import { useState, useCallback, useRef } from "react";
import ChatPanel from "./components/ChatPanel";
import TerminalPanel from "./components/TerminalPanel";
import InsightsPanel from "./components/InsightsPanel";
import PipelineSelector from "./components/PipelineSelector";
import { useAgentSocket } from "./hooks/useAgentSocket";
import { PIPELINES } from "./types";

export default function App() {
  const {
    messages,
    terminalLines,
    artifacts,
    status,
    activePipeline,
    report,
    sendChat,
    resetSession,
    selectPipeline,
  } = useAgentSocket();

  const pipelineConfig = PIPELINES.find((p) => p.id === activePipeline)!;

  /* ── Resizable left column ──────────────────────────── */
  const containerRef = useRef<HTMLDivElement>(null);
  const [leftWidth, setLeftWidth] = useState(50);
  const [topHeight, setTopHeight] = useState(60);

  const onDragCol = useCallback(
    (e: React.MouseEvent) => {
      e.preventDefault();
      const start = e.clientX;
      const startW = leftWidth;
      const container = containerRef.current;
      if (!container) return;
      const total = container.clientWidth;

      const onMove = (ev: MouseEvent) => {
        const delta = ev.clientX - start;
        const next = startW + (delta / total) * 100;
        setLeftWidth(Math.max(25, Math.min(75, next)));
      };
      const onUp = () => {
        window.removeEventListener("mousemove", onMove);
        window.removeEventListener("mouseup", onUp);
      };
      window.addEventListener("mousemove", onMove);
      window.addEventListener("mouseup", onUp);
    },
    [leftWidth],
  );

  const onDragRow = useCallback(
    (e: React.MouseEvent) => {
      e.preventDefault();
      const start = e.clientY;
      const startH = topHeight;
      const container = containerRef.current;
      if (!container) return;
      const leftEl = container.querySelector<HTMLDivElement>("[data-left-col]");
      if (!leftEl) return;
      const total = leftEl.clientHeight;

      const onMove = (ev: MouseEvent) => {
        const delta = ev.clientY - start;
        const next = startH + (delta / total) * 100;
        setTopHeight(Math.max(25, Math.min(80, next)));
      };
      const onUp = () => {
        window.removeEventListener("mousemove", onMove);
        window.removeEventListener("mouseup", onUp);
      };
      window.addEventListener("mousemove", onMove);
      window.addEventListener("mouseup", onUp);
    },
    [topHeight],
  );

  return (
    <div ref={containerRef} className="h-full flex flex-col overflow-hidden">
      {/* ── Header bar ───────────────────────────────────── */}
      <header className="flex items-center justify-between px-4 py-2 bg-surface-1 border-b border-border shrink-0">
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-2">
            <div className="w-2 h-2 rounded-full bg-accent status-pulse" />
            <h1 className="text-sm font-semibold tracking-wide text-gray-100">
              target<span className="text-accent">ONCO</span>
            </h1>
          </div>

          {/* Pipeline selector in header */}
          <div className="h-5 w-px bg-border" />
          <PipelineSelector
            activePipeline={activePipeline}
            onSelect={selectPipeline}
          />
        </div>

        <div className="flex items-center gap-4 text-xs text-gray-500">
          <StatusBadge status={status} />
          <button
            onClick={resetSession}
            className="px-2 py-1 rounded bg-surface-2 hover:bg-surface-3 text-gray-400 hover:text-gray-200 transition-colors border border-border"
          >
            New session
          </button>
        </div>
      </header>

      {/* ── Main grid ────────────────────────────────────── */}
      <div className="flex flex-1 overflow-hidden min-h-0">
        {/* Left column: Chat + Terminal */}
        <div
          data-left-col
          className="flex flex-col overflow-hidden min-w-0"
          style={{ width: `${leftWidth}%` }}
        >
          {/* Chat panel (top-left) */}
          <div
            className="overflow-hidden min-h-0"
            style={{ height: `${topHeight}%` }}
          >
            <ChatPanel
              messages={messages}
              status={status}
              onSend={sendChat}
              pipeline={pipelineConfig}
            />
          </div>

          {/* Horizontal resize handle */}
          <div className="resize-handle-h" onMouseDown={onDragRow} />

          {/* Terminal panel (bottom-left) */}
          <div className="flex-1 overflow-hidden min-h-0">
            <TerminalPanel lines={terminalLines} status={status} />
          </div>
        </div>

        {/* Vertical resize handle */}
        <div className="resize-handle" onMouseDown={onDragCol} />

        {/* Right column: Insights dashboard + Report drawer */}
        <div className="flex-1 overflow-hidden min-w-0">
          <InsightsPanel
            artifacts={artifacts}
            pipeline={pipelineConfig}
            report={report}
          />
        </div>
      </div>
    </div>
  );
}

/* ── Tiny status badge ────────────────────────────────── */
function StatusBadge({ status }: { status: string }) {
  const map: Record<string, { color: string; label: string }> = {
    idle: { color: "bg-gray-500", label: "Idle" },
    thinking: { color: "bg-yellow-400", label: "Thinking..." },
    executing: { color: "bg-blue-400", label: "Executing..." },
    done: { color: "bg-green-400", label: "Done" },
    error: { color: "bg-red-400", label: "Error" },
  };
  const s = map[status] ?? map.idle;
  return (
    <span className="flex items-center gap-1.5">
      <span
        className={`w-1.5 h-1.5 rounded-full ${s.color} ${
          status === "thinking" || status === "executing" ? "status-pulse" : ""
        }`}
      />
      <span className="text-gray-400">{s.label}</span>
    </span>
  );
}
