import { auth } from "@/lib/auth"
import { headers } from "next/headers"
import { SignJWT } from "jose"

const SECRET = new TextEncoder().encode(
  process.env.BETTER_AUTH_SECRET || ""
)

export async function GET() {
  const session = await auth.api.getSession({
    headers: await headers(),
  })

  if (!session) {
    return Response.json({ token: null }, { status: 401 })
  }

  // Generate a JWT signed with BETTER_AUTH_SECRET so the backend
  // can verify it without needing database access to the session table
  const jwt = await new SignJWT({
    sub: session.user.id,
    email: session.user.email,
  })
    .setProtectedHeader({ alg: "HS256" })
    .setIssuedAt()
    .setExpirationTime("7d")
    .sign(SECRET)

  return Response.json({ token: jwt })
}
