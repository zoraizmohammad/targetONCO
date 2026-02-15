/**
 * Horizontal tab bar showing all analysis sessions for the active pipeline.
 *
 * Each tab displays:
 *  - For non-active tabs: a running indicator (pulsing dot) or ready indicator (checkmark)
 *  - The session name — or an inline input if unnamed
 *
 * The user cannot switch away from an unnamed session until they type a name.
 * A "+" button at the end lets users upload files and start a new analysis.
 */

import { useState, useRef, useEffect, useCallback } from "react";
import type { AnalysisSession, PipelineId } from "../types";

interface Props {
  sessions: AnalysisSession[];
  activeSessionId: string | null;
  activePipeline: PipelineId;
  onSwitch: (sessionId: string) => boolean; // returns false if blocked
  onRename: (sessionId: string, name: string) => void;
  onNewSession: (files: File[]) => boolean; // returns false if blocked (unnamed active)
  /** Count of running sessions in the other pipeline */
  otherPipelineRunning: number;
  /** Which other pipeline has running sessions */
  otherRunningPipeline: PipelineId | null;
  /** Switch to the other pipeline */
  onSwitchPipeline: (id: PipelineId) => void;
}

/** Accepted file extensions per pipeline — must mirror LandingPage */
const ACCEPT: Record<string, string> = {
  OncoRAX: ".png,.jpg,.jpeg",
  OncoPathology: ".tif,.tiff,.ome.tif,.ome.tiff,.csv",
};

const ACCEPT_HINT: Record<string, string> = {
  OncoRAX: ".jpg / .png X-ray",
  OncoPathology: ".ome.tif + markers .csv",
};

const PIPELINE_LABELS: Record<string, string> = {
  OncoRAX: "OncoRAX",
  OncoPathology: "OncoPathology",
};

