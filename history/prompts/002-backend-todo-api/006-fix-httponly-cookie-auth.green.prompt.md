---
id: 006
title: Fix httpOnly Cookie Auth Token Flow
stage: green
date: 2026-02-05
surface: agent
model: claude-opus-4-5-20251101
feature: 002-backend-todo-api
branch: 002-backend-todo-api
user: DEewan Kelash Kumar
command: manual
labels: ["auth", "cookie", "httponly", "better-auth", "bugfix"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - frontend/lib/api.ts
  - frontend/lib/auth.ts
  - frontend/app/api/session-token/route.ts
tests:
  - Manual browser test: signup, login, task CRUD verified via Playwright
---

## Prompt

is project ko run kro
ap run kro browser per or check kro

## Response snapshot

Identified and fixed a critical authentication bug preventing the app from working after login/signup.

**Root Cause**: Better Auth's `nextCookies()` plugin sets the `better-auth.session_token` cookie as `httpOnly`. The frontend API client (`lib/api.ts`) used `document.cookie` to read this token for the `Authorization: Bearer` header sent to the backend. Since `httpOnly` cookies are not accessible via JavaScript, the token was always `null`, causing all backend API calls to fail with 401 Unauthorized. The frontend's 401 handler then called `signOut()` and redirected to `/login`, creating a redirect loop.

**Fix Applied**:
1. Created `/api/session-token/route.ts` - a Next.js server-side API route that reads the httpOnly session cookie using Better Auth's `auth.api.getSession()` and returns the token.
2. Modified `getAuthToken()` in `lib/api.ts` to be async, fetching the token from this server-side route instead of reading cookies directly. Added 1-minute client-side caching to avoid repeated server calls.
3. Added `clearAuthTokenCache()` export called on 401/signout to invalidate the cached token.

**Verification**: Signup, task creation, task listing all working correctly via Playwright browser testing.

## Outcome

- Impact: Critical auth bug fixed - app now fully functional end-to-end
- Tests: Manual Playwright E2E test passed (signup -> tasks page -> create task -> verify stats)
- Files: 3 files modified/created (api.ts, auth.ts, session-token/route.ts)
- Next prompts: Consider adding automated E2E tests for auth flow
- Reflection: httpOnly cookies are the default in Better Auth with nextCookies() plugin; any architecture that needs client-side token access must use a server-side proxy pattern

## Evaluation notes (flywheel)

- Failure modes observed: Initial attempts to configure `advanced.cookies.session_token.attributes.httpOnly: false` did not work because nextCookies() plugin overrides cookie settings. Attempt to read `better-auth.session_data` cookie cache also failed.
- Graders run and results (PASS/FAIL): Manual E2E PASS
- Prompt variant (if applicable): null
- Next experiment (smallest change to try): Add automated Playwright test for full auth + CRUD flow
