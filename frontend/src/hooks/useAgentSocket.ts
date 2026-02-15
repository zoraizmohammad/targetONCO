import { useCallback, useRef, useState } from "react";
import type {
  AgentStatus,
  Artifact,
  Message,
  PipelineId,
  ViewMode,
} from "../types";
import type { PipelineReport } from "../reportTemplates";
import { MCMICRO_STAGE_TEMPLATES, STAGE_MATCHERS } from "../reportTemplates";
import { DEMO_TERMINAL_LINES } from "../demoTerminalLog";
import { DEMO_MEDRAX_TERMINAL_LINES } from "../demoMedraxTerminalLog";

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
  const [messages, setMessages] = useState<Message[]>([]);
  const [terminalLines, setTerminalLines] = useState<string[]>(DEMO_TERMINAL_LINES);
  const [artifacts, setArtifacts] = useState<Artifact[]>([]);
  const [status, setStatus] = useState<AgentStatus>("idle");
  const [activePipeline, setActivePipeline] = useState<PipelineId>("mcmicro");
  const [liveReport, setLiveReport] = useState<PipelineReport | null>(null);

  // Abort controller for in-flight SSE requests
  const abortRef = useRef<AbortController | null>(null);

  /* ── Send chat via REST /api/chat with SSE streaming ── */
  const sendChat = useCallback(
    async (content: string, viewMode: ViewMode = "doctor") => {
      if (!content.trim()) return;

      // Add user message
      const userMsg: Message = {
        id: nextId(),
        role: "user",
        content,
        timestamp: Date.now(),
      };
      setMessages((prev) => [...prev, userMsg]);

      // Lazily create the live report on the first user message
      setLiveReport((prev) => {
        if (prev) return prev;
        const stageTemplates =
          activePipeline === "mcmicro"
            ? MCMICRO_STAGE_TEMPLATES
            : [{ id: "results", stageNumber: 1, title: "Results", description: "Pipeline output" }];
        return {
          id: `live-${activePipeline}-${Date.now()}`,
          pipeline: activePipeline,
          title: `Live — ${activePipeline.toUpperCase()} Run`,
          timestamp: Date.now(),
          summary: "",
          stages: stageTemplates.map((t) => ({ ...t, images: [] })),
        };
      });

      // Prepare the full conversation history for the API
      // We need the latest messages including the one we just added
      const allMessages = [...messages, userMsg].map((m) => ({
        role: m.role,
        content: m.content,
      }));

      setStatus("thinking");

      // Create abort controller for this request
      if (abortRef.current) abortRef.current.abort();
      const controller = new AbortController();
      abortRef.current = controller;

      // Create the assistant message placeholder
      const assistantId = nextId();
      let assistantText = "";

      setMessages((prev) => [
        ...prev,
        {
          id: assistantId,
          role: "assistant",
          content: "",
          timestamp: Date.now(),
        },
      ]);

      try {
        const response = await fetch("/api/chat", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ messages: allMessages, viewMode, pipeline: activePipeline }),
          signal: controller.signal,
        });

        if (!response.ok) {
          throw new Error(`Chat API returned ${response.status}`);
        }

        const reader = response.body!.getReader();
        const decoder = new TextDecoder();
        let buffer = "";

        while (true) {
          const { done, value } = await reader.read();
          if (done) break;

          buffer += decoder.decode(value, { stream: true });
          const lines = buffer.split("\n");
          buffer = lines.pop()!; // keep incomplete line in buffer

          for (const line of lines) {
            if (!line.startsWith("data: ")) continue;
            const raw = line.slice(6).trim();
            if (!raw) continue;

            try {
              const event = JSON.parse(raw);

              switch (event.type) {
                case "text":
                  assistantText += event.content;
                  setMessages((prev) =>
                    prev.map((m) =>
                      m.id === assistantId
                        ? { ...m, content: assistantText }
                        : m,
                    ),
                  );
                  break;

                case "searching":
                  setStatus("executing");
                  // Add a terminal line showing the web search
                  setTerminalLines((prev) => [
                    ...prev,
                    `\x1b[36m[web_search]\x1b[0m ${event.query}`,
                  ]);
                  break;

                case "done":
                  setStatus("done");
                  setTimeout(() => setStatus("idle"), 1500);
                  break;

                case "error":
                  setStatus("error");
                  setMessages((prev) =>
                    prev.map((m) =>
                      m.id === assistantId
                        ? {
                            ...m,
                            content:
                              assistantText +
                              `\n\n> **Error**: ${event.message}`,
                          }
                        : m,
                    ),
                  );
                  setTimeout(() => setStatus("idle"), 3000);
                  break;
              }
            } catch {
              // skip malformed SSE lines
            }
          }
        }

        // Stream ended — ensure status is updated (fallback if no "done" event)
        setStatus((prev) => {
          if (prev === "thinking" || prev === "executing") {
            setTimeout(() => setStatus("idle"), 1500);
            return "done";
          }
          return prev;
        });
      } catch (err: unknown) {
        if ((err as Error).name === "AbortError") return; // cancelled
        console.error("Chat error:", err);
        setStatus("error");
        setMessages((prev) =>
          prev.map((m) =>
            m.id === assistantId
              ? {
                  ...m,
                  content:
                    assistantText +
                    `\n\n> **Connection error**: ${(err as Error).message ?? "Unknown error"}. Make sure the backend server is running.`,
                }
              : m,
          ),
        );
        setTimeout(() => setStatus("idle"), 3000);
      }
    },
    [messages, activePipeline],
  );

  const resetSession = useCallback(() => {
    if (abortRef.current) abortRef.current.abort();
    setMessages([]);
    setTerminalLines(DEMO_TERMINAL_LINES);
    setArtifacts([]);
    setLiveReport(null);
    setStatus("idle");
  }, []);

  const selectPipeline = useCallback(
    (id: PipelineId) => {
      if (id !== activePipeline) {
        setActivePipeline(id);
        setLiveReport(null);
        // Swap demo terminal lines based on the selected pipeline
        setTerminalLines(
          id === "medrax" ? DEMO_MEDRAX_TERMINAL_LINES : DEMO_TERMINAL_LINES,
        );
      }
    },
    [activePipeline],
  );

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
