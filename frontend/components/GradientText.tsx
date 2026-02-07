"use client"

import { cn } from "@/lib/utils"

interface GradientTextProps {
  children: React.ReactNode
  className?: string
  gradient?: "primary" | "success" | "warning" | "danger"
  animate?: boolean
}

const gradientMap = {
  primary: "from-indigo-600 via-purple-600 to-pink-600 dark:from-indigo-400 dark:via-purple-400 dark:to-pink-400",
  success: "from-emerald-600 via-green-600 to-teal-600 dark:from-emerald-400 dark:via-green-400 dark:to-teal-400",
  warning: "from-amber-600 via-orange-600 to-yellow-600 dark:from-amber-400 dark:via-orange-400 dark:to-yellow-400",
  danger: "from-red-600 via-rose-600 to-pink-600 dark:from-red-400 dark:via-rose-400 dark:to-pink-400",
}

export function GradientText({
  children,
  className,
  gradient = "primary",
  animate = false
}: GradientTextProps) {
  return (
    <span
      className={cn(
        "bg-gradient-to-r bg-clip-text text-transparent font-semibold",
        gradientMap[gradient],
        animate && "animate-gradient bg-[length:200%_200%]",
        className
      )}
    >
      {children}
    </span>
  )
}
