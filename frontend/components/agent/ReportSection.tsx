'use client'

import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { ChevronDown, ChevronUp, TrendingUp } from 'lucide-react'
import { getConfidenceColor } from '@/lib/constants'
import { formatConfidence, cn } from '@/lib/utils'

interface ReportSectionProps {
  title: string
  content: string | React.ReactNode
  confidence: number
}

export function ReportSection({ title, content, confidence }: ReportSectionProps) {
  const [isExpanded, setIsExpanded] = useState(true)
  const confidenceColor = getConfidenceColor(confidence)

  return (
    <div className="rounded-lg border border-slate-700 bg-slate-800">
      <button
        onClick={() => setIsExpanded(!isExpanded)}
        className="flex w-full items-center justify-between p-4 text-left focus:outline-none focus:ring-2 focus:ring-slate-500 focus:ring-offset-2 focus:ring-offset-slate-800"
      >
        <div className="flex items-center gap-3">
          <span className="font-semibold text-slate-100">{title}</span>
          <div className="flex items-center gap-1.5">
            <TrendingUp className="h-3 w-3" style={{ color: confidenceColor }} />
            <span
              className="text-xs font-medium"
              style={{ color: confidenceColor }}
            >
              {formatConfidence(confidence)}
            </span>
          </div>
        </div>
        {isExpanded ? (
          <ChevronUp className="h-4 w-4 text-slate-400" />
        ) : (
          <ChevronDown className="h-4 w-4 text-slate-400" />
        )}
      </button>
      <AnimatePresence>
        {isExpanded && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: 'auto', opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            transition={{ duration: 0.2 }}
            className="overflow-hidden"
          >
            <div className="border-t border-slate-700 p-4">
              {typeof content === 'string' ? (
                <p className="text-sm leading-relaxed text-slate-300 whitespace-pre-wrap">
                  {content}
                </p>
              ) : (
                content
              )}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}

