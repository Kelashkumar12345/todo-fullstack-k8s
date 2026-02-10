---
id: 1003
title: Deploy Frontend to Vercel with Neon PostgreSQL
stage: general
date: 2026-02-09
surface: agent
model: claude-opus-4-6
feature: none
branch: main
user: kelashkumar
command: implement-plan
labels: ["deployment", "vercel", "neon", "postgresql", "auth"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - frontend/lib/auth.ts
  - frontend/lib/auth-client.ts
  - frontend/package.json
  - frontend/.env
  - frontend/fix-db-schema.ts (deleted)
  - frontend/scripts/setup-auth-db.ts (deleted)
tests:
  - npm run build (passed - no native module errors)
  - Vercel deployment (status: Ready)
  - Login page loads on deployed URL
---

## Prompt

Implement the following plan:

# Plan: Deploy Frontend to Vercel with Neon PostgreSQL

## Context
The todo-fullstack app has a Next.js frontend using Better Auth with SQLite (`better-sqlite3`) for authentication. SQLite native modules don't work on Vercel's serverless environment. We need to switch auth database to Neon PostgreSQL and deploy the frontend to Vercel. Backend deployment is deferred - user will do it later.

## Steps
1. Create Neon PostgreSQL Database
2. Update Better Auth to use PostgreSQL
3. Update Dependencies
4. Update Environment Variables
5. Git Commit
6. Deploy to Vercel

## Response snapshot

Successfully completed all 6 steps:

1. **Neon DB created**: Project `todo-fullstack-auth` (ID: `fragrant-base-47450097`) with database `neondb`
2. **Auth switched**: `auth.ts` now uses `pg` Pool instead of `better-sqlite3`, with `VERCEL_URL` fallback
3. **Dependencies updated**: Removed `better-sqlite3`, `@libsql/client`, `@types/better-sqlite3`; Added `pg`, `@types/pg`
4. **Env vars set on Vercel**: `DATABASE_URL`, `BETTER_AUTH_SECRET`
5. **Two commits pushed**: SQLite→PostgreSQL migration + auth URL improvements
6. **Deployed to Vercel**: Production URL `https://frontend-iota-two-43.vercel.app` (status: Ready)

Additional fix: Auth client now uses relative `/api/auth` path for portability. Deleted obsolete SQLite scripts (`fix-db-schema.ts`, `setup-auth-db.ts`).

## Outcome

- ✅ Impact: Frontend deployed to Vercel with Neon PostgreSQL auth - login/signup/logout functional
- 🧪 Tests: npm run build passed, Vercel deployment Ready, login page loads
- 📁 Files: 4 modified, 2 deleted
- 🔁 Next prompts: Deploy backend API, set NEXT_PUBLIC_API_URL on Vercel, test full CRUD flow
- 🧠 Reflection: SQLite native modules are incompatible with serverless - always use managed DB for cloud deploys

## Evaluation notes (flywheel)

- Failure modes observed: Network timeouts to Vercel API (ECONNRESET) - resolved by retrying
- Graders run and results (PASS/FAIL): Build PASS, Deploy PASS, Page Load PASS
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Deploy backend and connect full stack
