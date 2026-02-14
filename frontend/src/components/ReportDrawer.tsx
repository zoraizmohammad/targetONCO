import { useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import type { Report, Artifact } from "../types";
import { PIPELINES } from "../types";

interface Props {
  report: Report | null;
  /** All image artifacts from the session — shown in report body */
  images: Artifact[];
}

export default function ReportDrawer({ report, images }: Props) {
  const [open, setOpen] = useState(false);
  const [expandedImg, setExpandedImg] = useState<string | null>(null);

  const hasContent = (report && report.sections.length > 0) || images.length > 0;
  const pipeline = report
    ? PIPELINES.find((p) => p.id === report.pipeline)
    : null;

  return (
    <>
      {/* ── Tab handle — always visible at bottom edge ───── */}
      <button
        onClick={() => setOpen((v) => !v)}
        className={`
          flex items-center justify-center gap-2 w-full py-2 border-t border-border
          bg-surface-1 hover:bg-surface-2 transition-colors text-xs font-medium shrink-0
          ${hasContent ? "text-accent" : "text-gray-500"}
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
          {hasContent ? "Clinical Report" : "Report"}
          {report && report.sections.length > 0 && (
            <span className="ml-1.5 px-1.5 py-0.5 rounded-full bg-accent/15 text-accent text-[10px]">
              {report.sections.length}
            </span>
          )}
        </span>
        {pipeline && (
          <span className={`text-[10px] ${pipeline.color} opacity-70`}>
            {pipeline.shortLabel}
          </span>
        )}
      </button>

      {/* ── Drawer body ────────────────────────────────── */}
      {open && (
        <div className="border-t border-border bg-surface overflow-y-auto" style={{ maxHeight: "55vh" }}>
          <div className="p-4 space-y-5">
            {/* Summary section */}
            {report && report.summary && (
              <section>
                <h3 className="text-xs font-semibold text-gray-300 uppercase tracking-wider mb-2 flex items-center gap-2">
                  <svg className="w-3.5 h-3.5 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                    <path strokeLinecap="round" strokeLinejoin="round" d="M9 12h3.75M9 15h3.75M9 18h3.75m3 .75H18a2.25 2.25 0 002.25-2.25V6.108c0-1.135-.845-2.098-1.976-2.192a48.424 48.424 0 00-1.123-.08m-5.801 0c-.065.21-.1.433-.1.664 0 .414.336.75.75.75h4.5a.75.75 0 00.75-.75 2.25 2.25 0 00-.1-.664m-5.8 0A2.251 2.251 0 0113.5 2.25H15c1.012 0 1.867.668 2.15 1.586m-5.8 0c-.376.023-.75.05-1.124.08C9.095 4.01 8.25 4.973 8.25 6.108V8.25m0 0H4.875c-.621 0-1.125.504-1.125 1.125v11.25c0 .621.504 1.125 1.125 1.125h9.75c.621 0 1.125-.504 1.125-1.125V9.375c0-.621-.504-1.125-1.125-1.125H8.25z" />
                  </svg>
                  Clinical Summary
                </h3>
                <div className="chat-markdown bg-surface-1 rounded-lg p-4 border border-border">
                  <ReactMarkdown remarkPlugins={[remarkGfm]}>
                    {report.summary}
                  </ReactMarkdown>
                </div>
              </section>
            )}

            {/* Image results grid */}
            {images.length > 0 && (
              <section>
                <h3 className="text-xs font-semibold text-gray-300 uppercase tracking-wider mb-2 flex items-center gap-2">
                  <svg className="w-3.5 h-3.5 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                    <path strokeLinecap="round" strokeLinejoin="round" d="M2.25 15.75l5.159-5.159a2.25 2.25 0 013.182 0l5.159 5.159m-1.5-1.5l1.409-1.409a2.25 2.25 0 013.182 0l2.909 2.909M3.75 21h16.5A2.25 2.25 0 0022.5 18.75V5.25A2.25 2.25 0 0020.25 3H3.75A2.25 2.25 0 001.5 5.25v13.5A2.25 2.25 0 003.75 21z" />
                  </svg>
                  Image Results
                </h3>
                <div className="grid grid-cols-2 xl:grid-cols-3 gap-2">
                  {images.map((img) => (
                    <div
                      key={img.id}
                      className="rounded-lg border border-border bg-surface-1 overflow-hidden cursor-pointer hover:border-accent-dim transition-colors group"
                      onClick={() => setExpandedImg(img.data)}
                    >
                      <img
                        src={img.data}
                        alt={img.label || "Result"}
                        className="w-full h-auto"
                      />
                      {img.label && (
                        <div className="px-2 py-1.5 text-[11px] text-gray-500 border-t border-border truncate">
                          {img.label}
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </section>
            )}

            {/* Report sections */}
            {report && report.sections.map((section) => (
              <section key={section.id}>
                <h3 className="text-xs font-semibold text-gray-300 uppercase tracking-wider mb-2">
                  {section.title}
                </h3>
                <div className="chat-markdown bg-surface-1 rounded-lg p-4 border border-border">
                  <ReactMarkdown remarkPlugins={[remarkGfm]}>
                    {section.content}
                  </ReactMarkdown>
                </div>
                {section.images.length > 0 && (
                  <div className="grid grid-cols-2 gap-2 mt-2">
                    {section.images.map((img) => (
                      <div
                        key={img.id}
                        className="rounded-lg border border-border bg-surface-1 overflow-hidden cursor-pointer hover:border-accent-dim transition-colors"
                        onClick={() => setExpandedImg(img.data)}
                      >
                        <img src={img.data} alt={img.label} className="w-full h-auto" />
                      </div>
                    ))}
                  </div>
                )}
              </section>
            ))}

            {/* Empty state */}
            {!hasContent && (
              <div className="flex flex-col items-center justify-center py-12 text-center gap-2 opacity-40">
                <svg className="w-8 h-8 text-gray-600" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M19.5 14.25v-2.625a3.375 3.375 0 00-3.375-3.375h-1.5A1.125 1.125 0 0113.5 7.125v-1.5a3.375 3.375 0 00-3.375-3.375H8.25m0 12.75h7.5m-7.5 3H12M10.5 2.25H5.625c-.621 0-1.125.504-1.125 1.125v17.25c0 .621.504 1.125 1.125 1.125h12.75c.621 0 1.125-.504 1.125-1.125V11.25a9 9 0 00-9-9z" />
                </svg>
                <p className="text-xs text-gray-600">
                  Run a pipeline to generate a clinical report
                </p>
              </div>
            )}
          </div>
        </div>
      )}

      {/* ── Lightbox ───────────────────────────────────── */}
      {expandedImg && (
        <div
          className="fixed inset-0 z-50 bg-black/80 flex items-center justify-center p-8 cursor-pointer"
          onClick={() => setExpandedImg(null)}
        >
          <img
            src={expandedImg}
            alt="Expanded"
            className="max-w-full max-h-full object-contain rounded-lg shadow-2xl"
          />
          <button className="absolute top-6 right-6 text-gray-400 hover:text-white text-2xl">
            &times;
          </button>
        </div>
      )}
    </>
  );
}
