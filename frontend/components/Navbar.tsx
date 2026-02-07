"use client"

import { useRouter } from "next/navigation"
import Link from "next/link"
import { LogOut, User } from "lucide-react"
import { toast } from "sonner"
import { cn } from "@/lib/utils"
import { useSession, signOut } from "@/lib/auth-client"
import { ThemeToggle } from "@/components/ThemeToggle"
import { TodoIcon } from "@/components/TodoIcon"
import { Button } from "@/components/ui/button"
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"

interface NavbarProps {
  className?: string
}

export function Navbar({ className }: NavbarProps) {
  const router = useRouter()
  const { data: session } = useSession()

  async function handleLogout() {
    try {
      await signOut()
      sessionStorage.removeItem("auth_token")
      toast.success("Logged out successfully")
      router.push("/login")
    } catch (error) {
      console.error("Logout error:", error)
      toast.error("Failed to log out")
    }
  }

  return (
    <nav
      className={cn(
        "sticky top-0 z-50 w-full border-b border-border/40 bg-background/95 backdrop-blur-xl supports-[backdrop-filter]:bg-background/60 shadow-sm transition-shadow duration-300",
        className
      )}
    >
      <div className="container flex h-14 max-w-screen-2xl items-center px-4 sm:px-6 lg:px-8">
        <div className="mr-2 sm:mr-4 flex">
          <Link
            href="/"
            className="mr-3 sm:mr-6 flex items-center gap-2 group transition-all duration-300 hover:scale-105"
          >
            <div className="transition-transform duration-300 group-hover:rotate-12">
              <TodoIcon size="sm" animate={false} />
            </div>
            <span className="font-extrabold text-lg sm:text-xl bg-gradient-to-r from-indigo-600 via-purple-600 to-pink-600 dark:from-indigo-400 dark:via-purple-400 dark:to-pink-400 bg-clip-text text-transparent transition-all duration-300">
              TaskFlow
            </span>
          </Link>
        </div>

        <div className="flex flex-1 items-center justify-end space-x-1 sm:space-x-2">
          <ThemeToggle />

          {session?.user && (
            <DropdownMenu>
              <DropdownMenuTrigger asChild>
                <Button
                  variant="ghost"
                  size="icon"
                  className="h-11 w-11 sm:h-9 sm:w-9 transition-all duration-200 hover:scale-110 hover:bg-primary/10"
                  aria-label="Open user menu"
                >
                  <User className="h-4 w-4 sm:h-4 sm:w-4" />
                  <span className="sr-only">User menu</span>
                </Button>
              </DropdownMenuTrigger>
              <DropdownMenuContent
                align="end"
                className="animate-scale-in backdrop-blur-xl bg-popover/95 border-border/50 shadow-xl"
              >
                <DropdownMenuLabel className="truncate max-w-[200px]">
                  {session.user.email}
                </DropdownMenuLabel>
                <DropdownMenuSeparator />
                <DropdownMenuItem
                  onClick={handleLogout}
                  aria-label="Log out"
                  className="transition-colors duration-200 hover:bg-destructive/10 hover:text-destructive cursor-pointer"
                >
                  <LogOut className="mr-2 h-4 w-4" />
                  Log out
                </DropdownMenuItem>
              </DropdownMenuContent>
            </DropdownMenu>
          )}
        </div>
      </div>
    </nav>
  )
}
