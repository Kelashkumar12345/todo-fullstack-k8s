"use client"

import { useState } from "react"
import { Edit, Trash2, Sparkles } from "lucide-react"
import { Task } from "@/types"
import { Card, CardContent } from "@/components/ui/card"
import { Checkbox } from "@/components/ui/checkbox"
import { Button } from "@/components/ui/button"
import { cn } from "@/lib/utils"

interface TaskCardProps {
  task: Task
  onToggleComplete: (taskId: string, completed: boolean) => void
  onEdit: (task: Task) => void
  onDelete: (taskId: string) => void
}

export function TaskCard({
  task,
  onToggleComplete,
  onEdit,
  onDelete,
}: TaskCardProps) {
  const [isCompleting, setIsCompleting] = useState(false)

  const handleToggle = (checked: boolean) => {
    if (checked) {
      setIsCompleting(true)
      setTimeout(() => setIsCompleting(false), 600)
    }
    onToggleComplete(task.id, checked)
  }

  return (
    <Card
      className={cn(
        "relative overflow-hidden transition-all duration-500 group",
        "hover:-translate-y-2 hover:scale-[1.02]",
        task.completed
          ? "bg-gradient-to-br from-emerald-500/10 via-green-500/5 to-emerald-500/10 border-emerald-500/30 hover:shadow-2xl hover:shadow-emerald-500/20"
          : "hover:bg-accent/30 hover:shadow-2xl hover:shadow-primary/10 border-border/50 bg-card/50 backdrop-blur-sm"
      )}
    >
      {/* Animated gradient border on hover */}
      {!task.completed && (
        <div className="absolute inset-[-2px] bg-gradient-to-r from-indigo-500 via-purple-500 to-pink-500 rounded-lg opacity-0 group-hover:opacity-100 blur-sm -z-10 transition-opacity duration-500 animate-gradient-border" style={{ backgroundSize: '200% 200%' }} />
      )}

      {/* Completion celebration effect */}
      {isCompleting && (
        <div className="absolute inset-0 pointer-events-none">
          <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2">
            <Sparkles className="h-12 w-12 text-emerald-500 animate-scale-in" />
          </div>
        </div>
      )}

      {/* Shimmer effect on completed tasks */}
      {task.completed && (
        <div className="absolute inset-0 bg-gradient-to-r from-transparent via-emerald-400/10 to-transparent opacity-0 group-hover:opacity-100 animate-shimmer-slow pointer-events-none" />
      )}

      <CardContent className="flex items-start gap-3 sm:gap-4 p-3 sm:p-4 relative">
        {/* Checkbox with enhanced styling */}
        <Checkbox
          checked={task.completed}
          onCheckedChange={handleToggle}
          className={cn(
            "mt-1 h-5 w-5 sm:h-4 sm:w-4 transition-all duration-300 hover:scale-125",
            task.completed && "data-[state=checked]:bg-emerald-500 data-[state=checked]:border-emerald-500 animate-pulse-slow"
          )}
          aria-label={task.completed ? "Mark task as incomplete" : "Mark task as complete"}
        />

        {/* Task Content with enhanced animations */}
        <div className="flex-1 space-y-1 overflow-hidden min-w-0">
          <h3
            className={cn(
              "font-semibold leading-tight text-sm sm:text-base break-words transition-all duration-500",
              task.completed
                ? "line-through text-muted-foreground/70"
                : "text-foreground group-hover:text-transparent group-hover:bg-gradient-to-r group-hover:from-indigo-600 group-hover:via-purple-600 group-hover:to-pink-600 group-hover:dark:from-indigo-400 group-hover:dark:via-purple-400 group-hover:dark:to-pink-400 group-hover:bg-clip-text"
            )}
          >
            {task.title}
          </h3>
          {task.description && (
            <p
              className={cn(
                "text-xs sm:text-sm text-muted-foreground line-clamp-2 break-words transition-all duration-500",
                task.completed && "opacity-60"
              )}
            >
              {task.description}
            </p>
          )}
        </div>

        {/* Action Buttons with premium hover effects */}
        <div className="flex items-center gap-0.5 sm:gap-1 shrink-0 opacity-0 group-hover:opacity-100 transition-opacity duration-300">
          <Button
            variant="ghost"
            size="icon"
            className="h-11 w-11 sm:h-8 sm:w-8 transition-all duration-300 hover:scale-125 hover:bg-indigo-500/10 hover:text-indigo-600 dark:hover:text-indigo-400 hover:rotate-12"
            onClick={() => onEdit(task)}
            aria-label="Edit task"
          >
            <Edit className="h-4 w-4" />
            <span className="sr-only">Edit task</span>
          </Button>
          <Button
            variant="ghost"
            size="icon"
            className="h-11 w-11 sm:h-8 sm:w-8 text-muted-foreground hover:text-destructive transition-all duration-300 hover:scale-125 hover:bg-destructive/10 hover:-rotate-12"
            onClick={() => onDelete(task.id)}
            aria-label="Delete task"
          >
            <Trash2 className="h-4 w-4" />
            <span className="sr-only">Delete task</span>
          </Button>
        </div>
      </CardContent>
    </Card>
  )
}
