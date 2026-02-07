"use client"

import { LucideIcon } from "lucide-react"
import { Card, CardContent } from "@/components/ui/card"
import { cn } from "@/lib/utils"

interface FeatureCardProps {
  icon: LucideIcon
  title: string
  description: string
  gradient: string
  iconColor: string
  delay?: string
}

export function FeatureCard({
  icon: Icon,
  title,
  description,
  gradient,
  iconColor,
  delay = "0s"
}: FeatureCardProps) {
  return (
    <Card
      className={cn(
        "relative overflow-hidden transition-all duration-300 hover:-translate-y-2 hover:shadow-2xl",
        "animate-slide-up group bg-card/50 backdrop-blur-sm border-border/50"
      )}
      style={{ animationDelay: delay }}
    >
      {/* Animated gradient border on hover */}
      <div className={cn(
        "absolute inset-[-2px] rounded-lg opacity-0 group-hover:opacity-100 blur-sm -z-10 transition-opacity duration-500",
        gradient
      )} />

      {/* Glow effect */}
      <div className={cn(
        "absolute -inset-1 rounded-lg blur-xl opacity-0 group-hover:opacity-100 transition-opacity duration-500 -z-10",
        gradient.replace('to-r', 'to-br')
      )} />

      <CardContent className="p-6 space-y-4 relative">
        {/* Icon container with gradient background */}
        <div className={cn(
          "rounded-2xl p-4 w-16 h-16 flex items-center justify-center mx-auto",
          "transition-all duration-500 group-hover:scale-110 group-hover:rotate-6",
          gradient.replace('to-r', 'to-br'),
          "shadow-lg group-hover:shadow-2xl"
        )}>
          <Icon className={cn("h-8 w-8", iconColor)} strokeWidth={2.5} />
        </div>

        {/* Text content */}
        <div className="text-center space-y-2">
          <h3 className="font-bold text-xl bg-gradient-to-r from-foreground to-foreground/70 bg-clip-text text-transparent">
            {title}
          </h3>
          <p className="text-sm text-muted-foreground leading-relaxed">
            {description}
          </p>
        </div>
      </CardContent>
    </Card>
  )
}
