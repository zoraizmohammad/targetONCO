import { useState } from "react";
import type { Artifact, PipelineConfig, Report } from "../types";
import ReportDrawer from "./ReportDrawer";

interface Props {
  artifacts: Artifact[];
  pipeline: PipelineConfig;
  report: Report | null;
}

type Tab = "pipeline" | "visualizations" | "data" | "files";

export default function InsightsPanel({ artifacts, pipeline, report }: Props) {
  const [activeTab, setActiveTab] = useState<Tab>("pipeline");
  const [expandedImg, setExpandedImg] = useState<string | null>(null);

  const images = artifacts.filter((a) => a.type === "image");
  const tables = artifacts.filter((a) => a.type === "table");
  const files = artifacts.filter((a) => a.type === "file");

  const tabs: { key: Tab; label: string; count?: number }[] = [
    { key: "pipeline", label: "Pipeline" },
    { key: "visualizations", label: "Plots", count: images.length || undefined },
    { key: "data", label: "Data", count: tables.length || undefined },
    { key: "files", label: "Files", count: files.length || undefined },
  ];

  return (
    <div className="flex flex-col h-full bg-surface">
      {/* ── Header ─────────────────────────────────────── */}
      <div className="flex items-center gap-2 px-4 py-2 border-b border-border bg-surface-1 shrink-0">
        <svg
          className="w-4 h-4 text-accent"
          fill="none"
          viewBox="0 0 24 24"
          stroke="currentColor"
          strokeWidth={2}
        >
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            d="M3.75 3v11.25A2.25 2.25 0 006 16.5h2.25M3.75 3h-1.5m1.5 0h16.5m0 0h1.5m-1.5 0v11.25A2.25 2.25 0 0118 16.5h-2.25m-7.5 0h7.5m-7.5 0l-1 3m8.5-3l1 3m0 0l.5 1.5m-.5-1.5h-9.5m0 0l-.5 1.5"
          />
        </svg>
        <span className="text-xs font-medium text-gray-300">
          Insights Dashboard
        </span>
        <span className={`text-[10px] ml-auto ${pipeline.color} opacity-60`}>
          {pipeline.label}
        </span>
      </div>

      {/* ── Tabs ───────────────────────────────────────── */}
      <div className="flex gap-0 border-b border-border bg-surface-1 shrink-0">
        {tabs.map((tab) => (
          <button
            key={tab.key}
            onClick={() => setActiveTab(tab.key)}
            className={`px-4 py-2 text-xs font-medium transition-colors relative ${
              activeTab === tab.key
                ? "text-accent"
                : "text-gray-500 hover:text-gray-300"
            }`}
          >
            {tab.label}
            {tab.count && tab.count > 0 && (
              <span
                className={`ml-1.5 px-1.5 py-0.5 rounded-full text-[10px] ${
                  activeTab === tab.key
                    ? "bg-accent/15 text-accent"
                    : "bg-surface-3 text-gray-500"
                }`}
              >
                {tab.count}
              </span>
            )}
            {activeTab === tab.key && (
              <span className="absolute bottom-0 left-0 right-0 h-[2px] bg-accent" />
            )}
          </button>
        ))}
      </div>

      {/* ── Content ────────────────────────────────────── */}
      <div className="flex-1 overflow-y-auto min-h-0 p-4">
        {activeTab === "pipeline" && <PipelineTab pipeline={pipeline} artifacts={artifacts} />}
        {activeTab === "visualizations" && (
          <VisualizationsTab
            images={images}
            setExpandedImg={setExpandedImg}
          />
        )}
        {activeTab === "data" && <DataTab tables={tables} />}
        {activeTab === "files" && <FilesTab files={files} />}
      </div>

      {/* ── Report drawer at bottom ────────────────────── */}
      <ReportDrawer report={report} images={images} />

      {/* ── Lightbox ───────────────────────────────────── */}
      {expandedImg && (
        <div
          className="fixed inset-0 z-50 bg-black/80 flex items-center justify-center p-8 cursor-pointer"
          onClick={() => setExpandedImg(null)}
        >
          <img
            src={expandedImg}
            alt="Expanded plot"
            className="max-w-full max-h-full object-contain rounded-lg shadow-2xl"
          />
          <button className="absolute top-6 right-6 text-gray-400 hover:text-white text-2xl">
            &times;
          </button>
        </div>
      )}
    </div>
  );
}

