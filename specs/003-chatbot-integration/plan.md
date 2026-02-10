# Implementation Plan: AI Chatbot Integration

**Branch**: `003-chatbot-integration` | **Date**: 2026-02-09 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/003-chatbot-integration/spec.md`

## Summary

Integrate an AI-powered chatbot into the existing Phase 2 Todo
application. The chatbot uses the OpenAI Agents SDK with
`function_tool` decorators for task CRUD and user info queries.
Backend adds a stateless `POST /api/{user_id}/chat` endpoint with
JWT auth, Conversation/Message DB persistence, and 6 agent tools.
Frontend adds a floating chat icon in the Navbar that opens a
shadcn/ui Sheet with a custom chat interface.

## Technical Context

**Language/Version**: Python 3.11+ (backend), TypeScript 5 (frontend)
**Primary Dependencies**: FastAPI, SQLModel, openai-agents (backend); Next.js 16, shadcn/ui, lucide-react (frontend)
**Storage**: Neon PostgreSQL (async via asyncpg + SQLAlchemy)
**Testing**: Manual verification via curl + browser; Playwright for E2E
**Target Platform**: Linux server (backend), Vercel (frontend)
**Project Type**: Web application (monorepo: backend/ + frontend/)
**Performance Goals**: <10s task creation via chat (SC-001), <2s UI load (SC-004)
**Constraints**: Non-streaming responses, 2000 char message limit, 50 message history cap
**Scale/Scope**: <10k users, 6 user stories, 15 functional requirements

## Constitution Check

*GATE: Must pass before implementation.*

| Principle | Gate | Status |
|-----------|------|--------|
| I. No Breaking Changes | New files only; existing models/endpoints untouched | PASS |
| II. Stateless | DB-persisted history; no in-memory state | PASS |
| III. OpenAI Agents SDK | Using `openai-agents` with function_tool | PASS |
| IV. MCP Tools | function_tool serves as tool layer (see research R1) | PASS* |
| V. JWT Auth | Reuses `get_current_user` dependency | PASS |
| VI. User Isolation | All tools filter by user_id from context | PASS |
| VII. Error Handling | Agent-level friendly messages + HTTPException | PASS |
| VIII. No Hardcoded Secrets | OPENAI_API_KEY from .env | PASS |
| IX. Additive Schema | New Conversation + Message models only | PASS |
| X. ChatKit Frontend | Custom shadcn/ui chat (see research R5) | PASS* |
| XI. Smallest Diff | Minimal new files; reuses existing patterns | PASS |

*PASS* notes:
- **IV**: Uses `function_tool` instead of separate MCP server per
  research R1 — functionally equivalent, simpler integration.
- **X**: Custom chat UI instead of ChatKit per research R5 —
  better auth integration, no external dependency.

## Project Structure

### Documentation (this feature)

```text
specs/003-chatbot-integration/
├── plan.md              # This file
├── research.md          # Phase 0 research findings
├── data-model.md        # Entity definitions
├── quickstart.md        # Developer setup guide
├── contracts/
│   ├── chat-api.md      # HTTP endpoint contracts
│   └── tools-api.md     # Agent tool contracts
├── checklists/
│   └── requirements.md  # Spec quality checklist
└── tasks.md             # Phase 2 output (/sp.tasks)
```

### Source Code (Phase 3 additions)

```text
backend/
├── models.py            # MODIFY: Add Conversation + Message
├── agent.py             # NEW: Agent config + runner
├── tools.py             # NEW: 6 function_tool definitions
├── routes/chat.py       # NEW: Chat endpoint + schemas
├── main.py              # MODIFY: Include chat router
├── requirements.txt     # MODIFY: Add openai-agents

