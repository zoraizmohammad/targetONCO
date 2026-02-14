import type { ReactNode } from "react";
import type { PipelineConfig, PipelineId } from "../types";
import { PIPELINES } from "../types";

interface Props {
  activePipeline: PipelineId;
  onSelect: (id: PipelineId) => void;
}

const ICONS: Record<PipelineId, ReactNode> = {
  medrax: (
    // Lung / X-ray icon
    <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
      <path strokeLinecap="round" strokeLinejoin="round" d="M2.036 12.322a1.012 1.012 0 010-.639C3.423 7.51 7.36 4.5 12 4.5c4.638 0 8.573 3.007 9.963 7.178.07.207.07.431 0 .639C20.577 16.49 16.64 19.5 12 19.5c-4.638 0-8.573-3.007-9.963-7.178z" />
      <path strokeLinecap="round" strokeLinejoin="round" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
    </svg>
  ),
  mcmicro: (
    // Microscope / cells icon
    <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
      <path strokeLinecap="round" strokeLinejoin="round" d="M9.75 3.104v5.714a2.25 2.25 0 01-.659 1.591L5 14.5M9.75 3.104c-.251.023-.501.05-.75.082m.75-.082a24.301 24.301 0 014.5 0m0 0v5.714c0 .597.237 1.17.659 1.591L19 14.5M14.25 3.104c.251.023.501.05.75.082M19 14.5l-2.47 2.47a3.187 3.187 0 01-2.218.905H9.688a3.187 3.187 0 01-2.218-.905L5 14.5m14 0V17a3 3 0 01-3 3H8a3 3 0 01-3-3v-2.5" />
    </svg>
  ),
  embedding: (
    // Neural network / embedding icon
    <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
      <path strokeLinecap="round" strokeLinejoin="round" d="M20.25 6.375c0 2.278-3.694 4.125-8.25 4.125S3.75 8.653 3.75 6.375m16.5 0c0-2.278-3.694-4.125-8.25-4.125S3.75 4.097 3.75 6.375m16.5 0v11.25c0 2.278-3.694 4.125-8.25 4.125s-8.25-1.847-8.25-4.125V6.375m16.5 0v3.75c0 2.278-3.694 4.125-8.25 4.125s-8.25-1.847-8.25-4.125v-3.75m16.5 3.75v3.75c0 2.278-3.694 4.125-8.25 4.125s-8.25-1.847-8.25-4.125v-3.75" />
    </svg>
  ),
};

export default function PipelineSelector({ activePipeline, onSelect }: Props) {
  return (
    <div className="flex items-center gap-1">
      {PIPELINES.map((p) => (
        <PipelineButton
          key={p.id}
          pipeline={p}
          active={activePipeline === p.id}
          onSelect={onSelect}
        />
      ))}
    </div>
  );
}

function PipelineButton({
  pipeline,
  active,
  onSelect,
}: {
  pipeline: PipelineConfig;
  active: boolean;
  onSelect: (id: PipelineId) => void;
}) {
  return (
    <button
      onClick={() => onSelect(pipeline.id)}
      title={pipeline.description}
      className={`
        flex items-center gap-2 px-3 py-1.5 rounded-md text-xs font-medium transition-all
        ${
          active
            ? "bg-surface-3 text-gray-100 border border-accent/30 shadow-sm shadow-accent/5"
            : "bg-transparent text-gray-500 border border-transparent hover:text-gray-300 hover:bg-surface-2"
        }
      `}
    >
      <span className={active ? pipeline.color : "text-gray-500"}>
        {ICONS[pipeline.id]}
      </span>
      <span>{pipeline.shortLabel}</span>
    </button>
  );
}
