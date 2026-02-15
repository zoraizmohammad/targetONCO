import { useState, useCallback, useRef, useEffect } from "react";
import ChatPanel from "./components/ChatPanel";
import TerminalPanel from "./components/TerminalPanel";
import DoctorInsightsPanel from "./components/DoctorInsightsPanel";
import MedraxInsightsPanel from "./components/MedraxInsightsPanel";
import PatientInsightsPanel from "./components/PatientInsightsPanel";
import PipelineSelector from "./components/PipelineSelector";
import LandingPage from "./components/LandingPage";
import { useAgentSocket } from "./hooks/useAgentSocket";
import { useTheme } from "./hooks/useTheme";
import { PIPELINES } from "./types";
import type { PipelineId, ViewMode } from "./types";
import { DEMO_REPORTS } from "./reportTemplates";

export default function App() {
  const {
    messages,
    terminalLines,
    artifacts,
    status,
    activePipeline,
    liveReport,
    pipelineRunning,
    sendChat,
    runPipeline,
    resetSession,
    selectPipeline,
  } = useAgentSocket();

  const { theme, toggleTheme } = useTheme();
  const pipelineConfig = PIPELINES.find((p) => p.id === activePipeline)!;

  // Landing page state — shown on first load
  const [showLanding, setShowLanding] = useState(true);

  const handleLandingEnter = useCallback(
    (pipeline: PipelineId, files: File[]) => {
      selectPipeline(pipeline);
      setShowLanding(false);
      // If the user provided files, actually run the pipeline
      if (files.length > 0) {
        runPipeline(pipeline, files);
      }
    },
    [selectPipeline, runPipeline],
  );

  // View mode: doctor (full clinical) vs patient (simplified)
  const [viewMode, setViewMode] = useState<ViewMode>("doctor");

  // Toggle the `view-patient` class on <html> when mode changes
  useEffect(() => {
    const html = document.documentElement;
    if (viewMode === "patient") {
      html.classList.add("view-patient");
    } else {
      html.classList.remove("view-patient");
    }
    return () => html.classList.remove("view-patient");
  }, [viewMode]);

  // Build reports list: demo reports filtered by active pipeline + live report
  const reports = [
    ...DEMO_REPORTS.filter((r) => r.pipeline === activePipeline),
    ...(liveReport ? [liveReport] : []),
  ];

  // Active report — which report/analysis the user is viewing
  const [activeReportId, setActiveReportId] = useState<string | null>(null);

  // When the user selects a report, update terminal lines to match
  const handleSelectReport = useCallback(
    (reportId: string) => {
      setActiveReportId(reportId);
      // Find the report and switch terminal lines
      const allReports = [
        ...DEMO_REPORTS.filter((r) => r.pipeline === activePipeline),
        ...(liveReport ? [liveReport] : []),
      ];
      const report = allReports.find((r) => r.id === reportId);
      if (report?.terminalLines) {
        setTerminalLinesOverride(report.terminalLines);
      } else {
        // Fall back to the pipeline's default demo terminal lines
        setTerminalLinesOverride(null);
      }
    },
    [activePipeline, liveReport],
  );

  // Terminal lines override — when viewing a specific report's terminal
  const [terminalLinesOverride, setTerminalLinesOverride] = useState<string[] | null>(null);
  const displayTerminalLines = terminalLinesOverride ?? terminalLines;

  // Chat prefill — set by insight panels when user clicks "ask agent"
  const [chatPrefill, setChatPrefill] = useState("");
  const handleAskAgent = useCallback((context: string) => {
    setChatPrefill(context);
  }, []);

  // Wrap sendChat to always pass the current viewMode and pipeline
  const handleSend = useCallback(
    (content: string) => sendChat(content, viewMode),
    [sendChat, viewMode],
  );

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

  const isDoctor = viewMode === "doctor";

  // Show landing page (after all hooks so we never violate rules-of-hooks)
  if (showLanding) {
    return <LandingPage onEnter={handleLandingEnter} />;
  }

  return (
    <div ref={containerRef} className="h-full flex flex-col overflow-hidden">
      {/* ── Header bar ───────────────────────────────────── */}
      <header className="flex items-center justify-between px-5 py-2.5 bg-surface border-b border-border shrink-0">
        <div className="flex items-center gap-5">
          <div className="flex items-center gap-2.5">
            <div className="w-2 h-2 rounded-full bg-accent-2 status-pulse" />
            <h1 className="text-base font-semibold tracking-tight text-fg">
              target<span className="text-accent">ONCO</span>
            </h1>
          </div>

          {/* Pipeline selector — only in doctor mode */}
          {isDoctor && (
            <>
              <div className="h-5 w-px bg-border" />
              <PipelineSelector
                activePipeline={activePipeline}
                onSelect={selectPipeline}
              />
            </>
          )}
        </div>

        <div className="flex items-center gap-3 text-xs">
          {isDoctor && <StatusBadge status={status} pipelineRunning={pipelineRunning} />}

          {/* View mode toggle */}
          <ViewModeToggle mode={viewMode} onChange={setViewMode} />

          {/* Theme toggle */}
          <button
            onClick={toggleTheme}
            title={theme === "dark" ? "Switch to light mode" : "Switch to dark mode"}
            className="p-2 rounded-lg hover:bg-surface-2 text-fg-muted hover:text-fg transition-colors"
          >
            {theme === "dark" ? (
              <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M12 3v2.25m6.364.386l-1.591 1.591M21 12h-2.25m-.386 6.364l-1.591-1.591M12 18.75V21m-4.773-4.227l-1.591 1.591M5.25 12H3m4.227-4.773L5.636 5.636M15.75 12a3.75 3.75 0 11-7.5 0 3.75 3.75 0 017.5 0z" />
              </svg>
            ) : (
              <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M21.752 15.002A9.718 9.718 0 0118 15.75c-5.385 0-9.75-4.365-9.75-9.75 0-1.33.266-2.597.748-3.752A9.753 9.753 0 003 11.25C3 16.635 7.365 21 12.75 21a9.753 9.753 0 009.002-5.998z" />
              </svg>
            )}
          </button>

          {isDoctor && (
            <button
              onClick={resetSession}
              className="px-3 py-1.5 rounded-lg text-xs font-medium text-fg-2 hover:text-fg hover:bg-surface-2 transition-colors"
            >
              New session
            </button>
          )}
        </div>
      </header>

      {/* ── Main grid ────────────────────────────────────── */}
      <div className="flex flex-1 overflow-hidden min-h-0">
        {isDoctor ? (
          /* ── DOCTOR LAYOUT: Chat+Terminal left | Insights right ── */
          <>
            <div
              data-left-col
              className="flex flex-col overflow-hidden min-w-0"
              style={{ width: `${leftWidth}%` }}
            >
              <div className="overflow-hidden min-h-0" style={{ height: `${topHeight}%` }}>
                <ChatPanel
                  messages={messages}
                  status={status}
                  onSend={handleSend}
                  pipeline={pipelineConfig}
                  prefill={chatPrefill}
                  onPrefillConsumed={() => setChatPrefill("")}
                  pipelineRunning={pipelineRunning}
                />
              </div>
              <div className="resize-handle-h" onMouseDown={onDragRow} />
              <div className="flex-1 overflow-hidden min-h-0">
                <TerminalPanel lines={displayTerminalLines} status={status} theme={theme} />
              </div>
            </div>

            <div className="resize-handle" onMouseDown={onDragCol} />

            <div className="flex-1 overflow-hidden min-w-0">
              {activePipeline === "medrax" ? (
                <MedraxInsightsPanel
                  reports={reports}
                  onAskAgent={handleAskAgent}
                  pipelineRunning={pipelineRunning}
                  onSelectReport={handleSelectReport}
                  activeReportId={activeReportId}
                />
              ) : (
                <DoctorInsightsPanel
                  artifacts={artifacts}
                  pipeline={pipelineConfig}
                  reports={reports}
                  onAskAgent={handleAskAgent}
                  pipelineRunning={pipelineRunning}
                  onSelectReport={handleSelectReport}
                  activeReportId={activeReportId}
                />
              )}
            </div>
          </>
        ) : (
          /* ── PATIENT LAYOUT: Full chat left | Patient insights right ── */
          <>
            <div
              className="flex flex-col overflow-hidden min-w-0"
              style={{ width: `${leftWidth}%` }}
            >
              <ChatPanel
                messages={messages}
                status={status}
                onSend={handleSend}
                pipeline={pipelineConfig}
                prefill={chatPrefill}
                onPrefillConsumed={() => setChatPrefill("")}
                pipelineRunning={pipelineRunning}
              />
            </div>

            <div className="resize-handle" onMouseDown={onDragCol} />

            <div className="flex-1 overflow-hidden min-w-0">
              <PatientInsightsPanel
                reports={reports}
                onAskAgent={handleAskAgent}
                pipelineRunning={pipelineRunning}
                onSelectReport={handleSelectReport}
                activeReportId={activeReportId}
              />
            </div>
          </>
        )}
      </div>
    </div>
  );
}