frontend/
├── components/
│   ├── ChatIcon.tsx      # NEW: Floating chat button
│   ├── ChatDialog.tsx    # NEW: Chat Sheet/Dialog
│   └── ChatMessage.tsx   # NEW: Message bubble component
├── components/Navbar.tsx # MODIFY: Add ChatIcon
├── lib/api.ts            # MODIFY: Add chat methods
```

**Structure Decision**: Web application (Option 2) — extends the
existing `backend/` + `frontend/` monorepo structure from Phase 2.

## Complexity Tracking

| Deviation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|--------------------------------------|
| function_tool instead of MCP SDK server | Direct in-process tool calls; no IPC overhead | MCP server requires subprocess management, adds deployment complexity |
| Custom chat UI instead of ChatKit | Reuses existing shadcn/ui + api.ts auth patterns | ChatKit requires external domain key config, doesn't use existing auth flow |

---

# Implementation Tasks

## Phase 1: Preparation & Setup

### 1. Add Backend Dependencies

**Description**: Add the `openai-agents` package to
`backend/requirements.txt`. This is the only new Python
dependency needed — it includes the OpenAI client, Agent,
Runner, and function_tool primitives. The existing asyncpg,
SQLModel, and FastAPI packages already cover DB and HTTP needs.

**Files**: `backend/requirements.txt`
**Key libraries**: openai-agents
**Depends on**: none
**Complexity**: S
**Verification**: `pip install -r backend/requirements.txt` succeeds
without errors; `python -c "from agents import Agent, Runner, function_tool"` succeeds.

---

### 2. Add OPENAI_API_KEY to Environment

**Description**: Add `OPENAI_API_KEY` to the backend `.env` file
(not committed to VCS). Verify it loads via `python-dotenv` which
is already configured in `backend/main.py`. This key authenticates
all OpenAI Agents SDK calls. The key MUST NOT be hardcoded
anywhere per Constitution VIII.

**Files**: `backend/.env` (gitignored)
**Key libraries**: python-dotenv (existing)
**Depends on**: none
**Complexity**: S
**Verification**: `python -c "import os; from dotenv import load_dotenv; load_dotenv(); assert os.getenv('OPENAI_API_KEY')"` succeeds.

---

## Phase 2: Database Schema Extension

### 3. Add Conversation and Message Models

**Description**: Extend `backend/models.py` with two new SQLModel
table classes: `Conversation` (id, user_id, created_at, updated_at)
and `Message` (id, conversation_id, role, content, created_at).
Both use `Optional[int]` PK with `default=None` matching the
existing Task model pattern. Add `user_id` index on Conversation
and `conversation_id` FK + index on Message. The existing
`create_db_and_tables()` in `db.py` already calls
`SQLModel.metadata.create_all` which will auto-create these tables
on startup — no migration script needed.

**Files**: `backend/models.py`
**Key libraries**: SQLModel, Field, datetime
**Depends on**: none
**Complexity**: S
**Verification**: Start backend; check DB for `conversations` and
`messages` tables: `SELECT * FROM conversations LIMIT 1;`

---

## Phase 3: MCP Tools Implementation

### 4. Create Tool Context Dataclass

**Description**: Create `backend/tools.py` with a `ChatContext`
dataclass containing `user_id: str` and `db_session: AsyncSession`.
This context is passed to every tool via `RunContextWrapper[ChatContext]`
from the OpenAI Agents SDK. Import `RunContextWrapper` and
`function_tool` from `agents`. This file will hold all 6 tool
definitions.

**Files**: `backend/tools.py` (new)
**Key libraries**: agents (RunContextWrapper, function_tool), dataclasses, sqlalchemy.ext.asyncio
**Depends on**: [3]
**Complexity**: S
**Verification**: `python -c "from backend.tools import ChatContext"` imports cleanly.

---

### 5. Implement add_task Tool

**Description**: Define `@function_tool async def add_task(ctx, title, description=None)`
in `tools.py`. Creates a new Task record scoped to `ctx.context.user_id`
using the existing Task model from `models.py`. Uses
`ctx.context.db_session` for the insert. Returns a JSON string with
`task_id`, `status: "created"`, and `title`. This tool enables
US1 ("Add task buy groceries" → task created).

**Files**: `backend/tools.py`
**Key libraries**: agents.function_tool, models.Task, SQLModel select
**Depends on**: [4]
**Complexity**: S
**Verification**: Unit test — call `add_task` with mock context,
verify Task inserted in DB.

---

### 6. Implement list_tasks Tool

**Description**: Define `@function_tool async def list_tasks(ctx, status=None)`
in `tools.py`. Queries Task records filtered by `user_id` and
optional status ("all", "pending", "completed"). Returns max 10
tasks as a JSON array. If more exist, appends a note with the
remaining count per FR-002. Enables US2 ("Show my tasks").

**Files**: `backend/tools.py`
**Key libraries**: agents.function_tool, sqlmodel.select, models.Task
**Depends on**: [4]
**Complexity**: M
**Verification**: Add 15 tasks for a user; call list_tasks; verify
only 10 returned with "5 more" note.

---

### 7. Implement complete_task, delete_task, update_task Tools

**Description**: Three tools in `tools.py`:
- `complete_task(ctx, task_id)`: Toggles Task.completed, updates
  updated_at. Returns status + title.
- `delete_task(ctx, task_id)`: Deletes Task by ID + user_id.
  Returns status + title.
- `update_task(ctx, task_id, title=None, description=None)`:
  Updates specified fields. Returns status + title.
All tools validate ownership (user_id match) and return "Task
not found" if the task doesn't exist or belongs to another user
(Constitution VI). Enables US3.

**Files**: `backend/tools.py`
**Key libraries**: agents.function_tool, sqlmodel.select, models.Task
**Depends on**: [4]
**Complexity**: M
**Verification**: Create task for user A; try complete/delete/update
as user B → "Task not found". As user A → success.

---

### 8. Implement get_user_info Tool

**Description**: Define `@function_tool async def get_user_info(ctx)`
in `tools.py`. Queries the Better Auth `user` table via the
existing asyncpg auth pool (imported from `dependencies.py`).
Returns `{"email": str, "name": str|null}` for the authenticated
user. Does NOT accept user_id as a parameter — it reads from
context to prevent info leaks (Constitution VI). Enables US4.

**Files**: `backend/tools.py`, references `backend/dependencies.py`
**Key libraries**: agents.function_tool, asyncpg (existing _auth_pool)
**Depends on**: [4]
**Complexity**: S
**Verification**: Call get_user_info → returns correct email for
the authenticated user.

---

## Phase 4: AI Agent Configuration

### 9. Create Agent Configuration

**Description**: Create `backend/agent.py` with a function
`create_chat_agent()` that returns an `Agent` instance configured
with: name="Todo Assistant", a system prompt for task management
and user info, all 6 tools from `tools.py`, and model "gpt-4o".
The system prompt instructs the agent to confirm actions, handle
errors politely, cap task lists at 10, and ask for confirmation
on destructive bulk operations (FR-012). Uses `OPENAI_API_KEY`
from environment (auto-loaded by the openai-agents SDK).

**Files**: `backend/agent.py` (new)
**Key libraries**: agents.Agent, agents.ModelSettings, tools.*
**Depends on**: [5, 6, 7, 8]
**Complexity**: M
**Verification**: `python -c "from backend.agent import create_chat_agent; a = create_chat_agent(); print(a.name)"` prints "Todo Assistant".

---

## Phase 5: Backend Chat Endpoint & Routing

### 10. Create Chat Request/Response Schemas

**Description**: At the top of `backend/routes/chat.py`, define
Pydantic models: `ChatRequest(message: str, conversation_id: int | None)`
with message length validation (1-2000 chars), and
`ChatResponse(conversation_id: int, response: str, tool_calls: list)`.
These enforce the API contract defined in `contracts/chat-api.md`.

**Files**: `backend/routes/chat.py` (new)
**Key libraries**: pydantic.BaseModel, pydantic.Field
**Depends on**: none
**Complexity**: S
**Verification**: Import and instantiate schemas; validation rejects
empty/oversized messages.

---

### 11. Implement Chat Endpoint

**Description**: Create `POST /api/{user_id}/chat` in
`backend/routes/chat.py`. Flow:
1. JWT auth via `get_current_user` dependency
2. Validate user_id path param matches authenticated user (403 if not)
3. Fetch or create Conversation (scope to user_id)
4. Load last 50 Messages ordered by created_at
5. Store user's new Message
6. Build message history list for the agent
7. Create ChatContext with user_id + fresh async session
8. Run `await Runner.run(agent, input=messages, context=ctx)`
9. Extract `result.final_output` as the response
10. Store assistant Message
11. Return ChatResponse with conversation_id, response, tool_calls

Error handling: Wrap agent execution in try/except; on failure
return a friendly error message per FR-011 and Constitution VII.

**Files**: `backend/routes/chat.py`
**Key libraries**: FastAPI.APIRouter, agents.Runner, models.*, tools.ChatContext, agent.create_chat_agent
**Depends on**: [3, 9, 10]
**Complexity**: L
**Verification**: `curl -X POST localhost:8000/api/{user_id}/chat -H "Authorization: Bearer {token}" -d '{"message":"Hello"}'` returns 200 with response.

---

### 12. Add Conversation History Endpoints

**Description**: Add two GET endpoints in `backend/routes/chat.py`:
- `GET /api/{user_id}/conversations` — returns the most recent
  conversation for the user (or null).
- `GET /api/{user_id}/conversations/{conversation_id}/messages` —
  returns messages for a specific conversation.
Both require JWT auth and scope to user_id. These support the
frontend loading previous conversations on chat open (US6).

**Files**: `backend/routes/chat.py`
**Key libraries**: FastAPI, SQLModel select, models.*
**Depends on**: [3, 11]
**Complexity**: S
**Verification**: Create a conversation with messages via chat;
GET the conversation and verify messages returned.

---

### 13. Register Chat Router in main.py

**Description**: Import the chat router from `backend/routes/chat.py`
and add `app.include_router(chat_router)` in `backend/main.py`,
following the same pattern as the existing `tasks_router`. This
makes all chat endpoints live under the FastAPI app. No other
changes to main.py.

**Files**: `backend/main.py`
**Key libraries**: FastAPI (existing)
**Depends on**: [11]
**Complexity**: S
**Verification**: `curl localhost:8000/api/docs` shows chat endpoints
in Swagger.

---

## Phase 6: Frontend Chat UI & Icon Integration

### 14. Create ChatMessage Component

**Description**: Create `frontend/components/ChatMessage.tsx` — a
presentational component that renders a single chat message bubble.
Props: `role: "user" | "assistant"`, `content: string`,
`timestamp?: string`. User messages align right with primary color;
assistant messages align left with muted background. Supports dark
mode via existing Tailwind dark: classes. Renders tool call results
as small badges (e.g., "Task Created") when detected in content.

**Files**: `frontend/components/ChatMessage.tsx` (new)
**Key libraries**: React, cn (existing util), Tailwind CSS
**Depends on**: none
**Complexity**: S
**Verification**: Render component in Storybook or test page; verify
styling in light/dark mode.

---

### 15. Add Chat API Methods to lib/api.ts

**Description**: Add three methods to the existing `api` object in
`frontend/lib/api.ts`:
- `api.chat(userId, message, conversationId?)` → POST to
  `/api/{userId}/chat`
- `api.getConversation(userId)` → GET latest conversation
- `api.getMessages(userId, conversationId)` → GET messages
All use the existing `apiClient` which auto-attaches Bearer token
and handles 401/403 errors. No new auth logic needed.

**Files**: `frontend/lib/api.ts`
**Key libraries**: existing apiClient, existing getAuthToken
**Depends on**: [11, 12]
**Complexity**: S
**Verification**: Call `api.chat(userId, "Hello")` from browser
console; verify request sent with auth header.

---

### 16. Create ChatDialog Component

**Description**: Create `frontend/components/ChatDialog.tsx` — the
main chat interface. Uses shadcn/ui `Sheet` (slides from right,
full-height). Contains: ScrollArea for message list, input field
at bottom, send button. State: `messages[]`, `isLoading`,
`conversationId`. On open: calls `api.getConversation()` then
`api.getMessages()` to load history (US6). On send: calls
`api.chat()`, appends user message immediately (optimistic),
shows loading spinner, appends assistant response on completion.
On mobile (<768px): Sheet takes full width. Supports dark mode.

**Files**: `frontend/components/ChatDialog.tsx` (new)
**Key libraries**: shadcn/ui Sheet, ScrollArea, Input, Button; lucide-react Send; api.chat
**Depends on**: [14, 15]
**Complexity**: L
**Verification**: Open Sheet; send "Hello"; see loading spinner;
see response appear. Close and reopen; see history preserved.

---

### 17. Create ChatIcon Component

**Description**: Create `frontend/components/ChatIcon.tsx` — a
floating action button that opens the ChatDialog. Uses shadcn/ui
`Button` with lucide-react `MessageSquare` icon. Styled:
`rounded-full shadow-lg hover:scale-105 transition-all`. Only
renders when `session?.user` exists (auth check via `useSession`).
Controls ChatDialog open state.

**Files**: `frontend/components/ChatIcon.tsx` (new)
**Key libraries**: shadcn/ui Button, lucide-react MessageSquare, useSession
**Depends on**: [16]
**Complexity**: S
**Verification**: Log in → see chat icon. Log out → icon disappears.
Click → Sheet opens.

---

### 18. Add ChatIcon to Navbar

**Description**: Import `ChatIcon` in `frontend/components/Navbar.tsx`
and add it next to the `ThemeToggle` in the right-side nav area,
before the user dropdown. Only renders when `session?.user` exists
(already gated in ChatIcon itself). This is a minimal 2-line change
to the existing Navbar component.

**Files**: `frontend/components/Navbar.tsx`
**Key libraries**: ChatIcon (new)
**Depends on**: [17]
**Complexity**: S
**Verification**: Load app while authenticated; see chat icon in
navbar; click opens chat.

---

## Phase 7: Full Connectivity, Error Handling & Polish

### 19. Add Error Handling & Fallback Messages

**Description**: Ensure the full error path works:
- Backend `routes/chat.py`: Catch agent errors → return
  `{"response": "I'm having trouble right now. Please try again shortly.", "tool_calls": []}`
  with 200 status (not 500, so the frontend displays it as a
  chat message).
- Backend `tools.py`: Catch DB errors in each tool → return
  error string (not exception) so the agent can relay it.
- Frontend `ChatDialog.tsx`: Handle `api.chat()` failures →
  show toast + error message in chat.
- Frontend: Handle 401 from chat → existing apiClient redirects
  to login.

**Files**: `backend/routes/chat.py`, `backend/tools.py`, `frontend/components/ChatDialog.tsx`
**Key libraries**: FastAPI HTTPException, sonner toast
**Depends on**: [11, 16]
**Complexity**: M
**Verification**: Stop backend → send chat message → see friendly
error. Send invalid task ID → see "Task not found" in chat.

---

### 20. Add Message Input Validation & UX Polish

**Description**: Frontend: Add 2000 character counter on input,
disable send button when empty or loading, auto-focus input on
Sheet open, auto-scroll to bottom on new messages. Backend:
Pydantic `max_length=2000` already enforced in ChatRequest;
add `min_length=1`. Add subtle animations: message fade-in,
typing indicator (three dots) while loading.

**Files**: `frontend/components/ChatDialog.tsx`, `backend/routes/chat.py`
**Key libraries**: shadcn/ui, Tailwind animate classes
**Depends on**: [16, 19]
**Complexity**: S
**Verification**: Type >2000 chars → counter shows red, send
disabled. Empty input → send disabled. Messages animate in.

---

### 21. Tool Call Result Display

**Description**: Enhance `ChatMessage.tsx` to detect and display
tool call results embedded in assistant messages. When the
response contains tool confirmation patterns (e.g., "created",
"completed", "deleted", "updated"), show a small colored badge
next to the message. Colors: green for created/completed, red
for deleted, blue for updated. This provides visual feedback
beyond just text (FR-010, SC-001).

**Files**: `frontend/components/ChatMessage.tsx`
**Key libraries**: shadcn/ui Badge (or custom Tailwind badge)
**Depends on**: [14, 19]
**Complexity**: S
**Verification**: Add task via chat → see green "Task Created"
badge. Delete task → red "Task Deleted" badge.

---

## Phase 8: Testing, Verification & Deployment

### 22. Manual End-to-End Test Suite

**Description**: Execute a structured manual test of all 6 user
stories and edge cases:
1. US1: "Add task buy groceries" → task in DB + list
2. US2: "Show my tasks" → lists tasks; "List completed" → filter
3. US3: "Mark task X done" / "Delete task X" / "Update task X"
4. US4: "What's my email?" → correct email
5. US5: Icon visible/hidden, dark mode, mobile responsive
6. US6: Close + reopen chat → history preserved
7. Edge: Long message, invalid task ID, expired token, AI error

**Files**: none (manual testing)
**Key libraries**: Browser, curl
**Depends on**: [18, 19, 20, 21]
**Complexity**: M
**Verification**: All scenarios pass with expected behavior.

---

### 23. Security Verification

**Description**: Verify all security requirements from Constitution
V and VI:
1. Send chat request without token → 401
2. Send chat request with user A's token to user B's endpoint → 403
3. User A tries to complete/delete user B's task → "Task not found"
4. get_user_info returns only the authenticated user's info
5. OPENAI_API_KEY not exposed in any response or log
6. No SQL injection via message content (SQLModel parameterized)

**Files**: none (manual testing)
**Key libraries**: curl, browser dev tools
**Depends on**: [11, 7, 8]
**Complexity**: S
**Verification**: All 6 security tests pass.

---

### 24. Deployment Configuration

**Description**: Document and configure deployment env vars:
- Backend (Render/Railway): Add `OPENAI_API_KEY` to env vars
- Frontend (Vercel): No new env vars needed (chat goes through
  backend API)
- Verify CORS: Ensure frontend production URL is in `cors_origins`
  (already handled by `FRONTEND_URL` env var)
- No new infra needed: Uses existing Neon DB, tables auto-created

**Files**: none (deployment config)
**Key libraries**: none
**Depends on**: [22, 23]
**Complexity**: S
**Verification**: Deploy to staging; run smoke test (add task via
chat, verify in tasks page).

---

# Critical Path Summary

**Must-do-first (blocking all else)**:
1. Task 1 → Backend deps
2. Task 2 → API key
3. Task 3 → DB models
4. Tasks 4-8 → All 6 tools
5. Task 9 → Agent config
6. Task 11 → Chat endpoint

**Suggested first 4 tasks to start immediately**:
1. **Task 1**: Add openai-agents to requirements.txt
2. **Task 2**: Add OPENAI_API_KEY to .env
3. **Task 3**: Add Conversation + Message models
4. **Task 4**: Create ChatContext + tools.py scaffold

**Parallel opportunities**:
- Tasks 5, 6, 7, 8 can run in parallel (different tools, same file)
- Tasks 14, 15 can start once backend endpoints exist
- Tasks 19, 20, 21 can run in parallel (different files)

---

# Final Notes & Recommendations

## Potential Pitfalls & Mitigations

| Risk | Mitigation |
|------|------------|
| OPENAI_API_KEY rate limits | Add try/except on Runner.run(); return fallback message on RateLimitError |
| Agent hallucination (wrong tool) | System prompt explicitly lists valid operations; temperature 0.7 |
| Large conversation history tokens | Hard cap at 50 messages; truncate oldest |
| Slow agent response (>10s) | Frontend shows loading spinner; backend has no timeout (agent SDK manages) |
| JWT token expiry during chat | Frontend apiClient handles 401 → redirect to login |

## Testing Sequence

1. **Backend unit**: Verify each tool with mock DB session
2. **Backend integration**: curl chat endpoint with real DB
3. **Frontend component**: Verify ChatDialog renders correctly
4. **E2E manual**: Full flow login → chat → tasks page
5. **Security**: Cross-user isolation, auth bypass attempts
6. **Deployment**: Staging smoke test

## Deployment Reminders

- Add `OPENAI_API_KEY` to Render/Railway env vars
- Verify `FRONTEND_URL` points to Vercel production URL for CORS
- Tables auto-created on startup — no migration needed
- Monitor OpenAI API usage to track costs
