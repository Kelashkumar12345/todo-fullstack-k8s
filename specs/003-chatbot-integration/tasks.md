# Tasks: AI Chatbot Integration

**Input**: Design documents from `/specs/003-chatbot-integration/`
**Prerequisites**: plan.md (required), spec.md (required), research.md, data-model.md, contracts/
**Tests**: Manual verification only (no automated test suite requested)

**Organization**: Tasks are grouped into foundational backend phases (shared across all stories) followed by user-story-specific frontend phases. Backend tools are tagged with their target user story but live in shared infrastructure because the Agent requires all tools before the chat endpoint can serve any story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files or independent sections, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Backend**: `backend/` (FastAPI + SQLModel + openai-agents)
- **Frontend**: `frontend/` (Next.js 16 + shadcn/ui + Tailwind)

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Install new dependencies and configure environment variables. No code changes to existing logic.

- [X] T001 Add `openai-agents` to `backend/requirements.txt` and install
  - **File**: `backend/requirements.txt`
  - **Action**: Append `openai-agents` to requirements file
  - **Depends on**: none
  - **Complexity**: S
  - **Verify**: `pip install -r backend/requirements.txt` succeeds; `python -c "from agents import Agent, Runner, function_tool"` succeeds

- [X] T002 [P] Add `OPENAI_API_KEY` to backend environment
  - **File**: `backend/.env` (gitignored)
  - **Action**: Add `OPENAI_API_KEY=sk-...` entry; verify python-dotenv loads it
  - **Depends on**: none
  - **Complexity**: S
  - **Verify**: `python -c "import os; from dotenv import load_dotenv; load_dotenv(); assert os.getenv('OPENAI_API_KEY')"` succeeds

---

## Phase 2: Foundational — Database & Tool Layer

**Purpose**: Core backend infrastructure that ALL user stories depend on. Adds DB models, tool context, all 6 agent tools, agent configuration, chat endpoint, and router registration.

**CRITICAL**: No frontend or user story work can begin until this phase is complete through T013.

### Database Models

- [X] T003 Add Conversation and Message models to `backend/models.py`
  - **File**: `backend/models.py`
  - **Action**: Add `Conversation` (id, user_id, created_at, updated_at) and `Message` (id, conversation_id, role, content, created_at) SQLModel table classes following existing Task model pattern. Add user_id index on Conversation, conversation_id FK + index on Message. Existing `create_db_and_tables()` auto-creates tables on startup.
  - **Depends on**: none
  - **Complexity**: S
  - **Verify**: Start backend; check DB: `SELECT * FROM conversations LIMIT 1;` and `SELECT * FROM messages LIMIT 1;` succeed
  - **Ref**: data-model.md, plan.md Task 3

### Tool Context & Tools

- [X] T004 Create ChatContext dataclass in `backend/tools.py`
  - **File**: `backend/tools.py` (new)
  - **Action**: Create file with `ChatContext` dataclass containing `user_id: str` and `db_session: AsyncSession`. Import `RunContextWrapper` and `function_tool` from `agents`. This file will hold all 6 tool definitions.
  - **Depends on**: T003
  - **Complexity**: S
  - **Verify**: `python -c "from tools import ChatContext"` succeeds (from backend dir)
  - **Ref**: research.md R4, plan.md Task 4

- [X] T005 [P] [US1] Implement `add_task` function_tool in `backend/tools.py`
  - **File**: `backend/tools.py`
  - **Action**: `@function_tool async def add_task(ctx: RunContextWrapper[ChatContext], title: str, description: str | None = None) -> str`. Creates Task record scoped to `ctx.context.user_id`. Returns JSON string `{"task_id": int, "status": "created", "title": str}`.
  - **Depends on**: T004
  - **Complexity**: S
  - **Verify**: Call with mock context; verify Task inserted in DB
  - **Ref**: contracts/tools-api.md add_task, plan.md Task 5

- [X] T006 [P] [US2] Implement `list_tasks` function_tool in `backend/tools.py`
  - **File**: `backend/tools.py`
  - **Action**: `@function_tool async def list_tasks(ctx, status: str | None = None) -> str`. Queries Tasks by user_id with optional filter ("all", "pending", "completed"). Returns max 10 tasks as JSON array. If more exist, appends "(X more tasks. Ask to filter or see more.)".
  - **Depends on**: T004
  - **Complexity**: M
  - **Verify**: Create 15 tasks; call list_tasks; verify 10 returned with "5 more" note
  - **Ref**: contracts/tools-api.md list_tasks, FR-002, plan.md Task 6

