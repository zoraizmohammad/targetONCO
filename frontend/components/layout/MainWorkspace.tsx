'use client'

import { AgentChat } from '@/components/agent/AgentChat'
import { AgentReport } from '@/components/agent/AgentReport'
import { AgentLogs } from '@/components/agent/AgentLogs'
import { MetricsPanel } from '@/components/metrics/MetricsPanel'
import { AgentTimeline } from '@/components/agent/AgentTimeline'

export function MainWorkspace() {
  return (
    <div className="flex flex-1 flex-col overflow-hidden bg-slate-900">
      <div className="flex flex-1 overflow-hidden">
        {/* Left Panel: Agent Chat */}
        <div className="w-1/2 border-r border-slate-700">
          <AgentChat />
        </div>

        {/* Right Panel: Agent Report */}
        <div className="w-1/2 overflow-hidden">
          <AgentReport />
        </div>
      </div>

      {/* Bottom Panel: Logs */}
      <div className="h-64 border-t border-slate-700 shrink-0">
        <AgentLogs />
      </div>

      {/* Metrics and Timeline Row */}
      <div className="flex border-t border-slate-700 shrink-0" style={{ height: '300px' }}>
        <div className="w-2/3 border-r border-slate-700 overflow-hidden">
          <MetricsPanel />
        </div>
        <div className="w-1/3 overflow-hidden">
          <AgentTimeline />
        </div>
      </div>
    </div>
  )
}

