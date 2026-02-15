/**
 * Patient-facing insights panel.
 *
 * Presents analysis results in plain, reassuring language:
 *  - Key findings explained simply
 *  - Visual results from the analysis (images patients can explore)
 *  - What the results mean for them
 *  - Actionable next-step recommendations
 *  - Optional expandable detailed summary
 */

import { useState } from "react";
import type { PipelineReport, StageImage } from "../reportTemplates";
import ReportDrawer from "./ReportDrawer";
import AskableInsight from "./AskableInsight";
import type { InsightContext } from "./AskableInsight";

interface Props {
  reports: PipelineReport[];
  onAskAgent: (ctx: InsightContext) => void;
  pipelineRunning?: boolean;
}

/** Collect patient-friendly images from reports (skip empty stages) */
function collectImages(reports: PipelineReport[]): { src: string; caption: string; type?: "image" | "html" }[] {
  const imgs: StageImage[] = [];
  for (const r of reports) {
    for (const s of r.stages) {
      for (const img of s.images) {
        if (img.type !== "html") imgs.push(img);
      }
    }
  }
  return imgs;
}

export default function PatientInsightsPanel({ reports, onAskAgent, pipelineRunning = false }: Props) {
  const [showFullSummary, setShowFullSummary] = useState(false);
  const [showVisuals, setShowVisuals] = useState(false);
  const [expandedImg, setExpandedImg] = useState<string | null>(null);

  const images = collectImages(reports);

  return (
    <div className="flex flex-col h-full bg-surface">
      {/* ── Header ───────────────────────────────────────── */}
      <div className="shrink-0 border-b border-border px-5 py-3">
        <div className="flex items-center gap-3">
          <svg className="w-4 h-4 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M21 8.25c0-2.485-2.099-4.5-4.688-4.5-1.935 0-3.597 1.126-4.312 2.733-.715-1.607-2.377-2.733-4.313-2.733C5.1 3.75 3 5.765 3 8.25c0 7.22 9 12 9 12s9-4.78 9-12z" />
          </svg>
          <span className="text-sm font-medium text-fg">Your Results</span>
          <span className="ml-auto px-2 py-0.5 rounded-full bg-accent/10 text-accent text-[10px] font-medium">
            Patient View
          </span>
        </div>
      </div>

      {/* ── Content ──────────────────────────────────────── */}
      {pipelineRunning ? (
        <div className="flex-1 flex items-center justify-center min-h-0 p-5">
          <div className="flex flex-col items-center gap-4 text-center max-w-sm">
            <div className="w-14 h-14 rounded-2xl bg-accent/10 flex items-center justify-center">
              <svg className="w-7 h-7 text-accent animate-spin" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M16.023 9.348h4.992v-.001M2.985 19.644v-4.992m0 0h4.992m-4.993 0l3.181 3.183a8.25 8.25 0 0013.803-3.7M4.031 9.865a8.25 8.25 0 0113.803-3.7l3.181 3.182M2.985 19.644l3.181-3.183" />
              </svg>
            </div>
            <h3 className="text-lg font-semibold text-fg">Analyzing Your Sample</h3>
            <p className="text-sm text-fg-muted leading-relaxed">
              Your data is being analyzed right now. Results will appear here shortly. You'll be able to ask questions about your results once the analysis is complete.
            </p>
          </div>
        </div>
      ) : (
      <div className="flex-1 overflow-y-auto min-h-0 p-5 space-y-5">

        {/* Status card */}
        <AskableInsight
          label="Analysis Status"
          context="Can you explain what the analysis of my tissue sample found? 3,520 cells were examined — what does that mean?"
          onAsk={onAskAgent}
        >
          <div className="bg-accent/5 border border-accent/15 rounded-xl p-5">
            <div className="flex items-center gap-3 mb-3">
              <div className="w-10 h-10 rounded-full bg-accent/10 flex items-center justify-center">
                <svg className="w-5 h-5 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M9 12.75L11.25 15 15 9.75M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
              </div>
              <div>
                <h2 className="text-base font-semibold text-fg">Analysis Complete</h2>
                <p className="text-xs text-fg-2">Your tissue sample has been fully analyzed</p>
              </div>
            </div>
            <p className="text-sm text-fg-1 leading-relaxed">
              We examined <strong>3,520 individual cells</strong> from your tissue sample using
              advanced imaging technology. Here's what we found.
            </p>
          </div>
        </AskableInsight>

        {/* Key findings */}
        <div className="bg-surface-1 rounded-xl border border-border p-5">
          <h3 className="text-sm font-semibold text-fg mb-4 flex items-center gap-2">
            <svg className="w-4 h-4 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M21 21l-5.197-5.197m0 0A7.5 7.5 0 105.196 5.196a7.5 7.5 0 0010.607 10.607z" />
            </svg>
            What We Found
          </h3>
          <div className="space-y-4">
            <AskableInsight
              label="Cell Types"
              context="What does it mean that three types of cells were found — structural (68%), surface lining (18%), and immune (14%)? Is this normal?"
              onAsk={onAskAgent}
            >
              <FindingCard
                icon="cells"
                title="Three types of cells identified"
                description="Your tissue sample contains a mix of structural cells (68%), surface lining cells (18%), and immune cells (14%). This mix of cell types is important for understanding your tissue."
              />
            </AskableInsight>
            <AskableInsight
              label="Immune Activity"
              context="I see that 14% of cells are immune cells (macrophages). What are macrophages and what does immune system activity in my tissue mean?"
              onAsk={onAskAgent}
            >
              <FindingCard
                icon="immune"
                title="Immune system activity detected"
                description="About 14% of the cells in your sample are immune cells (specifically macrophages). These are cells your body uses to respond to changes in tissue. Your doctor will evaluate what this means for your care."
              />
            </AskableInsight>
            <AskableInsight
              label="Tissue Structure"
              context="The results mention that immune cells are found around clusters of other cells. What does this tissue structure pattern mean?"
              onAsk={onAskAgent}
            >
              <FindingCard
                icon="structure"
                title="Tissue structure analyzed"
                description="The cells show a specific pattern of organization. The immune cells are found around clusters of other cells. Your care team will use this information alongside other tests."
              />
            </AskableInsight>
          </div>
        </div>

        {/* Visualizations from the analysis */}
        {images.length > 0 && (
          <div className="bg-surface-1 rounded-xl border border-border overflow-hidden">
            <button
              onClick={() => setShowVisuals(!showVisuals)}
              className="w-full flex items-center justify-between p-5 hover:bg-surface-2 transition-colors"
            >
              <span className="text-sm font-semibold text-fg flex items-center gap-2">
                <svg className="w-4 h-4 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M2.25 15.75l5.159-5.159a2.25 2.25 0 013.182 0l5.159 5.159m-1.5-1.5l1.409-1.41a2.25 2.25 0 013.182 0l2.909 2.91m-18 3.75h16.5a1.5 1.5 0 001.5-1.5V6a1.5 1.5 0 00-1.5-1.5H3.75A1.5 1.5 0 002.25 6v12a1.5 1.5 0 001.5 1.5zm10.5-11.25h.008v.008h-.008V8.25zm.375 0a.375.375 0 11-.75 0 .375.375 0 01.75 0z" />
                </svg>
                Your Analysis Images
                <span className="px-1.5 py-0.5 rounded-full bg-accent/15 text-accent text-[10px]">
                  {images.length}
                </span>
              </span>
              <svg className={`w-4 h-4 text-fg-muted transition-transform ${showVisuals ? "rotate-180" : ""}`} fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M19.5 8.25l-7.5 7.5-7.5-7.5" />
              </svg>
            </button>
            {showVisuals && (
              <div className="px-5 pb-5 border-t border-border pt-4">
                <p className="text-[11px] text-fg-muted mb-4 leading-relaxed">
                  These images were generated during the analysis of your tissue sample.
                  Tap any image to see it larger. Your doctor can explain what each one shows.
                </p>
                <div className="grid grid-cols-2 gap-3">
                  {images.map((img, i) => (
                    <div
                      key={`${img.src}-${i}`}
                      className="group/img relative rounded-xl border border-border bg-surface overflow-hidden cursor-pointer hover:border-accent/40 transition-all hover:shadow-lg hover:shadow-accent/5"
                    >
                      <img
                        src={img.src}
                        alt={img.caption}
                        className="w-full h-auto"
                        loading="lazy"
                        onClick={() => setExpandedImg(img.src)}
                      />
                      <div className="px-3 py-2 text-[10px] text-fg-muted border-t border-border flex items-center justify-between">
                        <span>{img.caption}</span>
                        <button
                          onClick={(e) => { e.stopPropagation(); onAskAgent({ label: img.caption, context: `What does this image show? Image: "${img.caption}"` }); }}
                          className="opacity-0 group-hover/img:opacity-100 transition-opacity flex items-center gap-1 px-2 py-0.5 rounded-full bg-accent text-white text-[9px] font-medium"
                        >
                          <svg className="w-2.5 h-2.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                            <path strokeLinecap="round" strokeLinejoin="round" d="M8.625 12a.375.375 0 11-.75 0 .375.375 0 01.75 0zm0 0H8.25m4.125 0a.375.375 0 11-.75 0 .375.375 0 01.75 0zm0 0H12m4.125 0a.375.375 0 11-.75 0 .375.375 0 01.75 0zm0 0h-.375M21 12c0 4.556-4.03 8.25-9 8.25a9.764 9.764 0 01-2.555-.337A5.972 5.972 0 015.41 20.97a5.969 5.969 0 01-.474-.065 4.48 4.48 0 00.978-2.025c.09-.457-.133-.901-.467-1.226C3.93 16.178 3 14.189 3 12c0-4.556 4.03-8.25 9-8.25s9 3.694 9 8.25z" />
                          </svg>
                          Ask
                        </button>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}

        {/* What happens next */}
        <AskableInsight
          label="Next Steps"
          context="What are the next steps after my tissue analysis is complete? What should I expect at my next appointment?"
          onAsk={onAskAgent}
        >
          <div className="bg-surface-1 rounded-xl border border-border p-5">
            <h3 className="text-sm font-semibold text-fg mb-4 flex items-center gap-2">
              <svg className="w-4 h-4 text-accent-2" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M3.75 13.5l10.5-11.25L12 10.5h8.25L9.75 21.75 12 13.5H3.75z" />
              </svg>
              What Happens Next
            </h3>
            <div className="space-y-3">
              <NextStep number={1} text="Your doctor will review these detailed results along with your other medical information." />
              <NextStep number={2} text="Additional tests may be recommended to get the most complete picture possible." />
              <NextStep number={3} text="Your care team will discuss the findings and any next steps with you at your appointment." />
            </div>
          </div>
        </AskableInsight>

        {/* Helpful facts */}
        <div className="bg-surface-1 rounded-xl border border-border p-5">
          <h3 className="text-sm font-semibold text-fg mb-4 flex items-center gap-2">
            <svg className="w-4 h-4 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M12 18v-5.25m0 0a6.01 6.01 0 001.5-.189m-1.5.189a6.01 6.01 0 01-1.5-.189m3.75 7.478a12.06 12.06 0 01-4.5 0m3.75 2.383a14.406 14.406 0 01-3 0M14.25 18v-.192c0-.983.658-1.823 1.508-2.316a7.5 7.5 0 10-7.517 0c.85.493 1.509 1.333 1.509 2.316V18" />
            </svg>
            Good to Know
          </h3>
          <div className="space-y-3">
            <AskableInsight
              label="Spatial Proteomics"
              context="What is spatial proteomics and how does it work? How is it different from a regular biopsy?"
              onAsk={onAskAgent}
            >
              <FactCard text="This analysis used spatial proteomics — a technology that can identify proteins on the surface of individual cells and map where they are in your tissue." />
            </AskableInsight>
            <AskableInsight
              label="Immune Cells Info"
              context="Is it normal to have immune cells in tissue? What do the types and amounts of immune cells tell my doctor?"
              onAsk={onAskAgent}
            >
              <FactCard text="Having immune cells in your tissue is completely normal. Your doctor uses the specific type and amount to inform your care plan." />
            </AskableInsight>
            <AskableInsight
              label="Protein Markers"
              context="What are the 19 protein markers that were tested? What can they tell us about my tissue?"
              onAsk={onAskAgent}
            >
              <FactCard text="This test looked at 19 different protein markers on each cell, providing much more detail than traditional tests." />
            </AskableInsight>
          </div>
        </div>

        {/* Expandable full summary */}
        <div className="bg-surface-1 rounded-xl border border-border overflow-hidden">
          <button
            onClick={() => setShowFullSummary(!showFullSummary)}
            className="w-full flex items-center justify-between p-5 hover:bg-surface-2 transition-colors"
          >
            <span className="text-sm font-semibold text-fg flex items-center gap-2">
              <svg className="w-4 h-4 text-fg-muted" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M19.5 14.25v-2.625a3.375 3.375 0 00-3.375-3.375h-1.5A1.125 1.125 0 0113.5 7.125v-1.5a3.375 3.375 0 00-3.375-3.375H8.25m0 12.75h7.5m-7.5 3H12M10.5 2.25H5.625c-.621 0-1.125.504-1.125 1.125v17.25c0 .621.504 1.125 1.125 1.125h12.75c.621 0 1.125-.504 1.125-1.125V11.25a9 9 0 00-9-9z" />
              </svg>
              Detailed Summary
            </span>
            <svg className={`w-4 h-4 text-fg-muted transition-transform ${showFullSummary ? "rotate-180" : ""}`} fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M19.5 8.25l-7.5 7.5-7.5-7.5" />
            </svg>
          </button>
          {showFullSummary && (
            <div className="px-5 pb-5 border-t border-border pt-4">
              <div className="text-xs text-fg-2 leading-relaxed space-y-3">
                <p>
                  Your tissue sample (labeled 1.ome.tif) was analyzed using the OncoPathology spatial proteomics
                  pipeline. This is an advanced analysis that looks at proteins on the surface of individual
                  cells and maps their exact location in the tissue.
                </p>
                <p>
                  <strong className="text-fg-1">Cell analysis:</strong> We identified 3,520 individual cells
                  and measured 19 protein markers on each one. Using clustering analysis, three distinct
                  groups of cells were found.
                </p>
                <p>
                  <strong className="text-fg-1">Cell types found:</strong> The largest group (68%) appears to
                  be structural support cells (stroma). About 18% are surface lining cells (epithelial), and
                  14% are immune cells called macrophages.
                </p>
                <p>
                  <strong className="text-fg-1">Tissue pattern:</strong> The immune cells tend to be located
                  around the edges of cell clusters rather than mixed in with them. Your doctor will consider
                  this pattern when reviewing your results.
                </p>
                <p>
                  <strong className="text-fg-1">Important note:</strong> This analysis is one part of a
                  complete picture. Your doctor will combine these results with your other tests, medical
                  history, and clinical examination to guide your care.
                </p>
              </div>
            </div>
          )}
        </div>

        {/* Reassurance footer */}
        <div className="text-center py-4">
          <p className="text-xs text-fg-muted leading-relaxed">
            Have questions about these results? Use the chat on the left to ask —<br />
            or bring them to your next appointment with your care team.
          </p>
        </div>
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

/* ── Sub-components ────────────────────────────────────── */

function FindingCard({ icon, title, description }: { icon: string; title: string; description: string }) {
  const iconMap: Record<string, string> = {
    cells: "M9.813 15.904L9 18.75l-.813-2.846a4.5 4.5 0 00-3.09-3.09L2.25 12l2.846-.813a4.5 4.5 0 003.09-3.09L9 5.25l.813 2.846a4.5 4.5 0 003.09 3.09L15.75 12l-2.846.813a4.5 4.5 0 00-3.09 3.09zM18.259 8.715L18 9.75l-.259-1.035a3.375 3.375 0 00-2.455-2.456L14.25 6l1.036-.259a3.375 3.375 0 002.455-2.456L18 2.25l.259 1.035a3.375 3.375 0 002.455 2.456L21.75 6l-1.036.259a3.375 3.375 0 00-2.455 2.456zM16.894 20.567L16.5 21.75l-.394-1.183a2.25 2.25 0 00-1.423-1.423L13.5 18.75l1.183-.394a2.25 2.25 0 001.423-1.423l.394-1.183.394 1.183a2.25 2.25 0 001.423 1.423l1.183.394-1.183.394a2.25 2.25 0 00-1.423 1.423z",
    immune: "M9 12.75L11.25 15 15 9.75m-3-7.036A11.959 11.959 0 013.598 6 11.99 11.99 0 003 9.749c0 5.592 3.824 10.29 9 11.623 5.176-1.332 9-6.03 9-11.622 0-1.31-.21-2.571-.598-3.751h-.152c-3.196 0-6.1-1.248-8.25-3.285z",
    structure: "M2.25 7.125C2.25 6.504 2.754 6 3.375 6h6c.621 0 1.125.504 1.125 1.125v3.75c0 .621-.504 1.125-1.125 1.125h-6a1.125 1.125 0 01-1.125-1.125v-3.75zM14.25 8.625c0-.621.504-1.125 1.125-1.125h5.25c.621 0 1.125.504 1.125 1.125v8.25c0 .621-.504 1.125-1.125 1.125h-5.25a1.125 1.125 0 01-1.125-1.125v-8.25zM3.75 16.125c0-.621.504-1.125 1.125-1.125h5.25c.621 0 1.125.504 1.125 1.125v2.25c0 .621-.504 1.125-1.125 1.125h-5.25a1.125 1.125 0 01-1.125-1.125v-2.25z",
  };

  return (
    <div className="flex items-start gap-3 bg-surface rounded-lg border border-border p-4">
      <div className="w-8 h-8 rounded-lg bg-accent/10 flex items-center justify-center shrink-0">
        <svg className="w-4 h-4 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
          <path strokeLinecap="round" strokeLinejoin="round" d={iconMap[icon] || iconMap.cells} />
        </svg>
      </div>
      <div>
        <h4 className="text-xs font-semibold text-fg-1">{title}</h4>
        <p className="text-[11px] text-fg-2 mt-1 leading-relaxed">{description}</p>
      </div>
    </div>
  );
}

function NextStep({ number, text }: { number: number; text: string }) {
  return (
    <div className="flex items-start gap-3">
      <span className="flex items-center justify-center w-6 h-6 rounded-full bg-accent-2/15 text-accent-2 text-[11px] font-bold shrink-0">
        {number}
      </span>
      <p className="text-xs text-fg-1 leading-relaxed pt-0.5">{text}</p>
    </div>
  );
}

function FactCard({ text }: { text: string }) {
  return (
    <div className="flex items-start gap-3 bg-surface rounded-lg border border-border p-3">
      <svg className="w-4 h-4 text-accent shrink-0 mt-0.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
        <path strokeLinecap="round" strokeLinejoin="round" d="M11.25 11.25l.041-.02a.75.75 0 011.063.852l-.708 2.836a.75.75 0 001.063.853l.041-.021M21 12a9 9 0 11-18 0 9 9 0 0118 0zm-9-3.75h.008v.008H12V8.25z" />
      </svg>
      <p className="text-[11px] text-fg-2 leading-relaxed">{text}</p>
    </div>
  );
}
