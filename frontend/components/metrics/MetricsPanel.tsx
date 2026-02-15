'use client'

import { useAgent } from '@/contexts/AgentContext'
import { AccuracyChart } from './AccuracyChart'
import { ConfidenceGauge } from './ConfidenceGauge'
import { ResponseTimeChart } from './ResponseTimeChart'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'

export function MetricsPanel() {
  const { selectedAgent } = useAgent()

  return (
    <div className="flex h-full flex-col overflow-y-auto bg-slate-900 p-6">
      <div className="mb-4">
        <h3 className="text-lg font-semibold text-slate-100">Agent Metrics</h3>
        <p className="text-sm text-slate-400">Performance and confidence indicators</p>
      </div>
      <div className="grid grid-cols-3 gap-4">
        <Card>
          <CardHeader>
            <CardTitle className="text-base">Accuracy Trend</CardTitle>
          </CardHeader>
          <CardContent>
            <AccuracyChart agent={selectedAgent} />
          </CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle className="text-base">Confidence</CardTitle>
          </CardHeader>
          <CardContent>
            <ConfidenceGauge agent={selectedAgent} />
          </CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle className="text-base">Response Time</CardTitle>
          </CardHeader>
          <CardContent>
            <ResponseTimeChart agent={selectedAgent} />
          </CardContent>
        </Card>
      </div>
    </div>
  )
}


