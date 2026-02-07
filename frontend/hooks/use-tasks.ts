"use client"

import { useState, useEffect, useCallback } from "react"
import { api } from "@/lib/api"
import { Task } from "@/types"
import { TaskInput } from "@/lib/validations"

export type TaskStatus = "all" | "pending" | "completed"
export type TaskSort = "created" | "title"

interface UseTasksParams {
  userId: string
  status?: TaskStatus
  sort?: TaskSort
}

interface UseTasksReturn {
  tasks: Task[]
  isLoading: boolean
  error: string | null
  refetch: () => void
  createTask: (data: TaskInput) => Promise<Task>
  updateTask: (taskId: string, data: TaskInput) => Promise<Task>
  deleteTask: (taskId: string) => Promise<void>
}

/**
 * Custom hook to fetch and manage tasks from the API.
 *
 * @param userId - The ID of the current user
 * @param status - Filter tasks by status (all/pending/completed)
 * @param sort - Sort tasks by field (created/title)
 * @returns Object containing tasks array, loading state, error, and refetch function
 */
export function useTasks({
  userId,
  status = "all",
  sort = "created"
}: UseTasksParams): UseTasksReturn {
  const [tasks, setTasks] = useState<Task[]>([])
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const fetchTasks = useCallback(async () => {
    try {
      setIsLoading(true)
      setError(null)

      // Build query params
      const params = new URLSearchParams({
        status,
        sort,
      })

      const data = await api.get<Task[]>(`/api/${userId}/tasks?${params.toString()}`)
      setTasks(data)
    } catch (err) {
      const message = err instanceof Error ? err.message : "Failed to fetch tasks"
      setError(message)
      setTasks([])
    } finally {
      setIsLoading(false)
    }
  }, [userId, status, sort])

  useEffect(() => {
    if (userId) {
      fetchTasks()
    }
  }, [fetchTasks, userId])

  // Create task mutation (T042)
  const createTask = useCallback(
    async (data: TaskInput): Promise<Task> => {
      const task = await api.post<Task>(`/api/${userId}/tasks`, data)
      await fetchTasks() // Refetch to update list
      return task
    },
    [userId, fetchTasks]
  )

  // Update task mutation (T043)
  const updateTask = useCallback(
    async (taskId: string, data: TaskInput): Promise<Task> => {
      const task = await api.put<Task>(`/api/${userId}/tasks/${taskId}`, data)
      await fetchTasks() // Refetch to update list
      return task
    },
    [userId, fetchTasks]
  )

  // Delete task mutation (T045)
  const deleteTask = useCallback(
    async (taskId: string): Promise<void> => {
      await api.delete(`/api/${userId}/tasks/${taskId}`)
      await fetchTasks() // Refetch to update list
    },
    [userId, fetchTasks]
  )

  return {
    tasks,
    isLoading,
    error,
    refetch: fetchTasks,
    createTask,
    updateTask,
    deleteTask,
  }
}
