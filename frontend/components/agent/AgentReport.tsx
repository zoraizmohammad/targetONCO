'use client'

import { useAgent } from '@/contexts/AgentContext'
import { getReportForAgent } from '@/lib/mockData'
import { ReportSection } from './ReportSection'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'

export function AgentReport() {
  const { selectedAgent } = useAgent()
  const report = getReportForAgent(selectedAgent)

  if (!report) {
    return (
      <div className="flex h-full items-center justify-center bg-slate-900">
        <p className="text-sm text-slate-400">Report pending</p>
      </div>
    )
  }

  return (
    <div className="flex h-full flex-col overflow-y-auto bg-slate-900 p-6">
      <Card className="mb-6">
        <CardHeader>
          <CardTitle>Structured Report</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <ReportSection
            title="Findings"
            content={report.findings}
            confidence={report.confidence.findings}
          />
          <ReportSection
            title="Impression"
            content={report.impression}
            confidence={report.confidence.impression}
          />
          <ReportSection
            title="Differential"
            content={
              <ul className="list-disc list-inside space-y-1">
                {report.differential.map((item, idx) => (
                  <li key={idx} className="text-sm text-slate-300">
                    {item}
                  </li>
                ))}
              </ul>
            }
            confidence={report.confidence.differential}
          />
          <ReportSection
            title="Recommendations"
            content={report.recommendations}
            confidence={report.confidence.recommendations}
          />
        </CardContent>
      </Card>

      {/* Image Overlay Placeholder */}
      <Card>
        <CardHeader>
          <CardTitle className="text-base">Image Overlay</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex h-64 items-center justify-center rounded-lg border-2 border-dashed border-slate-700 bg-slate-800">
            <p className="text-sm text-slate-400">Image overlay placeholder</p>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}