- [X] T007 [P] [US3] Implement `complete_task`, `delete_task`, `update_task` tools in `backend/tools.py`
  - **File**: `backend/tools.py`
  - **Action**: Three `@function_tool` definitions:
    - `complete_task(ctx, task_id: int)` — sets Task.completed=True, returns status
    - `delete_task(ctx, task_id: int)` — deletes Task by id + user_id, returns status
    - `update_task(ctx, task_id: int, title=None, description=None)` — updates fields, returns status
    All validate ownership via user_id; return "Task not found" if task doesn't exist or belongs to another user (Constitution VI).
  - **Depends on**: T004
  - **Complexity**: M
  - **Verify**: Create task as user A; try complete/delete/update as user B → "Task not found"; as user A → success
  - **Ref**: contracts/tools-api.md, plan.md Task 7

- [X] T008 [P] [US4] Implement `get_user_info` function_tool in `backend/tools.py`
  - **File**: `backend/tools.py`, references `backend/dependencies.py`
  - **Action**: `@function_tool async def get_user_info(ctx) -> str`. Queries Better Auth `user` table via existing asyncpg `_auth_pool` from dependencies.py. Returns `{"email": str, "name": str|null}`. Does NOT accept user_id as parameter — reads from context only (Constitution VI).
  - **Depends on**: T004
  - **Complexity**: S
  - **Verify**: Call get_user_info → returns correct email for authenticated user
  - **Ref**: contracts/tools-api.md get_user_info, research.md R7, plan.md Task 8

### Agent Configuration

- [X] T009 Create Agent configuration in `backend/agent.py`
  - **File**: `backend/agent.py` (new)
  - **Action**: Create `create_chat_agent()` function returning `Agent` with: name="Todo Assistant", system prompt for task management, all 6 tools from tools.py, model="gpt-4o". System prompt instructs: confirm actions, handle errors politely, cap task lists at 10, ask confirmation on destructive bulk operations (FR-012). Uses OPENAI_API_KEY from env (auto-loaded by SDK).
  - **Depends on**: T005, T006, T007, T008
  - **Complexity**: M
  - **Verify**: `python -c "from agent import create_chat_agent; a = create_chat_agent(); print(a.name)"` prints "Todo Assistant"
  - **Ref**: research.md R1/R2, plan.md Task 9

### Chat Endpoint & Routing

- [X] T010 Create chat request/response schemas in `backend/routes/chat.py`
  - **File**: `backend/routes/chat.py` (new)
  - **Action**: Define Pydantic models: `ChatRequest(message: str, conversation_id: int | None)` with message validation (1-2000 chars via `Field(min_length=1, max_length=2000)`), `ChatResponse(conversation_id: int, response: str, tool_calls: list)`.
  - **Depends on**: none
  - **Complexity**: S
  - **Verify**: Instantiate schemas; validation rejects empty and oversized messages
  - **Ref**: contracts/chat-api.md, plan.md Task 10

- [X] T011 Implement `POST /api/{user_id}/chat` endpoint in `backend/routes/chat.py`
  - **File**: `backend/routes/chat.py`
  - **Action**: Full chat endpoint flow:
    1. JWT auth via `get_current_user` dependency
    2. Validate user_id path param matches authenticated user (403 if not)
    3. Fetch or create Conversation scoped to user_id
    4. Load last 50 Messages ordered by created_at
    5. Store user's new Message
    6. Build message history list for agent
    7. Create ChatContext with user_id + fresh async session
    8. Run `await Runner.run(agent, input=messages, context=wrapper)`
    9. Extract `result.final_output` as response text
    10. Store assistant Message
    11. Return ChatResponse with conversation_id, response, tool_calls
    Error handling: try/except on agent execution → friendly fallback message (FR-011, Constitution VII).
  - **Depends on**: T003, T009, T010
  - **Complexity**: L
  - **Verify**: `curl -X POST localhost:8000/api/{user_id}/chat -H "Authorization: Bearer {token}" -d '{"message":"Hello"}'` returns 200 with response
  - **Ref**: contracts/chat-api.md POST endpoint, research.md R2/R3/R6, plan.md Task 11

- [X] T012 Add conversation history GET endpoints to `backend/routes/chat.py`
  - **File**: `backend/routes/chat.py`
  - **Action**: Two GET endpoints:
    - `GET /api/{user_id}/conversations` — returns most recent conversation or null
    - `GET /api/{user_id}/conversations/{conversation_id}/messages` — returns messages for a conversation
    Both require JWT auth, scope to user_id (Constitution VI). Supports US6 frontend history loading.
  - **Depends on**: T003, T011
  - **Complexity**: S
  - **Verify**: Create conversation via chat; GET conversation and verify messages returned
  - **Ref**: contracts/chat-api.md GET endpoints, plan.md Task 12

