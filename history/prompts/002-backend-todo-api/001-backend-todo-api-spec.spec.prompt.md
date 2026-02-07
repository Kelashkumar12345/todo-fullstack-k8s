---
id: 001
title: Backend Todo API Specification
stage: spec
date: 2026-02-02
surface: agent
model: claude-opus-4-5-20251101
feature: 002-backend-todo-api
branch: 002-backend-todo-api
user: DEewan Kelash Kumar
command: /sp.specify
labels: ["backend", "fastapi", "jwt", "todo-api", "neon-postgresql"]
links:
  spec: specs/002-backend-todo-api/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/002-backend-todo-api/spec.md
  - specs/002-backend-todo-api/checklists/requirements.md
tests:
  - null
---

## Prompt

/sp.specify

1. Core Requirements
   - Multi-user Todo app: Each user sees/modifies ONLY their own tasks (enforce via JWT user_id).
   - Persistent Neon PostgreSQL storage.
   - REST API endpoints under /api/{user_id}/tasks... (exact match from spec).
   - Authentication: Verify JWT issued by Better Auth (frontend handles signup/signin).
   - JWT: Use python-jose for verification. Preferred: Fetch JWKS from frontend's /api/auth/jwks (Better Auth JWT plugin exposes it). Fallback: Verify with shared secret BETTER_AUTH_SECRET if JWKS not used.
   - Payload: Assume 'sub' claim = user.id (str); default payload includes entire user object.
   - User isolation: Decode token → get user_id from 'sub' → match URL {user_id} == token user_id else 403; always filter queries by token user_id.

2. Environment & Secrets (Use exactly these)
   - DATABASE_URL = postgresql://neondb_owner:npg_qoOfdZh0bWP1@ep-frosty-base-a1wyhng1-pooler.ap-southeast-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require
   - BETTER_AUTH_SECRET = 1RtjgYz5V0YGDkLZWRSGgv1Kk9CZVeQD (fallback for HMAC verification if no JWKS)
   - Load via python-dotenv in main.py
   - Frontend URL for CORS: http://localhost:3000

3. Tech Stack (Locked)
   - FastAPI
   - SQLModel (ORM + Pydantic)
   - python-jose[cryptography] for JWT
   - sqlalchemy[asyncio] for async engine
   - uvicorn
   - python-dotenv
   - Async DB connection with create_async_engine + async_sessionmaker
   - CORS middleware: allow origin http://localhost:3000, credentials=True

4. Database Schema (Exact)
   - tasks table with id, user_id, title, description, completed, created_at, updated_at
   - Indexes: user_id, completed
   - Create tables on startup

5. API Endpoints (Implement ALL)
   - GET/POST /api/{user_id}/tasks
   - GET/PUT/DELETE /api/{user_id}/tasks/{id}
   - PATCH /api/{user_id}/tasks/{id}/complete

6. JWT Verification
   - Try JWKS first, fallback to HMAC with shared secret
   - Extract user_id from 'sub' claim

7. File Structure
   backend/main.py, db.py, models.py, dependencies.py, routes/tasks.py, schemas.py, .env.example, requirements.txt

## Response snapshot

Created complete feature specification for Backend Todo API with:
- 4 user stories covering CRUD, completion toggle, filtering, and security
- 12 functional requirements with clear acceptance criteria
- 8 success criteria (measurable, technology-agnostic)
- Edge cases documented
- Assumptions, constraints, and non-goals defined
- Requirements checklist passed all validation items

## Outcome

- Impact: Created foundational specification for backend implementation
- Tests: N/A (spec phase)
- Files: spec.md, checklists/requirements.md created
- Next prompts: /sp.plan to create implementation architecture
- Reflection: Comprehensive spec captures all user requirements with security-first approach

## Evaluation notes (flywheel)

- Failure modes observed: None - specification complete
- Graders run and results (PASS/FAIL): Requirements checklist PASS (all items checked)
- Prompt variant (if applicable): N/A
- Next experiment: Proceed to planning phase
