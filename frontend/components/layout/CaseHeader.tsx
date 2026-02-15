'use client'

import { getCurrentPatient } from '@/lib/mockData'
import { formatMedicalDate, formatConfidence } from '@/lib/utils'
import { RiskScoreBadge } from '@/components/shared/RiskScoreBadge'
import { getConfidenceColor } from '@/lib/constants'

export function CaseHeader() {
  const patient = getCurrentPatient()

  return (
    <header className="border-b border-slate-700 bg-slate-800 px-6 py-4">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-6">
          <div>
            <h2 className="text-lg font-semibold text-slate-100">
              {patient.name}
            </h2>
            <p className="text-sm text-slate-400">
              Age {patient.age} • {patient.scanType}
            </p>
          </div>
          <RiskScoreBadge riskScore={patient.riskScore} />
        </div>
        <div className="flex items-center gap-6">
          <div className="text-right">
            <p className="text-xs text-slate-400">Confidence</p>
            <p
              className="text-sm font-semibold"
              style={{ color: getConfidenceColor(patient.confidence) }}
            >
              {formatConfidence(patient.confidence)}
            </p>
          </div>
          <div className="text-right">
            <p className="text-xs text-slate-400">Timestamp</p>
            <p className="text-sm text-slate-300">
              {formatMedicalDate(patient.timestamp)}
            </p>
          </div>
        </div>
      </div>
    </header>
  )
}


