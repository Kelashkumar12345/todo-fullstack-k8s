"use client"

import { useState } from "react"
import { useRouter } from "next/navigation"
import { useForm } from "react-hook-form"
import { zodResolver } from "@hookform/resolvers/zod"
import Link from "next/link"
import { toast } from "sonner"
import { signIn } from "@/lib/auth-client"
import { loginSchema, type LoginInput } from "@/lib/validations"
import { TodoIcon } from "@/components/TodoIcon"
import { Button } from "@/components/ui/button"
import {
  Card,
  CardContent,
  CardDescription,
  CardFooter,
  CardHeader,
  CardTitle,
} from "@/components/ui/card"
import {
  Form,
  FormControl,
  FormField,
  FormItem,
  FormLabel,
  FormMessage,
} from "@/components/ui/form"
import { Input } from "@/components/ui/input"

export default function LoginPage() {
  const router = useRouter()
  const [isLoading, setIsLoading] = useState(false)

  const form = useForm<LoginInput>({
    resolver: zodResolver(loginSchema),
    defaultValues: {
      email: "",
      password: "",
    },
  })

  async function onSubmit(data: LoginInput) {
    setIsLoading(true)

    try {
      const result = await signIn.email({
          email: data.email,
          password: data.password,
      })

      if (result?.error) {
        toast.error(result.error.message || "Invalid email or password")
      } else {
        toast.success("Logged in successfully!")
        window.location.href = "/tasks"
      }
    } catch (error: any) {
      console.error("Login error:", error)
      toast.error(error?.message || "An unexpected error occurred. Please try again.")
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <Card className="w-full max-w-md backdrop-blur-xl bg-card/90 border-border/50 shadow-2xl shadow-primary/10 animate-scale-in relative overflow-hidden">
      {/* Decorative gradient border effect */}
      <div className="absolute inset-0 bg-gradient-to-br from-indigo-500/10 via-purple-500/10 to-pink-500/10 pointer-events-none" />

      <CardHeader className="space-y-4 px-4 sm:px-6 relative z-10">
        {/* Logo */}
        <div className="flex justify-center">
          <TodoIcon size="lg" animate={true} />
        </div>

        {/* Title */}
        <div className="text-center space-y-2">
          <CardTitle className="text-2xl sm:text-3xl font-extrabold bg-gradient-to-r from-indigo-600 via-purple-600 to-pink-600 dark:from-indigo-400 dark:via-purple-400 dark:to-pink-400 bg-clip-text text-transparent">
            Welcome Back
          </CardTitle>
          <CardDescription className="text-sm">
            Sign in to continue to TaskFlow
          </CardDescription>
        </div>
      </CardHeader>
      <CardContent className="px-4 sm:px-6 relative z-10">
        <Form {...form}>
          <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-4">
            <FormField
              control={form.control}
              name="email"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>Email</FormLabel>
                  <FormControl>
                    <Input
                      type="email"
                      placeholder="john@example.com"
                      autoComplete="email"
                      disabled={isLoading}
                      className="h-11 sm:h-10 transition-all duration-200 focus:scale-[1.02] focus:shadow-lg focus:shadow-primary/10"
                      {...field}
                    />
                  </FormControl>
                  <FormMessage className="animate-slide-in-bottom" />
                </FormItem>
              )}
            />
            <FormField
              control={form.control}
              name="password"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>Password</FormLabel>
                  <FormControl>
                    <Input
                      type="password"
                      placeholder="Enter your password"
                      autoComplete="current-password"
                      disabled={isLoading}
                      className="h-11 sm:h-10 transition-all duration-200 focus:scale-[1.02] focus:shadow-lg focus:shadow-primary/10"
                      {...field}
                    />
                  </FormControl>
                  <FormMessage className="animate-slide-in-bottom" />
                </FormItem>
              )}
            />
            <Button
              type="submit"
              className="w-full h-11 sm:h-10 transition-all duration-300 hover:scale-[1.02] hover:shadow-xl hover:shadow-primary/30 bg-gradient-to-r from-indigo-600 via-purple-600 to-pink-600 hover:from-indigo-500 hover:via-purple-500 hover:to-pink-500 text-white border-0"
              disabled={isLoading}
            >
              {isLoading ? "Signing in..." : "Sign In"}
            </Button>
          </form>
        </Form>
      </CardContent>
      <CardFooter className="flex flex-col space-y-2 px-4 sm:px-6 relative z-10">
        <div className="text-sm text-muted-foreground text-center">
          Don&apos;t have an account?{" "}
          <Link
            href="/signup"
            className="bg-gradient-to-r from-indigo-600 to-purple-600 dark:from-indigo-400 dark:to-purple-400 bg-clip-text text-transparent hover:from-indigo-500 hover:to-purple-500 font-semibold transition-all duration-200 hover:scale-105 inline-block"
          >
            Sign up
          </Link>
        </div>
      </CardFooter>
    </Card>
  )
}