export default function AnalysisTabBar({
  sessions,
  activeSessionId,
  activePipeline,
  onSwitch,
  onRename,
  onNewSession,
  otherPipelineRunning,
  otherRunningPipeline,
  onSwitchPipeline,
}: Props) {
  const [editingId, setEditingId] = useState<string | null>(null);
  const [editValue, setEditValue] = useState("");
  const inputRef = useRef<HTMLInputElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  // Track the previous activeSessionId so we only trigger edit-mode on *change*
  const prevActiveRef = useRef<string | null>(null);

  // Is the current tab unnamed? (blocks New + tab switching)
  const activeUnnamed = (() => {
    const active = sessions.find((s) => s.id === activeSessionId);
    return active ? !active.name.trim() : false;
  })();

  useEffect(() => {
    if (activeSessionId === prevActiveRef.current) return;
    prevActiveRef.current = activeSessionId;

    const active = sessions.find((s) => s.id === activeSessionId);
    if (active && !active.name.trim() && editingId !== active.id) {
      setEditingId(active.id);
      setEditValue("");
    }
  }, [activeSessionId, sessions, editingId]);

  // Auto-focus when editing starts
  useEffect(() => {
    if (editingId) {
      setTimeout(() => inputRef.current?.focus(), 30);
    }
  }, [editingId]);

  const flashInput = useCallback(() => {
    inputRef.current?.focus();
    inputRef.current?.classList.add("ring-2", "ring-red-400/60");
    setTimeout(() => {
      inputRef.current?.classList.remove("ring-2", "ring-red-400/60");
    }, 600);
  }, []);

  const commitRename = useCallback(
    (sessionId: string) => {
      const trimmed = editValue.trim();
      if (!trimmed) return;
      onRename(sessionId, trimmed);
      setEditingId(null);
      setEditValue("");
    },
    [editValue, onRename],
  );

  const handleTabClick = useCallback(
    (sessionId: string) => {
      if (sessionId === activeSessionId) {
        const session = sessions.find((s) => s.id === sessionId);
        if (session && session.name.trim()) {
          setEditingId(sessionId);
          setEditValue(session.name);
        }
        return;
      }
      const switched = onSwitch(sessionId);
      if (!switched) flashInput();
    },
    [activeSessionId, sessions, onSwitch, flashInput],
  );

  const handleNewClick = useCallback(() => {
    if (activeUnnamed) {
      flashInput();
      return;
    }
    fileInputRef.current?.click();
  }, [activeUnnamed, flashInput]);

  const handleFilesSelected = useCallback(
    (e: React.ChangeEvent<HTMLInputElement>) => {
      const files = e.target.files;
      if (!files || files.length === 0) return;
      const ok = onNewSession(Array.from(files));
      if (!ok) flashInput();
      // Reset so the same file can be re-selected
      e.target.value = "";
    },
    [onNewSession, flashInput],
  );

  if (sessions.length === 0) return null;

  return (
    <div className="shrink-0 flex items-center gap-1 px-3 py-1.5 bg-surface border-b border-border overflow-x-auto">
      {sessions.map((session) => {
        const isActive = session.id === activeSessionId;
        const isEditing = editingId === session.id;
        const unnamed = !session.name.trim();

        return (
          <button
            key={session.id}
            onClick={() => handleTabClick(session.id)}
            className={`
              group flex items-center gap-2 px-3 py-1.5 rounded-lg text-xs font-medium
              transition-all whitespace-nowrap min-w-0 max-w-[240px]
              ${isActive
                ? "bg-accent/10 text-accent border border-accent/20"
                : "text-fg-muted hover:text-fg hover:bg-surface-1 border border-transparent"
              }
            `}
          >
            {/* Status indicator — only on NON-active tabs */}
            {!isActive && (
              session.running ? (
                <span className="flex items-center gap-0.5 shrink-0">
                  <span className="w-1.5 h-1.5 rounded-full bg-accent-2 typing-dot" />
                  <span className="w-1.5 h-1.5 rounded-full bg-accent-2 typing-dot" style={{ animationDelay: "0.15s" }} />
                </span>
              ) : (
                <svg className="w-3 h-3 shrink-0 text-accent-2" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M4.5 12.75l6 6 9-13.5" />
                </svg>
              )
            )}

            {/* Name or inline input */}
            {isEditing ? (
              <input
                ref={inputRef}
                value={editValue}
                onChange={(e) => setEditValue(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === "Enter") commitRename(session.id);
                  if (e.key === "Escape" && session.name.trim()) {
                    setEditingId(null);
                    setEditValue("");
                  }
                }}
                onBlur={() => {
                  if (editValue.trim()) {
                    commitRename(session.id);
                  } else if (session.name.trim()) {
                    setEditingId(null);
                    setEditValue("");
                  }
                }}
                placeholder="Name this analysis..."
                className="bg-transparent outline-none text-xs text-fg placeholder:text-fg-muted/50 w-[140px] border-b border-accent/30 pb-0.5 transition-all"
                onClick={(e) => e.stopPropagation()}
              />
            ) : (
              <span className="truncate">
                {unnamed ? (
                  <span className="italic text-fg-muted/50">Untitled</span>
                ) : (
                  session.name
                )}
              </span>
            )}

            {/* Running label — only on non-active tabs */}
            {!isActive && session.running && !isEditing && (
              <span className="text-[9px] text-accent-2 font-medium uppercase tracking-wider shrink-0">
                Running
              </span>
            )}
          </button>
        );
      })}

      {/* ── Separator + New analysis button ──────────── */}
      <div className="shrink-0 w-px h-5 bg-border mx-1.5" />

      <button
        onClick={handleNewClick}
        className={`
          shrink-0 flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium
          border transition-all
          ${activeUnnamed
            ? "text-fg-muted/30 border-border/30 cursor-not-allowed"
            : "text-fg-muted hover:text-fg hover:bg-surface-1 border-border hover:border-accent/30"
          }
        `}
        title={activeUnnamed ? "Name the current tab first" : `Upload files (${ACCEPT_HINT[activePipeline] ?? ""})`}
      >
        <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
          <path strokeLinecap="round" strokeLinejoin="round" d="M12 4.5v15m7.5-7.5h-15" />
        </svg>
        <span className="hidden sm:inline">New</span>
      </button>

      {/* ── Cross-pipeline running indicator ─────────── */}
      {otherPipelineRunning > 0 && otherRunningPipeline && (
        <>
          <div className="shrink-0 w-px h-5 bg-border mx-1.5" />
          <button
            onClick={() => onSwitchPipeline(otherRunningPipeline)}
            className="shrink-0 flex items-center gap-1.5 px-2.5 py-1 rounded-lg text-[10px] font-medium text-accent-2/70 hover:text-accent-2 hover:bg-accent-2/5 border border-accent-2/10 hover:border-accent-2/20 transition-all"
            title={`Switch to ${PIPELINE_LABELS[otherRunningPipeline] ?? otherRunningPipeline}`}
          >
            <span className="flex items-center gap-0.5">
              <span className="w-1 h-1 rounded-full bg-accent-2 typing-dot" />
              <span className="w-1 h-1 rounded-full bg-accent-2 typing-dot" style={{ animationDelay: "0.15s" }} />
            </span>
            <span className="hidden sm:inline">
              {otherPipelineRunning} {PIPELINE_LABELS[otherRunningPipeline] ?? otherRunningPipeline}
            </span>
          </button>
        </>
      )}

      {/* Hidden file input */}
      <input
        ref={fileInputRef}
        type="file"
        multiple
        accept={ACCEPT[activePipeline] ?? ""}
        onChange={handleFilesSelected}
        className="hidden"
      />
    </div>
  );
}
