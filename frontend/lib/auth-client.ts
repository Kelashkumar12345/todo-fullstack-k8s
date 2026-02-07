import { createAuthClient } from "better-auth/react"

export const authClient = createAuthClient({
  baseURL: process.env.NEXT_PUBLIC_AUTH_URL || "http://localhost:3000/api/auth",
  fetchOptions: {
    credentials: "include",
    mode: "cors",
  },
})

export const { signIn, signOut, signUp, useSession } = authClient
