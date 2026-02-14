'use client'

import { useEffect, useState, useRef } from 'react'
import { useAgent } from '@/contexts/AgentContext'
import { getLogsForAgent } from '@/lib/mockData'
import { type LogEntry } from '@/lib/types'
import { LogEntry as LogEntryComponent } from './LogEntry'
import { Button } from '@/components/ui/button'

export function AgentLogs() {
  const { selectedAgent } = useAgent()
  const allLogs = getLogsForAgent(selectedAgent)
  const [logs, setLogs] = useState<LogEntry[]>([])
  const [autoScroll, setAutoScroll] = useState(true)
  const scrollRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    // Reset logs when agent changes
    setLogs([])
    
    // Simulate log streaming
    let currentIndex = 0
    const interval = setInterval(() => {
      if (currentIndex < allLogs.length) {
        setLogs((prev) => [...prev, allLogs[currentIndex]])
        currentIndex++
      } else {
        clearInterval(interval)
      }
    }, 1000 + Math.random() * 2000) // 1-3 seconds

    return () => clearInterval(interval)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [selectedAgent])

  useEffect(() => {
    if (autoScroll && scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight
    }
  }, [logs, autoScroll])

  return (
    <div className="flex h-full flex-col bg-slate-900">
      <div className="flex items-center justify-between border-b border-slate-700 bg-slate-800 px-6 py-3">
        <h3 className="text-lg font-semibold text-slate-100">Agent Activity Log</h3>
        <Button
          variant="outline"
          size="sm"
          onClick={() => setAutoScroll(!autoScroll)}
          className="text-xs"
        >
          {autoScroll ? 'Disable' : 'Enable'} Auto-scroll
        </Button>
      </div>
      <div
        ref={scrollRef}
        className="flex-1 overflow-y-auto p-4 font-mono text-sm"
      >
        {logs.length > 0 ? (
          <div className="space-y-1">
            {logs.map((log) => (
              <LogEntryComponent key={log.id} log={log} />
            ))}
          </div>
        ) : (
          <div className="flex h-full items-center justify-center">
            <p className="text-sm text-slate-400">Waiting for agent activity...</p>
          </div>
        )}
      </div>
    </div>
  )
}

