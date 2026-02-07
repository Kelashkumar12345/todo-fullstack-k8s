"use client"

import { useState, useEffect } from "react"

interface StarPosition {
  id: number
  left: number
  top: number
  animationDelay: number
  animationDuration: number
}

export default function AuthLayout({
  children,
}: {
  children: React.ReactNode
}) {
  // Generate star positions only on client to avoid hydration mismatch
  const [starPositions, setStarPositions] = useState<StarPosition[]>([])

  useEffect(() => {
    const positions = Array.from({ length: 15 }, (_, i) => ({
      id: i,
      left: Math.random() * 100,
      top: Math.random() * 100,
      animationDelay: Math.random() * 3,
      animationDuration: 2 + Math.random() * 2,
    }))
    setStarPositions(positions)
  }, [])

  return (
    <div className="relative min-h-screen flex items-center justify-center overflow-hidden bg-gradient-to-br from-indigo-500/10 via-purple-500/10 to-pink-500/10 dark:from-indigo-500/5 dark:via-purple-500/5 dark:to-pink-500/5">
      {/* Subtle grid pattern overlay */}
      <div className="absolute inset-0 bg-[linear-gradient(rgba(124,58,237,0.02)_1px,transparent_1px),linear-gradient(90deg,rgba(124,58,237,0.02)_1px,transparent_1px)] bg-[size:64px_64px] [mask-image:radial-gradient(ellipse_80%_50%_at_50%_50%,black,transparent)]" />

      {/* Decorative floating shapes with morphing animation */}
      <div className="absolute inset-0 overflow-hidden pointer-events-none">
        <div className="absolute top-1/4 left-10 w-64 h-64 bg-gradient-to-br from-indigo-500/20 to-indigo-500/5 blur-3xl animate-morph" />
        <div className="absolute bottom-1/4 right-10 w-72 h-72 bg-gradient-to-br from-purple-500/20 to-purple-500/5 blur-3xl animate-morph" style={{ animationDelay: '3s' }} />
        <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-80 h-80 bg-gradient-to-br from-pink-500/15 to-pink-500/5 blur-3xl animate-morph" style={{ animationDelay: '6s' }} />
      </div>

      {/* Twinkling stars */}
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

      <div className="relative w-full max-w-md px-4">
        {children}
      </div>
    </div>
  )
}
