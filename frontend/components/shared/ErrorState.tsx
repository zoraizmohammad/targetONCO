import { cn } from '@/lib/utils'

interface ErrorStateProps {
  message: string
  className?: string
}

export function ErrorState({ message, className }: ErrorStateProps) {
  return (
    <div className={cn('flex h-full items-center justify-center', className)}>
      <div className="text-center">
        <p className="text-sm text-red-400">{message}</p>
        <p className="text-xs text-slate-500 mt-2">Please try again or contact support</p>
      </div>
    </div>
  )
}


