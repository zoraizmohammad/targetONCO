import { useEffect, useRef } from "react";
import { Terminal } from "@xterm/xterm";
import { FitAddon } from "@xterm/addon-fit";
import "@xterm/xterm/css/xterm.css";
import type { AgentStatus } from "../types";

interface Props {
  lines: string[];
  status: AgentStatus;
  theme?: "light" | "dark";
}

const DARK_THEME = {
  background: "#0d0d14",
  foreground: "#d0d0e0",
  cursor: "#a78bfa",
  cursorAccent: "#0d0d14",
  selectionBackground: "#a78bfa33",
  black: "#0d0d14",
  red: "#f87171",
  green: "#22c55e",
  yellow: "#fbbf24",
  blue: "#60a5fa",
  magenta: "#a78bfa",
  cyan: "#22d3ee",
  white: "#ededf5",
  brightBlack: "#606075",
  brightRed: "#fca5a5",
  brightGreen: "#4ade80",
  brightYellow: "#fde68a",
  brightBlue: "#93c5fd",
  brightMagenta: "#c4b5fd",
  brightCyan: "#67e8f9",
  brightWhite: "#f5f5ff",
};

const LIGHT_THEME = {
  background: "#f8f8fc",
  foreground: "#111120",
  cursor: "#7c3aed",
  cursorAccent: "#f8f8fc",
  selectionBackground: "#7c3aed33",
  black: "#111120",
  red: "#dc2626",
  green: "#16a34a",
  yellow: "#ca8a04",
  blue: "#2563eb",
  magenta: "#7c3aed",
  cyan: "#0891b2",
  white: "#f0f0f6",
  brightBlack: "#8888a0",
  brightRed: "#ef4444",
  brightGreen: "#22c55e",
  brightYellow: "#eab308",
  brightBlue: "#3b82f6",
  brightMagenta: "#8b5cf6",
  brightCyan: "#06b6d4",
  brightWhite: "#ffffff",
};

export default function TerminalPanel({ lines, status, theme = "dark" }: Props) {
  const containerRef = useRef<HTMLDivElement>(null);
  const termRef = useRef<Terminal | null>(null);
  const fitRef = useRef<FitAddon | null>(null);
  const writtenCount = useRef(0);

  // Initialize xterm once
  useEffect(() => {
    if (!containerRef.current || termRef.current) return;

    const term = new Terminal({
      theme: theme === "dark" ? DARK_THEME : LIGHT_THEME,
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

    // Write any pre-seeded lines immediately after init
    if (lines.length > 0) {
      for (const line of lines) {
        term.writeln(line);
      }
      writtenCount.current = lines.length;
    }

    // Delayed re-fit to catch container sizing after layout settles
    const timer = setTimeout(() => {
      try { fit.fit(); } catch { /* ignore */ }
    }, 100);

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
      clearTimeout(timer);
      observer.disconnect();
      term.dispose();
      termRef.current = null;
      fitRef.current = null;
    };
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // Update terminal theme when theme prop changes
  useEffect(() => {
    if (termRef.current) {
      termRef.current.options.theme = theme === "dark" ? DARK_THEME : LIGHT_THEME;
    }
  }, [theme]);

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
      <div className="flex items-center gap-2 px-5 py-2.5 border-b border-border bg-surface shrink-0">
        <svg
          className="w-4 h-4 text-accent"
          fill="none"
          viewBox="0 0 24 24"
          stroke="currentColor"
          strokeWidth={1.5}
        >
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            d="M6.75 7.5l3 2.25-3 2.25m4.5 0h3m-9 8.25h13.5A2.25 2.25 0 0021 18V6a2.25 2.25 0 00-2.25-2.25H5.25A2.25 2.25 0 003 6v12a2.25 2.25 0 002.25 2.25z"
          />
        </svg>
        <span className="text-xs font-medium text-fg-1">
          Tool Execution
        </span>
        {status === "executing" && (
          <span className="ml-auto flex items-center gap-1.5 text-xs text-accent-2">
            <span className="w-1.5 h-1.5 rounded-full bg-accent-2 status-pulse" />
            Running
          </span>
        )}
      </div>

      {/* ── Terminal ───────────────────────────────────── */}
      <div ref={containerRef} className="flex-1 min-h-0" />
    </div>
  );
}
