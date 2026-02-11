import { betterAuth } from "better-auth"
import { nextCookies } from "better-auth/next-js"
import { Pool } from "pg"

const pool = new Pool({
  connectionString: process.env.DATABASE_URL,
})

export const auth = betterAuth({
  database: pool,
  emailAndPassword: {
    enabled: true,
  },
  session: {
    expiresIn: 60 * 60 * 24 * 7, // 7 days
    updateAge: 60 * 60 * 24, // 1 day
    cookieCache: {
      enabled: true,
      maxAge: 60 * 60 * 24 * 7, // 7 days - Match session expiration time
    },
  },
  secret: process.env.BETTER_AUTH_SECRET,
  baseURL: process.env.VERCEL_URL ? `https://${process.env.VERCEL_URL}/api/auth` : "http://localhost:3000/api/auth",
  trustedOrigins: (origin) => {
    if (!origin) return false
    if (origin === "http://localhost:3000") return true
    if (origin.endsWith(".vercel.app")) return true
    return false
  },
  plugins: [
    nextCookies(),
  ],
  advanced: {
    useSecureCookies: process.env.NODE_ENV === "production",
    crossSubDomainCookies: {
      enabled: false,
    },
  },
})
