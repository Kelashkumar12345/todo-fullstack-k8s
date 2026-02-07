"use client"

import { Sparkles, Plus } from "lucide-react"
import { TodoIcon } from "@/components/TodoIcon"
import { Button } from "@/components/ui/button"

interface EmptyTasksProps {
  onCreateClick: () => void
}

export function EmptyTasks({ onCreateClick }: EmptyTasksProps) {
  return (
    <div className="flex flex-col items-center justify-center py-16 text-center animate-fade-in">
      {/* Animated icon with glow effect */}
      <div className="relative mb-6">
        <div className="absolute inset-0 bg-gradient-to-br from-indigo-500/20 via-purple-500/20 to-pink-500/20 rounded-full blur-2xl animate-pulse-slow" />
        <div className="relative rounded-full bg-gradient-to-br from-indigo-500/10 via-purple-500/10 to-pink-500/10 border-2 border-indigo-500/30 p-8 animate-float">
          <TodoIcon size="xl" animate={true} />
        </div>
      </div>

      {/* Title with gradient */}
      <h3 className="text-2xl font-bold mb-3 bg-gradient-to-r from-indigo-600 via-purple-600 to-pink-600 dark:from-indigo-400 dark:via-purple-400 dark:to-pink-400 bg-clip-text text-transparent">
        Your canvas awaits
      </h3>

      {/* Subtitle */}
      <p className="text-muted-foreground mb-2 max-w-sm text-lg">
        No tasks yet. Start organizing your life!
      </p>

      <p className="text-sm text-muted-foreground/70 mb-8 max-w-md flex items-center gap-2 justify-center">
        <Sparkles className="h-4 w-4 text-purple-500" />
        Create your first task and experience seamless productivity
      </p>

      {/* Premium CTA button */}
      <Button
        onClick={onCreateClick}
        size="lg"
        className="gap-2 group transition-all duration-300 hover:scale-105 hover:shadow-2xl hover:shadow-primary/40 bg-gradient-to-r from-indigo-600 via-purple-600 to-pink-600 hover:from-indigo-500 hover:via-purple-500 hover:to-pink-500 text-white border-0 px-8"
      >
        <Plus className="h-5 w-5 transition-transform duration-300 group-hover:rotate-90" />
        Create Your First Task
      </Button>
    </div>
  )
}
