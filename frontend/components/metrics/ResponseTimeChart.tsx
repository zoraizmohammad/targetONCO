'use client'

import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'
import { AgentType } from '@/lib/constants'
import { getMetricsForAgent } from '@/lib/mockData'
import { AGENT_CONFIG } from '@/lib/constants'
import { formatResponseTime } from '@/lib/utils'

interface ResponseTimeChartProps {
  agent: AgentType
}

export function ResponseTimeChart({ agent }: ResponseTimeChartProps) {
  const metrics = getMetricsForAgent(agent)
  const config = AGENT_CONFIG[agent]

  // Format data for last 7 days
  const data = metrics.responseTime.slice(-7).map((item) => ({
    date: new Date(item.date).toLocaleDateString('en-US', { month: 'short', day: 'numeric' }),
    time: Math.round(item.value),
  }))

  return (
    <ResponsiveContainer width="100%" height={200}>
      <BarChart data={data}>
        <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
        <XAxis
          dataKey="date"
          stroke="#94A3B8"
          style={{ fontSize: '12px' }}
        />
        <YAxis
          stroke="#94A3B8"
          style={{ fontSize: '12px' }}
        />
        <Tooltip
          contentStyle={{
            backgroundColor: '#1E293B',
            border: '1px solid #334155',
            borderRadius: '8px',
            color: '#F1F5F9',
          }}
          formatter={(value: number) => formatResponseTime(value)}
        />
        <Bar
          dataKey="time"
          fill={config.color}
          radius={[4, 4, 0, 0]}
        />
      </BarChart>
    </ResponsiveContainer>
  )
}


