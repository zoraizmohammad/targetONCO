'use client'

import { motion } from 'framer-motion'
import { ReasoningBubble as ReasoningBubbleType } from '@/lib/types'
import { AGENT_CONFIG } from '@/lib/constants'
import { formatMedicalDate } from '@/lib/utils'

interface ReasoningBubbleProps {
  bubble: ReasoningBubbleType
  summaryMode: 'doctor' | 'patient'
}

export function ReasoningBubble({ bubble, summaryMode }: ReasoningBubbleProps) {
  const config = AGENT_CONFIG[bubble.agent]

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
      className="flex flex-col gap-2"
    >
      <div
        className="rounded-lg border-l-4 p-4"
        style={{
          borderLeftColor: config.color,
          backgroundColor: `${config.color}10`,
        }}
      >
        <div className="flex items-center gap-2 mb-2">
          <span
            className="text-xs font-semibold"
            style={{ color: config.color }}
          >
            {config.name}
          </span>
          <span className="text-xs text-slate-400">
            {formatMedicalDate(bubble.timestamp)}
          </span>
        </div>
        <p className="text-sm text-slate-200 leading-relaxed">
          {bubble.message}
        </p>
      </div>
    </motion.div>
  )
}


