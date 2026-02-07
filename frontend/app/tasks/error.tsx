"use client"

import { useEffect } from "react"
import { AlertCircle } from "lucide-react"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"

export default function TasksError({
  error,
  reset,
}: {
  error: Error & { digest?: string }
  reset: () => void
}) {
  useEffect(() => {
    console.error("Tasks page error:", error)
  }, [error])

  return (
    <div className="container max-w-4xl mx-auto py-8 px-4 animate-fade-in">
      <Card className="backdrop-blur-xl bg-card/95 border-destructive/20 shadow-xl animate-scale-in">
        <CardHeader className="text-center">
          <div className="rounded-full bg-destructive/10 w-12 h-12 flex items-center justify-center mx-auto mb-3 animate-pulse-slow">
            <AlertCircle className="h-6 w-6 text-destructive" />
          </div>
          <CardTitle className="text-destructive">Failed to load tasks</CardTitle>
          <CardDescription>
            {error.message || "An unexpected error occurred while loading your tasks."}
          </CardDescription>
        </CardHeader>
        <CardContent className="flex justify-center gap-2">
          <Button
            onClick={reset}
            className="transition-all duration-300 hover:scale-[1.02] hover:shadow-lg hover:shadow-primary/25"
          >
            Try again
          </Button>
          <Button
            variant="outline"
            onClick={() => window.location.reload()}
            className="transition-all duration-200 hover:scale-[1.02]"
          >
            Refresh page
          </Button>
        </CardContent>
      </Card>
    </div>
  )
}