/* ── Pipeline overview tab ────────────────────────────── */
function PipelineTab({
  pipeline,
  artifacts,
}: {
  pipeline: PipelineConfig;
  artifacts: Artifact[];
}) {
  // Determine which stage we're approximately on based on artifacts
  const imageCount = artifacts.filter((a) => a.type === "image").length;
  const hasAnyArtifact = artifacts.length > 0;
  // Simple heuristic: stage index based on output presence
  const activeStage = hasAnyArtifact
    ? Math.min(
        Math.floor((imageCount + 1) * (pipeline.stages.length / 4)),
        pipeline.stages.length - 1,
      )
    : 0;

  return (
    <div className="space-y-6">
      {/* Pipeline description */}
      <div className="bg-surface-1 rounded-lg border border-border p-4">
        <h3 className={`text-sm font-semibold mb-1 ${pipeline.color}`}>
          {pipeline.label}
        </h3>
        <p className="text-xs text-gray-500 leading-relaxed">
          {pipeline.description}
        </p>
        <div className="mt-3 flex items-center gap-1 text-[10px] text-gray-600">
          <span>Input:</span>
          <code className="bg-surface-2 px-1.5 py-0.5 rounded text-gray-400">
            {pipeline.inputLabel}
          </code>
          <span className="ml-1">({pipeline.acceptedFiles})</span>
        </div>
      </div>

      {/* Pipeline stages */}
      <div>
        <h4 className="text-xs font-medium text-gray-400 uppercase tracking-wider mb-3">
          Pipeline Stages
        </h4>
        <div className="space-y-0">
          {pipeline.stages.map((stage, i) => {
            const isComplete = i < activeStage;
            const isCurrent = i === activeStage && hasAnyArtifact;
            const isPending = i > activeStage || (!hasAnyArtifact && i > 0);

            return (
              <div key={stage} className="flex items-stretch">
                {/* Connector line + circle */}
                <div className="flex flex-col items-center mr-3 w-5">
                  <div
                    className={`w-2.5 h-2.5 rounded-full border-2 shrink-0 ${
                      isComplete
                        ? "bg-accent border-accent"
                        : isCurrent
                          ? "bg-transparent border-accent status-pulse"
                          : "bg-transparent border-gray-600"
                    }`}
                  />
                  {i < pipeline.stages.length - 1 && (
                    <div
                      className={`w-px flex-1 min-h-[24px] ${
                        isComplete ? "bg-accent/40" : "bg-gray-700"
                      }`}
                    />
                  )}
                </div>

                {/* Label */}
                <div className="pb-4">
                  <span
                    className={`text-xs ${
                      isComplete
                        ? "text-accent"
                        : isCurrent
                          ? "text-gray-200 font-medium"
                          : "text-gray-600"
                    }`}
                  >
                    {stage}
                  </span>
                  {isCurrent && (
                    <span className="ml-2 text-[10px] text-yellow-400/70">
                      in progress
                    </span>
                  )}
                  {isComplete && (
                    <span className="ml-2 text-[10px] text-accent/50">
                      done
                    </span>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}

/* ── Visualizations tab ───────────────────────────────── */
function VisualizationsTab({
  images,
  setExpandedImg,
}: {
  images: Artifact[];
  setExpandedImg: (v: string | null) => void;
}) {
  if (images.length === 0) {
    return (
      <EmptyState
        icon="chart"
        text="Plots and visualizations will appear here as the pipeline generates them"
      />
    );
  }

  return (
    <div className="grid grid-cols-1 xl:grid-cols-2 gap-3">
      {images.map((img) => (
        <div
          key={img.id}
          className="group rounded-lg border border-border bg-surface-1 overflow-hidden cursor-pointer hover:border-accent-dim transition-colors"
          onClick={() => setExpandedImg(img.data)}
        >
          <img
            src={img.data}
            alt={img.label || "Agent-generated plot"}
            className="w-full h-auto"
          />
          {img.label && (
            <div className="px-3 py-2 text-xs text-gray-500 border-t border-border flex items-center justify-between">
              <span>{img.label}</span>
              <span className="text-gray-600 opacity-0 group-hover:opacity-100 transition-opacity">
                Click to expand
              </span>
            </div>
          )}
        </div>
      ))}
    </div>
  );
}

/* ── Data tab ─────────────────────────────────────────── */
function DataTab({ tables }: { tables: Artifact[] }) {
  if (tables.length === 0) {
    return (
      <EmptyState
        icon="table"
        text="Structured data tables will appear here when the pipeline produces tabular results"
      />
    );
  }

  return (
    <div className="space-y-4">
      {tables.map((t) => {
        let parsed: { headers: string[]; rows: string[][] } | null = null;
        try {
          parsed = JSON.parse(t.data);
        } catch {
          // raw text
        }

        if (parsed && parsed.headers && parsed.rows) {
          return (
            <div
              key={t.id}
              className="rounded-lg border border-border overflow-x-auto"
            >
              {t.label && (
                <div className="px-3 py-2 text-xs text-gray-400 bg-surface-1 border-b border-border font-medium">
                  {t.label}
                </div>
              )}
              <table className="w-full text-xs">
                <thead>
                  <tr className="bg-surface-2">
                    {parsed.headers.map((h, i) => (
                      <th
                        key={i}
                        className="text-left px-3 py-2 text-gray-400 font-medium border-b border-border"
                      >
                        {h}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {parsed.rows.map((row, ri) => (
                    <tr
                      key={ri}
                      className="border-b border-border last:border-0 hover:bg-surface-1 transition-colors"
                    >
                      {row.map((cell, ci) => (
                        <td key={ci} className="px-3 py-1.5 text-gray-400">
                          {cell}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          );
        }

        return (
          <div
            key={t.id}
            className="rounded-lg border border-border p-3 bg-surface-1"
          >
            <pre className="text-xs text-gray-400 whitespace-pre-wrap font-mono">
              {t.data}
            </pre>
          </div>
        );
      })}
    </div>
  );
}

/* ── Files tab ────────────────────────────────────────── */
function FilesTab({ files }: { files: Artifact[] }) {
  if (files.length === 0) {
    return (
      <EmptyState
        icon="file"
        text="Files generated by the pipeline will be listed here"
      />
    );
  }

  return (
    <div className="space-y-1">
      {files.map((f) => (
        <div
          key={f.id}
          className="flex items-center gap-3 px-3 py-2 rounded-lg hover:bg-surface-1 transition-colors"
        >
          <svg
            className="w-4 h-4 text-gray-500 shrink-0"
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
            strokeWidth={2}
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              d="M19.5 14.25v-2.625a3.375 3.375 0 00-3.375-3.375h-1.5A1.125 1.125 0 0113.5 7.125v-1.5a3.375 3.375 0 00-3.375-3.375H8.25m2.25 0H5.625c-.621 0-1.125.504-1.125 1.125v17.25c0 .621.504 1.125 1.125 1.125h12.75c.621 0 1.125-.504 1.125-1.125V11.25a9 9 0 00-9-9z"
            />
          </svg>
          <div className="min-w-0">
            <p className="text-xs text-gray-300 truncate font-mono">{f.data}</p>
            {f.label && (
              <p className="text-[11px] text-gray-600 truncate">{f.label}</p>
            )}
          </div>
        </div>
      ))}
    </div>
  );
}

/* ── Empty state ──────────────────────────────────────── */
function EmptyState({
  icon,
  text,
}: {
  icon: "chart" | "table" | "file";
  text: string;
}) {
  const iconPaths: Record<string, string> = {
    chart:
      "M3.75 3v11.25A2.25 2.25 0 006 16.5h2.25M3.75 3h-1.5m1.5 0h16.5m0 0h1.5m-1.5 0v11.25A2.25 2.25 0 0118 16.5h-2.25m-7.5 0h7.5m-7.5 0l-1 3m8.5-3l1 3m0 0l.5 1.5m-.5-1.5h-9.5m0 0l-.5 1.5",
    table:
      "M3.375 19.5h17.25m-17.25 0a1.125 1.125 0 01-1.125-1.125M3.375 19.5h7.5c.621 0 1.125-.504 1.125-1.125m-9.75 0V5.625m0 12.75v-1.5c0-.621.504-1.125 1.125-1.125m18.375 2.625V5.625m0 12.75c0 .621-.504 1.125-1.125 1.125m1.125-1.125v-1.5c0-.621-.504-1.125-1.125-1.125m0 3.75h-7.5A1.125 1.125 0 0112 18.375m9.75-12.75c0-.621-.504-1.125-1.125-1.125H3.375c-.621 0-1.125.504-1.125 1.125m19.5 0v1.5c0 .621-.504 1.125-1.125 1.125M2.25 5.625v1.5c0 .621.504 1.125 1.125 1.125m0 0h17.25m-17.25 0h7.5c.621 0 1.125.504 1.125 1.125M3.375 8.25c-.621 0-1.125.504-1.125 1.125v1.5c0 .621.504 1.125 1.125 1.125m17.25-3.75h-7.5c-.621 0-1.125.504-1.125 1.125m8.625-1.125c.621 0 1.125.504 1.125 1.125v1.5c0 .621-.504 1.125-1.125 1.125m-17.25 0h7.5m-7.5 0c-.621 0-1.125.504-1.125 1.125v1.5c0 .621.504 1.125 1.125 1.125M12 10.875v-1.5m0 1.5c0 .621-.504 1.125-1.125 1.125M12 10.875c0 .621.504 1.125 1.125 1.125m-2.25 0c.621 0 1.125.504 1.125 1.125M10.875 12c-.621 0-1.125.504-1.125 1.125M12 12c.621 0 1.125.504 1.125 1.125m0 0v1.5c0 .621-.504 1.125-1.125 1.125m1.125-2.625c.621 0 1.125.504 1.125 1.125v1.5c0 .621-.504 1.125-1.125 1.125M10.875 12c-.621 0-1.125.504-1.125 1.125v1.5c0 .621.504 1.125 1.125 1.125m-2.25 0c.621 0 1.125.504 1.125 1.125",
    file: "M19.5 14.25v-2.625a3.375 3.375 0 00-3.375-3.375h-1.5A1.125 1.125 0 0113.5 7.125v-1.5a3.375 3.375 0 00-3.375-3.375H8.25m2.25 0H5.625c-.621 0-1.125.504-1.125 1.125v17.25c0 .621.504 1.125 1.125 1.125h12.75c.621 0 1.125-.504 1.125-1.125V11.25a9 9 0 00-9-9z",
  };

  return (
    <div className="flex flex-col items-center justify-center h-full text-center gap-3 opacity-40">
      <svg
        className="w-10 h-10 text-gray-600"
        fill="none"
        viewBox="0 0 24 24"
        stroke="currentColor"
        strokeWidth={1}
      >
        <path
          strokeLinecap="round"
          strokeLinejoin="round"
          d={iconPaths[icon]}
        />
      </svg>
      <p className="text-xs text-gray-600 max-w-[240px]">{text}</p>
    </div>
  );
}
