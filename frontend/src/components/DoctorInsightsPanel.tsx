/**
 * Doctor-facing insights panel.
 *
 * Shows clinically relevant findings from the pipeline analysis:
 *  - Cell composition breakdown
 *  - Biomarker expression & flagged markers
 *  - Spatial patterns & tissue classification
 *  - Clinical recommendations & follow-up
 *
 * Data is derived from the demo pipeline outputs.
 */

import { useState } from "react";
import type { Artifact, PipelineConfig } from "../types";
import type { PipelineReport } from "../reportTemplates";
import ReportDrawer from "./ReportDrawer";
import AskableInsight from "./AskableInsight";
import type { InsightContext } from "./AskableInsight";

interface Props {
  artifacts: Artifact[];
  pipeline: PipelineConfig;
  reports: PipelineReport[];
  onAskAgent: (ctx: InsightContext) => void;
  pipelineRunning?: boolean;
}

type Tab = "findings" | "biomarkers" | "pipeline" | "data";

/* ── Static demo findings (derived from one_core_demo outputs) ─── */

const CELL_POPULATIONS = [
  { name: "Stromal / Other", count: 2391, pct: 67.9, color: "bg-violet-500", markers: "Low marker expression overall", flag: null },
  { name: "Epithelial", count: 623, pct: 17.7, color: "bg-emerald-500", markers: "ECAD+, KERATIN+", flag: "possible carcinoma" },
  { name: "Macrophages / Monocytes", count: 506, pct: 14.4, color: "bg-amber-500", markers: "CD14+, CD163+, CD11B+", flag: "immune infiltrate" },
];

const BIOMARKER_FLAGS = [
  { marker: "ECAD", finding: "Elevated in Cluster 1 (epithelial)", significance: "Suggests epithelial-to-mesenchymal transition potential", severity: "moderate" as const },
  { marker: "CD163", finding: "Strong expression in macrophage population", significance: "M2-polarized macrophages — associated with immunosuppressive microenvironment", severity: "high" as const },
  { marker: "CD14", finding: "Co-expressed with CD163 in 14.4% of cells", significance: "Tumor-associated macrophage (TAM) signature", severity: "high" as const },
  { marker: "FDX1", finding: "Variably expressed across all clusters", significance: "Ferredoxin-1 linked to cuproptosis pathway — emerging therapeutic target", severity: "moderate" as const },
  { marker: "SMA", finding: "Focal expression in stromal cells", significance: "Cancer-associated fibroblast (CAF) activity in stroma", severity: "low" as const },
  { marker: "CD45", finding: "Low overall expression", significance: "Limited pan-leukocyte presence — low immune infiltration", severity: "moderate" as const },
];

const SPATIAL_FINDINGS = [
  { title: "Immune Compartmentalization", detail: "Macrophages cluster peripherally around epithelial nests rather than infiltrating them — suggests immune exclusion pattern." },
  { title: "Stromal Dominance", detail: "67.9% stromal content with fibroblastic/mesenchymal features. Desmoplastic reaction possible." },
  { title: "Epithelial Clustering", detail: "ECAD+ cells form tight clusters with sharp boundaries — consistent with adenocarcinoma morphology." },
];

const CLINICAL_RECS = [
  { priority: "high" as const, text: "Recommend IHC confirmation of adenocarcinoma with CK20/CDX2 panel" },
  { priority: "high" as const, text: "Evaluate PD-L1 expression on TAMs — potential checkpoint inhibitor candidate" },
  { priority: "moderate" as const, text: "Consider MSI/MMR testing given immune exclusion pattern" },
  { priority: "moderate" as const, text: "FDX1 expression warrants copper metabolism workup if cuproptosis-targeting therapy considered" },
  { priority: "low" as const, text: "SMA+ CAF population suggests potential TGF-β pathway involvement" },
];

