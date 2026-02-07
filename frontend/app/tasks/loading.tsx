import { Skeleton } from "@/components/ui/skeleton"
import { Card, CardContent } from "@/components/ui/card"

function TaskSkeleton({ delay = 0 }: { delay?: number }) {
  return (
    <Card className="animate-pulse" style={{ animationDelay: `${delay}ms` }}>
      <CardContent className="flex items-start gap-4 p-4">
        <Skeleton className="h-5 w-5 rounded mt-1" />
        <div className="flex-1 space-y-2">
          <Skeleton className="h-5 w-3/4" />
          <Skeleton className="h-4 w-full" />
        </div>
        <div className="flex gap-1">
          <Skeleton className="h-8 w-8" />
          <Skeleton className="h-8 w-8" />
        </div>
      </CardContent>
    </Card>
  )
}

export default function TasksLoading() {
  return (
    <div className="container max-w-4xl mx-auto py-4 sm:py-6 lg:py-8 px-3 sm:px-4 lg:px-6 animate-fade-in">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 mb-4 sm:mb-6 animate-slide-up">
        <div className="flex items-center gap-2 sm:gap-3">
          <Skeleton className="h-8 sm:h-9 w-32 sm:w-40" />
          <Skeleton className="h-6 w-12 rounded-full" />
        </div>
        <Skeleton className="h-11 sm:h-10 w-full sm:w-28" />
      </div>

      <div className="mb-4 sm:mb-6 animate-slide-up" style={{ animationDelay: '0.1s' }}>
        <div className="flex flex-wrap items-center gap-2">
          <Skeleton className="h-10 sm:h-9 w-32" />
          <Skeleton className="h-10 sm:h-9 w-36" />
        </div>
      </div>

      <div className="space-y-3 animate-slide-up" style={{ animationDelay: '0.2s' }}>
        <TaskSkeleton delay={0} />
        <TaskSkeleton delay={100} />
        <TaskSkeleton delay={200} />
        <TaskSkeleton delay={300} />
        <TaskSkeleton delay={400} />
      </div>
    </div>
  )
}
