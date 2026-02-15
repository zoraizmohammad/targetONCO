'use client'

import { motion } from 'framer-motion'
import { LogEntry as LogEntryType } from '@/lib/types'
import { AGENT_CONFIG } from '@/lib/constants'
import { formatMedicalDate } from '@/lib/utils'

interface LogEntryProps {
  log: LogEntryType
}

export function LogEntry({ log }: LogEntryProps) {
  const config = AGENT_CONFIG[log.agent]

  return (
    <motion.div
      initial={{ opacity: 0, y: 5 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.2 }}
      className="flex items-start gap-3 rounded px-2 py-1 hover:bg-slate-800/50"
    >
      <span className="text-xs text-slate-500 font-mono">
        {formatMedicalDate(log.timestamp).split(' ')[1]}
      </span>
      <span
        className="font-semibold"
        style={{ color: config.color }}
      >
        {log.message.split(':')[0]}:
      </span>
      <span className="text-slate-300 flex-1">
        {log.message.split(':').slice(1).join(':').trim()}
      </span>
    </motion.div>
  )
}