- [X] T013 Register chat router in `backend/main.py`
  - **File**: `backend/main.py`
  - **Action**: Import chat router from `backend/routes/chat.py` and add `app.include_router(chat_router)` following existing `tasks_router` pattern. No other changes to main.py.
  - **Depends on**: T011
  - **Complexity**: S
  - **Verify**: `curl localhost:8000/docs` shows chat endpoints in Swagger UI
  - **Ref**: plan.md Task 13

**Checkpoint**: Backend fully functional. All 6 user stories can be tested via curl. US1-US4 work through the chat endpoint, US6 via history endpoints.

---

## Phase 3: US1 — Add Task via Chat (Priority: P1) — MVP

**Goal**: Deliver the first end-to-end frontend flow: user clicks chat, types "Add task buy groceries", sees confirmation. This simultaneously enables US2-US4 since the ChatDialog sends arbitrary messages to the same endpoint.

**Independent Test**: Log in → open chat → type "Add task buy groceries" → task appears in task list and chat confirms creation.

### Implementation

- [X] T014 [P] [US1] Create ChatMessage component in `frontend/components/ChatMessage.tsx`
  - **File**: `frontend/components/ChatMessage.tsx` (new)
  - **Action**: Presentational component rendering a single chat bubble. Props: `role: "user" | "assistant"`, `content: string`, `timestamp?: string`. User messages align right (primary color); assistant messages align left (muted bg). Supports dark mode via Tailwind `dark:` classes.
  - **Depends on**: none
  - **Complexity**: S
  - **Verify**: Render in both light/dark mode; user/assistant messages styled differently
  - **Ref**: plan.md Task 14

- [X] T015 [US1] Add chat API methods to `frontend/lib/api.ts`
  - **File**: `frontend/lib/api.ts`
  - **Action**: Add three methods to existing `api` object:
    - `api.chat(userId, message, conversationId?)` → POST `/api/{userId}/chat`
    - `api.getConversation(userId)` → GET `/api/{userId}/conversations`
    - `api.getMessages(userId, conversationId)` → GET `/api/{userId}/conversations/{conversationId}/messages`
    All use existing `apiClient` with auto Bearer token. No new auth logic needed.
  - **Depends on**: T011, T012 (backend endpoints must exist)
  - **Complexity**: S
  - **Verify**: Call `api.chat(userId, "Hello")` from browser console; verify request with auth header
  - **Ref**: plan.md Task 15

- [X] T016 [US1] Create ChatDialog component in `frontend/components/ChatDialog.tsx`
  - **File**: `frontend/components/ChatDialog.tsx` (new)
  - **Action**: Main chat interface using shadcn/ui `Sheet` (slides from right, full-height). Contains: ScrollArea for message list, input field at bottom, send Button. State: `messages[]`, `isLoading`, `conversationId`. On open: calls `api.getConversation()` then `api.getMessages()` to load history (US6). On send: calls `api.chat()`, appends user message immediately (optimistic), shows loading spinner, appends assistant response. On mobile (<768px): Sheet takes full width. Supports dark mode.
  - **Depends on**: T014, T015
  - **Complexity**: L
  - **Verify**: Open Sheet → send "Hello" → see loading spinner → see response. Close/reopen → history preserved.
  - **Ref**: research.md R5, plan.md Task 16

**Checkpoint**: US1 fully testable. US2 ("Show my tasks"), US3 ("Mark task 1 done"), US4 ("What's my email?") also work because the ChatDialog sends messages to the agent which routes to the appropriate tool. US6 (persistence) works because ChatDialog loads history on open.

---

## Phase 4: US5 — Premium Chat UI Experience (Priority: P5)

**Goal**: Integrate the chat into the app's navigation with a floating icon, making it discoverable and polished.

**Independent Test**: Authenticated user sees chat icon in Navbar → click opens chat sheet → unauthenticated user sees no icon.

### Implementation

- [X] T017 [US5] Create ChatIcon component in `frontend/components/ChatIcon.tsx`
  - **File**: `frontend/components/ChatIcon.tsx` (new)
  - **Action**: Floating action button using shadcn/ui `Button` with lucide-react `MessageSquare` icon. Styled: `rounded-full shadow-lg hover:scale-105 transition-all`. Only renders when `session?.user` exists (auth check via `useSession`). Controls ChatDialog open state.
  - **Depends on**: T016
  - **Complexity**: S
  - **Verify**: Log in → see icon. Log out → icon disappears. Click → Sheet opens.
  - **Ref**: plan.md Task 17, FR-009

