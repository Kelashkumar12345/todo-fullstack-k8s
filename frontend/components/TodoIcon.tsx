import { CheckCircle2 } from "lucide-react"
import { cn } from "@/lib/utils"

interface TodoIconProps {
  className?: string
  size?: "sm" | "md" | "lg" | "xl"
  animate?: boolean
}

const sizeMap = {
  sm: "h-4 w-4",
  md: "h-6 w-6",
  lg: "h-10 w-10",
  xl: "h-14 w-14",
}

const containerSizeMap = {
  sm: "p-1",
  md: "p-1.5",
  lg: "p-2",
  xl: "p-2.5",
}

export function TodoIcon({ className, size = "md", animate = true }: TodoIconProps) {
  return (
    <div
      className={cn(
        "relative inline-flex items-center justify-center rounded-full bg-gradient-to-br from-indigo-500 via-purple-500 to-pink-500",
        containerSizeMap[size],
        animate && "animate-pulse-slow",
        className
      )}
    >
      <div className="rounded-full bg-background/95 p-1">
        <CheckCircle2
          className={cn(
            sizeMap[size],
            "text-indigo-600 dark:text-indigo-400"
          )}
          strokeWidth={2.5}
        />
      </div>
    </div>
  )
}
