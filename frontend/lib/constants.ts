export type AgentType = 'OncoRAX' | 'OncoPathology' | 'rag'

export const AGENT_CONFIG = {
  OncoRAX: {
    name: 'OncoRAX',
    color: '#06B6D4', // cyan-500
    description: 'X-ray analysis and radiology reporting',
  },
  OncoPathology: {
    name: 'OncoPathology',
    color: '#F59E0B', // amber-500
    description: 'Cell annotation and pathology analysis',
  },
  rag: {
    name: 'RAG Agent',
    color: '#8B5CF6', // violet-500
    description: 'Historical retrieval and context-aware reasoning',
  },
} as const

export const RISK_SCORE_COLORS = {
  LOW: '#10B981', // emerald-500
  MEDIUM: '#F59E0B', // amber-500
  HIGH: '#EF4444', // red-500
} as const

export const CONFIDENCE_COLORS = {
  high: '#10B981', // > 0.8
  medium: '#F59E0B', // 0.6 - 0.8
  low: '#EF4444', // < 0.6
} as const

export function getConfidenceColor(value: number): string {
  if (value >= 0.8) return CONFIDENCE_COLORS.high
  if (value >= 0.6) return CONFIDENCE_COLORS.medium
  return CONFIDENCE_COLORS.low
}