- [X] T018 [US5] Add ChatIcon to Navbar in `frontend/components/Navbar.tsx`
  - **File**: `frontend/components/Navbar.tsx`
  - **Action**: Import `ChatIcon` and add it next to `ThemeToggle` in the right-side nav area, before user dropdown. Only renders when authenticated (already gated in ChatIcon). Minimal 2-line change.
  - **Depends on**: T017
  - **Complexity**: S
  - **Verify**: Load app authenticated → chat icon visible in navbar → click opens chat
  - **Ref**: plan.md Task 18

**Checkpoint**: Full UI integration complete. All 6 user stories now have their complete frontend path.

---

## Phase 5: Polish & Error Handling

**Purpose**: Cross-cutting improvements that enhance all user stories: error resilience, input validation, and visual feedback for tool operations.

- [X] T019 [P] Add error handling and fallback messages across backend and frontend
  - **Files**: `backend/routes/chat.py`, `backend/tools.py`, `frontend/components/ChatDialog.tsx`
  - **Action**:
    - Backend `routes/chat.py`: Catch agent errors → return `{"response": "I'm having trouble right now. Please try again shortly.", "tool_calls": []}` with 200 status (displayed as chat message, not HTTP error)
    - Backend `tools.py`: Catch DB errors in each tool → return error string (not exception) so agent relays it
    - Frontend `ChatDialog.tsx`: Handle `api.chat()` failures → show toast + error message in chat
    - Frontend: 401 from chat → existing apiClient redirects to login
  - **Depends on**: T011, T016
  - **Complexity**: M
  - **Verify**: Stop backend → send message → see friendly error. Send invalid task ID → "Task not found" in chat.
  - **Ref**: FR-011, Constitution VII, plan.md Task 19

- [X] T020 [P] Add message input validation and UX polish to `frontend/components/ChatDialog.tsx`
  - **File**: `frontend/components/ChatDialog.tsx`, `backend/routes/chat.py`
  - **Action**: Frontend: 2000-char counter on input, disable send when empty/loading, auto-focus input on Sheet open, auto-scroll to bottom on new messages. Add subtle animations: message fade-in, typing indicator (three dots) while loading. Backend: `min_length=1` already in ChatRequest schema (T010).
  - **Depends on**: T016, T019
  - **Complexity**: S
  - **Verify**: Type >2000 chars → counter red, send disabled. Empty → send disabled. Messages animate in.
  - **Ref**: FR-015, plan.md Task 20

- [X] T021 [P] Add tool call result badges to `frontend/components/ChatMessage.tsx`
  - **File**: `frontend/components/ChatMessage.tsx`
  - **Action**: Detect tool call patterns in assistant messages (e.g., "created", "completed", "deleted", "updated") and show colored badges: green for created/completed, red for deleted, blue for updated. Provides visual feedback beyond text.
  - **Depends on**: T014, T019
  - **Complexity**: S
  - **Verify**: Add task via chat → green "Task Created" badge. Delete task → red "Task Deleted" badge.
  - **Ref**: FR-010, SC-001, plan.md Task 21

---

## Phase 6: Testing, Security & Deployment

**Purpose**: Validate all user stories end-to-end, verify security guarantees, and configure production environment.

- [X] T022 Manual end-to-end test suite covering all 6 user stories
  - **Files**: none (manual testing)
  - **Action**: Execute structured test plan:
    1. **US1**: "Add task buy groceries" → task in DB + task list
    2. **US2**: "Show my tasks" → lists tasks; "List completed" → filtered
    3. **US3**: "Mark task X done" / "Delete task X" / "Update task X title to Y"
    4. **US4**: "What's my email?" → correct email returned
    5. **US5**: Icon visible/hidden by auth state, dark mode, mobile responsive
    6. **US6**: Close + reopen chat → history preserved
    7. **Edge cases**: Long message, invalid task ID, expired token, AI error fallback
  - **Depends on**: T018, T019, T020, T021
  - **Complexity**: M
  - **Verify**: All 7 test groups pass with expected behavior
  - **Ref**: spec.md acceptance scenarios, plan.md Task 22

- [X] T023 [P] Security verification for auth and user isolation
  - **Files**: none (manual testing)
  - **Action**: Verify Constitution V (JWT auth) and VI (user isolation):
    1. Chat request without token → 401
    2. Chat with user A's token to user B's endpoint → 403
    3. User A completes/deletes user B's task → "Task not found"
    4. get_user_info returns only authenticated user's info
    5. OPENAI_API_KEY not exposed in any response or log
    6. No SQL injection via message content (SQLModel parameterized queries)
  - **Depends on**: T011, T007, T008
  - **Complexity**: S
  - **Verify**: All 6 security tests pass
  - **Ref**: Constitution V/VI, SC-003, plan.md Task 23