export default function DoctorInsightsPanel({ artifacts, pipeline, reports, onAskAgent, pipelineRunning = false }: Props) {
  const [activeTab, setActiveTab] = useState<Tab>("findings");
  const [expandedImg, setExpandedImg] = useState<string | null>(null);

  const images = artifacts.filter((a) => a.type === "image");
  const tables = artifacts.filter((a) => a.type === "table");

  const tabs: { key: Tab; label: string; count?: number }[] = [
    { key: "findings", label: "Clinical Findings" },
    { key: "biomarkers", label: "Biomarkers" },
    { key: "pipeline", label: "Pipeline" },
    { key: "data", label: "Data", count: (images.length + tables.length) || undefined },
  ];

  return (
    <div className="flex flex-col h-full bg-surface">
      {/* ── Header + Tabs ────────────────────────────────── */}
      <div className="shrink-0 border-b border-border">
        <div className="flex items-center gap-3 px-5 pt-3 pb-0">
          <svg className="w-4 h-4 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M9.75 3.104v5.714a2.25 2.25 0 01-.659 1.591L5 14.5M9.75 3.104c-.251.023-.501.05-.75.082m.75-.082a24.301 24.301 0 014.5 0m0 0v5.714c0 .597.237 1.17.659 1.591L19.8 15.3M14.25 3.104c.251.023.501.05.75.082M19.8 15.3l-1.57.393A9.065 9.065 0 0112 15a9.065 9.065 0 00-6.23.693L5 14.5m14.8.8l1.402 1.402c1.232 1.232.65 3.318-1.067 3.611A48.309 48.309 0 0112 21c-2.773 0-5.491-.235-8.135-.687-1.718-.293-2.3-2.379-1.067-3.61L5 14.5" />
          </svg>
          <span className="text-sm font-medium text-fg">Clinical Insights</span>
          <span className="ml-auto px-2 py-0.5 rounded-full bg-accent/10 text-accent text-[10px] font-medium">
            Clinician View
          </span>
        </div>

        <div className="flex gap-0 px-5 mt-2">
          {tabs.map((tab) => (
            <button
              key={tab.key}
              onClick={() => setActiveTab(tab.key)}
              className={`px-4 py-2.5 text-xs font-medium transition-colors relative ${
                activeTab === tab.key ? "text-accent" : "text-fg-muted hover:text-fg-2"
              }`}
            >
              {tab.label}
              {tab.count && tab.count > 0 && (
                <span className={`ml-1.5 px-1.5 py-0.5 rounded-full text-[10px] ${
                  activeTab === tab.key ? "bg-accent/15 text-accent" : "bg-surface-3 text-fg-muted"
                }`}>
                  {tab.count}
                </span>
              )}
              {activeTab === tab.key && (
                <span className="absolute bottom-0 left-0 right-0 h-[2px] bg-accent rounded-full" />
              )}
            </button>
          ))}
        </div>
      </div>

      {/* ── Content ──────────────────────────────────────── */}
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
              The pipeline agent is processing your data. Clinical insights will appear here once analysis is complete. You can monitor progress in the terminal panel.
            </p>
          </div>
        </div>
      ) : (
        <div className="flex-1 overflow-y-auto min-h-0 p-5">
          {activeTab === "findings" && <FindingsTab onAsk={onAskAgent} />}
          {activeTab === "biomarkers" && <BiomarkersTab onAsk={onAskAgent} />}
          {activeTab === "pipeline" && <PipelineOverviewTab pipeline={pipeline} artifacts={artifacts} />}
          {activeTab === "data" && <DataArtifactsTab images={images} tables={tables} setExpandedImg={setExpandedImg} />}
        </div>
      )}

      {/* ── Report drawer at bottom ──────────────────────── */}
      <ReportDrawer reports={reports} />

      {/* ── Lightbox ─────────────────────────────────────── */}
      {expandedImg && (
        <div
          className="fixed inset-0 z-50 bg-black/85 backdrop-blur-sm flex items-center justify-center p-8 cursor-pointer"
          onClick={() => setExpandedImg(null)}
        >
          <img src={expandedImg} alt="Expanded" className="max-w-full max-h-full object-contain rounded-xl shadow-2xl" />
          <button className="absolute top-6 right-6 text-white/60 hover:text-white text-2xl transition-colors">&times;</button>
        </div>
      )}
    </div>
  );
}

/* ═══════════════════════════════════════════════════════
   FINDINGS TAB
   ═══════════════════════════════════════════════════════ */

