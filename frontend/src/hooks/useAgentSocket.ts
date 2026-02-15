import { useCallback, useRef, useState } from "react";
import type {
  AgentStatus,
  AnalysisSession,
  Message,
  PipelineId,
  ViewMode,
} from "../types";
import type { PipelineReport } from "../reportTemplates";
import {
  MCMICRO_STAGE_TEMPLATES,
  DEMO_REPORTS,
} from "../reportTemplates";
import { DEMO_TERMINAL_LINES } from "../demoTerminalLog";
import { DEMO_MEDRAX_TERMINAL_LINES } from "../demoMedraxTerminalLog";

/* ── Helpers ──────────────────────────────────────────── */

let _msgId = 0;
const nextId = () => `msg-${++_msgId}`;
let _sessionId = 0;
const nextSessionId = () => `session-${++_sessionId}`;

function demoLines(pipeline: PipelineId): string[] {
  return pipeline === "medrax" ? DEMO_MEDRAX_TERMINAL_LINES : DEMO_TERMINAL_LINES;
}

/**
 * Randomised delay between streamed lines.
 *  80%: 30-120 ms (fast), 15%: 250-600 ms (stutter), 5%: 800-2000 ms (pause)
 */
function randomDelay(): number {
  const r = Math.random();
  if (r < 0.05) return 800 + Math.random() * 1200;
  if (r < 0.20) return 250 + Math.random() * 350;
  return 30 + Math.random() * 90;
}

/* ── Build pre-populated demo sessions ────────────────── */

function buildDemoSessions(pipeline: PipelineId): AnalysisSession[] {
  const reports = DEMO_REPORTS.filter((r) => r.pipeline === pipeline);
  return reports.map((report) => ({
    id: nextSessionId(),
    name: report.title,
    pipeline,
    running: false,
    messages: [],
    terminalLines: report.terminalLines ?? demoLines(pipeline),
    artifacts: [],
    chatStatus: "idle" as AgentStatus,
    reportId: report.id,
    createdAt: report.timestamp,
  }));
}

/* ── Streaming state per session ──────────────────────── */

interface StreamState {
  cursor: number;
  timer: ReturnType<typeof setTimeout> | null;
  cancelled: boolean;
}

/* ══════════════════════════════════════════════════════════
   Hook
   ══════════════════════════════════════════════════════════ */

