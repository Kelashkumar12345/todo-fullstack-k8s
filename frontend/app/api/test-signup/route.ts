import { auth } from "@/lib/auth"
import { NextRequest, NextResponse } from "next/server"

export async function POST(request: NextRequest) {
  try {
    console.log("Test signup endpoint called")
    console.log("Auth secret:", process.env.BETTER_AUTH_SECRET ? "SET" : "NOT SET")
    console.log("Auth options:", JSON.stringify(auth.options, null, 2))

    const body = await request.json()
    console.log("Request body:", body)

    // Try to call the sign-up API directly
    const result = await auth.api.signUpEmail({
      body,
      headers: request.headers,
    })

    console.log("Sign-up result:", result)

    return NextResponse.json(result)
  } catch (error) {
    console.error("Error in test signup:", error)
    return NextResponse.json(
      { error: error instanceof Error ? error.message : "Unknown error" },
      { status: 500 }
    )
  }
}
