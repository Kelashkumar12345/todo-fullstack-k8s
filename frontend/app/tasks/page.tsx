"use client"

import { useState, useMemo } from "react"
import { useSession } from "@/lib/auth-client"
import { useTasks, TaskStatus, TaskSort } from "@/hooks/use-tasks"
import { api } from "@/lib/api"
import { Task } from "@/types"
import { TaskInput } from "@/lib/validations"
import { TaskFilters } from "@/components/TaskFilters"
import { TaskList } from "@/components/TaskList"
import { TaskForm } from "@/components/TaskForm"
import { DeleteConfirmDialog } from "@/components/DeleteConfirmDialog"
import { StatsCard } from "@/components/StatsCard"
import { GradientText } from "@/components/GradientText"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Plus, ListTodo, CheckCircle2, Clock, TrendingUp } from "lucide-react"
import { toast } from "sonner"

export default function TasksPage() {
  const { data: session } = useSession()
  const [status, setStatus] = useState<TaskStatus>("all")
  const [sort, setSort] = useState<TaskSort>("created")

  // Dialog states (T046, T047, T048)
  const [createDialogOpen, setCreateDialogOpen] = useState(false)
  const [editDialogOpen, setEditDialogOpen] = useState(false)
  const [deleteDialogOpen, setDeleteDialogOpen] = useState(false)
  const [selectedTask, setSelectedTask] = useState<Task | null>(null)

  // Fetch tasks with current filters and mutations
  const { tasks, isLoading, refetch, createTask, updateTask, deleteTask } = useTasks({
    userId: session?.user?.id || "",
    status,
    sort,
  })

  // Calculate statistics
  const stats = useMemo(() => {
    const total = tasks.length
    const completed = tasks.filter(t => t.completed).length
    const pending = total - completed
    const completionRate = total > 0 ? Math.round((completed / total) * 100) : 0

    return { total, completed, pending, completionRate }
  }, [tasks])

  // Toggle task completion (T027, T049)
  const handleToggleComplete = async (taskId: string, completed: boolean) => {
    try {
      await api.patch(`/api/${session?.user?.id}/tasks/${taskId}/complete`, {
        completed,
      })
      toast.success(
        completed
          ? "Task marked as complete"
          : "Task marked as incomplete"
      )
      refetch()
    } catch (error) {
      // Error is already handled by api client with toast
      console.error("Failed to toggle task:", error)
    }
  }

  // Create task handler (T046, T049)
  const handleCreateTask = async (data: TaskInput) => {
    try {
      await createTask(data)
      toast.success("Task created successfully")
    } catch (error) {
      // Error is already handled by api client with toast
      console.error("Failed to create task:", error)
    }
  }

  // Edit task handlers (T047, T049)
  const handleEdit = (task: Task) => {
    setSelectedTask(task)
    setEditDialogOpen(true)
  }

  const handleUpdateTask = async (data: TaskInput) => {
    if (!selectedTask) return

    try {
      await updateTask(selectedTask.id, data)
      toast.success("Task updated successfully")
      setSelectedTask(null)
    } catch (error) {
      // Error is already handled by api client with toast
      console.error("Failed to update task:", error)
    }
  }

  // Delete task handlers (T048, T049)
  const handleDelete = (taskId: string) => {
    const task = tasks.find((t) => t.id === taskId)
    if (task) {
      setSelectedTask(task)
      setDeleteDialogOpen(true)
    }
  }

  const handleConfirmDelete = async () => {
    if (!selectedTask) return

    try {
      await deleteTask(selectedTask.id)
      toast.success("Task deleted successfully")
      setSelectedTask(null)
      setDeleteDialogOpen(false)
    } catch (error) {
      // Error is already handled by api client with toast
      console.error("Failed to delete task:", error)
    }
  }

  return (
    <div className="container max-w-6xl mx-auto py-4 sm:py-6 lg:py-8 px-3 sm:px-4 lg:px-6">
      {/* Welcome Header with gradient */}
      <div className="mb-6 sm:mb-8 space-y-2 animate-slide-up">
        <h1 className="text-3xl sm:text-4xl lg:text-5xl font-extrabold tracking-tight">
          <GradientText gradient="primary" animate>
            Welcome back{session?.user?.name ? `, ${session.user.name.split(' ')[0]}` : ''}!
          </GradientText>
        </h1>
        <p className="text-sm sm:text-base text-muted-foreground">
          Here&apos;s what you need to accomplish today
        </p>
      </div>

      {/* Statistics Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-6 sm:mb-8">
        <StatsCard
          title="Total Tasks"
          value={stats.total}
          icon={ListTodo}
          gradient="bg-gradient-to-r from-indigo-500 via-purple-500 to-pink-500"
          delay="0s"
        />
        <StatsCard
          title="Completed"
          value={stats.completed}
          icon={CheckCircle2}
          gradient="bg-gradient-to-r from-emerald-500 via-green-500 to-teal-500"
          delay="0.1s"
        />
        <StatsCard
          title="Pending"
          value={stats.pending}
          icon={Clock}
          gradient="bg-gradient-to-r from-amber-500 via-orange-500 to-yellow-500"
          delay="0.2s"
        />
        <StatsCard
          title="Completion Rate"
          value={stats.completionRate}
          icon={TrendingUp}
          gradient="bg-gradient-to-r from-blue-500 via-cyan-500 to-teal-500"
          delay="0.3s"
          suffix="%"
        />
      </div>

      {/* Action Bar with title and create button */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 mb-4 sm:mb-6 animate-slide-up" style={{ animationDelay: '0.4s' }}>
        <div className="flex items-center gap-2 sm:gap-3">
          <h2 className="text-xl sm:text-2xl font-bold tracking-tight bg-gradient-to-r from-foreground to-foreground/70 bg-clip-text text-transparent">
            Your Tasks
          </h2>
          <Badge
            variant="secondary"
            className="text-xs sm:text-sm bg-gradient-to-r from-indigo-500/10 to-purple-500/10 border-indigo-500/20 transition-all duration-300 hover:scale-110"
          >
            {tasks.length}
          </Badge>
        </div>
        <Button
          onClick={() => setCreateDialogOpen(true)}
          className="w-full sm:w-auto h-11 sm:h-10 group relative overflow-hidden transition-all duration-300 hover:scale-105 hover:shadow-xl hover:shadow-primary/30 bg-gradient-to-r from-indigo-600 via-purple-600 to-pink-600 hover:from-indigo-500 hover:via-purple-500 hover:to-pink-500 text-white border-0"
        >
          <span className="absolute inset-0 bg-gradient-to-r from-white/20 via-white/10 to-transparent opacity-0 group-hover:opacity-100 animate-shimmer-slow" />
          <Plus className="mr-2 h-4 w-4 transition-transform duration-300 group-hover:rotate-90 relative z-10" />
          <span className="relative z-10">New Task</span>
        </Button>
      </div>

      {/* Filters */}
      <div className="mb-4 sm:mb-6 animate-slide-up" style={{ animationDelay: '0.5s' }}>
        <TaskFilters
          status={status}
          sort={sort}
          onStatusChange={setStatus}
          onSortChange={setSort}
        />
      </div>

      {/* Task List with all states (T028) */}
      <div className="animate-slide-up" style={{ animationDelay: '0.6s' }}>
        <TaskList
          tasks={tasks}
          isLoading={isLoading}
          onToggleComplete={handleToggleComplete}
          onEdit={handleEdit}
          onDelete={handleDelete}
          onCreateClick={() => setCreateDialogOpen(true)}
        />
      </div>

      {/* Create Task Dialog (T046) */}
      <TaskForm
        open={createDialogOpen}
        onOpenChange={setCreateDialogOpen}
        onSubmit={handleCreateTask}
        mode="create"
      />

      {/* Edit Task Dialog (T047) */}
      <TaskForm
        open={editDialogOpen}
        onOpenChange={(open) => {
          setEditDialogOpen(open)
          if (!open) setSelectedTask(null)
        }}
        onSubmit={handleUpdateTask}
        initialData={
          selectedTask
            ? { title: selectedTask.title, description: selectedTask.description }
            : undefined
        }
        mode="edit"
      />

      {/* Delete Confirmation Dialog (T048) */}
      <DeleteConfirmDialog
        open={deleteDialogOpen}
        onOpenChange={(open) => {
          setDeleteDialogOpen(open)
          if (!open) setSelectedTask(null)
        }}
        onConfirm={handleConfirmDelete}
        taskTitle={selectedTask?.title || ""}
      />
    </div>
  )
}
