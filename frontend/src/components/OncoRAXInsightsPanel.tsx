/**
 * OncoRAX doctor-facing insights panel.
 *
 * Structured from cancer4_full_report.json with tabs:
 *  - Findings: 8 radiological findings with confidence bars
 *  - Differential: differential diagnosis table
 *  - Comparisons: retrieved similar cases
 *  - Visualizations: 5 cancer4 PNGs
 *
 * All items wrapped with AskableInsight for click-to-ask-agent.
 */

import { useState } from "react";
import type { PipelineReport } from "../reportTemplates";
import ReportDrawer from "./ReportDrawer";
import AskableInsight from "./AskableInsight";
import type { InsightContext } from "./AskableInsight";

interface Props {
  reports: PipelineReport[];
  onAskAgent: (ctx: InsightContext) => void;
  pipelineRunning?: boolean;
}

/* ── Static data from cancer4_full_report.json ─────────── */

const FINDINGS = [
  { name: "Opacity", location: null, confidence: 0.8, count: 1 },
  { name: "Opacities", location: "mediastinum", confidence: 0.8, count: 1 },
  { name: "Atelectasis", location: null, confidence: 0.8, count: 2 },
  { name: "Mass", location: null, confidence: 0.8, count: 2 },
  { name: "Nodule", location: null, confidence: 0.8, count: 2 },
];

const IMPRESSION =
  "The X-ray suggests the presence of a significant mass, along with lung opacities " +
  "and possible enlargement of the mediastinum. There is also a moderate likelihood of " +
  "nodule presence, consolidation, infiltration, and emphysema. These findings could be " +
  "indicative of a malignant process, but further clinical correlation and possibly " +
  "additional imaging or biopsy may be needed for definitive diagnosis.";

const UNCERTAINTY_NOTES = [
  "Impression contains uncertain language. Additional evaluation may be needed.",
];

const RECOMMENDATIONS =
  "Consider clinical correlation for mass/nodule. Additional evaluation recommended for: " +
  "heart size, pneumothorax, mediastinal shift.";

const DIFFERENTIAL = [
  { condition: "Mass/Nodule", probability: 0.9998, supporting: ["opacity", "mass", "nodule"] },
  { condition: "Atelectasis", probability: 0.0001, supporting: ["opacity"] },
  { condition: "Pleural Effusion", probability: 0.0, supporting: [] },
  { condition: "Pulmonary Edema", probability: 0.0, supporting: ["opacity"] },
  { condition: "Pneumonia", probability: 0.0, supporting: ["opacity"] },
  { condition: "Pneumothorax", probability: 0.0, supporting: [] },
  { condition: "Cardiomegaly", probability: 0.0, supporting: [] },
  { condition: "Normal", probability: 0.0, supporting: [] },
];

const RETRIEVAL_CARDS = [
  { caseId: "00020622_003", similarity: 0.285, diffs: ["Missing: opacities, atelectasis", "Extra: pleural_effusion, pneumothorax"], why: "5 word overlap, 3 matching findings" },
  { caseId: "00022977_009", similarity: 0.285, diffs: ["Missing: opacities, atelectasis", "Extra: pleural_effusion"], why: "5 word overlap, 3 matching findings" },
  { caseId: "00011782_005", similarity: 0.285, diffs: ["Missing: opacities, atelectasis", "Extra: pleural_effusion"], why: "5 word overlap, 3 matching findings" },
  { caseId: "00010007_017", similarity: 0.276, diffs: ["Missing: opacities, atelectasis", "Extra: pleural_effusion"], why: "4 word overlap, 3 matching findings" },
  { caseId: "00019306_001", similarity: 0.196, diffs: ["Missing: opacities, atelectasis"], why: "4 word overlap, 2 matching findings" },
];

const VIZ_IMAGES = [
  { src: "/api/OncoRAX/logs/visualizations/annotated_xray_cancer4.png", caption: "Annotated X-Ray" },
  { src: "/api/OncoRAX/logs/visualizations/confidence_dist_cancer4.png", caption: "Confidence Distribution" },
  { src: "/api/OncoRAX/logs/visualizations/differential_chart_cancer4.png", caption: "Differential Diagnosis Chart" },
  { src: "/api/OncoRAX/logs/visualizations/finding_stats_cancer4.png", caption: "Finding Statistics" },
  { src: "/api/OncoRAX/logs/visualizations/regional_heatmap_cancer4.png", caption: "Regional Heatmap" },
];

