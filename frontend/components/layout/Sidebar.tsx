'use client'

import { motion } from 'framer-motion'
import { useAgent } from '@/contexts/AgentContext'
import { AgentType, AGENT_CONFIG } from '@/lib/constants'
import { cn } from '@/lib/utils'
import { Activity, Microscope, Database } from 'lucide-react'

const agentIcons = {
  OncoRAX: Activity,
  OncoPathology: Microscope,
  rag: Database,
}

export function Sidebar() {
  const { selectedAgent, setSelectedAgent } = useAgent()

  const agents: AgentType[] = ['OncoRAX', 'OncoPathology', 'rag']

  return (
    <motion.nav
      initial={{ opacity: 0, x: -20 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ duration: 0.3 }}
      className="w-64 border-r border-slate-700 bg-slate-800 p-4"
    >
      <div className="mb-6">
        <h1 className="text-xl font-semibold text-slate-100">MedAgent</h1>
        <p className="text-xs text-slate-400">Command Center</p>
      </div>
      <div className="space-y-2">
        {agents.map((agent) => {
          const config = AGENT_CONFIG[agent]
          const Icon = agentIcons[agent]
          const isActive = selectedAgent === agent

          return (
            <button
              key={agent}
              onClick={() => setSelectedAgent(agent)}
              className={cn(
                'w-full flex items-center gap-3 px-4 py-3 rounded-lg text-left transition-colors',
                'focus:outline-none focus:ring-2 focus:ring-slate-500 focus:ring-offset-2 focus:ring-offset-slate-800',
                {
                  'bg-slate-700': isActive,
                  'hover:bg-slate-700/50': !isActive,
                }
              )}
              style={{
                borderLeft: isActive ? `3px solid ${config.color}` : '3px solid transparent',
              }}
            >
              <Icon
                className="h-5 w-5"
                style={{ color: isActive ? config.color : '#94A3B8' }}
              />
              <div className="flex-1">
                <div
                  className="text-sm font-medium"
                  style={{ color: isActive ? config.color : '#CBD5E1' }}
                >
                  {config.name}
                </div>
                <div className="text-xs text-slate-400 mt-0.5">
                  {config.description}
                </div>
              </div>
            </button>
          )
        })}
      </div>
    </motion.nav>
  )
}

