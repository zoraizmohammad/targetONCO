import { useCallback, useEffect, useRef, useState } from "react";
import type {
  AgentStatus,
  Artifact,
  Message,
  PipelineId,
  ServerEvent,
} from "../types";
import type { PipelineReport, ReportStage } from "../reportTemplates";
import { MCMICRO_STAGE_TEMPLATES, STAGE_MATCHERS } from "../reportTemplates";

const WS_URL =
  (window.location.protocol === "https:" ? "wss://" : "ws://") +
  window.location.host +
  "/api/ws";

let _msgId = 0;
const nextId = () => String(++_msgId);

/**
 * Given a label string, find the best matching stage ID.
 */
function matchStage(label: string): string | null {
  const lower = label.toLowerCase();
  for (const [stageId, keywords] of Object.entries(STAGE_MATCHERS)) {
    if (keywords.some((kw) => lower.includes(kw))) return stageId;
  }
  return null;
}

export function useAgentSocket() {
  const wsRef = useRef<WebSocket | null>(null);
  const reconnectTimer = useRef<ReturnType<typeof setTimeout> | null>(null);

  const [messages, setMessages] = useState<Message[]>([]);
  const [terminalLines, setTerminalLines] = useState<string[]>([]);
  const [artifacts, setArtifacts] = useState<Artifact[]>([]);
  const [status, setStatus] = useState<AgentStatus>("idle");
  const [activePipeline, setActivePipeline] = useState<PipelineId>("mcmicro");
  const [liveReport, setLiveReport] = useState<PipelineReport | null>(null);

  // Buffer for accumulating streaming assistant text within one turn
  const assistantBuffer = useRef("");
  const currentAssistantId = useRef<string | null>(null);

  /* ── Connect / reconnect ────────────────────────────── */
  const connect = useCallback(() => {
    if (wsRef.current?.readyState === WebSocket.OPEN) return;

    const ws = new WebSocket(WS_URL);
    wsRef.current = ws;

    ws.onopen = () => {
      setStatus("idle");
    };

    ws.onclose = () => {
      wsRef.current = null;
      reconnectTimer.current = setTimeout(connect, 2000);
    };

    ws.onerror = () => {
      ws.close();
    };

    ws.onmessage = (ev) => {
      try {
        const event: ServerEvent = JSON.parse(ev.data);
        handleEvent(event);
      } catch {
        // ignore malformed messages
      }
    };
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    connect();
    return () => {
      if (reconnectTimer.current) clearTimeout(reconnectTimer.current);
      wsRef.current?.close();
    };
  }, [connect]);

  /* ── Event handler ──────────────────────────────────── */
  const handleEvent = useCallback((event: ServerEvent) => {
    switch (event.type) {
      case "assistant_text": {
        assistantBuffer.current += event.content;
        const id = currentAssistantId.current ?? nextId();
        if (!currentAssistantId.current) {
          currentAssistantId.current = id;
          setMessages((prev) => [
            ...prev,
            {
              id,
              role: "assistant",
              content: assistantBuffer.current,
              timestamp: Date.now(),
            },
          ]);
        } else {
          setMessages((prev) =>
            prev.map((m) =>
              m.id === id
                ? { ...m, content: assistantBuffer.current }
                : m,
            ),
          );
        }
        break;
      }

      case "tool_exec": {
        const line = `\x1b[36m[${event.tool}]\x1b[0m ${truncate(event.input, 500)}`;
        setTerminalLines((prev) => [...prev, line]);
        break;
      }

      case "tool_result": {
        const prefix = event.is_error ? "\x1b[31m[ERROR]\x1b[0m " : "";
        const lines = (prefix + event.output).split("\n");
        setTerminalLines((prev) => [...prev, ...lines]);
        break;
      }

      case "artifact": {
        const artifact: Artifact = {
          id: nextId(),
          type: event.artifact_type,
          data: event.data,
          label: event.label ?? "",
          timestamp: Date.now(),
        };
        setArtifacts((prev) => [...prev, artifact]);

        // Auto-accumulate images into the live report by matching stage
        if (event.artifact_type === "image") {
          setLiveReport((prev) => {
            if (!prev) return prev;
            const stageId = matchStage(event.label ?? "");
            const stages = prev.stages.map((s) => {
              if (stageId && s.id === stageId) {
                return {
                  ...s,
                  images: [
                    ...s.images,
                    { src: event.data, caption: event.label ?? "Pipeline output" },
                  ],
                };
              }
              return s;
            });

            // If no stage matched, append to the last stage
            if (!stageId && stages.length > 0) {
              const last = { ...stages[stages.length - 1] };
              last.images = [
                ...last.images,
                { src: event.data, caption: event.label ?? "Pipeline output" },
              ];
              stages[stages.length - 1] = last;
            }

            return { ...prev, stages };
          });
        }
        break;
      }

      case "status": {
        if (event.status === "done" || event.status === "error") {
          assistantBuffer.current = "";
          currentAssistantId.current = null;

          // When done, update live report summary from last assistant message
          if (event.status === "done") {
            setMessages((msgs) => {
              const lastAssistant = [...msgs].reverse().find((m) => m.role === "assistant");
              if (lastAssistant) {
                setLiveReport((prev) => {
                  if (!prev) return prev;
                  return { ...prev, summary: lastAssistant.content };
                });
              }
              return msgs;
            });
          }

          setStatus(event.status);
          setTimeout(() => setStatus("idle"), 1500);
        } else {
          setStatus(event.status);
        }
        break;
      }
    }
  }, []);

  /* ── Actions ────────────────────────────────────────── */
  const sendChat = useCallback(
    (content: string) => {
      if (!content.trim()) return;

      setMessages((prev) => [
        ...prev,
        { id: nextId(), role: "user", content, timestamp: Date.now() },
      ]);

      assistantBuffer.current = "";
      currentAssistantId.current = null;

      wsRef.current?.send(
        JSON.stringify({ type: "chat", content, pipeline: activePipeline }),
      );
    },
    [activePipeline],
  );

  const resetSession = useCallback(() => {
    wsRef.current?.send(JSON.stringify({ type: "reset" }));
    setMessages([]);
    setTerminalLines([]);
    setArtifacts([]);
    setLiveReport(null);
    assistantBuffer.current = "";
    currentAssistantId.current = null;
    setStatus("idle");
  }, []);

  const selectPipeline = useCallback(
    (id: PipelineId) => {
      if (id !== activePipeline) {
        setActivePipeline(id);
        // Initialize a fresh live report with empty stage templates
        initLiveReport(id);
      }
    },
    [activePipeline],
  );

  /** Build an empty live report from stage templates */
  function initLiveReport(pipelineId: PipelineId) {
    // Currently only MCMicro has templates; others get generic stages
    const stageTemplates =
      pipelineId === "mcmicro"
        ? MCMICRO_STAGE_TEMPLATES
        : [{ id: "results", stageNumber: 1, title: "Results", description: "Pipeline output" }];

    const stages: ReportStage[] = stageTemplates.map((t) => ({
      ...t,
      images: [],
    }));

    setLiveReport({
      id: `live-${pipelineId}-${Date.now()}`,
      pipeline: pipelineId,
      title: `Live — ${pipelineId.toUpperCase()} Run`,
      timestamp: Date.now(),
      summary: "",
      stages,
    });
  }

  // Initialize live report on mount
  useEffect(() => {
    initLiveReport(activePipeline);
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return {
    messages,
    terminalLines,
    artifacts,
    status,
    activePipeline,
    liveReport,
    sendChat,
    resetSession,
    selectPipeline,
  };
}

/* ── Helpers ──────────────────────────────────────────── */
function truncate(s: string, max: number): string {
  return s.length > max ? s.slice(0, max) + "..." : s;
}
