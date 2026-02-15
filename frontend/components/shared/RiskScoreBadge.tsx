import { Badge } from '@/components/ui/badge'
import { RISK_SCORE_COLORS } from '@/lib/constants'
import { cn } from '@/lib/utils'

interface RiskScoreBadgeProps {
  riskScore: 'LOW' | 'MEDIUM' | 'HIGH'
  className?: string
}

export function RiskScoreBadge({ riskScore, className }: RiskScoreBadgeProps) {
  const color = RISK_SCORE_COLORS[riskScore]

  return (
    <Badge
      className={cn('font-semibold', className)}
      style={{
        backgroundColor: `${color}20`,
        borderColor: color,
        color: color,
      }}
    >
      {riskScore} RISK
    </Badge>
  )
}


