import { useCallback, useEffect, useRef, useState } from "react";
import type {
  AgentStatus,
  Artifact,
  Message,
  PipelineId,
  Report,
  ReportSection,
  ServerEvent,
} from "../types";

const WS_URL =
  (window.location.protocol === "https:" ? "wss://" : "ws://") +
  window.location.host +
  "/api/ws";

let _msgId = 0;
const nextId = () => String(++_msgId);

export function useAgentSocket() {
  const wsRef = useRef<WebSocket | null>(null);
  const reconnectTimer = useRef<ReturnType<typeof setTimeout> | null>(null);

  const [messages, setMessages] = useState<Message[]>([]);
  const [terminalLines, setTerminalLines] = useState<string[]>([]);
  const [artifacts, setArtifacts] = useState<Artifact[]>([]);
  const [status, setStatus] = useState<AgentStatus>("idle");
  const [activePipeline, setActivePipeline] = useState<PipelineId>("mcmicro");
  const [report, setReport] = useState<Report | null>(null);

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

        // Accumulate images into the report automatically
        if (event.artifact_type === "image") {
          setReport((prev) => {
            if (!prev) return prev;
            // Append to the latest section, or create one
            const sections = [...prev.sections];
            if (sections.length === 0) {
              sections.push({
                id: nextId(),
                title: "Analysis Results",
                content: "",
                images: [artifact],
                timestamp: Date.now(),
              });
            } else {
              const last = { ...sections[sections.length - 1] };
              last.images = [...last.images, artifact];
              sections[sections.length - 1] = last;
            }
            return { ...prev, sections };
          });
        }
        break;
      }

      case "status": {
        if (event.status === "done" || event.status === "error") {
          assistantBuffer.current = "";
          currentAssistantId.current = null;

          // When done, update report summary from last assistant message
          if (event.status === "done") {
            setMessages((msgs) => {
              const lastAssistant = [...msgs].reverse().find((m) => m.role === "assistant");
              if (lastAssistant) {
                setReport((prev) => {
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
    setReport(null);
    assistantBuffer.current = "";
    currentAssistantId.current = null;
    setStatus("idle");
  }, []);

  const selectPipeline = useCallback(
    (id: PipelineId) => {
      if (id !== activePipeline) {
        setActivePipeline(id);
        // Initialize a fresh report for this pipeline
        setReport({
          pipeline: id,
          sections: [],
          summary: "",
          generatedAt: Date.now(),
        });
      }
    },
    [activePipeline],
  );

  // Initialize report on mount
  useEffect(() => {
    setReport({
      pipeline: activePipeline,
      sections: [],
      summary: "",
      generatedAt: Date.now(),
    });
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return {
    messages,
    terminalLines,
    artifacts,
    status,
    activePipeline,
    report,
    sendChat,
    resetSession,
    selectPipeline,
  };
}

/* ── Helpers ──────────────────────────────────────────── */
function truncate(s: string, max: number): string {
  return s.length > max ? s.slice(0, max) + "..." : s;
}
