import * as React from "react"
import { cn } from "@/lib/utils"

export interface BadgeProps extends React.HTMLAttributes<HTMLDivElement> {
  variant?: "default" | "secondary" | "outline"
}

function Badge({ className, variant = "default", ...props }: BadgeProps) {
  return (
    <div
      className={cn(
        "inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold transition-colors",
        {
          "border-transparent bg-slate-700 text-slate-100": variant === "default",
          "border-transparent bg-slate-600 text-slate-200": variant === "secondary",
          "text-slate-300": variant === "outline",
        },
        className
      )}
      {...props}
    />
  )
}

export { Badge }