function FindingsTab({ onAsk }: { onAsk: (ctx: InsightContext) => void }) {
  return (
    <div className="space-y-5">
      {/* Tissue classification banner */}
      <AskableInsight label="Tissue Classification" context="Tell me more about the tissue classification 'Mixed Tumor Type' — what does moderate confidence mean and what additional markers would clarify the diagnosis?" onAsk={onAsk}>
        <div className="bg-amber-500/10 border border-amber-500/20 rounded-xl p-4">
          <div className="flex items-start gap-3">
            <svg className="w-5 h-5 text-amber-500 shrink-0 mt-0.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M12 9v3.75m-9.303 3.376c-.866 1.5.217 3.374 1.948 3.374h14.71c1.73 0 2.813-1.874 1.948-3.374L13.949 3.378c-.866-1.5-3.032-1.5-3.898 0L2.697 16.126zM12 15.75h.007v.008H12v-.008z" />
            </svg>
            <div>
              <h3 className="text-sm font-semibold text-fg">Tissue Classification: Mixed Tumor Type</h3>
              <p className="text-xs text-fg-2 mt-1 leading-relaxed">
                Confidence: <span className="text-amber-500 font-medium">Moderate</span> — requires additional
                markers for definitive diagnosis. Pattern consistent with stromal-rich adenocarcinoma or
                desmoplastic carcinoma.
              </p>
            </div>
          </div>
        </div>
      </AskableInsight>

      {/* Cell composition */}
      <div className="bg-surface-1 rounded-xl border border-border p-5">
        <h3 className="text-xs font-semibold text-fg uppercase tracking-wider mb-4 flex items-center gap-2">
          <svg className="w-3.5 h-3.5 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M10.5 6a7.5 7.5 0 107.5 7.5h-7.5V6z" />
            <path strokeLinecap="round" strokeLinejoin="round" d="M13.5 10.5H21A7.5 7.5 0 0013.5 3v7.5z" />
          </svg>
          Cell Composition — 3,520 cells analyzed
        </h3>
        <div className="space-y-3">
          {CELL_POPULATIONS.map((pop) => (
            <AskableInsight
              key={pop.name}
              label={pop.name}
              context={`Explain the ${pop.name} cell population (${pop.pct}%, ${pop.count.toLocaleString()} cells). Markers: ${pop.markers}.${pop.flag ? ` Flag: ${pop.flag}.` : ""} What does this mean clinically?`}
              onAsk={onAsk}
            >
              <div>
                <div className="flex items-center justify-between mb-1">
                  <span className="text-xs text-fg-1 font-medium">{pop.name}</span>
                  <div className="flex items-center gap-2">
                    {pop.flag && (
                      <span className="px-2 py-0.5 rounded-full bg-amber-500/10 text-amber-500 text-[10px] font-medium">
                        {pop.flag}
                      </span>
                    )}
                    <span className="text-xs text-fg-muted">{pop.count.toLocaleString()} ({pop.pct}%)</span>
                  </div>
                </div>
                <div className="h-2 bg-surface-3 rounded-full overflow-hidden">
                  <div className={`h-full ${pop.color} rounded-full transition-all`} style={{ width: `${pop.pct}%` }} />
                </div>
                <p className="text-[10px] text-fg-muted mt-1">{pop.markers}</p>
              </div>
            </AskableInsight>
          ))}
        </div>
      </div>

      {/* Spatial patterns */}
      <div className="bg-surface-1 rounded-xl border border-border p-5">
        <h3 className="text-xs font-semibold text-fg uppercase tracking-wider mb-4 flex items-center gap-2">
          <svg className="w-3.5 h-3.5 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M9 6.75V15m6-6v8.25m.503 3.498l4.875-2.437c.381-.19.622-.58.622-1.006V4.82c0-.836-.88-1.38-1.628-1.006l-3.869 1.934c-.317.159-.69.159-1.006 0L9.503 3.252a1.125 1.125 0 00-1.006 0L3.622 5.689C3.24 5.88 3 6.27 3 6.695V19.18c0 .836.88 1.38 1.628 1.006l3.869-1.934c.317-.159.69-.159 1.006 0l4.994 2.497c.317.158.69.158 1.006 0z" />
          </svg>
          Spatial Patterns
        </h3>
        <div className="space-y-3">
          {SPATIAL_FINDINGS.map((f) => (
            <AskableInsight
              key={f.title}
              label={f.title}
              context={`Explain the spatial finding "${f.title}": ${f.detail} What is the clinical significance?`}
              onAsk={onAsk}
            >
              <div className="bg-surface rounded-lg border border-border p-3">
                <h4 className="text-xs font-semibold text-fg-1">{f.title}</h4>
                <p className="text-[11px] text-fg-2 mt-1 leading-relaxed">{f.detail}</p>
              </div>
            </AskableInsight>
          ))}
        </div>
      </div>

      {/* Clinical recommendations */}
      <div className="bg-surface-1 rounded-xl border border-border p-5">
        <h3 className="text-xs font-semibold text-fg uppercase tracking-wider mb-4 flex items-center gap-2">
          <svg className="w-3.5 h-3.5 text-accent-2" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M9 12.75L11.25 15 15 9.75m-3-7.036A11.959 11.959 0 013.598 6 11.99 11.99 0 003 9.749c0 5.592 3.824 10.29 9 11.623 5.176-1.332 9-6.03 9-11.622 0-1.31-.21-2.571-.598-3.751h-.152c-3.196 0-6.1-1.248-8.25-3.285z" />
          </svg>
          Recommendations
        </h3>
        <div className="space-y-2">
          {CLINICAL_RECS.map((rec, i) => (
            <AskableInsight
              key={i}
              label={`Recommendation — ${rec.priority}`}
              context={`Tell me more about this recommendation: "${rec.text}" (priority: ${rec.priority}). Why is this recommended and what would the next steps be?`}
              onAsk={onAsk}
            >
              <div className="flex items-start gap-3 p-2.5 rounded-lg hover:bg-surface transition-colors">
                <span className={`mt-0.5 w-2 h-2 rounded-full shrink-0 ${
                  rec.priority === "high" ? "bg-red-400" : rec.priority === "moderate" ? "bg-amber-400" : "bg-fg-muted"
                }`} />
                <p className="text-xs text-fg-1 leading-relaxed">{rec.text}</p>
              </div>
            </AskableInsight>
          ))}
        </div>
      </div>
    </div>
  );
}

