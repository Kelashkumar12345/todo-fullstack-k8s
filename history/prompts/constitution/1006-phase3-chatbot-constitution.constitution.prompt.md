---
id: 1006
title: Phase 3 Chatbot Constitution
stage: constitution
date: 2026-02-09
surface: agent
model: claude-opus-4-6
feature: none
branch: main
user: DEewan Kelash Kumar
command: /sp.constitution
labels: ["constitution", "chatbot", "phase3", "openai-agents", "mcp"]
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

1. Project Overview & Integration Goals
   - Build on Phase 2 full-stack: Reuse /backend for FastAPI app, add chat endpoint and MCP server; /frontend for ChatKit UI integration; Neon DB for persistence.
   - Chatbot: Natural language interface for task CRUD (add, list, update, delete, complete), plus user info (e.g., logged-in email from DB).
   - Stateless architecture: No server state; persist conversations/messages in DB for scalability/resilience.
   - AI: Use OpenAI Agents SDK with OPENAI_API_KEY (env var) for agent/runner; parse NLP to call MCP tools.
   - Frontend: Integrate OpenAI ChatKit into existing Next.js (e.g., /app/chat/page.tsx or dialog in tasks page).
   - No breaking Phase 2: Reuse JWT auth (get_current_user dependency), Task model, endpoints.

2. Environment & Secrets (Locked – Add These)
   - Reuse from Phase 2: DATABASE_URL, BETTER_AUTH_SECRET.
   - New: OPENAI_API_KEY (for OpenAI Agents SDK and any embeddings if needed).
   - Frontend: NEXT_PUBLIC_OPENAI_DOMAIN_KEY (for ChatKit domain allowlist).
   - Load via python-dotenv in backend/main.py; process.env in frontend.

3. Tech Stack & Conventions (Locked)
   - Backend: FastAPI + SQLModel + OpenAI Agents SDK (with OPENAI_API_KEY) + Official MCP SDK.
   - AI Agent: Configure agent with tools, system prompt for Todo management + user info; use openai.ChatCompletion or Agents SDK runner.
   - MCP Server: Expose tools as stateless functions (DB-backed); integrate with agent via SDK.
   - Frontend: Next.js + OpenAI ChatKit (hosted or embedded); shadcn/ui for styling; Better Auth session for user_id/email.
   - DB: Extend schema with Conversation and Message models.
   - CORS: Allow frontend origins.

4. Authentication & Security Rules
   - All chat/MCP endpoints require JWT (reuse Phase 2 dependency).
   - User isolation: Tools/endpoints filter by token's user_id ('sub'); no cross-user access.
   - OpenAI API: Use OPENAI_API_KEY securely (env only, no hardcode).
   - Errors: Graceful handling; HTTPException for 401/403/404.

5. Database Schema Extension (Exact)
   - Conversation and Message SQLModel tables with FKs and indexes.

6. Chat API Endpoint
   - POST /api/{user_id}/chat: Auth with JWT; stateless fetch/store history; run agent; return response.

7. MCP Tools
   - add_task, list_tasks, complete_task, delete_task, update_task, get_user_info — all user-scoped.

8. AI Agent Behavior
   - OpenAI Agents SDK with system prompt; NLP mapping to tools.

9. Frontend Integration (ChatKit)
   - shadcn/ui, auth token, responsive, dark mode.

10. File Structure Updates
    - backend/agent.py, backend/mcp.py, backend/routes/chat.py, models.py extensions.
    - frontend/app/chat/page.tsx, frontend/components/Chatbot.tsx.

11. Output Format — Every Response
    - Thinking, referenced files, code blocks with full path.

## Response snapshot

Created constitution v1.0.0 at `.specify/memory/constitution.md` with 11 core principles covering: Phase 2 compatibility (I), stateless architecture (II), OpenAI Agents SDK (III), MCP tools (IV), JWT auth (V), user isolation (VI), error handling (VII), secrets management (VIII), DB schema extension (IX), ChatKit frontend (X), and smallest viable diff (XI). Includes environment table, tech stack matrix, schema spec, file structure, and governance rules. Sync Impact Report embedded as HTML comment. All templates verified compatible.

## Outcome

- Impact: Initial constitution ratified for Phase 3 chatbot integration
- Tests: N/A (governance document)
- Files: .specify/memory/constitution.md (created)
- Next prompts: /sp.specify (chatbot feature spec), /sp.plan (implementation plan)
- Reflection: All 11 user-provided sections mapped to declarative, testable principles with MUST/MUST NOT language

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): Manual validation PASS — no unresolved placeholders, dates ISO format, principles declarative
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): N/A
