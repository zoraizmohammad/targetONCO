'use client'

import { useAgent } from '@/contexts/AgentContext'
import { useReport } from '@/contexts/ReportContext'
import { getReasoningForAgent } from '@/lib/mockData'
import { ReasoningBubble } from './ReasoningBubble'
import { Button } from '@/components/ui/button'

export function AgentChat() {
  const { selectedAgent } = useAgent()
  const { summaryMode, setSummaryMode } = useReport()
  const reasoning = getReasoningForAgent(selectedAgent)

  return (
    <div className="flex h-full flex-col bg-slate-900">
      {/* Header with Toggle */}
      <div className="border-b border-slate-700 bg-slate-800 px-6 py-4">
        <div className="flex items-center justify-between">
          <h3 className="text-lg font-semibold text-slate-100">Agent Reasoning</h3>
          <div className="flex gap-2">
            <Button
              variant={summaryMode === 'doctor' ? 'default' : 'outline'}
              size="sm"
              onClick={() => setSummaryMode('doctor')}
              className="text-xs"
            >
              Doctor
            </Button>
            <Button
              variant={summaryMode === 'patient' ? 'default' : 'outline'}
              size="sm"
              onClick={() => setSummaryMode('patient')}
              className="text-xs"
            >
              Patient
            </Button>
          </div>
        </div>
      </div>

      {/* Reasoning Bubbles */}
      <div className="flex-1 overflow-y-auto p-6 space-y-4">
        {reasoning.length > 0 ? (
          reasoning.map((bubble) => (
            <ReasoningBubble
              key={bubble.id}
              bubble={bubble}
              summaryMode={summaryMode}
            />
          ))
        ) : (
          <div className="flex h-full items-center justify-center">
            <p className="text-sm text-slate-400">No reasoning available</p>
          </div>
        )}
      </div>

      {/* User Input (Disabled for MVP) */}
      <div className="border-t border-slate-700 bg-slate-800 p-4">
        <input
          type="text"
          placeholder="User input (coming soon)"
          disabled
          className="w-full rounded-lg border border-slate-700 bg-slate-900 px-4 py-2 text-sm text-slate-300 placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-slate-500 disabled:cursor-not-allowed disabled:opacity-50"
        />
      </div>
    </div>
  )
}

