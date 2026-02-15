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

/** Get the demo terminal lines for a pipeline */
function demoLines(pipeline: PipelineId): string[] {
  return pipeline === "medrax" ? DEMO_MEDRAX_TERMINAL_LINES : DEMO_TERMINAL_LINES;
}

export function useAgentSocket() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [terminalLines, setTerminalLines] = useState<string[]>(DEMO_TERMINAL_LINES);
  const [artifacts, setArtifacts] = useState<Artifact[]>([]);
  const [status, setStatus] = useState<AgentStatus>("idle");
  const [activePipeline, setActivePipeline] = useState<PipelineId>("mcmicro");
  const [liveReport, setLiveReport] = useState<PipelineReport | null>(null);

  // Pipeline execution state
  const [pipelineRunning, setPipelineRunning] = useState(false);

  // Abort controller for in-flight SSE requests
  const abortRef = useRef<AbortController | null>(null);

  // WebSocket ref for pipeline execution
  const wsRef = useRef<WebSocket | null>(null);

  /* ── Run a pipeline via WebSocket ─────────────────────── */
  const runPipeline = useCallback(
    async (pipeline: PipelineId, files: File[]) => {
      setActivePipeline(pipeline);
      setPipelineRunning(true);
      setTerminalLines([]); // start with empty terminal
      setMessages([]);
      setArtifacts([]);
      setStatus("executing");
      setLiveReport(null);

      // 1. Upload files to the server
      const formData = new FormData();
      for (const f of files) {
        formData.append("files", f);
      }

      let filePaths: { name: string; path: string }[] = [];
      try {
        const uploadRes = await fetch("/api/upload", {
          method: "POST",
          body: formData,
        });
        if (!uploadRes.ok) throw new Error(`Upload failed: ${uploadRes.status}`);
        const uploadData = await uploadRes.json();
        filePaths = uploadData.files;
      } catch (err) {
        console.error("Upload error:", err);
        setTerminalLines([
          `\x1b[31m[ERROR]\x1b[0m Failed to upload files: ${(err as Error).message}`,
        ]);
        setStatus("error");
        setPipelineRunning(false);
        setTimeout(() => setStatus("idle"), 3000);
        return;
      }

      // 2. Build prompt for the Claude SDK agent
      const fileList = filePaths.map((f) => f.path).join(", ");
      let prompt: string;
      if (pipeline === "medrax") {
        prompt = `Run the MedRAX radiology analysis pipeline on the following X-ray image(s): ${fileList}. Generate a full radiology report with findings, differential diagnosis, and recommendations.`;
      } else {
        const tifFiles = filePaths.filter((f) => /\.tiff?$/i.test(f.name)).map((f) => f.path);
        const csvFiles = filePaths.filter((f) => /\.csv$/i.test(f.name)).map((f) => f.path);
        prompt = `Run the MCMicro spatial proteomics pipeline on the OME-TIFF file(s): ${tifFiles.join(", ")} with markers CSV: ${csvFiles.join(", ")}. Execute the full pipeline: probability maps, segmentation, quantification, clustering, annotation, and analysis.`;
      }

      // 3. Connect via WebSocket and stream output
      const wsUrl = `${window.location.protocol === "https:" ? "wss:" : "ws:"}//${window.location.host}/api/ws`;

      try {
        const ws = new WebSocket(wsUrl);
        wsRef.current = ws;

        ws.onopen = () => {
          setTerminalLines((prev) => [
            ...prev,
            `\x1b[1m\x1b[36m[PIPELINE]\x1b[0m Connecting to agent...`,
            `\x1b[90mPipeline:\x1b[0m ${pipeline.toUpperCase()}`,
            `\x1b[90mFiles:\x1b[0m ${filePaths.map((f) => f.name).join(", ")}`,
            ``,
          ]);
          // Send the pipeline prompt
          ws.send(JSON.stringify({ type: "chat", content: prompt }));
        };

        ws.onmessage = (event) => {
          try {
            const data = JSON.parse(event.data);

            switch (data.type) {
              case "status":
                if (data.status === "done") {
                  setTerminalLines((prev) => [
                    ...prev,
                    ``,
                    `\x1b[1m\x1b[32m✓ Pipeline finished successfully.\x1b[0m`,
                  ]);
                  setStatus("done");
                  setPipelineRunning(false);
                  setTimeout(() => setStatus("idle"), 1500);
                  ws.close();
                } else if (data.status === "error") {
                  setTerminalLines((prev) => [
                    ...prev,
                    ``,
                    `\x1b[31m✗ Pipeline encountered an error.\x1b[0m`,
                    data.detail ? `\x1b[31m  ${data.detail}\x1b[0m` : "",
                  ]);
                  setStatus("error");
                  setPipelineRunning(false);
                  setTimeout(() => setStatus("idle"), 3000);
                  ws.close();
                } else if (data.status === "thinking") {
                  setStatus("thinking");
                } else if (data.status === "executing") {
                  setStatus("executing");
                }
                break;

              case "tool_exec":
                setTerminalLines((prev) => [
                  ...prev,
                  `\x1b[36m[${data.tool}]\x1b[0m ${data.input?.substring(0, 200) ?? ""}`,
                ]);
                break;

              case "tool_result":
                if (data.is_error) {
                  setTerminalLines((prev) => [
                    ...prev,
                    `\x1b[31m[ERROR]\x1b[0m ${data.output?.substring(0, 500) ?? ""}`,
                  ]);
                } else {
                  // Show abbreviated output
                  const out = data.output ?? "";
                  const lines = out.split("\n").slice(0, 10);
                  if (out.split("\n").length > 10) lines.push("  ...(truncated)");
                  setTerminalLines((prev) => [
                    ...prev,
                    ...lines.map((l: string) => `\x1b[90m  ${l}\x1b[0m`),
                  ]);
                }
                break;

              case "assistant_text":
                // Show assistant text in terminal during pipeline run
                setTerminalLines((prev) => [
                  ...prev,
                  `\x1b[33m[AGENT]\x1b[0m ${data.content?.substring(0, 300) ?? ""}`,
                ]);
                break;

              case "artifact":
                setArtifacts((prev) => [
                  ...prev,
                  {
                    id: nextId(),
                    type: data.artifact_type ?? "image",
                    data: data.data,
                    label: data.label ?? "Pipeline output",
                    timestamp: Date.now(),
                  },
                ]);
                break;
            }
          } catch {
            // skip malformed messages
          }
        };

        ws.onerror = () => {
          setTerminalLines((prev) => [
            ...prev,
            `\x1b[31m[ERROR]\x1b[0m WebSocket connection failed. Is the backend server running?`,
          ]);
          setStatus("error");
          setPipelineRunning(false);
          setTimeout(() => setStatus("idle"), 3000);
        };

        ws.onclose = (event) => {
          wsRef.current = null;
          // Only flag an error if the WS closed unexpectedly while pipeline was still running
          // Normal closure (code 1000) after pipeline finishes is fine
          if (event.code !== 1000) {
            setPipelineRunning((prev) => {
              if (prev) {
                setStatus("error");
                setTimeout(() => setStatus("idle"), 3000);
              }
              return false;
            });
          }
        };
      } catch (err) {
        console.error("WebSocket error:", err);
        setTerminalLines((prev) => [
          ...prev,
          `\x1b[31m[ERROR]\x1b[0m Failed to connect: ${(err as Error).message}`,
        ]);
        setStatus("error");
        setPipelineRunning(false);
        setTimeout(() => setStatus("idle"), 3000);
      }
    },
    [],
  );

  /* ── Send chat via REST /api/chat with SSE streaming ── */
  const sendChat = useCallback(
    async (content: string, viewMode: ViewMode = "doctor") => {
      if (!content.trim() || pipelineRunning) return;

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

        // Stream ended — ensure status is updated
        setStatus((prev) => {
          if (prev === "thinking" || prev === "executing") {
            setTimeout(() => setStatus("idle"), 1500);
            return "done";
          }
          return prev;
        });
      } catch (err: unknown) {
        if ((err as Error).name === "AbortError") return;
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
    [messages, activePipeline, pipelineRunning],
  );

  const resetSession = useCallback(() => {
    if (abortRef.current) abortRef.current.abort();
    if (wsRef.current) { wsRef.current.close(); wsRef.current = null; }
    setMessages([]);
    setTerminalLines(demoLines(activePipeline));
    setArtifacts([]);
    setLiveReport(null);
    setStatus("idle");
    setPipelineRunning(false);
  }, [activePipeline]);

  const selectPipeline = useCallback(
    (id: PipelineId) => {
      if (id !== activePipeline) {
        setActivePipeline(id);
        setLiveReport(null);
        setTerminalLines(demoLines(id));
        setMessages([]);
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
    pipelineRunning,
    sendChat,
    runPipeline,
    resetSession,
    selectPipeline,
  };
}
