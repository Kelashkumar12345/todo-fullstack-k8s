---
id: 001
title: Phase 2 Constitution Creation
stage: constitution
date: 2026-01-30
surface: agent
model: claude-opus-4-5-20251101
feature: none
branch: main
user: DEewan Kelash Kumar
command: /sp.constitution
labels: ["constitution", "phase2", "setup", "governance"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .specify/memory/constitution.md
tests:
  - N/A
---

## Prompt

/sp.constitution

PROJECT CONSTITUTION – PHASE 2 RULES (MUST FOLLOW ALWAYS)

1. Core Objective
   - Convert Phase 1 console Todo app → modern multi-user web app
   - Persistent storage in Neon Serverless PostgreSQL
   - Multi-user: Each user ONLY sees/modifies THEIR OWN tasks
   - Features: Full Task CRUD + toggle complete
   - Authentication: Better Auth (frontend) + JWT for backend verification
   - Monorepo: hackathon-todo/ with frontend/ (Next.js 16+ App Router) + backend/ (FastAPI + SQLModel)

2. Absolute Rules – Never Violate
   - ALWAYS reference specs using exact format: @specs/features/task-crud.md , @specs/api/rest-endpoints.md , etc.
   - Before ANY code generation: Read + summarize relevant specs first in your thinking.
   - User isolation 100% enforced: Backend MUST filter EVERY query/operation by authenticated user_id from JWT
   - No cross-user data access allowed – EVER (security violation = immediate rejection)
   - All API endpoints REQUIRE valid JWT → 401 Unauthorized if missing/invalid
   - JWT shared secret: BETTER_AUTH_SECRET env var (same in frontend & backend)
   - Use PyJWT or python-jose in FastAPI for verification (no external session DB calls for auth)
   - Frontend: Attach Authorization: Bearer <token> to EVERY backend API call via /lib/api.ts
   - Database: SQLModel models, user_id: str foreign key to users.id (Better Auth manages users table)
   - No inline styles – only Tailwind CSS classes
   - Server components default in Next.js; client components ONLY when needed (use 'use client')
   - Error handling: FastAPI → HTTPException; Frontend → proper toast/error UI

3. Tech Stack & Conventions (Locked)
   Frontend: Next.js 16+ App Router + TypeScript + Tailwind, Better Auth with JWT plugin, API client /lib/api.ts
   Backend: FastAPI + SQLModel + Neon PostgreSQL, get_current_user dependency, Task model with user_id

4. API Endpoints (Locked)
   GET/POST/PUT/DELETE /api/{user_id}/tasks, PATCH /api/{user_id}/tasks/{id}/complete

5. Response Style & Workflow
   Think step-by-step, reference specs, output summary → plan → code blocks with paths

6. Security & Quality Gates
   JWT verification, no hardcoded secrets, input validation, no SQL injection, responsive UI

## Response snapshot

Created `.specify/memory/constitution.md` v1.0.0 with:
- 6 Core Principles: User Isolation, JWT Auth, Tech Stack, API Contracts, Security Gates, Code Quality
- Absolute Rules section (6 non-negotiable rules)
- Development Workflow section with response format and project structure
- Governance section with amendment process and compliance requirements
- Sync Impact Report embedded as HTML comment
- All placeholders filled, no TODOs remaining

## Outcome

- Impact: Initial constitution ratified for Phase 2 development
- Tests: N/A (governance document)
- Files: 1 created (.specify/memory/constitution.md)
- Next prompts: Implement backend project structure, setup JWT verification, create Task model
- Reflection: Constitution provides clear guardrails for multi-user isolation and security

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): N/A
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): N/A