/* ═══════════════════════════════════════════════════════
   BIOMARKERS TAB
   ═══════════════════════════════════════════════════════ */

function BiomarkersTab({ onAsk }: { onAsk: (ctx: InsightContext) => void }) {
  return (
    <div className="space-y-5">
      <div className="bg-surface-1 rounded-xl border border-border p-5">
        <h3 className="text-xs font-semibold text-fg uppercase tracking-wider mb-1">
          19-Marker Panel Analysis
        </h3>
        <p className="text-[11px] text-fg-muted mb-4">
          Flagged markers with clinical significance from single-cell quantification
        </p>

        <div className="space-y-3">
          {BIOMARKER_FLAGS.map((b) => (
            <AskableInsight
              key={b.marker}
              label={`${b.marker} Biomarker`}
              context={`Tell me about the ${b.marker} biomarker: "${b.finding}" — significance: "${b.significance}" (severity: ${b.severity}). What does this mean for diagnosis and treatment?`}
              onAsk={onAsk}
            >
              <div className="bg-surface rounded-xl border border-border p-4">
                <div className="flex items-center gap-2 mb-2">
                  <code className="px-2 py-0.5 rounded-md bg-accent/10 text-accent text-xs font-mono font-medium">
                    {b.marker}
                  </code>
                  <span className={`px-2 py-0.5 rounded-full text-[10px] font-medium ${
                    b.severity === "high"
                      ? "bg-red-500/10 text-red-400"
                      : b.severity === "moderate"
                        ? "bg-amber-500/10 text-amber-400"
                        : "bg-surface-3 text-fg-muted"
                  }`}>
                    {b.severity}
                  </span>
                </div>
                <p className="text-xs text-fg-1 font-medium">{b.finding}</p>
                <p className="text-[11px] text-fg-2 mt-1 leading-relaxed">{b.significance}</p>
              </div>
            </AskableInsight>
          ))}
        </div>
      </div>

      {/* Marker panel overview */}
      <div className="bg-surface-1 rounded-xl border border-border p-5">
        <h3 className="text-xs font-semibold text-fg uppercase tracking-wider mb-3">
          Full Marker Panel
        </h3>
        <div className="flex flex-wrap gap-1.5">
          {["DNA_1", "DNA_2", "FDX1", "CD357", "CD1D", "CD163", "CD3D", "CD31", "CD14", "KERATIN", "CD8A", "CD45", "SMA", "CD4", "CD11B", "ECAD", "LDH", "VDAC1", "IBA1"].map((m) => {
            const flagged = BIOMARKER_FLAGS.find((b) => b.marker === m);
            return (
              <span
                key={m}
                onClick={() => onAsk({ label: `${m} Marker`, context: `Tell me about the ${m} marker — what does it indicate and what were the findings from this analysis?` })}
                className={`px-2.5 py-1 rounded-full text-[11px] font-mono border cursor-pointer hover:ring-1 hover:ring-accent/40 transition-all ${
                  flagged
                    ? flagged.severity === "high"
                      ? "bg-red-500/5 border-red-500/20 text-red-400"
                      : flagged.severity === "moderate"
                        ? "bg-amber-500/5 border-amber-500/20 text-amber-400"
                        : "bg-surface-2 border-border text-fg-2"
                    : "bg-surface-2 border-border text-fg-muted"
                }`}
                title="Click to ask agent"
              >
                {m}
              </span>
            );
          })}
        </div>
      </div>
    </div>
  );
}