export function useAgentSocket() {
  const [sessions, setSessions] = useState<AnalysisSession[]>([]);
  const [activeSessionId, setActiveSessionId] = useState<string | null>(null);
  const [activePipeline, setActivePipeline] = useState<PipelineId>("mcmicro");

  // Per-session streaming timers (refs so callbacks don't go stale)
  const streamsRef = useRef<Map<string, StreamState>>(new Map());

  // Abort controller for in-flight SSE chat requests
  const abortRef = useRef<AbortController | null>(null);

  /* ── Convenience: active session ─────────────────────── */
  const activeSession = sessions.find((s) => s.id === activeSessionId) ?? null;

  /* ── Update a single session by ID ──────────────────── */
  const updateSession = useCallback(
    (id: string, patch: Partial<AnalysisSession>) => {
      setSessions((prev) =>
        prev.map((s) => (s.id === id ? { ...s, ...patch } : s)),
      );
    },
    [],
  );

  /* ── Append terminal lines to a specific session ────── */
  const appendLines = useCallback(
    (id: string, lines: string[]) => {
      setSessions((prev) =>
        prev.map((s) =>
          s.id === id
            ? { ...s, terminalLines: [...s.terminalLines, ...lines] }
            : s,
        ),
      );
    },
    [],
  );

  /* ── Start streaming demo log for a session ─────────── */
  const startStream = useCallback(
    (sessionId: string, pipeline: PipelineId) => {
      // Cancel any existing stream for this session
      const existing = streamsRef.current.get(sessionId);
      if (existing) {
        existing.cancelled = true;
        if (existing.timer) clearTimeout(existing.timer);
      }

      const sourceLines = demoLines(pipeline);
      const state: StreamState = { cursor: 0, timer: null, cancelled: false };
      streamsRef.current.set(sessionId, state);

      // Alternate status for realism
      let tick = 0;
      const nextStatus = (): AgentStatus => {
        tick++;
        return tick % 12 === 0 ? "thinking" : "executing";
      };

      const scheduleNext = () => {
        if (state.cancelled) return;
        state.timer = setTimeout(() => {
          if (state.cancelled) return;

          const line = sourceLines[state.cursor];
          appendLines(sessionId, [line]);
          updateSession(sessionId, { chatStatus: nextStatus() });

          state.cursor++;
          if (state.cursor >= sourceLines.length) {
            state.cursor = 0;
            appendLines(sessionId, [
              "",
              `\x1b[90m${"─".repeat(60)}\x1b[0m`,
              `\x1b[1m\x1b[36m[PIPELINE]\x1b[0m Re-executing pipeline pass...`,
              "",
            ]);
          }
          scheduleNext();
        }, randomDelay());
      };

      scheduleNext();
    },
    [appendLines, updateSession],
  );

  /* ── Stop streaming for a session ───────────────────── */
  const stopStream = useCallback((sessionId: string) => {
    const state = streamsRef.current.get(sessionId);
    if (state) {
      state.cancelled = true;
      if (state.timer) clearTimeout(state.timer);
      streamsRef.current.delete(sessionId);
    }
  }, []);

  /* ── Stop ALL streams ───────────────────────────────── */
  const stopAllStreams = useCallback(() => {
    streamsRef.current.forEach((state) => {
      state.cancelled = true;
      if (state.timer) clearTimeout(state.timer);
    });
    streamsRef.current.clear();
  }, []);

  /* ══════════════════════════════════════════════════════
     Public API
     ══════════════════════════════════════════════════════ */

  /**
   * Called from the landing page. Sets up demo sessions + a new running session.
   */
  const initPipeline = useCallback(
    (pipeline: PipelineId, files: File[]) => {
      stopAllStreams();
      setActivePipeline(pipeline);

      // Build demo "ready" sessions
      const demoSessions = buildDemoSessions(pipeline);

      // Build new "running" session
      const liveId = nextSessionId();
      const liveSession: AnalysisSession = {
        id: liveId,
        name: "",
        pipeline,
        running: true,
        messages: [],
        terminalLines: [
          `\x1b[1m\x1b[36m[PIPELINE]\x1b[0m Initializing ${pipeline.toUpperCase()} agent...`,
          `\x1b[90mFiles:\x1b[0m ${files.map((f) => f.name).join(", ") || "(demo)"}`,
          "",
        ],
        artifacts: [],
        chatStatus: "executing",
        reportId: null,
        createdAt: Date.now(),
      };

      // Live session first, then demos
      setSessions([liveSession, ...demoSessions]);
      setActiveSessionId(liveId);

      // Start streaming demo log into the live session
      // (needs a tick so state is flushed before appendLines fires)
      setTimeout(() => startStream(liveId, pipeline), 50);
    },
    [stopAllStreams, startStream],
  );

  /**
   * Switch active session. Returns false if blocked (current session unnamed).
   */
  const switchSession = useCallback(
    (targetId: string): boolean => {
      if (targetId === activeSessionId) return true;

      // Block if the current session is unnamed
      const current = sessions.find((s) => s.id === activeSessionId);
      if (current && !current.name.trim()) return false;

      setActiveSessionId(targetId);
      return true;
    },
    [activeSessionId, sessions],
  );

  /**
   * Rename a session.
   */
  const renameSession = useCallback(
    (sessionId: string, name: string) => {
      updateSession(sessionId, { name });
    },
    [updateSession],
  );

  /**
   * Add a new running session to the current pipeline (from tab bar "+" button).
   * Does NOT wipe existing sessions.
   */
  const addSession = useCallback(
    (files: File[]) => {
      // Block if the current active session is unnamed
      const current = sessions.find((s) => s.id === activeSessionId);
      if (current && !current.name.trim()) return false;

      const pipeline = activePipeline;
      const liveId = nextSessionId();
      const liveSession: AnalysisSession = {
        id: liveId,
        name: "",
        pipeline,
        running: true,
        messages: [],
        terminalLines: [
          `\x1b[1m\x1b[36m[PIPELINE]\x1b[0m Initializing ${pipeline.toUpperCase()} agent...`,
          `\x1b[90mFiles:\x1b[0m ${files.map((f) => f.name).join(", ") || "(demo)"}`,
          "",
        ],
        artifacts: [],
        chatStatus: "executing",
        reportId: null,
        createdAt: Date.now(),
      };

      setSessions((prev) => [liveSession, ...prev]);
      setActiveSessionId(liveId);
      setTimeout(() => startStream(liveId, pipeline), 50);
      return true;
    },
    [sessions, activeSessionId, activePipeline, startStream],
  );

  /**
   * Switch pipelines (from header selector).
   */
  const selectPipeline = useCallback(
    (id: PipelineId) => {
      if (id === activePipeline) return;
      stopAllStreams();
      setActivePipeline(id);

      // Rebuild sessions for the new pipeline
      const demoSessions = buildDemoSessions(id);
      setSessions(demoSessions);
      setActiveSessionId(demoSessions[0]?.id ?? null);
    },
    [activePipeline, stopAllStreams],
  );

  /**
   * Send chat message (for the active session).
   */
  const sendChat = useCallback(
    async (content: string, viewMode: ViewMode = "doctor") => {
      if (!activeSession || !content.trim() || activeSession.running) return;
      const sid = activeSession.id;

      // Add user message
      const userMsg: Message = {
        id: nextId(),
        role: "user",
        content,
        timestamp: Date.now(),
      };

      setSessions((prev) =>
        prev.map((s) =>
          s.id === sid
            ? { ...s, messages: [...s.messages, userMsg], chatStatus: "thinking" as AgentStatus }
            : s,
        ),
      );

      // Build conversation history
      const allMessages = [...activeSession.messages, userMsg].map((m) => ({
        role: m.role,
        content: m.content,
      }));

      // Abort previous request
      if (abortRef.current) abortRef.current.abort();
      const controller = new AbortController();
      abortRef.current = controller;

      // Create placeholder assistant message
      const assistantId = nextId();
      let assistantText = "";
      setSessions((prev) =>
        prev.map((s) =>
          s.id === sid
            ? {
                ...s,
                messages: [
                  ...s.messages,
                  { id: assistantId, role: "assistant" as const, content: "", timestamp: Date.now() },
                ],
              }
            : s,
        ),
      );

      try {
        const response = await fetch("/api/chat", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ messages: allMessages, viewMode, pipeline: activePipeline }),
          signal: controller.signal,
        });
        if (!response.ok) throw new Error(`Chat API returned ${response.status}`);

        const reader = response.body!.getReader();
        const decoder = new TextDecoder();
        let buffer = "";

        while (true) {
          const { done, value } = await reader.read();
          if (done) break;
          buffer += decoder.decode(value, { stream: true });
          const lines = buffer.split("\n");
          buffer = lines.pop()!;

          for (const line of lines) {
            if (!line.startsWith("data: ")) continue;
            const raw = line.slice(6).trim();
            if (!raw) continue;
            try {
              const event = JSON.parse(raw);
              switch (event.type) {
                case "text":
                  assistantText += event.content;
                  setSessions((prev) =>
                    prev.map((s) =>
                      s.id === sid
                        ? {
                            ...s,
                            messages: s.messages.map((m) =>
                              m.id === assistantId ? { ...m, content: assistantText } : m,
                            ),
                          }
                        : s,
                    ),
                  );
                  break;
                case "searching":
                  updateSession(sid, { chatStatus: "executing" });
                  appendLines(sid, [`\x1b[36m[web_search]\x1b[0m ${event.query}`]);
                  break;
                case "done":
                  updateSession(sid, { chatStatus: "done" });
                  setTimeout(() => updateSession(sid, { chatStatus: "idle" }), 1500);
                  break;
                case "error":
                  updateSession(sid, { chatStatus: "error" });
                  setSessions((prev) =>
                    prev.map((s) =>
                      s.id === sid
                        ? {
                            ...s,
                            messages: s.messages.map((m) =>
                              m.id === assistantId
                                ? { ...m, content: assistantText + `\n\n> **Error**: ${event.message}` }
                                : m,
                            ),
                          }
                        : s,
                    ),
                  );
                  setTimeout(() => updateSession(sid, { chatStatus: "idle" }), 3000);
                  break;
              }
            } catch { /* skip */ }
          }
        }

        // Stream ended fallback
        setSessions((prev) =>
          prev.map((s) => {
            if (s.id !== sid) return s;
            if (s.chatStatus === "thinking" || s.chatStatus === "executing") {
              setTimeout(() => updateSession(sid, { chatStatus: "idle" }), 1500);
              return { ...s, chatStatus: "done" as AgentStatus };
            }
            return s;
          }),
        );
      } catch (err: unknown) {
        if ((err as Error).name === "AbortError") return;
        console.error("Chat error:", err);
        updateSession(sid, { chatStatus: "error" });
        setSessions((prev) =>
          prev.map((s) =>
            s.id === sid
              ? {
                  ...s,
                  messages: s.messages.map((m) =>
                    m.id === assistantId
                      ? { ...m, content: assistantText + `\n\n> **Connection error**: ${(err as Error).message}` }
                      : m,
                  ),
                }
              : s,
          ),
        );
        setTimeout(() => updateSession(sid, { chatStatus: "idle" }), 3000);
      }
    },
    [activeSession, activePipeline, updateSession, appendLines],
  );

  /** Reset the active session. */
  const resetSession = useCallback(() => {
    if (!activeSession) return;
    if (abortRef.current) abortRef.current.abort();
    stopStream(activeSession.id);
    updateSession(activeSession.id, {
      messages: [],
      terminalLines: activeSession.running ? [] : (
        DEMO_REPORTS.find((r) => r.id === activeSession.reportId)?.terminalLines ?? demoLines(activePipeline)
      ),
      artifacts: [],
      chatStatus: "idle",
    });
  }, [activeSession, activePipeline, stopStream, updateSession]);

  /* ── Derived convenience values from active session ── */
  const messages = activeSession?.messages ?? [];
  const terminalLines = activeSession?.terminalLines ?? [];
  const artifacts = activeSession?.artifacts ?? [];
  const status: AgentStatus = activeSession?.chatStatus ?? "idle";
  const pipelineRunning = activeSession?.running ?? false;

  // The report object for the active session
  const activeReport: PipelineReport | null = activeSession?.reportId
    ? DEMO_REPORTS.find((r) => r.id === activeSession.reportId) ?? null
    : null;

  return {
    // Session management
    sessions,
    activeSessionId,
    activeSession,
    activeReport,

    // Derived state (from active session, for backward compat)
    messages,
    terminalLines,
    artifacts,
    status,
    pipelineRunning,
    activePipeline,

    // Actions
    initPipeline,
    addSession,
    switchSession,
    renameSession,
    selectPipeline,
    sendChat,
    resetSession,
  };
}
