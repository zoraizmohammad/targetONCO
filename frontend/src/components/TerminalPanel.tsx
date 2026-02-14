import { useEffect, useRef } from "react";
import { Terminal } from "@xterm/xterm";
import { FitAddon } from "@xterm/addon-fit";
import "@xterm/xterm/css/xterm.css";
import type { AgentStatus } from "../types";

interface Props {
  lines: string[];
  status: AgentStatus;
}

export default function TerminalPanel({ lines, status }: Props) {
  const containerRef = useRef<HTMLDivElement>(null);
  const termRef = useRef<Terminal | null>(null);
  const fitRef = useRef<FitAddon | null>(null);
  const writtenCount = useRef(0);

  // Initialize xterm once
  useEffect(() => {
    if (!containerRef.current || termRef.current) return;

    const term = new Terminal({
      theme: {
        background: "#0f1117",
        foreground: "#c9d1d9",
        cursor: "#2dd4bf",
        cursorAccent: "#0f1117",
        selectionBackground: "#2dd4bf33",
        black: "#0f1117",
        red: "#f87171",
        green: "#34d399",
        yellow: "#fbbf24",
        blue: "#60a5fa",
        magenta: "#c084fc",
        cyan: "#2dd4bf",
        white: "#e5e7eb",
        brightBlack: "#6b7280",
        brightRed: "#fca5a5",
        brightGreen: "#6ee7b7",
        brightYellow: "#fde68a",
        brightBlue: "#93c5fd",
        brightMagenta: "#d8b4fe",
        brightCyan: "#5eead4",
        brightWhite: "#f9fafb",
      },
      fontFamily: '"JetBrains Mono", "Fira Code", monospace',
      fontSize: 12,
      lineHeight: 1.4,
      cursorBlink: false,
      cursorStyle: "underline",
      disableStdin: true,
      convertEol: true,
      scrollback: 10000,
    });

    const fit = new FitAddon();
    term.loadAddon(fit);
    term.open(containerRef.current);
    fit.fit();

    termRef.current = term;
    fitRef.current = fit;

    // Fit on resize
    const observer = new ResizeObserver(() => {
      try {
        fit.fit();
      } catch {
        // ignore fit errors when not visible
      }
    });
    observer.observe(containerRef.current);

    return () => {
      observer.disconnect();
      term.dispose();
      termRef.current = null;
      fitRef.current = null;
    };
  }, []);

  // Write new lines as they arrive
  useEffect(() => {
    const term = termRef.current;
    if (!term) return;

    const newLines = lines.slice(writtenCount.current);
    for (const line of newLines) {
      term.writeln(line);
    }
    writtenCount.current = lines.length;
  }, [lines]);

  // Clear on reset (lines becomes empty)
  useEffect(() => {
    if (lines.length === 0 && termRef.current) {
      termRef.current.clear();
      writtenCount.current = 0;
    }
  }, [lines.length]);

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
            d="M6.75 7.5l3 2.25-3 2.25m4.5 0h3m-9 8.25h13.5A2.25 2.25 0 0021 18V6a2.25 2.25 0 00-2.25-2.25H5.25A2.25 2.25 0 003 6v12a2.25 2.25 0 002.25 2.25z"
          />
        </svg>
        <span className="text-xs font-medium text-gray-300">
          Tool Execution
        </span>
        {status === "executing" && (
          <span className="ml-auto flex items-center gap-1.5 text-xs text-blue-400">
            <span className="w-1.5 h-1.5 rounded-full bg-blue-400 status-pulse" />
            Running
          </span>
        )}
      </div>

      {/* ── Terminal ───────────────────────────────────── */}
      <div ref={containerRef} className="flex-1 min-h-0" />
    </div>
  );
}
