import { cn } from '@/lib/utils'

interface EmptyStateProps {
  message: string
  className?: string
}

export function EmptyState({ message, className }: EmptyStateProps) {
  return (
    <div className={cn('flex h-full items-center justify-center', className)}>
      <p className="text-sm text-slate-400">{message}</p>
    </div>
  )
}


