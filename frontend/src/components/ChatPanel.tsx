import {
  useRef,
  useEffect,
  useState,
  type KeyboardEvent,
  type FormEvent,
} from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import type { AgentStatus, Message, PipelineConfig } from "../types";

interface Props {
  messages: Message[];
  status: AgentStatus;
  onSend: (content: string) => void;
  pipeline: PipelineConfig;
}

const PIPELINE_HINTS: Record<string, { empty: string; placeholder: string }> = {
  medrax: {
    empty: "Upload an X-ray image and the MedRAX pipeline will generate a radiology report",
    placeholder: "Describe the X-ray or ask about the radiology findings...",
  },
  mcmicro: {
    empty: "Upload an OME-TIFF to run MCMicro segmentation, quantification, and cell annotation",
    placeholder: "Upload an OME-TIFF or describe the spatial proteomics analysis...",
  },
  embedding: {
    empty: "Upload an OME-TIFF to generate embeddings and search patient histories via RAG",
    placeholder: "Upload an OME-TIFF or query patient history embeddings...",
  },
};

export default function ChatPanel({ messages, status, onSend, pipeline }: Props) {
  const [input, setInput] = useState("");
  const bottomRef = useRef<HTMLDivElement>(null);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  const hints = PIPELINE_HINTS[pipeline.id] ?? PIPELINE_HINTS.mcmicro;

  // Auto-scroll on new messages
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  // Auto-resize textarea
  useEffect(() => {
    const el = textareaRef.current;
    if (!el) return;
    el.style.height = "auto";
    el.style.height = Math.min(el.scrollHeight, 160) + "px";
  }, [input]);

  const submit = () => {
    if (!input.trim() || status === "thinking" || status === "executing") return;
    onSend(input.trim());
    setInput("");
  };

  const onKeyDown = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      submit();
    }
  };

  const onFormSubmit = (e: FormEvent) => {
    e.preventDefault();
    submit();
  };

  const busy = status === "thinking" || status === "executing";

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
            d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z"
          />
        </svg>
        <span className="text-xs font-medium text-gray-300">Agent Chat</span>
        <span className={`text-[10px] ml-auto ${pipeline.color} opacity-60`}>
          {pipeline.label}
        </span>
      </div>

      {/* ── Messages ───────────────────────────────────── */}
      <div className="flex-1 overflow-y-auto px-4 py-3 space-y-3 min-h-0">
        {messages.length === 0 && (
          <div className="flex flex-col items-center justify-center h-full text-center gap-4 opacity-50">
            {/* Pipeline stage indicators */}
            <div className="flex items-center gap-1.5 flex-wrap justify-center px-4">
              {pipeline.stages.map((stage, i) => (
                <span key={stage} className="flex items-center gap-1.5">
                  <span className="text-[10px] text-gray-500 bg-surface-2 px-2 py-0.5 rounded-full border border-border">
                    {stage}
                  </span>
                  {i < pipeline.stages.length - 1 && (
                    <svg className="w-3 h-3 text-gray-600" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                      <path strokeLinecap="round" strokeLinejoin="round" d="M8.25 4.5l7.5 7.5-7.5 7.5" />
                    </svg>
                  )}
                </span>
              ))}
            </div>
            <div>
              <p className="text-sm text-gray-400">{hints.empty}</p>
              <p className="text-xs text-gray-600 mt-2">
                Accepted: <code className="text-gray-500">{pipeline.acceptedFiles}</code>
              </p>
            </div>
          </div>
        )}

        {messages.map((msg) => (
          <MessageBubble key={msg.id} message={msg} />
        ))}

        {/* Streaming indicator */}
        {busy && (
          <div className="flex items-center gap-2 text-xs text-gray-500 pl-1">
            <span className="flex gap-1">
              <span className="w-1.5 h-1.5 rounded-full bg-accent status-pulse" />
              <span
                className="w-1.5 h-1.5 rounded-full bg-accent status-pulse"
                style={{ animationDelay: "0.2s" }}
              />
              <span
                className="w-1.5 h-1.5 rounded-full bg-accent status-pulse"
                style={{ animationDelay: "0.4s" }}
              />
            </span>
            <span>{status === "thinking" ? "Thinking..." : "Running pipeline..."}</span>
          </div>
        )}

        <div ref={bottomRef} />
      </div>

      {/* ── Input ──────────────────────────────────────── */}
      <form
        onSubmit={onFormSubmit}
        className="shrink-0 border-t border-border bg-surface-1 px-3 py-2"
      >
        <div className="flex items-end gap-2 bg-surface-2 rounded-lg border border-border focus-within:border-accent-dim transition-colors">
          <textarea
            ref={textareaRef}
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={onKeyDown}
            placeholder={busy ? "Pipeline is running..." : hints.placeholder}
            disabled={busy}
            rows={1}
            className="flex-1 bg-transparent text-sm text-gray-200 placeholder:text-gray-600 px-3 py-2.5 resize-none outline-none disabled:opacity-40"
          />
          <button
            type="submit"
            disabled={busy || !input.trim()}
            className="px-3 py-2 text-accent hover:text-accent-glow disabled:text-gray-600 transition-colors"
          >
            <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
              <path d="M10.894 2.553a1 1 0 00-1.788 0l-7 14a1 1 0 001.169 1.409l5-1.429A1 1 0 009 15.571V11a1 1 0 112 0v4.571a1 1 0 00.725.962l5 1.428a1 1 0 001.17-1.408l-7-14z" />
            </svg>
          </button>
        </div>
      </form>
    </div>
  );
}

/* ── Single message bubble ────────────────────────────── */
function MessageBubble({ message }: { message: Message }) {
  const isUser = message.role === "user";

  return (
    <div className={`flex ${isUser ? "justify-end" : "justify-start"}`}>
      <div
        className={`max-w-[85%] rounded-lg px-3 py-2 text-sm leading-relaxed ${
          isUser
            ? "bg-accent/10 text-gray-200 border border-accent/20"
            : "bg-surface-1 text-gray-300 border border-border"
        }`}
      >
        {isUser ? (
          <p className="whitespace-pre-wrap">{message.content}</p>
        ) : (
          <div className="chat-markdown">
            <ReactMarkdown remarkPlugins={[remarkGfm]}>
              {message.content}
            </ReactMarkdown>
          </div>
        )}
      </div>
    </div>
  );
}
