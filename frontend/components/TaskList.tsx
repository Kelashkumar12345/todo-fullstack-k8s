"use client"

import { Task } from "@/types"
import { TaskCard } from "@/components/TaskCard"
import { EmptyTasks } from "@/components/EmptyTasks"
import { LoadingSpinner } from "@/components/LoadingSpinner"
import { Skeleton } from "@/components/ui/skeleton"
import { Card, CardContent } from "@/components/ui/card"

interface TaskListProps {
  tasks: Task[]
  isLoading: boolean
  onToggleComplete: (taskId: string, completed: boolean) => void
  onEdit: (task: Task) => void
  onDelete: (taskId: string) => void
  onCreateClick: () => void
}

function TaskSkeleton({ delay = 0 }: { delay?: number }) {
  return (
    <Card className="animate-pulse backdrop-blur-sm bg-card/80 border-border/50" style={{ animationDelay: `${delay}ms` }}>
      <CardContent className="flex items-start gap-4 p-4">
        <Skeleton className="h-5 w-5 rounded mt-1 bg-gradient-to-br from-indigo-500/20 to-purple-500/20" />
        <div className="flex-1 space-y-2">
          <Skeleton className="h-5 w-3/4 bg-gradient-to-r from-indigo-500/20 via-purple-500/20 to-pink-500/20" />
          <Skeleton className="h-4 w-full bg-gradient-to-r from-purple-500/10 to-pink-500/10" />
        </div>
        <div className="flex gap-1">
          <Skeleton className="h-8 w-8 rounded-md bg-muted/50" />
          <Skeleton className="h-8 w-8 rounded-md bg-muted/50" />
        </div>
      </CardContent>
    </Card>
  )
}

export function TaskList({
  tasks,
  isLoading,
  onToggleComplete,
  onEdit,
  onDelete,
  onCreateClick,
}: TaskListProps) {
  // Loading state with premium spinner and skeleton animations
  if (isLoading) {
    return (
      <div className="space-y-8">
        <div className="flex justify-center py-8">
          <LoadingSpinner size="lg" text="Loading your tasks..." />
        </div>
        <div className="space-y-3">
          <TaskSkeleton delay={0} />
          <TaskSkeleton delay={100} />
          <TaskSkeleton delay={200} />
        </div>
      </div>
    )
  }

  // Empty state
  if (tasks.length === 0) {
    return <EmptyTasks onCreateClick={onCreateClick} />
  }

  // Tasks list with staggered entrance animations
  return (
    <div className="space-y-3">
      {tasks.map((task, index) => (
        <div
          key={task.id}
          className="animate-slide-in-bottom"
          style={{ animationDelay: `${index * 50}ms` }}
        >
          <TaskCard
            task={task}
            onToggleComplete={onToggleComplete}
            onEdit={onEdit}
            onDelete={onDelete}
          />
        </div>
      ))}
    </div>
  )
}