type Tab = "findings" | "differential" | "comparisons" | "visualizations";

export default function OncoRAXInsightsPanel({ reports, onAskAgent, pipelineRunning = false }: Props) {
  const [activeTab, setActiveTab] = useState<Tab>("findings");
  const [expandedImg, setExpandedImg] = useState<string | null>(null);

  const onAsk = onAskAgent;

  const TABS: { id: Tab; label: string }[] = [
    { id: "findings", label: "Findings" },
    { id: "differential", label: "Differential" },
    { id: "comparisons", label: "Comparisons" },
    { id: "visualizations", label: "Visualizations" },
  ];

  return (
    <div className="h-full flex flex-col bg-surface overflow-hidden">
      {/* Header */}
      <div className="shrink-0 px-5 pt-4 pb-2 border-b border-border">
        <div className="flex items-center justify-between mb-3">
          <div>
            <h2 className="text-sm font-semibold text-fg tracking-tight flex items-center gap-2">
              <svg className="w-4 h-4 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M2.036 12.322a1.012 1.012 0 010-.639C3.423 7.51 7.36 4.5 12 4.5c4.638 0 8.573 3.007 9.963 7.178.07.207.07.431 0 .639C20.577 16.49 16.64 19.5 12 19.5c-4.638 0-8.573-3.007-9.963-7.178z" />
                <path strokeLinecap="round" strokeLinejoin="round" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
              </svg>
              OncoRAX Radiology Report
            </h2>
            <p className="text-[11px] text-fg-muted mt-0.5">cancer4.png — Chest X-ray Analysis</p>
          </div>
          <span className="text-[10px] text-fg-muted bg-surface-2 px-2 py-1 rounded-full">
            5 unique findings &middot; 80% confidence
          </span>
        </div>

        {/* Tabs */}
        <div className="flex gap-1">
          {TABS.map((t) => (
            <button
              key={t.id}
              onClick={() => setActiveTab(t.id)}
              className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-all ${
                activeTab === t.id
                  ? "bg-accent text-white"
                  : "text-fg-muted hover:text-fg hover:bg-surface-2"
              }`}
            >
              {t.label}
            </button>
          ))}
        </div>
      </div>

      {/* Content */}
      {pipelineRunning ? (
        <div className="flex-1 flex items-center justify-center min-h-0 p-5">
          <div className="flex flex-col items-center gap-4 text-center max-w-sm">
            <div className="w-14 h-14 rounded-2xl bg-accent-2/10 flex items-center justify-center">
              <svg className="w-7 h-7 text-accent-2 animate-spin" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M16.023 9.348h4.992v-.001M2.985 19.644v-4.992m0 0h4.992m-4.993 0l3.181 3.183a8.25 8.25 0 0013.803-3.7M4.031 9.865a8.25 8.25 0 0113.803-3.7l3.181 3.182M2.985 19.644l3.181-3.183" />
              </svg>
            </div>
            <h3 className="text-lg font-semibold text-fg">Analysis In Progress</h3>
            <p className="text-sm text-fg-muted leading-relaxed">
              The OncoRAX agent is analyzing the X-ray image. Radiology findings will appear here once the analysis is complete. You can monitor progress in the terminal panel.
            </p>
          </div>
        </div>
      ) : (
        <div className="flex-1 overflow-y-auto px-5 py-4 space-y-4">
          {activeTab === "findings" && <FindingsTab onAsk={onAsk} />}
          {activeTab === "differential" && <DifferentialTab onAsk={onAsk} />}
          {activeTab === "comparisons" && <ComparisonsTab onAsk={onAsk} />}
          {activeTab === "visualizations" && (
            <VisualizationsTab onAsk={onAsk} expandedImg={expandedImg} setExpandedImg={setExpandedImg} />
          )}
        </div>
      )}

      {/* Report drawer */}
      {reports.length > 0 && <ReportDrawer reports={reports} />}

      {/* Lightbox */}
      {expandedImg && (
        <div
          className="fixed inset-0 z-50 bg-black/80 flex items-center justify-center p-8 cursor-pointer"
          onClick={() => setExpandedImg(null)}
        >
          <img src={expandedImg} alt="" className="max-w-full max-h-full rounded-lg shadow-2xl" />
        </div>
      )}
    </div>
  );
}

/* ═══════════════════════════════════════════════════════
   FINDINGS TAB
   ═══════════════════════════════════════════════════════ */

function FindingsTab({ onAsk }: { onAsk: (c: InsightContext) => void }) {
  return (
    <>
      {/* Impression banner */}
      <AskableInsight
        label="Impression"
        context={`Tell me more about this impression: "${IMPRESSION}" — what additional imaging would you recommend?`}
        onAsk={onAsk}
      >
        <div className="bg-amber-500/10 border border-amber-500/20 rounded-xl p-4">
          <div className="flex items-center gap-2 mb-2">
            <svg className="w-4 h-4 text-amber-500" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M12 9v3.75m-9.303 3.376c-.866 1.5.217 3.374 1.948 3.374h14.71c1.73 0 2.813-1.874 1.948-3.374L13.949 3.378c-.866-1.5-3.032-1.5-3.898 0L2.697 16.126zM12 15.75h.007v.008H12v-.008z" />
            </svg>
            <span className="text-xs font-semibold text-amber-500">Impression</span>
          </div>
          <p className="text-xs text-fg-1 leading-relaxed">{IMPRESSION}</p>
        </div>
      </AskableInsight>

      {/* Uncertainty */}
      {UNCERTAINTY_NOTES.map((note, i) => (
        <div key={i} className="bg-surface-2 border border-border rounded-xl px-4 py-3">
          <p className="text-[11px] text-fg-muted italic">{note}</p>
        </div>
      ))}

      {/* Findings list */}
      <div className="space-y-2">
        <h3 className="text-xs font-semibold text-fg-muted uppercase tracking-wider">Structured Findings</h3>
        {FINDINGS.map((f, i) => (
          <AskableInsight
            key={i}
            label={f.name}
            context={`What does "${f.name}" finding mean${f.location ? ` in the ${f.location}` : ""}? Confidence is ${Math.round(f.confidence * 100)}%. What are the clinical implications?`}
            onAsk={onAsk}
          >
            <div className="flex items-center gap-3 bg-surface-1 rounded-xl px-4 py-3 border border-border">
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2">
                  <span className="text-xs font-semibold text-fg">{f.name}</span>
                  {f.count > 1 && (
                    <span className="text-[10px] text-accent font-medium bg-accent/10 px-1.5 py-0.5 rounded">
                      ×{f.count}
                    </span>
                  )}
                  {f.location && (
                    <span className="text-[10px] text-fg-muted bg-surface-2 px-1.5 py-0.5 rounded">
                      {f.location}
                    </span>
                  )}
                </div>
              </div>
              <div className="flex items-center gap-2 shrink-0">
                <div className="w-24 h-2 rounded-full bg-surface-3 overflow-hidden">
                  <div
                    className="h-full rounded-full bg-accent transition-all"
                    style={{ width: `${f.confidence * 100}%` }}
                  />
                </div>
                <span className="text-[10px] font-mono text-fg-2 w-8 text-right">
                  {Math.round(f.confidence * 100)}%
                </span>
              </div>
            </div>
          </AskableInsight>
        ))}
      </div>

      {/* Recommendations */}
      <AskableInsight
        label="Recommendations"
        context={`Explain the recommended follow-up: "${RECOMMENDATIONS}" — what tests should be prioritized?`}
        onAsk={onAsk}
      >
        <div className="bg-accent/5 border border-accent/20 rounded-xl p-4">
          <h3 className="text-xs font-semibold text-accent mb-2 flex items-center gap-1.5">
            <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M9 12.75L11.25 15 15 9.75M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            Recommendations
          </h3>
          <p className="text-xs text-fg-1 leading-relaxed">{RECOMMENDATIONS}</p>
        </div>
      </AskableInsight>
    </>
  );
}

/* ═══════════════════════════════════════════════════════
   DIFFERENTIAL TAB
   ═══════════════════════════════════════════════════════ */

function DifferentialTab({ onAsk }: { onAsk: (c: InsightContext) => void }) {
  return (
    <div className="space-y-2">
      <h3 className="text-xs font-semibold text-fg-muted uppercase tracking-wider mb-3">
        Differential Diagnosis
      </h3>
      {DIFFERENTIAL.map((d, i) => (
        <AskableInsight
          key={i}
          label={d.condition}
          context={`Tell me more about the differential diagnosis "${d.condition}" with probability ${(d.probability * 100).toFixed(2)}%. What does this mean clinically?`}
          onAsk={onAsk}
        >
          <div className="flex items-center gap-3 bg-surface-1 rounded-xl px-4 py-3 border border-border">
            <div className="w-5 text-center">
              <span className="text-[10px] font-bold text-fg-muted">{i + 1}</span>
            </div>
            <div className="flex-1 min-w-0">
              <span className="text-xs font-semibold text-fg">{d.condition}</span>
              {d.supporting.length > 0 && (
                <p className="text-[10px] text-fg-muted mt-0.5">
                  Supported by: {d.supporting.join(", ")}
                </p>
              )}
            </div>
            <div className="flex items-center gap-2 shrink-0">
              <div className="w-20 h-2 rounded-full bg-surface-3 overflow-hidden">
                <div
                  className={`h-full rounded-full transition-all ${
                    d.probability > 0.5 ? "bg-red-500" : d.probability > 0.001 ? "bg-amber-500" : "bg-surface-3"
                  }`}
                  style={{ width: `${Math.max(d.probability * 100, d.probability > 0 ? 2 : 0)}%` }}
                />
              </div>
              <span className="text-[10px] font-mono text-fg-2 w-14 text-right">
                {(d.probability * 100).toFixed(2)}%
              </span>
            </div>
          </div>
        </AskableInsight>
      ))}
    </div>
  );
}

/* ═══════════════════════════════════════════════════════
   COMPARISONS TAB
   ═══════════════════════════════════════════════════════ */

function ComparisonsTab({ onAsk }: { onAsk: (c: InsightContext) => void }) {
  return (
    <div className="space-y-3">
      <h3 className="text-xs font-semibold text-fg-muted uppercase tracking-wider mb-3">
        Retrieved Similar Cases
      </h3>
      {RETRIEVAL_CARDS.map((c, i) => (
        <AskableInsight
          key={i}
          label={`Case ${c.caseId}`}
          context={`Tell me more about the comparison with Case ${c.caseId} (similarity ${(c.similarity * 100).toFixed(1)}%). Key differences: ${c.diffs.join("; ")}. What does this comparison tell us?`}
          onAsk={onAsk}
        >
          <div className="bg-surface-1 border border-border rounded-xl p-4">
            <div className="flex items-center justify-between mb-2">
              <span className="text-xs font-semibold text-fg">Case {c.caseId}</span>
              <span className="text-[10px] font-mono text-accent bg-accent/10 px-2 py-0.5 rounded-full">
                {(c.similarity * 100).toFixed(1)}% similar
              </span>
            </div>
            <p className="text-[10px] text-fg-muted mb-2">{c.why}</p>
            <div className="flex flex-wrap gap-1">
              {c.diffs.map((d, j) => (
                <span key={j} className="text-[10px] text-fg-2 bg-surface-2 px-2 py-0.5 rounded">
                  {d}
                </span>
              ))}
            </div>
          </div>
        </AskableInsight>
      ))}
    </div>
  );
}

/* ═══════════════════════════════════════════════════════
   VISUALIZATIONS TAB
   ═══════════════════════════════════════════════════════ */

function VisualizationsTab({
  onAsk,
  expandedImg,
  setExpandedImg,
}: {
  onAsk: (c: InsightContext) => void;
  expandedImg: string | null;
  setExpandedImg: (v: string | null) => void;
}) {
  return (
    <div className="space-y-3">
      <h3 className="text-xs font-semibold text-fg-muted uppercase tracking-wider mb-3">
        Pipeline Visualizations
      </h3>
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
        {VIZ_IMAGES.map((img, i) => (
          <AskableInsight
            key={i}
            label={img.caption}
            context={`Explain this visualization: "${img.caption}" — what does it show about the patient's X-ray findings?`}
            onAsk={onAsk}
          >
            <div
              className="group/img rounded-xl border border-border bg-surface-1 overflow-hidden cursor-pointer hover:border-accent/40 transition-all hover:shadow-lg hover:shadow-accent/5"
              onClick={() => setExpandedImg(img.src)}
            >
              <img
                src={img.src}
                alt={img.caption}
                className="w-full h-auto"
                loading="lazy"
              />
              <div className="px-3 py-2 text-[10px] text-fg-muted border-t border-border">
                {img.caption}
              </div>
            </div>
          </AskableInsight>
        ))}
      </div>
    </div>
  );
}
