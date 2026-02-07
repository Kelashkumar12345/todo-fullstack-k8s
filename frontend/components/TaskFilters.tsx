"use client"

import { Filter, ArrowUpDown } from "lucide-react"
import { Button } from "@/components/ui/button"
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"
import { TaskStatus, TaskSort } from "@/hooks/use-tasks"

interface TaskFiltersProps {
  status: TaskStatus
  sort: TaskSort
  onStatusChange: (status: TaskStatus) => void
  onSortChange: (sort: TaskSort) => void
}

const statusLabels: Record<TaskStatus, string> = {
  all: "All Tasks",
  pending: "Pending",
  completed: "Completed",
}

const sortLabels: Record<TaskSort, string> = {
  created: "Created Date",
  title: "Title",
}

export function TaskFilters({
  status,
  sort,
  onStatusChange,
  onSortChange,
}: TaskFiltersProps) {
  return (
    <div className="flex flex-wrap items-center gap-2">
      {/* Status Filter */}
      <DropdownMenu>
        <DropdownMenuTrigger asChild>
          <Button
            variant="outline"
            size="sm"
            className="h-10 sm:h-9 min-w-[120px] text-sm transition-all duration-200 hover:scale-[1.02] hover:shadow-md hover:border-primary/50"
          >
            <Filter className="mr-2 h-4 w-4 shrink-0" />
            <span className="truncate">{statusLabels[status]}</span>
          </Button>
        </DropdownMenuTrigger>
        <DropdownMenuContent
          align="start"
          className="w-[160px] backdrop-blur-xl bg-popover/95 border-border/50 shadow-xl animate-scale-in"
        >
          <DropdownMenuItem
            onClick={() => onStatusChange("all")}
            className="transition-colors duration-200 cursor-pointer hover:bg-primary/10"
          >
            All Tasks
          </DropdownMenuItem>
          <DropdownMenuItem
            onClick={() => onStatusChange("pending")}
            className="transition-colors duration-200 cursor-pointer hover:bg-primary/10"
          >
            Pending
          </DropdownMenuItem>
          <DropdownMenuItem
            onClick={() => onStatusChange("completed")}
            className="transition-colors duration-200 cursor-pointer hover:bg-primary/10"
          >
            Completed
          </DropdownMenuItem>
        </DropdownMenuContent>
      </DropdownMenu>

      {/* Sort Filter */}
      <DropdownMenu>
        <DropdownMenuTrigger asChild>
          <Button
            variant="outline"
            size="sm"
            className="h-10 sm:h-9 min-w-[140px] text-sm transition-all duration-200 hover:scale-[1.02] hover:shadow-md hover:border-primary/50"
          >
            <ArrowUpDown className="mr-2 h-4 w-4 shrink-0" />
            <span className="truncate">{sortLabels[sort]}</span>
          </Button>
        </DropdownMenuTrigger>
        <DropdownMenuContent
          align="start"
          className="w-[160px] backdrop-blur-xl bg-popover/95 border-border/50 shadow-xl animate-scale-in"
        >
          <DropdownMenuItem
            onClick={() => onSortChange("created")}
            className="transition-colors duration-200 cursor-pointer hover:bg-primary/10"
          >
            Created Date
          </DropdownMenuItem>
          <DropdownMenuItem
            onClick={() => onSortChange("title")}
            className="transition-colors duration-200 cursor-pointer hover:bg-primary/10"
          >
            Title
          </DropdownMenuItem>
        </DropdownMenuContent>
      </DropdownMenu>
    </div>
  )
}
