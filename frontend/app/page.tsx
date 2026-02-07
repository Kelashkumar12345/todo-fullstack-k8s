"use client"

import { useEffect, useRef, useState } from "react"
import { useRouter } from "next/navigation"
import Link from "next/link"
import { ArrowRight, Sparkles, Shield, Zap } from "lucide-react"
import { useSession } from "@/lib/auth-client"
import { Button } from "@/components/ui/button"
import { Card, CardContent } from "@/components/ui/card"
import { TodoIcon } from "@/components/TodoIcon"
import { Footer } from "@/components/Footer"

interface StarPosition {
  id: number
  left: number
  top: number
  animationDelay: number
  animationDuration: number
}

export default function Home() {
  const router = useRouter()
  const { data: session, isPending } = useSession()
  const cardRefs = useRef<(HTMLDivElement | null)[]>([])

  // Generate star positions only on client to avoid hydration mismatch
  const [starPositions, setStarPositions] = useState<StarPosition[]>([])

  useEffect(() => {
    const positions = Array.from({ length: 20 }, (_, i) => ({
      id: i,
      left: Math.random() * 100,
      top: Math.random() * 100,
      animationDelay: Math.random() * 3,
      animationDuration: 2 + Math.random() * 2,
    }))
    setStarPositions(positions)
  }, [])

  useEffect(() => {
    if (!isPending && session?.user) {
      router.push("/tasks")
    }
  }, [session, isPending, router])

  // 3D card tilt effect
  const handleMouseMove = (e: React.MouseEvent<HTMLDivElement>, index: number) => {
    const card = cardRefs.current[index]
    if (!card) return

    const rect = card.getBoundingClientRect()
    const x = e.clientX - rect.left
    const y = e.clientY - rect.top
    const centerX = rect.width / 2
    const centerY = rect.height / 2
    const rotateX = ((y - centerY) / centerY) * 5
    const rotateY = ((x - centerX) / centerX) * 5

    card.style.transform = `perspective(1000px) rotateX(${-rotateX}deg) rotateY(${rotateY}deg) scale(1.05)`
  }

  const handleMouseLeave = (index: number) => {
    const card = cardRefs.current[index]
    if (!card) return
    card.style.transform = 'perspective(1000px) rotateX(0deg) rotateY(0deg) scale(1)'
  }

  // Show loading state while checking session
  if (isPending) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-gradient-to-br from-indigo-500/10 via-purple-500/10 to-pink-500/10">
        <div className="flex flex-col items-center gap-4">
          <TodoIcon size="xl" animate={true} />
          <div className="text-muted-foreground animate-pulse">Loading your experience...</div>
        </div>
      </div>
    )
  }

  return (
    <div className="relative min-h-screen overflow-hidden bg-gradient-to-br from-indigo-500/10 via-purple-500/10 to-pink-500/10 dark:from-indigo-500/5 dark:via-purple-500/5 dark:to-pink-500/5">
      {/* Subtle grid pattern overlay */}
      <div className="absolute inset-0 bg-[linear-gradient(rgba(124,58,237,0.03)_1px,transparent_1px),linear-gradient(90deg,rgba(124,58,237,0.03)_1px,transparent_1px)] bg-[size:64px_64px] [mask-image:radial-gradient(ellipse_80%_50%_at_50%_50%,black,transparent)]" />

      {/* Floating particles/stars */}
      <div className="absolute inset-0 overflow-hidden pointer-events-none">
        {starPositions.map((star) => (
          <div
            key={star.id}
            className="absolute w-1 h-1 bg-white rounded-full animate-twinkle"
            style={{
              left: `${star.left}%`,
              top: `${star.top}%`,
              animationDelay: `${star.animationDelay}s`,
              animationDuration: `${star.animationDuration}s`,
            }}
          />
        ))}
      </div>

      {/* Decorative morphing blobs with enhanced animation */}
      <div className="absolute inset-0 overflow-hidden pointer-events-none">
        <div className="absolute top-20 left-10 w-72 h-72 bg-gradient-to-br from-indigo-500/30 via-indigo-500/20 to-transparent blur-3xl animate-morph" />
        <div className="absolute bottom-20 right-10 w-96 h-96 bg-gradient-to-br from-purple-500/30 via-purple-500/20 to-transparent blur-3xl animate-morph" style={{ animationDelay: '3s' }} />
        <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-80 h-80 bg-gradient-to-br from-pink-500/30 via-pink-500/20 to-transparent blur-3xl animate-morph" style={{ animationDelay: '6s' }} />
        <div className="absolute top-40 right-1/4 w-64 h-64 bg-gradient-to-br from-indigo-400/20 via-indigo-400/10 to-transparent blur-2xl animate-morph" style={{ animationDelay: '1.5s' }} />
        <div className="absolute bottom-40 left-1/4 w-56 h-56 bg-gradient-to-br from-pink-400/20 via-pink-400/10 to-transparent blur-2xl animate-morph" style={{ animationDelay: '4.5s' }} />
      </div>

      <div className="relative container mx-auto px-4 py-16">
        <div className="max-w-4xl mx-auto text-center space-y-8">
          {/* Hero Section */}
          <div className="space-y-6 animate-fade-in">
            {/* Logo */}
            <div className="flex justify-center animate-bounce-subtle">
              <TodoIcon size="xl" animate={true} />
            </div>

            {/* Premium Title with Neon Glow & Multiple Effects */}
            <div className="relative">
              <h1 className="relative text-6xl font-extrabold tracking-tight sm:text-7xl lg:text-8xl animate-slide-up hover-letter-expand">
                <span className="relative inline-block bg-gradient-to-r from-indigo-600 via-purple-600 to-pink-600 dark:from-indigo-400 dark:via-purple-400 dark:to-pink-400 bg-clip-text text-transparent animate-gradient">
                  <span className="absolute inset-0 bg-gradient-to-r from-white via-white/50 to-transparent bg-clip-text text-transparent opacity-30 animate-text-shimmer">
                    TaskFlow
                  </span>
                  <span className="relative animate-neon-pulse" style={{
                    textShadow: '0 0 40px rgba(124, 58, 237, 0.8), 0 0 80px rgba(124, 58, 237, 0.6), 0 0 120px rgba(168, 85, 247, 0.4), 2px 2px 4px rgba(0, 0, 0, 0.3)'
                  }}>
                    TaskFlow
                  </span>
                </span>
              </h1>
              <div className="absolute -inset-4 bg-gradient-to-r from-indigo-600 via-purple-600 to-pink-600 opacity-20 blur-3xl -z-10 animate-glow-pulse" />
              <div className="absolute -inset-2 bg-gradient-to-r from-indigo-400 via-purple-400 to-pink-400 opacity-10 blur-xl -z-10" />
              <div className="absolute -inset-6 bg-gradient-to-r from-indigo-500 via-purple-500 to-pink-500 opacity-10 blur-2xl -z-10 animate-morph" />
            </div>

            {/* Tagline with glow effect */}
            <p className="text-2xl font-medium text-muted-foreground max-w-2xl mx-auto animate-slide-up" style={{ animationDelay: '0.1s' }}>
              <span className="bg-gradient-to-r from-indigo-600 via-purple-600 to-pink-600 dark:from-indigo-400 dark:via-purple-400 dark:to-pink-400 bg-clip-text text-transparent font-semibold">
                Elevate your productivity
              </span>{" "}
              with intelligent task management
            </p>

            <p className="text-lg text-muted-foreground/80 max-w-xl mx-auto animate-slide-up" style={{ animationDelay: '0.2s' }}>
              Secure authentication. Real-time sync. Beautiful design.
            </p>
          </div>

          {/* CTA Buttons with Premium Effects */}
          <div className="flex justify-center gap-4 animate-slide-up" style={{ animationDelay: '0.3s' }}>
            <Button
              asChild
              size="lg"
              className="gap-2 group relative overflow-hidden transition-all duration-500 hover:scale-110 bg-gradient-to-r from-indigo-600 via-purple-600 to-pink-600 hover:from-indigo-500 hover:via-purple-500 hover:to-pink-500 text-white border-0 px-8 shadow-lg hover:shadow-[0_20px_50px_rgba(124,58,237,0.5)]"
            >
              <Link href="/login" className="flex items-center gap-2">
                {/* Animated gradient border */}
                <span className="absolute inset-[-2px] bg-gradient-to-r from-indigo-400 via-purple-400 to-pink-400 rounded-lg opacity-0 group-hover:opacity-100 animate-gradient-border blur-sm" style={{ backgroundSize: '200% 200%' }} />
                {/* Shimmer overlay */}
                <span className="absolute inset-0 bg-gradient-to-r from-white/20 via-white/10 to-transparent opacity-0 group-hover:opacity-100 animate-shimmer-slow" />
                {/* Ripple effect container */}
                <span className="relative z-10">Get Started</span>
                <ArrowRight className="h-5 w-5 transition-transform duration-300 group-hover:translate-x-1 relative z-10" />
              </Link>
            </Button>
            <Button
              asChild
              variant="outline"
              size="lg"
              className="relative overflow-hidden transition-all duration-500 hover:scale-110 hover:shadow-[0_10px_40px_rgba(124,58,237,0.3)] border-2 px-8 group glass"
            >
              <Link href="/signup" className="flex items-center gap-2 hover-underline-expand">
                {/* Animated gradient border */}
                <span className="absolute inset-[-2px] bg-gradient-to-r from-pink-400 via-purple-400 to-indigo-400 rounded-lg opacity-0 group-hover:opacity-100 animate-gradient-border" style={{ backgroundSize: '200% 200%' }} />
                {/* Glassmorphism background */}
                <span className="absolute inset-0 bg-gradient-to-r from-indigo-500/10 via-purple-500/10 to-pink-500/10 opacity-0 group-hover:opacity-100 transition-opacity duration-500 reflection" />
                <span className="relative z-10">Sign Up</span>
                <Sparkles className="h-4 w-4 transition-transform duration-300 group-hover:rotate-12 group-hover:text-purple-500 relative z-10 hover-rotate-icon" />
              </Link>
            </Button>
          </div>

          {/* Features with 3D Tilt & Premium Effects */}
          <div className="grid gap-6 sm:grid-cols-3 mt-20">
            <Link href="/signup" className="block group">
              <div
                ref={(el) => { cardRefs.current[0] = el }}
                onMouseMove={(e) => handleMouseMove(e, 0)}
                onMouseLeave={() => handleMouseLeave(0)}
                className="transition-transform duration-300 ease-out"
                style={{ transformStyle: 'preserve-3d' }}
              >
                <Card className="relative overflow-hidden border-emerald-500/30 animate-slide-in-bottom glass cursor-pointer h-full" style={{ animationDelay: '0.4s' }}>
                  {/* Animated gradient border */}
                  <div className="absolute inset-[-2px] bg-gradient-to-r from-emerald-400 via-teal-400 to-emerald-400 rounded-lg opacity-0 group-hover:opacity-100 animate-gradient-border blur-sm -z-10" style={{ backgroundSize: '200% 200%' }} />

                  {/* Glassmorphism overlay */}
                  <div className="absolute inset-0 bg-gradient-to-br from-emerald-500/10 to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-500" />
                  <div className="absolute inset-0 bg-gradient-to-tr from-transparent via-emerald-400/10 to-transparent opacity-0 group-hover:opacity-100 animate-shimmer-slow reflection" />

                  {/* Neon glow on hover */}
                  <div className="absolute -inset-1 bg-emerald-500/20 rounded-lg blur-xl opacity-0 group-hover:opacity-100 transition-opacity duration-500 -z-10" />

                  <CardContent className="pt-6 space-y-3 relative z-10">
                    <div className="rounded-full bg-gradient-to-br from-emerald-500/20 to-emerald-600/20 w-16 h-16 flex items-center justify-center mx-auto mb-2 group-hover:scale-125 transition-transform duration-500 shadow-lg group-hover:shadow-emerald-500/50 hover-bounce-icon">
                      <Zap className="h-8 w-8 text-emerald-500 group-hover:animate-neon-pulse" />
                    </div>
                    <h3 className="font-bold text-lg bg-gradient-to-r from-emerald-600 to-emerald-500 dark:from-emerald-400 dark:to-emerald-300 bg-clip-text text-transparent group-hover:scale-105 transition-transform duration-300 hover-letter-expand">
                      Lightning Fast
                    </h3>
                    <p className="text-sm text-muted-foreground">
                      Instant task creation and real-time updates across all your devices
                    </p>
                  </CardContent>
                </Card>
              </div>
            </Link>

            <Link href="/signup" className="block group">
              <div
                ref={(el) => { cardRefs.current[1] = el }}
                onMouseMove={(e) => handleMouseMove(e, 1)}
                onMouseLeave={() => handleMouseLeave(1)}
                className="transition-transform duration-300 ease-out"
                style={{ transformStyle: 'preserve-3d' }}
              >
                <Card className="relative overflow-hidden border-blue-500/30 animate-slide-in-bottom glass cursor-pointer h-full" style={{ animationDelay: '0.5s' }}>
                  {/* Animated gradient border */}
                  <div className="absolute inset-[-2px] bg-gradient-to-r from-blue-400 via-cyan-400 to-blue-400 rounded-lg opacity-0 group-hover:opacity-100 animate-gradient-border blur-sm -z-10" style={{ backgroundSize: '200% 200%' }} />

                  {/* Glassmorphism overlay */}
                  <div className="absolute inset-0 bg-gradient-to-br from-blue-500/10 to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-500" />
                  <div className="absolute inset-0 bg-gradient-to-tr from-transparent via-blue-400/10 to-transparent opacity-0 group-hover:opacity-100 animate-shimmer-slow reflection" />

                  {/* Neon glow on hover */}
                  <div className="absolute -inset-1 bg-blue-500/20 rounded-lg blur-xl opacity-0 group-hover:opacity-100 transition-opacity duration-500 -z-10" />

                  <CardContent className="pt-6 space-y-3 relative z-10">
                    <div className="rounded-full bg-gradient-to-br from-blue-500/20 to-blue-600/20 w-16 h-16 flex items-center justify-center mx-auto mb-2 group-hover:scale-125 transition-transform duration-500 shadow-lg group-hover:shadow-blue-500/50 hover-bounce-icon">
                      <Shield className="h-8 w-8 text-blue-500 group-hover:animate-neon-pulse" />
                    </div>
                    <h3 className="font-bold text-lg bg-gradient-to-r from-blue-600 to-blue-500 dark:from-blue-400 dark:to-blue-300 bg-clip-text text-transparent group-hover:scale-105 transition-transform duration-300 hover-letter-expand">
                      Bank-Grade Security
                    </h3>
                    <p className="text-sm text-muted-foreground">
                      Enterprise-level encryption with Better Auth authentication
                    </p>
                  </CardContent>
                </Card>
              </div>
            </Link>

            <Link href="/login" className="block group">
              <div
                ref={(el) => { cardRefs.current[2] = el }}
                onMouseMove={(e) => handleMouseMove(e, 2)}
                onMouseLeave={() => handleMouseLeave(2)}
                className="transition-transform duration-300 ease-out"
                style={{ transformStyle: 'preserve-3d' }}
              >
                <Card className="relative overflow-hidden border-purple-500/30 animate-slide-in-bottom glass cursor-pointer h-full" style={{ animationDelay: '0.6s' }}>
                  {/* Animated gradient border */}
                  <div className="absolute inset-[-2px] bg-gradient-to-r from-purple-400 via-pink-400 to-purple-400 rounded-lg opacity-0 group-hover:opacity-100 animate-gradient-border blur-sm -z-10" style={{ backgroundSize: '200% 200%' }} />

                  {/* Glassmorphism overlay */}
                  <div className="absolute inset-0 bg-gradient-to-br from-purple-500/10 to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-500" />
                  <div className="absolute inset-0 bg-gradient-to-tr from-transparent via-purple-400/10 to-transparent opacity-0 group-hover:opacity-100 animate-shimmer-slow reflection" />

                  {/* Neon glow on hover */}
                  <div className="absolute -inset-1 bg-purple-500/20 rounded-lg blur-xl opacity-0 group-hover:opacity-100 transition-opacity duration-500 -z-10" />

                  <CardContent className="pt-6 space-y-3 relative z-10">
                    <div className="rounded-full bg-gradient-to-br from-purple-500/20 to-purple-600/20 w-16 h-16 flex items-center justify-center mx-auto mb-2 group-hover:scale-125 transition-transform duration-500 shadow-lg group-hover:shadow-purple-500/50 hover-rotate-icon">
                      <Sparkles className="h-8 w-8 text-purple-500 group-hover:animate-neon-pulse" />
                    </div>
                    <h3 className="font-bold text-lg bg-gradient-to-r from-purple-600 to-purple-500 dark:from-purple-400 dark:to-purple-300 bg-clip-text text-transparent group-hover:scale-105 transition-transform duration-300 hover-letter-expand">
                      Beautiful Design
                    </h3>
                    <p className="text-sm text-muted-foreground">
                      Stunning dark mode and adaptive themes that match your style
                    </p>
                  </CardContent>
                </Card>
              </div>
            </Link>
          </div>
        </div>
      </div>

      {/* Premium Footer */}
      <Footer />
    </div>
  )
}