- [X] T024 Configure deployment environment variables
  - **Files**: none (deployment config)
  - **Action**:
    - Backend (Render/Railway): Add `OPENAI_API_KEY` to env vars
    - Frontend (Vercel): No new env vars needed
    - Verify CORS: `FRONTEND_URL` in cors_origins covers production URL
    - No new infra: existing Neon DB, tables auto-created on startup
  - **Depends on**: T022, T023
  - **Complexity**: S
  - **Verify**: Deploy to staging; smoke test: add task via chat, verify in tasks page
  - **Ref**: plan.md Task 24

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — start immediately
- **Foundational (Phase 2)**: Depends on Phase 1 — **BLOCKS all user stories**
- **US1 MVP (Phase 3)**: Depends on Phase 2 backend completion (T013)
- **US5 UI (Phase 4)**: Depends on Phase 3 (T016 ChatDialog)
- **Polish (Phase 5)**: Depends on Phase 3 + Phase 4
- **Testing (Phase 6)**: Depends on Phase 5

### Task Dependency Graph

```
T001 ──┐
T002 ──┤
       ├── T003 ──── T004 ──┬── T005 [P] ──┐
       │                    ├── T006 [P] ──┤
       │                    ├── T007 [P] ──┤
       │                    └── T008 [P] ──┤
       │                                   └── T009 ──┐
       │                                              │
       │   T010 ──────────────────────────────────────┤
       │                                              └── T011 ──┬── T012
       │                                                         └── T013
       │
       │   T014 [P] ──────────────────────┐
       │                                  ├── T016 ──── T017 ──── T018
       │   T015 (needs T011, T012) ───────┘
       │
       │   T019 [P] ──┐
       │   T020 [P] ──┤── T022
       │   T021 [P] ──┘    │
       │                    ├── T024
       │   T023 [P] ────────┘
```

### Parallel Opportunities

| Parallel Group | Tasks | Condition |
|----------------|-------|-----------|
| Setup | T001, T002 | No dependencies |
| Tool implementation | T005, T006, T007, T008 | After T004; different tool sections in same file |
| Frontend scaffold | T014 (ChatMessage) | After Phase 2; no backend dependency |
| Polish | T019, T020, T021 | After T016; different files |
| Testing | T022, T023 | After Phase 5; independent test scopes |

### User Story → Task Mapping

| Story | Backend Tasks | Frontend Tasks | Total |
|-------|--------------|----------------|-------|
| US1 — Add Task | T005, T011 | T014, T015, T016 | 5 |
| US2 — List Tasks | T006, T011 | T016 (shared) | 2 |
| US3 — Update/Complete/Delete | T007, T011 | T016 (shared) | 2 |
| US4 — User Info | T008, T011 | T016 (shared) | 2 |
| US5 — Premium UI | — | T017, T018, T021 | 3 |
| US6 — Persistence | T012 | T015, T016 (shared) | 2 |
| Shared infra | T001-T004, T009-T010, T013 | — | 7 |
| Cross-cutting | T019, T020 | T019, T020 | 2 |

---

## Implementation Strategy

### MVP First (US1 Only)

1. Complete Phase 1: Setup (T001-T002)
2. Complete Phase 2: Foundational backend (T003-T013)
3. Complete Phase 3: US1 frontend (T014-T016)
4. **STOP and VALIDATE**: Test "Add task buy groceries" end-to-end
5. US2-US4 already work (same endpoint, different tools)

### Incremental Delivery

1. Phase 1-2: Backend core → all tools callable via curl
2. Phase 3: ChatMessage + ChatDialog → US1-US4 testable in browser
3. Phase 4: ChatIcon + Navbar → polished discoverable UI
4. Phase 5: Error handling + validation + badges → production-ready
5. Phase 6: Full verification → deploy

### Critical Path

**Longest chain**: T001 → T003 → T004 → T005 → T009 → T011 → T013 → T015 → T016 → T017 → T018 → T022 → T024

**Estimated task count**: 24 tasks total (13 backend, 7 frontend, 4 testing/deployment)

---

## Notes

- [P] tasks = different files or independent sections, no blocking dependencies
- [USx] label maps task to specific user story for traceability
- All backend tools (T005-T008) can be implemented in parallel after T004
- Frontend T014 (ChatMessage) has no backend dependency — can start during Phase 2
- US2, US3, US4 have no separate frontend tasks because ChatDialog (T016) handles all message types via the agent
- Commit after each task or logical group
- Stop at any checkpoint to validate independently
