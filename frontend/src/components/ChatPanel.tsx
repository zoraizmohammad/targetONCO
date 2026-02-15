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
  /** Externally-set text to prefill into the input (e.g. from insight click) */
  prefill?: string;
  /** Called after the prefill has been consumed */
  onPrefillConsumed?: () => void;
  /** Whether a pipeline is currently running */
  pipelineRunning?: boolean;
}

const PIPELINE_HINTS: Record<string, { empty: string; placeholder: string }> = {
  medrax: {
    empty: "Upload an X-ray image and the MedRAX pipeline will generate a radiology report",
    placeholder: "Ask anything...",
  },
  mcmicro: {
    empty: "Upload an OME-TIFF and a markers CSV to run the full MCMicro pipeline — segmentation, quantification, clustering, annotation, and RAG retrieval",
    placeholder: "Ask anything...",
  },
};

export default function ChatPanel({ messages, status, onSend, pipeline, prefill, onPrefillConsumed, pipelineRunning = false }: Props) {
  const [input, setInput] = useState("");
  const bottomRef = useRef<HTMLDivElement>(null);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  const hints = PIPELINE_HINTS[pipeline.id] ?? PIPELINE_HINTS.mcmicro;

  // Auto-scroll on new messages
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  // Handle external prefill from insight clicks
  useEffect(() => {
    if (prefill) {
      setInput((prev) => prev ? `${prev}\n\n${prefill}` : prefill);
      onPrefillConsumed?.();
      // Focus and scroll to textarea
      setTimeout(() => {
        textareaRef.current?.focus();
        textareaRef.current?.scrollIntoView({ behavior: "smooth", block: "center" });
      }, 50);
    }
  }, [prefill, onPrefillConsumed]);

  // Auto-resize textarea
  useEffect(() => {
    const el = textareaRef.current;
    if (!el) return;
    el.style.height = "auto";
    el.style.height = Math.min(el.scrollHeight, 200) + "px";
  }, [input]);

  const submit = () => {
    if (!input.trim() || status === "thinking" || status === "executing" || pipelineRunning) return;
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

  const busy = status === "thinking" || status === "executing" || pipelineRunning;
  const hasMessages = messages.length > 0;

  return (
    <div className="flex flex-col h-full bg-surface">
      {/* ── Pipeline running banner ────────────────────── */}
      {pipelineRunning && (
        <div className="shrink-0 px-4 py-3 bg-accent-2/10 border-b border-accent-2/20">
          <div className="flex items-center gap-3 max-w-thread mx-auto">
            <div className="flex gap-1">
              <span className="w-1.5 h-1.5 rounded-full bg-accent-2 typing-dot" />
              <span className="w-1.5 h-1.5 rounded-full bg-accent-2 typing-dot" style={{ animationDelay: "0.15s" }} />
              <span className="w-1.5 h-1.5 rounded-full bg-accent-2 typing-dot" style={{ animationDelay: "0.3s" }} />
            </div>
            <p className="text-sm text-accent-2 font-medium">
              Analysis in progress — agent chat will be available once the pipeline completes
            </p>
          </div>
        </div>
      )}

      {/* ── Messages ───────────────────────────────────── */}
      <div className="flex-1 overflow-y-auto px-4 pt-8 min-h-0">
        {!hasMessages ? (
          <WelcomeScreen pipeline={pipeline} hints={hints} pipelineRunning={pipelineRunning} />
        ) : (
          <div className="max-w-thread mx-auto pb-4">
            {messages.map((msg) => (
              <MessageBlock key={msg.id} message={msg} />
            ))}

            {/* Streaming indicator */}
            {busy && (
              <div className="py-4">
                <h2 className="mb-3 inline-flex items-center gap-2 text-xl font-semibold text-accent">
                  <SparkleIcon className="w-5 h-5" /> Answer
                </h2>
                <div className="flex items-center gap-1.5 ml-7">
                  <span className="w-1.5 h-1.5 rounded-full bg-accent-2 typing-dot" />
                  <span className="w-1.5 h-1.5 rounded-full bg-accent-2 typing-dot" style={{ animationDelay: "0.15s" }} />
                  <span className="w-1.5 h-1.5 rounded-full bg-accent-2 typing-dot" style={{ animationDelay: "0.3s" }} />
                  <span className="ml-2 text-sm text-fg-muted">
                    {status === "thinking" ? "Thinking..." : "Searching the web..."}
                  </span>
                </div>
              </div>
            )}

            <div ref={bottomRef} />
          </div>
        )}
      </div>

      {/* ── Composer ────────────────────────────────────── */}
      <div className="shrink-0 px-4 pb-4 pt-2">
        <form onSubmit={onFormSubmit} className="max-w-thread mx-auto">
          {/* Follow-up mode: pill. Welcome mode: rounded-xl */}
          <div
            className={`
              flex items-end bg-surface-1 border border-border focus-ring
              ${hasMessages
                ? "rounded-full px-2.5 py-2"
                : "rounded-xl px-2.5 shadow-sm"
              }
            `}
          >
            <textarea
              ref={textareaRef}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={onKeyDown}
              placeholder={pipelineRunning ? "Chat available after analysis completes..." : (busy ? "Processing..." : (hasMessages ? "Ask follow-up" : hints.placeholder))}
              disabled={busy}
              rows={1}
              className="flex-1 bg-transparent text-lg text-fg placeholder:text-fg-muted px-3 py-3.5 resize-none outline-none disabled:cursor-not-allowed disabled:opacity-40 focus:ring-0"
            />
            <div className="flex gap-2 shrink-0">
              <button
                type="submit"
                disabled={busy || !input.trim()}
                className="my-2.5 w-9 h-9 flex items-center justify-center rounded-full bg-accent hover:bg-accent-dim disabled:bg-surface-3 disabled:text-fg-muted text-white transition-colors"
              >
                <svg className="w-4.5 h-4.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M4.5 10.5L12 3m0 0l7.5 7.5M12 3v18" />
                </svg>
              </button>
            </div>
          </div>
        </form>
      </div>
    </div>
  );
}

/* ── Welcome screen ──────────────────────────────────── */
function WelcomeScreen({
  hints,
  pipelineRunning,
}: {
  pipeline: PipelineConfig;
  hints: { empty: string; placeholder: string };
  pipelineRunning: boolean;
}) {
  if (pipelineRunning) {
    return (
      <div className="flex h-full w-full items-center justify-center px-4">
        <div className="flex w-full max-w-thread grow flex-col items-center gap-6">
          <div className="w-12 h-12 rounded-2xl bg-accent-2/15 flex items-center justify-center mb-2">
            <svg className="w-6 h-6 text-accent-2 animate-spin" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M16.023 9.348h4.992v-.001M2.985 19.644v-4.992m0 0h4.992m-4.993 0l3.181 3.183a8.25 8.25 0 0013.803-3.7M4.031 9.865a8.25 8.25 0 0113.803-3.7l3.181 3.182M2.985 19.644l3.181-3.183" />
            </svg>
          </div>
          <p className="text-3xl md:text-4xl font-normal text-fg text-center">
            Pipeline is <span className="text-accent-2">running</span>
          </p>
          <p className="text-sm text-fg-2 max-w-md text-center leading-relaxed">
            The analysis agent is processing your data. You can monitor progress in the terminal below. Agent chat will be available once the pipeline completes.
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="flex h-full w-full items-center justify-center px-4">
      <div className="flex w-full max-w-thread grow flex-col items-center gap-6">
        <p className="text-4xl md:text-5xl font-normal text-fg text-center">
          What do you want to <span className="text-accent">analyze</span>?
        </p>
        <p className="text-sm text-fg-2 max-w-md text-center leading-relaxed">
          {hints.empty}
        </p>
      </div>
    </div>
  );
}

/* ── Message block — Perplexity typography ────────────── */
function MessageBlock({ message }: { message: Message }) {
  const isUser = message.role === "user";

  if (isUser) {
    // User message: large text, no bubble — like a search query
    return (
      <div className="py-4">
        <p className="text-2xl text-fg break-words">
          {message.content}
        </p>
      </div>
    );
  }

  // Assistant message: "Answer" heading + body with generous line-height
  return (
    <div className="py-4">
      <h2 className="mb-3 inline-flex items-center gap-2 text-xl font-semibold text-accent">
        <SparkleIcon className="w-5 h-5" /> Answer
      </h2>
      <div className="chat-markdown">
        <ReactMarkdown remarkPlugins={[remarkGfm]}>
          {message.content}
        </ReactMarkdown>
      </div>
    </div>
  );
}

/* ── Sparkle icon ────────────────────────────────────── */
function SparkleIcon({ className }: { className?: string }) {
  return (
    <svg className={className} viewBox="0 0 24 24" fill="currentColor">
      <path d="M12 2L14.09 8.26L20 9.27L15.55 13.97L16.91 20L12 16.9L7.09 20L8.45 13.97L4 9.27L9.91 8.26L12 2Z" />
    </svg>
  );
}
