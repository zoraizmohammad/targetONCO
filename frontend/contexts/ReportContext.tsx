'use client'

import React, { createContext, useContext, useState } from 'react'

type SummaryMode = 'doctor' | 'patient'

interface ReportContextType {
  summaryMode: SummaryMode
  setSummaryMode: (mode: SummaryMode) => void
}

const ReportContext = createContext<ReportContextType | undefined>(undefined)

export function ReportProvider({ children }: { children: React.ReactNode }) {
  const [summaryMode, setSummaryMode] = useState<SummaryMode>('doctor')

  return (
    <ReportContext.Provider value={{ summaryMode, setSummaryMode }}>
      {children}
    </ReportContext.Provider>
  )
}

export function useReport() {
  const context = useContext(ReportContext)
  if (context === undefined) {
    throw new Error('useReport must be used within a ReportProvider')
  }
  return context
}