/* ── View mode toggle ─────────────────────────────────── */
function ViewModeToggle({
  mode,
  onChange,
}: {
  mode: ViewMode;
  onChange: (m: ViewMode) => void;
}) {
  return (
    <div className="flex items-center bg-surface-1 rounded-full border border-border p-0.5">
      <button
        onClick={() => onChange("doctor")}
        className={`px-3 py-1 rounded-full text-[11px] font-medium transition-all ${
          mode === "doctor"
            ? "bg-accent text-white shadow-sm"
            : "text-fg-muted hover:text-fg-2"
        }`}
      >
        <span className="flex items-center gap-1.5">
          <svg className="w-3 h-3" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M9.75 3.104v5.714a2.25 2.25 0 01-.659 1.591L5 14.5M9.75 3.104c-.251.023-.501.05-.75.082m.75-.082a24.301 24.301 0 014.5 0m0 0v5.714c0 .597.237 1.17.659 1.591L19.8 15.3M14.25 3.104c.251.023.501.05.75.082M19.8 15.3l-1.57.393A9.065 9.065 0 0112 15a9.065 9.065 0 00-6.23.693L5 14.5m14.8.8l1.402 1.402c1.232 1.232.65 3.318-1.067 3.611A48.309 48.309 0 0112 21c-2.773 0-5.491-.235-8.135-.687-1.718-.293-2.3-2.379-1.067-3.61L5 14.5" />
          </svg>
          Clinician
        </span>
      </button>
      <button
        onClick={() => onChange("patient")}
        className={`px-3 py-1 rounded-full text-[11px] font-medium transition-all ${
          mode === "patient"
            ? "bg-accent text-white shadow-sm"
            : "text-fg-muted hover:text-fg-2"
        }`}
      >
        <span className="flex items-center gap-1.5">
          <svg className="w-3 h-3" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M15.75 6a3.75 3.75 0 11-7.5 0 3.75 3.75 0 017.5 0zM4.501 20.118a7.5 7.5 0 0114.998 0A17.933 17.933 0 0112 21.75c-2.676 0-5.216-.584-7.499-1.632z" />
          </svg>
          Patient
        </span>
      </button>
    </div>
  );
}

/* ── Tiny status badge ────────────────────────────────── */
function StatusBadge({ status, pipelineRunning }: { status: string; pipelineRunning: boolean }) {
  if (pipelineRunning) {
    return (
      <span className="flex items-center gap-2">
        <span className="w-1.5 h-1.5 rounded-full bg-accent-2 status-pulse" />
        <span className="text-accent-2 text-xs font-medium">Pipeline running...</span>
      </span>
    );
  }
  const map: Record<string, { color: string; label: string }> = {
    idle: { color: "bg-fg-muted", label: "Idle" },
    thinking: { color: "bg-accent", label: "Thinking..." },
    executing: { color: "bg-accent-2", label: "Searching web..." },
    done: { color: "bg-accent-2", label: "Done" },
    error: { color: "bg-red-400", label: "Error" },
  };
  const s = map[status] ?? map.idle;
  return (
    <span className="flex items-center gap-2">
      <span
        className={`w-1.5 h-1.5 rounded-full ${s.color} ${
          status === "thinking" || status === "executing" ? "status-pulse" : ""
        }`}
      />
      <span className="text-fg-muted text-xs">{s.label}</span>
    </span>
  );
}
