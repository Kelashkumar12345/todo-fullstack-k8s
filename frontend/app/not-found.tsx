import Link from "next/link"
import { FileQuestion } from "lucide-react"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from "@/components/ui/card"

export default function NotFound() {
  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-indigo-500/10 via-purple-500/10 to-pink-500/10 dark:from-indigo-500/5 dark:via-purple-500/5 dark:to-pink-500/5 p-4 animate-fade-in">
      <Card className="w-full max-w-md backdrop-blur-xl bg-card/95 border-border/50 shadow-2xl text-center animate-scale-in">
        <CardHeader>
          <div className="rounded-full bg-gradient-to-br from-indigo-500/10 to-purple-500/10 border border-indigo-500/20 w-20 h-20 flex items-center justify-center mx-auto mb-4 animate-float">
            <FileQuestion className="h-10 w-10 text-indigo-500 dark:text-indigo-400" />
          </div>
          <CardTitle className="text-4xl font-bold bg-gradient-to-r from-indigo-600 to-purple-600 dark:from-indigo-400 dark:to-purple-400 bg-clip-text text-transparent">
            404
          </CardTitle>
          <CardDescription className="text-lg mt-2">
            Page not found
          </CardDescription>
        </CardHeader>
        <CardContent>
          <p className="text-muted-foreground">
            The page you&apos;re looking for doesn&apos;t exist or has been moved.
          </p>
        </CardContent>
        <CardFooter className="flex justify-center">
          <Button
            asChild
            className="transition-all duration-300 hover:scale-105 hover:shadow-lg hover:shadow-primary/25"
          >
            <Link href="/">
              Go back home
            </Link>
          </Button>
        </CardFooter>
      </Card>
    </div>
  )
}
