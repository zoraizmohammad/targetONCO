'use client'

import { useAgent } from '@/contexts/AgentContext'
import { getTimelineForAgent } from '@/lib/mockData'
import { AGENT_CONFIG } from '@/lib/constants'
import { motion } from 'framer-motion'
import { formatMedicalDate } from '@/lib/utils'

export function AgentTimeline() {
  const { selectedAgent } = useAgent()
  const timeline = getTimelineForAgent(selectedAgent)

  return (
    <div className="flex h-full flex-col overflow-y-auto bg-slate-900 p-6">
      <div className="mb-4">
        <h3 className="text-lg font-semibold text-slate-100">Agent Collaboration</h3>
        <p className="text-sm text-slate-400">Execution timeline</p>
      </div>
      <div className="relative">
        {/* Timeline line */}
        <div className="absolute left-6 top-0 bottom-0 w-0.5 bg-slate-700" />
        
        <div className="space-y-6">
          {timeline.map((node, index) => {
            const config = AGENT_CONFIG[node.agent]
            
            return (
              <motion.div
                key={index}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: index * 0.1, duration: 0.3 }}
                className="relative flex items-start gap-4"
              >
                {/* Timeline node */}
                <div
                  className="relative z-10 flex h-12 w-12 items-center justify-center rounded-full border-2 border-slate-700"
                  style={{
                    backgroundColor: `${config.color}20`,
                    borderColor: config.color,
                  }}
                >
                  <div
                    className="h-3 w-3 rounded-full"
                    style={{ backgroundColor: config.color }}
                  />
                </div>
                
                {/* Content */}
                <div className="flex-1 pt-1">
                  <div className="flex items-center gap-2 mb-1">
                    <span
                      className="text-sm font-semibold"
                      style={{ color: config.color }}
                    >
                      {config.name}
                    </span>
                    <span className="text-xs text-slate-400">
                      {formatMedicalDate(node.timestamp).split(' ')[1]}
                    </span>
                  </div>
                  {node.output && (
                    <p className="text-sm text-slate-300">{node.output}</p>
                  )}
                </div>
              </motion.div>
            )
          })}
        </div>
      </div>
    </div>
  )
}


