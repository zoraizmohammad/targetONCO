import React, {
  useRef,
  useEffect,
  useState,
  type KeyboardEvent,
  type FormEvent,
} from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import type { AgentStatus, Message, PipelineConfig } from "../types";
import type { InsightContext } from "./AskableInsight";

interface Props {
  messages: Message[];
  status: AgentStatus;
  onSend: (content: string) => void;
  pipeline: PipelineConfig;
  /** Attached context from insight click */
  prefill?: InsightContext | null;
  /** Called after the prefill has been consumed */
  onPrefillConsumed?: () => void;
  /** Whether a pipeline is currently running */
  pipelineRunning?: boolean;
}

const PIPELINE_HINTS: Record<string, { empty: string; placeholder: string }> = {
  OncoRAX: {
    empty: "Your radiology analysis results will appear here. Ask any question about the findings.",
    placeholder: "What do you want to know?",
  },
  OncoPathology: {
    empty: "Your spatial proteomics results will appear here. Ask any question about the analysis.",
    placeholder: "What do you want to know?",
  },
};

export default function ChatPanel({ messages, status, onSend, pipeline, prefill, onPrefillConsumed, pipelineRunning = false }: Props) {
  const [input, setInput] = useState("");
  const [attachedContexts, setAttachedContexts] = useState<InsightContext[]>([]);
  const bottomRef = useRef<HTMLDivElement>(null);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  const hints = PIPELINE_HINTS[pipeline.id] ?? PIPELINE_HINTS.OncoPathology;

  // Auto-scroll on new messages
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  // Handle external prefill from insight clicks — add as context chip
  useEffect(() => {
    if (prefill) {
      setAttachedContexts((prev) => {
        // Don't duplicate the same label
        if (prev.some((c) => c.label === prefill.label)) return prev;
        return [...prev, prefill];
      });
      onPrefillConsumed?.();
      setTimeout(() => {
        textareaRef.current?.focus();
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

  const removeContext = (label: string) => {
    setAttachedContexts((prev) => prev.filter((c) => c.label !== label));
  };

  const submit = () => {
    const hasText = input.trim().length > 0;
    const hasContext = attachedContexts.length > 0;
    if ((!hasText && !hasContext) || status === "thinking" || status === "executing" || pipelineRunning) return;

    // Build the full message: context blocks first, then user text
    let fullContent = "";
    if (hasContext) {
      const contextParts = attachedContexts.map((c) => `[Context: ${c.label}]\n${c.context}`);
      fullContent = contextParts.join("\n\n");
      if (hasText) fullContent += `\n\n${input.trim()}`;
    } else {
      fullContent = input.trim();
    }

    onSend(fullContent);
    setInput("");
    setAttachedContexts([]);
  };

  const onKeyDown = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      submit();
    }
    // Backspace on empty input removes last context chip
    if (e.key === "Backspace" && !input && attachedContexts.length > 0) {
      setAttachedContexts((prev) => prev.slice(0, -1));
    }
  };

  const onFormSubmit = (e: FormEvent) => {
    e.preventDefault();
    submit();
  };

  const busy = status === "thinking" || status === "executing" || pipelineRunning;
  const hasMessages = messages.length > 0;
  const hasAnything = input.trim().length > 0 || attachedContexts.length > 0;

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

            {/* Streaming indicator — only when no assistant placeholder is already in messages */}
            {busy && !pipelineRunning && messages[messages.length - 1]?.role !== "assistant" && (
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
          <div
            className={`
              flex flex-col bg-surface-1 border border-border focus-ring
              ${hasMessages
                ? "rounded-2xl px-2.5 py-2"
                : "rounded-xl px-2.5 shadow-sm"
              }
            `}
          >
            {/* Context chips */}
            {attachedContexts.length > 0 && (
              <div className="flex flex-wrap gap-1.5 px-1 pt-2 pb-1">
                {attachedContexts.map((ctx) => (
                  <span
                    key={ctx.label}
                    className="inline-flex items-center gap-1.5 pl-2.5 pr-1.5 py-1 rounded-lg bg-accent/10 border border-accent/15 text-[11px] font-medium text-accent"
                  >
                    <svg className="w-3 h-3 shrink-0 opacity-60" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                      <path strokeLinecap="round" strokeLinejoin="round" d="M19.5 14.25v-2.625a3.375 3.375 0 00-3.375-3.375h-1.5A1.125 1.125 0 0113.5 7.125v-1.5a3.375 3.375 0 00-3.375-3.375H8.25m0 12.75h7.5m-7.5 3H12M10.5 2.25H5.625c-.621 0-1.125.504-1.125 1.125v17.25c0 .621.504 1.125 1.125 1.125h12.75c.621 0 1.125-.504 1.125-1.125V11.25a9 9 0 00-9-9z" />
                    </svg>
                    {ctx.label}
                    <button
                      type="button"
                      onClick={(e) => { e.stopPropagation(); removeContext(ctx.label); }}
                      className="ml-0.5 p-0.5 rounded hover:bg-accent/15 text-accent/50 hover:text-accent transition-colors"
                    >
                      <svg className="w-3 h-3" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                        <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12" />
                      </svg>
                    </button>
                  </span>
                ))}
              </div>
            )}

            {/* Text input row */}
            <div className="flex items-end">
              <textarea
                ref={textareaRef}
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={onKeyDown}
                placeholder={
                  pipelineRunning
                    ? "Chat available after analysis completes..."
                    : busy
                      ? "Processing..."
                      : attachedContexts.length > 0
                        ? "Add a question or just send..."
                        : hasMessages
                          ? "Ask follow-up"
                          : hints.placeholder
                }
                disabled={busy}
                rows={1}
                className="flex-1 bg-transparent text-lg text-fg placeholder:text-fg-muted px-3 py-3.5 resize-none outline-none disabled:cursor-not-allowed disabled:opacity-40 focus:ring-0"
              />
              <div className="flex gap-2 shrink-0">
                <button
                  type="submit"
                  disabled={busy || !hasAnything}
                  className="my-2.5 w-9 h-9 flex items-center justify-center rounded-full bg-accent hover:bg-accent-dim disabled:bg-surface-3 disabled:text-fg-muted text-white transition-colors"
                >
                  <svg className="w-4.5 h-4.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
                    <path strokeLinecap="round" strokeLinejoin="round" d="M4.5 10.5L12 3m0 0l7.5 7.5M12 3v18" />
                  </svg>
                </button>
              </div>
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
          What do you want to <span className="text-accent">know</span>?
        </p>
        <p className="text-sm text-fg-2 max-w-md text-center leading-relaxed">
          {hints.empty}
        </p>
      </div>
    </div>
  );
}

/* ── Message block ────────────────────────────────────── */
function MessageBlock({ message }: { message: Message }) {
  const isUser = message.role === "user";

  if (isUser) {
    return (
      <div className="py-4">
        <UserMessageContent content={message.content} />
      </div>
    );
  }

  return (
    <div className="py-4">
      <h2 className="mb-3 inline-flex items-center gap-2 text-xl font-semibold text-accent">
        <SparkleIcon className="w-5 h-5" /> Answer
      </h2>
      {message.content ? (
        <div className="chat-markdown">
          <ReactMarkdown
            remarkPlugins={[remarkGfm]}
            components={{
              // Render the AI disclaimer block with a distinct box
              blockquote: ({ children }) => {
                // Check if the blockquote content contains the disclaimer marker
                const text = extractText(children);
                if (text.includes("AI Disclaimer") || text.includes("AI disclaimer") || text.includes("not medical advice")) {
                  return (
                    <div className="my-4 rounded-xl border border-amber-500/20 bg-amber-500/5 px-4 py-3">
                      <div className="flex items-start gap-2.5">
                        <svg className="w-4 h-4 text-amber-500 shrink-0 mt-0.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                          <path strokeLinecap="round" strokeLinejoin="round" d="M12 9v3.75m-9.303 3.376c-.866 1.5.217 3.374 1.948 3.374h14.71c1.73 0 2.813-1.874 1.948-3.374L13.949 3.378c-.866-1.5-3.032-1.5-3.898 0L2.697 16.126zM12 15.75h.007v.008H12v-.008z" />
                        </svg>
                        <div className="text-xs text-amber-200/80 leading-relaxed [&>p]:m-0">{children}</div>
                      </div>
                    </div>
                  );
                }
                return <blockquote className="border-l-2 border-accent/30 pl-4 italic text-fg-2">{children}</blockquote>;
              },
            }}
          >
            {message.content}
          </ReactMarkdown>
        </div>
      ) : (
        <div className="flex items-center gap-1.5 ml-7">
          <span className="w-1.5 h-1.5 rounded-full bg-accent-2 typing-dot" />
          <span className="w-1.5 h-1.5 rounded-full bg-accent-2 typing-dot" style={{ animationDelay: "0.15s" }} />
          <span className="w-1.5 h-1.5 rounded-full bg-accent-2 typing-dot" style={{ animationDelay: "0.3s" }} />
          <span className="ml-2 text-sm text-fg-muted">Thinking...</span>
        </div>
      )}
    </div>
  );
}

/**
 * Renders user message content. If the message contains [Context: Label] blocks,
 * show them as compact chips above the actual question text.
 */
function UserMessageContent({ content }: { content: string }) {
  // Parse out [Context: Label] blocks
  const contextPattern = /\[Context: (.+?)\]\n[\s\S]*?(?=\n\n\[Context:|\n\n(?!\[Context:)|$)/g;
  const contextLabels: string[] = [];
  let remaining = content;

  let match;
  while ((match = contextPattern.exec(content)) !== null) {
    contextLabels.push(match[1]);
  }

  if (contextLabels.length > 0) {
    // Strip context blocks to get the user's actual text
    remaining = content
      .replace(/\[Context: .+?\]\n[\s\S]*?(?=\n\n\[Context:|\n\n(?!\[Context:)|$)/g, "")
      .trim();
  }

  if (contextLabels.length === 0) {
    return <p className="text-2xl text-fg break-words">{content}</p>;
  }

  return (
    <div className="space-y-2">
      <div className="flex flex-wrap gap-1.5">
        {contextLabels.map((label) => (
          <span
            key={label}
            className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-accent/8 border border-accent/12 text-[11px] font-medium text-accent/80"
          >
            <svg className="w-3 h-3 shrink-0 opacity-50" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M19.5 14.25v-2.625a3.375 3.375 0 00-3.375-3.375h-1.5A1.125 1.125 0 0113.5 7.125v-1.5a3.375 3.375 0 00-3.375-3.375H8.25m0 12.75h7.5m-7.5 3H12M10.5 2.25H5.625c-.621 0-1.125.504-1.125 1.125v17.25c0 .621.504 1.125 1.125 1.125h12.75c.621 0 1.125-.504 1.125-1.125V11.25a9 9 0 00-9-9z" />
            </svg>
            {label}
          </span>
        ))}
      </div>
      {remaining && (
        <p className="text-2xl text-fg break-words">{remaining}</p>
      )}
    </div>
  );
}

/* ── Helper: extract plain text from React children ──── */
function extractText(node: React.ReactNode): string {
  if (typeof node === "string") return node;
  if (typeof node === "number") return String(node);
  if (Array.isArray(node)) return node.map(extractText).join("");
  if (node && typeof node === "object" && "props" in node) {
    const el = node as React.ReactElement<{ children?: React.ReactNode }>;
    return extractText(el.props.children);
  }
  return "";
}

/* ── Sparkle icon ────────────────────────────────────── */
function SparkleIcon({ className }: { className?: string }) {
  return (
    <svg className={className} viewBox="0 0 24 24" fill="currentColor">
      <path d="M12 2L14.09 8.26L20 9.27L15.55 13.97L16.91 20L12 16.9L7.09 20L8.45 13.97L4 9.27L9.91 8.26L12 2Z" />
    </svg>
  );
}
