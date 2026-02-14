'use client'

import { AgentType, getConfidenceColor } from '@/lib/constants'
import { getMetricsForAgent } from '@/lib/mockData'
import { formatConfidence } from '@/lib/utils'

interface ConfidenceGaugeProps {
  agent: AgentType
}

export function ConfidenceGauge({ agent }: ConfidenceGaugeProps) {
  const metrics = getMetricsForAgent(agent)
  const confidence = metrics.retrievalConfidence
  const color = getConfidenceColor(confidence)

  return (
    <div className="flex flex-col items-center justify-center h-[200px]">
      <div className="relative">
        {/* Circular progress indicator */}
        <svg className="transform -rotate-90" width="120" height="120">
          <circle
            cx="60"
            cy="60"
            r="50"
            stroke="#334155"
            strokeWidth="8"
            fill="none"
          />
          <circle
            cx="60"
            cy="60"
            r="50"
            stroke={color}
            strokeWidth="8"
            fill="none"
            strokeDasharray={`${2 * Math.PI * 50}`}
            strokeDashoffset={`${2 * Math.PI * 50 * (1 - confidence)}`}
            strokeLinecap="round"
          />
        </svg>
        <div className="absolute inset-0 flex items-center justify-center">
          <div className="text-center">
            <div
              className="text-2xl font-bold"
              style={{ color }}
            >
              {formatConfidence(confidence)}
            </div>
            <div className="text-xs text-slate-400 mt-1">Confidence</div>
          </div>
        </div>
      </div>
    </div>
  )
}

