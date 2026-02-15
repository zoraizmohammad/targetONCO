import { AgentType } from './constants'

export interface Patient {
  id: string
  name: string
  age: number
  scanType: string
  riskScore: 'LOW' | 'MEDIUM' | 'HIGH'
  timestamp: string // ISO 8601
  confidence: number // 0.00 - 1.00
}

export interface Report {
  id: string
  agent: AgentType
  findings: string
  impression: string
  differential: string[]
  recommendations: string
  confidence: {
    findings: number
    impression: number
    differential: number
    recommendations: number
  }
  doctorSummary: string
  patientSummary: string
}

export interface ReasoningBubble {
  id: string
  agent: AgentType
  message: string
  timestamp: string
  type: 'analysis' | 'retrieval' | 'annotation' | 'reasoning'
}

export interface LogEntry {
  id: string
  agent: AgentType
  message: string
  timestamp: string
  level: 'info' | 'warning' | 'error'
}

export interface Metrics {
  agent: AgentType
  accuracy: {
    date: string
    value: number
  }[]
  retrievalConfidence: number
  responseTime: {
    date: string
    value: number // milliseconds
  }[]
}

export interface TimelineNode {
  agent: AgentType
  timestamp: string
  status: 'pending' | 'active' | 'completed'
  output?: string
}