/* ═══════════════════════════════════════════════════════
   PIPELINE TAB (reuse from old InsightsPanel)
   ═══════════════════════════════════════════════════════ */

function PipelineOverviewTab({ pipeline, artifacts }: { pipeline: PipelineConfig; artifacts: Artifact[] }) {
  const imageCount = artifacts.filter((a) => a.type === "image").length;
  const hasAny = artifacts.length > 0;
  const activeStage = hasAny
    ? Math.min(Math.floor((imageCount + 1) * (pipeline.stages.length / 4)), pipeline.stages.length - 1)
    : 0;

  return (
    <div className="space-y-6">
      <div className="bg-surface-1 rounded-xl border border-border p-5">
        <h3 className="text-sm font-semibold mb-1.5 text-accent">{pipeline.label}</h3>
        <p className="text-xs text-fg-2 leading-relaxed">{pipeline.description}</p>
        <div className="mt-3 flex items-center gap-1.5 text-[11px] text-fg-muted">
          <span>Input:</span>
          <code className="bg-surface-2 px-2 py-0.5 rounded-md text-fg-2 font-mono">{pipeline.inputLabel}</code>
        </div>
      </div>

      <div>
        <h4 className="text-xs font-medium text-fg-muted uppercase tracking-wider mb-4">Pipeline Stages</h4>
        <div className="space-y-0">
          {pipeline.stages.map((stage, i) => {
            const isComplete = i < activeStage;
            const isCurrent = i === activeStage && hasAny;
            return (
              <div key={stage} className="flex items-stretch">
                <div className="flex flex-col items-center mr-3 w-5">
                  <div className={`w-2.5 h-2.5 rounded-full border-2 shrink-0 ${
                    isComplete ? "bg-accent-2 border-accent-2" : isCurrent ? "bg-transparent border-accent status-pulse" : "bg-transparent border-fg-muted/40"
                  }`} />
                  {i < pipeline.stages.length - 1 && (
                    <div className={`w-px flex-1 min-h-[28px] ${isComplete ? "bg-accent-2/30" : "bg-border"}`} />
                  )}
                </div>
                <div className="pb-5">
                  <span className={`text-xs ${isComplete ? "text-accent-2" : isCurrent ? "text-fg font-medium" : "text-fg-muted"}`}>
                    {stage}
                  </span>
                  {isCurrent && <span className="ml-2 text-[10px] text-accent/60">in progress</span>}
                  {isComplete && <span className="ml-2 text-[10px] text-accent-2/40">done</span>}
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}

/* ═══════════════════════════════════════════════════════
   DATA TAB
   ═══════════════════════════════════════════════════════ */

function DataArtifactsTab({
  images,
  tables,
  setExpandedImg,
}: {
  images: Artifact[];
  tables: Artifact[];
  setExpandedImg: (v: string | null) => void;
}) {
  if (images.length === 0 && tables.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center h-full text-center gap-4 opacity-40">
        <svg className="w-12 h-12 text-fg-muted" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={0.75}>
          <path strokeLinecap="round" strokeLinejoin="round" d="M3.75 3v11.25A2.25 2.25 0 006 16.5h2.25M3.75 3h-1.5m1.5 0h16.5m0 0h1.5m-1.5 0v11.25A2.25 2.25 0 0118 16.5h-2.25m-7.5 0h7.5m-7.5 0l-1 3m8.5-3l1 3m0 0l.5 1.5m-.5-1.5h-9.5m0 0l-.5 1.5" />
        </svg>
        <p className="text-xs text-fg-muted max-w-[260px] leading-relaxed">
          Plots and data tables will appear here as the pipeline generates them
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      {images.length > 0 && (
        <div className="grid grid-cols-1 xl:grid-cols-2 gap-3">
          {images.map((img) => (
            <div
              key={img.id}
              className="group rounded-xl border border-border bg-surface-1 overflow-hidden cursor-pointer hover:border-accent/40 transition-all hover:shadow-lg hover:shadow-accent/5"
              onClick={() => setExpandedImg(img.data)}
            >
              <img src={img.data} alt={img.label || "Plot"} className="w-full h-auto" />
              {img.label && (
                <div className="px-3 py-2.5 text-xs text-fg-muted border-t border-border">
                  {img.label}
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
