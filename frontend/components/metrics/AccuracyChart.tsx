'use client'

import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'
import { AgentType } from '@/lib/constants'
import { getMetricsForAgent } from '@/lib/mockData'
import { AGENT_CONFIG } from '@/lib/constants'

interface AccuracyChartProps {
  agent: AgentType
}

export function AccuracyChart({ agent }: AccuracyChartProps) {
  const metrics = getMetricsForAgent(agent)
  const config = AGENT_CONFIG[agent]

  // Format data for last 7 days
  const data = metrics.accuracy.slice(-7).map((item) => ({
    date: new Date(item.date).toLocaleDateString('en-US', { month: 'short', day: 'numeric' }),
    accuracy: Math.round(item.value),
  }))

  return (
    <ResponsiveContainer width="100%" height={200}>
      <LineChart data={data}>
        <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
        <XAxis
          dataKey="date"
          stroke="#94A3B8"
          style={{ fontSize: '12px' }}
        />
        <YAxis
          stroke="#94A3B8"
          style={{ fontSize: '12px' }}
          domain={[80, 100]}
        />
        <Tooltip
          contentStyle={{
            backgroundColor: '#1E293B',
            border: '1px solid #334155',
            borderRadius: '8px',
            color: '#F1F5F9',
          }}
        />
        <Line
          type="monotone"
          dataKey="accuracy"
          stroke={config.color}
          strokeWidth={2}
          dot={{ fill: config.color, r: 3 }}
        />
      </LineChart>
    </ResponsiveContainer>
  )
}


