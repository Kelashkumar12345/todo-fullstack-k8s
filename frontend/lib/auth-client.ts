import { createAuthClient } from "better-auth/react"

const getBaseURL = () => {
  if (typeof window !== "undefined") return `${window.location.origin}/api/auth`
  if (process.env.VERCEL_URL) return `https://${process.env.VERCEL_URL}/api/auth`
  return "http://localhost:3000/api/auth"
}

export const authClient = createAuthClient({
  baseURL: getBaseURL(),
  fetchOptions: {
    credentials: "include",
  },
})

export const { signIn, signOut, signUp, useSession } = authClient
