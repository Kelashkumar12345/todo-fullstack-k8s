"use client"

import { useEffect, useState } from "react"
import { LucideIcon } from "lucide-react"
import { Card, CardContent } from "@/components/ui/card"
import { cn } from "@/lib/utils"

interface StatsCardProps {
  title: string
  value: number
  icon: LucideIcon
  gradient: string
  delay?: string
  suffix?: string
}

export function StatsCard({ title, value, icon: Icon, gradient, delay = "0s", suffix = "" }: StatsCardProps) {
  const [displayValue, setDisplayValue] = useState(0)

  // Animated counter effect
  useEffect(() => {
    const duration = 1000 // 1 second animation
    const steps = 30
    const stepValue = value / steps
    const stepDuration = duration / steps

    let current = 0
    const timer = setInterval(() => {
      current += stepValue
      if (current >= value) {
        setDisplayValue(value)
        clearInterval(timer)
      } else {
        setDisplayValue(Math.floor(current))
      }
    }, stepDuration)

    return () => clearInterval(timer)
  }, [value])

  return (
    <Card
      className={cn(
        "relative overflow-hidden border-border/50 transition-all duration-500 hover:-translate-y-2 hover:scale-[1.02] animate-slide-up group",
        "bg-gradient-to-br from-card to-card/50 backdrop-blur-sm hover:shadow-2xl"
      )}
      style={{ animationDelay: delay }}
    >
      {/* Animated gradient border effect */}
      <div className={cn(
        "absolute inset-[-2px] rounded-lg opacity-0 group-hover:opacity-100 blur-sm -z-10 transition-opacity duration-500 animate-gradient-border",
        gradient
      )} style={{ backgroundSize: '200% 200%' }} />

      {/* Subtle glow on hover */}
      <div className={cn(
        "absolute -inset-1 rounded-lg blur-xl opacity-0 group-hover:opacity-100 transition-opacity duration-500 -z-10",
        gradient.replace('bg-gradient-to-r', 'bg-gradient-to-br')
      )} />

      {/* Shimmer effect on hover */}
      <div className="absolute inset-0 bg-gradient-to-r from-transparent via-white/10 to-transparent opacity-0 group-hover:opacity-100 animate-shimmer-slow pointer-events-none" />

      <CardContent className="p-6 relative">
        <div className="flex items-center justify-between">
          <div className="space-y-1">
            <p className="text-sm font-medium text-muted-foreground">
              {title}
            </p>
            <p className="text-3xl font-bold bg-gradient-to-r from-foreground to-foreground/70 bg-clip-text text-transparent animate-counter">
              {displayValue}{suffix}
            </p>
          </div>
          <div className={cn(
            "rounded-full p-3 transition-all duration-500 group-hover:scale-125 group-hover:rotate-12",
            gradient.replace('bg-gradient-to-r', 'bg-gradient-to-br'),
            "shadow-lg group-hover:shadow-2xl"
          )}>
            <Icon className="h-6 w-6 text-white" strokeWidth={2.5} />
          </div>
        </div>
      </CardContent>
    </Card>
  )
}
