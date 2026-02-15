import { useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import type { PipelineReport, ReportStage, StageImage } from "../reportTemplates";

interface Props {
  reports: PipelineReport[];
  /** Called whenever the user selects a different report */
  onSelectReport?: (reportId: string) => void;
  /** Externally-controlled active report ID */
  activeReportId?: string | null;
}

export default function ReportDrawer({ reports, onSelectReport, activeReportId: externalActiveId }: Props) {
  const [open, setOpen] = useState(false);
  const [internalActiveId, setInternalActiveId] = useState<string | null>(null);
  const [expandedImg, setExpandedImg] = useState<string | null>(null);

  // Use external ID if provided, otherwise internal
  const activeReportId = externalActiveId ?? internalActiveId;
  const setActiveReportId = (id: string) => {
    setInternalActiveId(id);
    onSelectReport?.(id);
  };

  const hasReports = reports.length > 0;
  const activeReport = reports.find((r) => r.id === activeReportId) ?? null;

  return (
    <>
      {/* ── Tab handle — always visible at bottom edge ───── */}
      <button
        onClick={() => {
          setOpen((v) => !v);
          // Auto-select first report if none selected
          if (!open && !activeReportId && reports.length > 0) {
            setActiveReportId(reports[0].id);
          }
        }}
        className={`
          flex items-center justify-center gap-2 w-full py-2.5 border-t border-border
          bg-surface hover:bg-surface-1 transition-colors text-xs font-medium shrink-0
          ${hasReports ? "text-accent" : "text-fg-muted"}
        `}
      >
        <svg
          className={`w-3.5 h-3.5 transition-transform ${open ? "rotate-180" : ""}`}
          fill="none"
          viewBox="0 0 24 24"
          stroke="currentColor"
          strokeWidth={2}
        >
          <path strokeLinecap="round" strokeLinejoin="round" d="M4.5 15.75l7.5-7.5 7.5 7.5" />
        </svg>
        <span>
          {hasReports ? "Pipeline Reports" : "Reports"}
          {hasReports && (
            <span className="ml-1.5 px-1.5 py-0.5 rounded-full bg-accent/15 text-accent text-[10px]">
              {reports.length}
            </span>
          )}
        </span>
      </button>

      {/* ── Drawer body ────────────────────────────────────── */}
      {open && (
        <div className="border-t border-border bg-surface overflow-hidden flex flex-col" style={{ maxHeight: "85vh" }}>
          {/* Report list (clickable titles) */}
          <div className="flex gap-0 border-b border-border bg-surface shrink-0 overflow-x-auto px-2">
            {reports.map((report) => (
              <button
                key={report.id}
                onClick={() => setActiveReportId(report.id)}
                className={`
                  px-4 py-2.5 text-xs font-medium transition-colors whitespace-nowrap relative
                  ${activeReportId === report.id ? "text-accent" : "text-fg-muted hover:text-fg-2"}
                `}
              >
                <span className="flex items-center gap-1.5">
                  <svg className="w-3 h-3 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                    <path strokeLinecap="round" strokeLinejoin="round" d="M19.5 14.25v-2.625a3.375 3.375 0 00-3.375-3.375h-1.5A1.125 1.125 0 0113.5 7.125v-1.5a3.375 3.375 0 00-3.375-3.375H8.25m0 12.75h7.5m-7.5 3H12M10.5 2.25H5.625c-.621 0-1.125.504-1.125 1.125v17.25c0 .621.504 1.125 1.125 1.125h12.75c.621 0 1.125-.504 1.125-1.125V11.25a9 9 0 00-9-9z" />
                  </svg>
                  {report.title}
                </span>
                {activeReportId === report.id && (
                  <span className="absolute bottom-0 left-0 right-0 h-[2px] bg-accent rounded-full" />
                )}
              </button>
            ))}

            {!hasReports && (
              <span className="px-4 py-2.5 text-xs text-fg-muted italic">
                No reports yet -- run a pipeline to generate one
              </span>
            )}
          </div>

          {/* Active report content */}
          <div className="flex-1 overflow-y-auto min-h-0">
            {activeReport ? (
              <ReportContent
                report={activeReport}
                onImageClick={setExpandedImg}
              />
            ) : (
              <div className="flex items-center justify-center py-12 text-fg-muted text-xs opacity-50">
                Select a report to view
              </div>
            )}
          </div>
        </div>
      )}

      {/* ── Lightbox ──────────────────────────────────────── */}
      {expandedImg && (
        <div
          className="fixed inset-0 z-50 bg-black/85 backdrop-blur-sm flex items-center justify-center p-8 cursor-pointer"
          onClick={() => setExpandedImg(null)}
        >
          <img
            src={expandedImg}
            alt="Expanded"
            className="max-w-full max-h-full object-contain rounded-xl shadow-2xl"
          />
          <button className="absolute top-6 right-6 text-white/60 hover:text-white text-2xl transition-colors">
            &times;
          </button>
        </div>
      )}
    </>
  );
}

/* ── Full report renderer ─────────────────────────────── */
function ReportContent({
  report,
  onImageClick,
}: {
  report: PipelineReport;
  onImageClick: (src: string) => void;
}) {
  const [collapsedStages, setCollapsedStages] = useState<Set<string>>(new Set());

  const toggleStage = (id: string) => {
    setCollapsedStages((prev) => {
      const next = new Set(prev);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      return next;
    });
  };

  return (
    <div className="p-5 space-y-4">
      {/* Report header */}
      <div className="bg-surface-1 rounded-xl border border-border p-5">
        <h2 className="text-sm font-semibold text-fg mb-1">{report.title}</h2>
        <p className="text-[11px] text-fg-muted">
          {new Date(report.timestamp).toLocaleDateString("en-US", {
            year: "numeric",
            month: "long",
            day: "numeric",
            hour: "2-digit",
            minute: "2-digit",
          })}
        </p>
      </div>

      {/* Summary */}
      {report.summary && (
        <div className="bg-surface-1 rounded-xl border border-border p-5">
          <h3 className="text-xs font-semibold text-fg-1 uppercase tracking-wider mb-3 flex items-center gap-2">
            <svg className="w-3.5 h-3.5 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M9 12h3.75M9 15h3.75M9 18h3.75m3 .75H18a2.25 2.25 0 002.25-2.25V6.108c0-1.135-.845-2.098-1.976-2.192a48.424 48.424 0 00-1.123-.08m-5.801 0c-.065.21-.1.433-.1.664 0 .414.336.75.75.75h4.5a.75.75 0 00.75-.75 2.25 2.25 0 00-.1-.664m-5.8 0A2.251 2.251 0 0113.5 2.25H15c1.012 0 1.867.668 2.15 1.586m-5.8 0c-.376.023-.75.05-1.124.08C9.095 4.01 8.25 4.973 8.25 6.108V8.25m0 0H4.875c-.621 0-1.125.504-1.125 1.125v11.25c0 .621.504 1.125 1.125 1.125h9.75c.621 0 1.125-.504 1.125-1.125V9.375c0-.621-.504-1.125-1.125-1.125H8.25z" />
            </svg>
            Summary
          </h3>
          <div className="chat-markdown text-xs">
            <ReactMarkdown remarkPlugins={[remarkGfm]}>
              {report.summary}
            </ReactMarkdown>
          </div>
        </div>
      )}

      {/* Pipeline stages */}
      {report.stages.map((stage) => {
        const isCollapsed = collapsedStages.has(stage.id);
        const imageCount = stage.images.length;

        return (
          <StageSection
            key={stage.id}
            stage={stage}
            isCollapsed={isCollapsed}
            imageCount={imageCount}
            onToggle={() => toggleStage(stage.id)}
            onImageClick={onImageClick}
          />
        );
      })}
    </div>
  );
}

/* ── Single pipeline stage section ────────────────────── */
function StageSection({
  stage,
  isCollapsed,
  imageCount,
  onToggle,
  onImageClick,
}: {
  stage: ReportStage;
  isCollapsed: boolean;
  imageCount: number;
  onToggle: () => void;
  onImageClick: (src: string) => void;
}) {
  return (
    <div className="rounded-xl border border-border overflow-hidden">
      {/* Clickable stage header */}
      <button
        onClick={onToggle}
        className="w-full flex items-center gap-3 px-5 py-3.5 bg-surface-1 hover:bg-surface-2 transition-colors text-left"
      >
        {/* Stage number badge */}
        <span className="flex items-center justify-center w-6 h-6 rounded-full bg-accent-2/15 text-accent-2 text-[11px] font-bold shrink-0">
          {stage.stageNumber}
        </span>

        {/* Title + description */}
        <div className="flex-1 min-w-0">
          <h4 className="text-xs font-semibold text-fg">{stage.title}</h4>
          {isCollapsed && (
            <p className="text-[10px] text-fg-muted truncate mt-0.5">
              {stage.description}
            </p>
          )}
        </div>

        {/* Item count + chevron */}
        <div className="flex items-center gap-2 shrink-0">
          {imageCount > 0 && (
            <span className="px-2 py-0.5 rounded-full bg-surface-3 text-fg-muted text-[10px]">
              {imageCount} {imageCount === 1 ? "item" : "items"}
            </span>
          )}
          <svg
            className={`w-3.5 h-3.5 text-fg-muted transition-transform ${isCollapsed ? "" : "rotate-180"}`}
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
            strokeWidth={2}
          >
            <path strokeLinecap="round" strokeLinejoin="round" d="M19.5 8.25l-7.5 7.5-7.5-7.5" />
          </svg>
        </div>
      </button>

      {/* Expandable content */}
      {!isCollapsed && (
        <div className="px-5 py-4 bg-surface space-y-3">
          <p className="text-[11px] text-fg-2 leading-relaxed">
            {stage.description}
          </p>

          {/* Image grid (regular images) */}
          {stage.images.filter((i) => i.type !== "html").length > 0 && (
            <ImageGrid
              images={stage.images.filter((i) => i.type !== "html")}
              onImageClick={onImageClick}
            />
          )}

          {/* Interactive HTML views */}
          {stage.images.filter((i) => i.type === "html").length > 0 && (
            <HtmlViewCards items={stage.images.filter((i) => i.type === "html")} />
          )}

          {stage.images.length === 0 && (
            <p className="text-[10px] text-fg-muted italic py-2">
              No images yet for this stage
            </p>
          )}
        </div>
      )}
    </div>
  );
}

/* ── Interactive HTML view cards ──────────────────────── */

/** Virtual size the iframe renders at before being scaled down */
const PREVIEW_W = 1440;
const PREVIEW_H = 900;
/** Visible preview height in the card */
const PREVIEW_VISIBLE_H = 220;

function HtmlViewCards({ items }: { items: StageImage[] }) {
  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
      {items.map((item, i) => (
        <div
          key={`${item.src}-${i}`}
          className="rounded-xl border border-border bg-surface-1 overflow-hidden flex flex-col"
        >
          {/* Zoomed-out, non-interactive preview thumbnail */}
          <div
            className="relative w-full bg-black overflow-hidden"
            style={{ height: PREVIEW_VISIBLE_H }}
          >
            <iframe
              src={item.src}
              title={item.caption}
              className="absolute top-0 left-0 border-0 origin-top-left"
              style={{
                width: PREVIEW_W,
                height: PREVIEW_H,
                transform: `scale(${PREVIEW_VISIBLE_H / PREVIEW_H})`,
                pointerEvents: "none",
              }}
              tabIndex={-1}
              sandbox="allow-scripts allow-same-origin"
            />
            {/* Overlay blocks all mouse events */}
            <div className="absolute inset-0 z-10" />
          </div>

          {/* Caption + Open Full View link */}
          <div className="px-4 py-2.5 flex items-center justify-between border-t border-border">
            <div className="min-w-0">
              <p className="text-xs font-semibold text-fg truncate">{item.caption}</p>
              <p className="text-[10px] text-fg-muted">Interactive 3D</p>
            </div>
            <a
              href={item.src}
              target="_blank"
              rel="noopener noreferrer"
              className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg shrink-0
                bg-accent/15 hover:bg-accent/25 text-[11px] font-medium text-accent transition-colors"
            >
              <svg className="w-3 h-3" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M13.5 6H5.25A2.25 2.25 0 003 8.25v10.5A2.25 2.25 0 005.25 21h10.5A2.25 2.25 0 0018 18.75V10.5m-10.5 6L21 3m0 0h-5.25M21 3v5.25" />
              </svg>
              Open Full View
            </a>
          </div>
        </div>
      ))}
    </div>
  );
}

