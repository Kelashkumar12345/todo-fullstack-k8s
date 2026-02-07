"use client"

import { Github, Twitter, Linkedin, Heart } from "lucide-react"
import { GradientText } from "@/components/GradientText"

export function Footer() {
  const currentYear = new Date().getFullYear()

  return (
    <footer className="relative mt-20 border-t border-border/40 bg-background/50 backdrop-blur-xl">
      <div className="container mx-auto px-4 py-8 sm:py-12">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8 mb-8">
          {/* Brand Section */}
          <div className="space-y-4">
            <h3 className="text-lg font-bold">
              <GradientText gradient="primary">TaskFlow</GradientText>
            </h3>
            <p className="text-sm text-muted-foreground max-w-xs">
              Elevate your productivity with intelligent task management. Secure, fast, and beautiful.
            </p>
          </div>

          {/* Quick Links */}
          <div className="space-y-4">
            <h4 className="text-sm font-semibold text-foreground">Quick Links</h4>
            <ul className="space-y-2 text-sm text-muted-foreground">
              <li>
                <a href="#features" className="hover:text-foreground transition-colors duration-200 hover:underline">
                  Features
                </a>
              </li>
              <li>
                <a href="/login" className="hover:text-foreground transition-colors duration-200 hover:underline">
                  Sign In
                </a>
              </li>
              <li>
                <a href="/signup" className="hover:text-foreground transition-colors duration-200 hover:underline">
                  Sign Up
                </a>
              </li>
            </ul>
          </div>

          {/* Social Links */}
          <div className="space-y-4">
            <h4 className="text-sm font-semibold text-foreground">Connect</h4>
            <div className="flex gap-3">
              <a
                href="https://github.com"
                target="_blank"
                rel="noopener noreferrer"
                className="rounded-full p-2 bg-muted/50 hover:bg-muted transition-all duration-300 hover:scale-110 hover:shadow-lg group"
                aria-label="GitHub"
              >
                <Github className="h-4 w-4 text-muted-foreground group-hover:text-foreground transition-colors" />
              </a>
              <a
                href="https://twitter.com"
                target="_blank"
                rel="noopener noreferrer"
                className="rounded-full p-2 bg-muted/50 hover:bg-muted transition-all duration-300 hover:scale-110 hover:shadow-lg group"
                aria-label="Twitter"
              >
                <Twitter className="h-4 w-4 text-muted-foreground group-hover:text-foreground transition-colors" />
              </a>
              <a
                href="https://linkedin.com"
                target="_blank"
                rel="noopener noreferrer"
                className="rounded-full p-2 bg-muted/50 hover:bg-muted transition-all duration-300 hover:scale-110 hover:shadow-lg group"
                aria-label="LinkedIn"
              >
                <Linkedin className="h-4 w-4 text-muted-foreground group-hover:text-foreground transition-colors" />
              </a>
            </div>
          </div>
        </div>

        {/* Bottom Bar */}
        <div className="pt-6 border-t border-border/40 flex flex-col sm:flex-row justify-between items-center gap-4">
          <p className="text-sm text-muted-foreground text-center sm:text-left">
            &copy; {currentYear} TaskFlow. All rights reserved.
          </p>
          <p className="text-sm text-muted-foreground flex items-center gap-1">
            Built with <Heart className="h-3 w-3 text-red-500 animate-pulse-slow" /> and precision
          </p>
        </div>
      </div>
    </footer>
  )
}
