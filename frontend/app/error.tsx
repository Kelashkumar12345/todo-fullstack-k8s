"use client"

import { useEffect } from "react"
import { AlertTriangle } from "lucide-react"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from "@/components/ui/card"

export default function Error({
  error,
  reset,
}: {
  error: Error & { digest?: string }
  reset: () => void
}) {
  useEffect(() => {
    console.error("Global error:", error)
  }, [error])

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-red-500/10 via-orange-500/10 to-yellow-500/10 dark:from-red-500/5 dark:via-orange-500/5 dark:to-yellow-500/5 p-4 animate-fade-in">
      <Card className="w-full max-w-md backdrop-blur-xl bg-card/95 border-border/50 shadow-2xl animate-scale-in">
        <CardHeader className="text-center">
          <div className="rounded-full bg-destructive/10 w-16 h-16 flex items-center justify-center mx-auto mb-4 animate-pulse-slow">
            <AlertTriangle className="h-8 w-8 text-destructive" />
          </div>
          <CardTitle className="text-2xl bg-gradient-to-r from-red-600 to-orange-600 dark:from-red-400 dark:to-orange-400 bg-clip-text text-transparent">
            Something went wrong
          </CardTitle>
          <CardDescription className="mt-2">
            We encountered an unexpected error. Please try again.
          </CardDescription>
        </CardHeader>
        <CardContent>
          {error.message && (
            <div className="bg-muted/50 border border-border/50 rounded-lg p-3 mb-4">
              <p className="text-sm text-muted-foreground font-mono break-words">
                {error.message}
              </p>
            </div>
          )}
        </CardContent>
        <CardFooter className="flex gap-2">
          <Button
            onClick={reset}
            className="flex-1 transition-all duration-300 hover:scale-[1.02] hover:shadow-lg hover:shadow-primary/25"
          >
            Try again
          </Button>
          <Button
            variant="outline"
            onClick={() => window.location.href = "/"}
            className="flex-1 transition-all duration-200 hover:scale-[1.02]"
          >
            Go home
          </Button>
        </CardFooter>
      </Card>
    </div>
  )
}
