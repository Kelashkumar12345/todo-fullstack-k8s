"use client"

import { useState } from "react"
import { useRouter } from "next/navigation"
import { useForm } from "react-hook-form"
import { zodResolver } from "@hookform/resolvers/zod"
import Link from "next/link"
import { toast } from "sonner"
import { signUp } from "@/lib/auth-client"
import { signupSchema, type SignupInput } from "@/lib/validations"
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

export default function SignupPage() {
  const router = useRouter()
  const [isLoading, setIsLoading] = useState(false)

  const form = useForm<SignupInput>({
    resolver: zodResolver(signupSchema),
    defaultValues: {
      name: "",
      email: "",
      password: "",
      confirmPassword: "",
    },
  })

  async function onSubmit(data: SignupInput) {
    setIsLoading(true)

    try {
      const result = await signUp.email({
          email: data.email,
          password: data.password,
          name: data.name || "",
      })

      if (result?.error) {
        toast.error(result.error.message || "Failed to create account")
      } else {
        toast.success("Account created successfully!")
        window.location.href = "/tasks"
      }
    } catch (error: any) {
      console.error("Signup error:", error)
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
            Join TaskFlow
          </CardTitle>
          <CardDescription className="text-sm">
            Create your account to get started
          </CardDescription>
        </div>
      </CardHeader>
      <CardContent className="px-4 sm:px-6 relative z-10">
        <Form {...form}>
          <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-4">
            <FormField
              control={form.control}
              name="name"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>Name (Optional)</FormLabel>
                  <FormControl>
                    <Input
                      type="text"
                      placeholder="John Doe"
                      autoComplete="name"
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
                      placeholder="Create a password"
                      autoComplete="new-password"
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
              name="confirmPassword"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>Confirm Password</FormLabel>
                  <FormControl>
                    <Input
                      type="password"
                      placeholder="Confirm your password"
                      autoComplete="new-password"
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
              {isLoading ? "Creating account..." : "Create Account"}
            </Button>
          </form>
        </Form>
      </CardContent>
      <CardFooter className="flex flex-col space-y-2 px-4 sm:px-6 relative z-10">
        <div className="text-sm text-muted-foreground text-center">
          Already have an account?{" "}
          <Link
            href="/login"
            className="bg-gradient-to-r from-indigo-600 to-purple-600 dark:from-indigo-400 dark:to-purple-400 bg-clip-text text-transparent hover:from-indigo-500 hover:to-purple-500 font-semibold transition-all duration-200 hover:scale-105 inline-block"
          >
            Sign in
          </Link>
        </div>
      </CardFooter>
    </Card>
  )
}
