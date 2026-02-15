'use client'

import React, { createContext, useContext, useState } from 'react'
import { AgentType } from '@/lib/constants'

interface AgentContextType {
  selectedAgent: AgentType
  setSelectedAgent: (agent: AgentType) => void
}

const AgentContext = createContext<AgentContextType | undefined>(undefined)

export function AgentProvider({ children }: { children: React.ReactNode }) {
  const [selectedAgent, setSelectedAgent] = useState<AgentType>('OncoRAX')

  return (
    <AgentContext.Provider value={{ selectedAgent, setSelectedAgent }}>
      {children}
    </AgentContext.Provider>
  )
}

export function useAgent() {
  const context = useContext(AgentContext)
  if (context === undefined) {
    throw new Error('useAgent must be used within an AgentProvider')
  }
  return context
}