/* ── Image grid for a stage ───────────────────────────── */
function ImageGrid({
  images,
  onImageClick,
}: {
  images: StageImage[];
  onImageClick: (src: string) => void;
}) {
  // 1 image: full width. 2: side by side. 3+: 2-col grid
  const gridClass =
    images.length === 1
      ? "grid grid-cols-1"
      : images.length === 2
        ? "grid grid-cols-2 gap-3"
        : "grid grid-cols-2 xl:grid-cols-3 gap-3";

  return (
    <div className={gridClass}>
      {images.map((img, i) => (
        <div
          key={`${img.src}-${i}`}
          className="group rounded-xl border border-border bg-surface-1 overflow-hidden cursor-pointer hover:border-accent/40 transition-all hover:shadow-lg hover:shadow-accent/5"
          onClick={() => onImageClick(img.src)}
        >
          <img
            src={img.src}
            alt={img.caption}
            className="w-full h-auto"
            loading="lazy"
          />
          <div className="px-3 py-2 text-[10px] text-fg-muted border-t border-border flex items-center justify-between">
            <span className="truncate">{img.caption}</span>
            <span className="text-fg-muted opacity-0 group-hover:opacity-100 transition-opacity shrink-0 ml-2">
              Expand
            </span>
          </div>
        </div>
      ))}
    </div>
  );
}
