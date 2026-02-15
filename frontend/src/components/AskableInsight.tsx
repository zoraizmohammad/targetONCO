/**
 * Wrapper that makes any insight card "askable" — on hover it shows
 * a subtle "Click to ask agent" overlay, and on click it attaches
 * a context chip to the agent chat input.
 */

import type { ReactNode } from "react";

export interface InsightContext {
  label: string;
  context: string;
}

interface Props {
  /** Short display label for the chip (e.g. "Impression", "CD163 Biomarker") */
  label: string;
  /** Full context string that will be sent to the agent */
  context: string;
  /** Callback to attach context to the chat */
  onAsk: (ctx: InsightContext) => void;
  /** Child content to wrap */
  children: ReactNode;
  /** Optional extra class names */
  className?: string;
}

export default function AskableInsight({ label, context, onAsk, children, className = "" }: Props) {
  return (
    <div
      className={`group/ask relative cursor-pointer ${className}`}
      onClick={() => onAsk({ label, context })}
    >
      {children}

      {/* Hover overlay */}
      <div className="absolute inset-0 rounded-xl bg-accent/[0.04] opacity-0 group-hover/ask:opacity-100 transition-opacity pointer-events-none" />
      <div className="absolute top-2 right-2 flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-accent text-white text-[10px] font-medium opacity-0 group-hover/ask:opacity-100 transition-opacity shadow-lg pointer-events-none">
        <svg className="w-3 h-3" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
          <path strokeLinecap="round" strokeLinejoin="round" d="M8.625 12a.375.375 0 11-.75 0 .375.375 0 01.75 0zm0 0H8.25m4.125 0a.375.375 0 11-.75 0 .375.375 0 01.75 0zm0 0H12m4.125 0a.375.375 0 11-.75 0 .375.375 0 01.75 0zm0 0h-.375M21 12c0 4.556-4.03 8.25-9 8.25a9.764 9.764 0 01-2.555-.337A5.972 5.972 0 015.41 20.97a5.969 5.969 0 01-.474-.065 4.48 4.48 0 00.978-2.025c.09-.457-.133-.901-.467-1.226C3.93 16.178 3 14.189 3 12c0-4.556 4.03-8.25 9-8.25s9 3.694 9 8.25z" />
        </svg>
        Ask agent
      </div>
    </div>
  );
}
