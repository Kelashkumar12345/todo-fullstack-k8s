# Tasks: Backend Todo API

**Input**: Design documents from `/specs/002-backend-todo-api/`
**Prerequisites**: plan.md, spec.md, data-model.md, contracts/openapi.yaml, research.md, quickstart.md

**Tests**: Included (requested in plan.md Phase 9)

**Organization**: Tasks grouped by user story to enable independent implementation and testing.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2, US3, US4)
- Exact file paths included in all descriptions

## Path Conventions

- **Backend**: `backend/` directory structure per plan.md
- **Tests**: `tests/backend/` directory

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [x] T001 Create backend directory structure: `backend/`, `backend/routes/`, `tests/backend/`
- [x] T002 Create requirements.txt with all dependencies in `backend/requirements.txt`
- [x] T003 [P] Create .env.example with placeholder variables in `backend/.env.example`
- [x] T004 [P] Create .env with actual secrets in `backend/.env` (gitignored)

**Checkpoint**: Project structure ready, dependencies installable

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**CRITICAL**: No user story work can begin until this phase is complete

- [x] T005 Create FastAPI app with CORS middleware in `backend/main.py`
- [x] T006 [P] Create async database connection module in `backend/db.py`
- [x] T007 [P] Create Task SQLModel in `backend/models.py`
- [x] T008 [P] Create Pydantic request/response schemas in `backend/schemas.py`
- [x] T009 Add lifespan context manager for DB table creation in `backend/main.py`
- [x] T010 Create JWT verification dependency (get_current_user) in `backend/dependencies.py`
- [x] T011 Add user isolation verification (verify_user_access) in `backend/dependencies.py`
- [x] T012 Create routes package init in `backend/routes/__init__.py`
- [x] T013 Add health check endpoint (/health) in `backend/main.py`
- [x] T014 Add readiness check endpoint (/ready) in `backend/main.py`

**Checkpoint**: Foundation ready - FastAPI app runs, connects to DB, JWT verification works

---

## Phase 3: User Story 1 - Authenticated Task Management (Priority: P1)

**Goal**: Enable authenticated users to create, read, update, and delete their own tasks

**Independent Test**: Create a task, retrieve it, update it, delete it - full CRUD cycle with valid JWT

### Tests for User Story 1

- [x] T015 [P] [US1] Create pytest conftest with fixtures in `tests/backend/conftest.py`
- [x] T016 [P] [US1] Create CRUD integration tests in `tests/backend/test_tasks.py`

### Implementation for User Story 1

- [x] T017 [US1] Create tasks router with GET list endpoint in `backend/routes/tasks.py`
- [x] T018 [US1] Implement POST create task endpoint in `backend/routes/tasks.py`
- [x] T019 [US1] Implement GET single task endpoint in `backend/routes/tasks.py`
- [x] T020 [US1] Implement PUT update task endpoint in `backend/routes/tasks.py`
- [x] T021 [US1] Implement DELETE task endpoint in `backend/routes/tasks.py`
- [x] T022 [US1] Register tasks router in main app in `backend/main.py`
- [x] T023 [US1] Add task ownership verification to all endpoints in `backend/routes/tasks.py`

**Checkpoint**: Full CRUD operations work for authenticated users. MVP complete.

---

## Phase 4: User Story 2 - Task Completion Toggle (Priority: P2)

**Goal**: Allow users to mark tasks as complete or incomplete

**Independent Test**: Create task, toggle complete (verify true), toggle again (verify false)

### Tests for User Story 2

- [x] T024 [P] [US2] Add toggle complete test cases in `tests/backend/test_tasks.py`

### Implementation for User Story 2

- [x] T025 [US2] Implement PATCH toggle complete endpoint in `backend/routes/tasks.py`

**Checkpoint**: Tasks can be marked complete/incomplete. US1 + US2 functional.

---

## Phase 5: User Story 3 - Filtered Task Retrieval (Priority: P3)

**Goal**: Enable filtering tasks by status and sorting by field

**Independent Test**: Create multiple tasks with different statuses, filter by pending/completed, sort by title/created

### Tests for User Story 3

- [x] T026 [P] [US3] Add filter and sort test cases in `tests/backend/test_tasks.py`

### Implementation for User Story 3

- [x] T027 [US3] Add status filter query param (all/pending/completed) to GET list in `backend/routes/tasks.py`
- [x] T028 [US3] Add sort query param (created/title) to GET list in `backend/routes/tasks.py`

**Checkpoint**: Tasks can be filtered and sorted. US1 + US2 + US3 functional.

---

## Phase 6: User Story 4 - User Isolation Security (Priority: P1)

**Goal**: Ensure users cannot access other users' tasks

**Independent Test**: User A creates task, User B attempts access via URL manipulation - verify 403/404

### Tests for User Story 4

- [x] T029 [P] [US4] Create auth verification tests in `tests/backend/test_auth.py`
- [x] T030 [P] [US4] Create user isolation tests in `tests/backend/test_isolation.py`

### Implementation for User Story 4

- [x] T031 [US4] Ensure URL user_id matches token user_id (already in T011, verify coverage)
- [x] T032 [US4] Ensure task.user_id matches current_user in all operations (defense-in-depth)
- [x] T033 [US4] Return 404 (not 403) for wrong-user task access to prevent enumeration

**Checkpoint**: Security verification complete. Cross-user access blocked at URL and task levels.

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Error handling, validation, and final hardening

- [x] T034 [P] Add global exception handlers (422, 500) in `backend/main.py`
- [x] T035 [P] Add logging configuration in `backend/main.py`
- [x] T036 Verify CORS configuration allows frontend origin in `backend/main.py`
- [x] T037 [P] Add validation error test cases in `tests/backend/test_tasks.py`
- [x] T038 Run full test suite and verify all pass: `pytest tests/backend/ -v`
- [x] T039 Verify quickstart.md instructions work end-to-end

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Setup)**: No dependencies - start immediately
- **Phase 2 (Foundational)**: Depends on Phase 1 - BLOCKS all user stories
- **Phase 3-6 (User Stories)**: All depend on Phase 2 completion
  - US1 and US4 are both P1 but US4 builds on US1 endpoints
  - US2 and US3 build on US1 endpoints
- **Phase 7 (Polish)**: Depends on all user stories complete

### User Story Dependencies

| Story | Priority | Depends On | Can Start After |
|-------|----------|------------|-----------------|
| US1 | P1 | Foundational | Phase 2 complete |
| US4 | P1 | US1 endpoints | T022 (router registered) |
| US2 | P2 | US1 endpoints | T022 (router registered) |
| US3 | P3 | US1 endpoints | T022 (router registered) |

### Recommended Execution Order

1. Phase 1: T001 → T002 → T003, T004 (parallel)
2. Phase 2: T005 → T006, T007, T008 (parallel) → T009 → T010 → T011 → T012 → T013, T014 (parallel)
3. Phase 3 (US1): T015, T016 (parallel) → T017 → T018 → T019 → T020 → T021 → T022 → T023
4. Phase 4 (US2): T024 → T025
5. Phase 5 (US3): T026 → T027 → T028
6. Phase 6 (US4): T029, T030 (parallel) → T031 → T032 → T033
7. Phase 7: T034, T035, T036, T037 (parallel) → T038 → T039

---

## Implementation Status

| Phase | Tasks | Completed | Status |
|-------|-------|-----------|--------|
| 1. Setup | 4 | 4 | COMPLETE |
| 2. Foundational | 10 | 10 | COMPLETE |
| 3. US1 (CRUD) | 9 | 9 | COMPLETE |
| 4. US2 (Toggle) | 2 | 2 | COMPLETE |
| 5. US3 (Filter) | 3 | 3 | COMPLETE |
| 6. US4 (Security) | 5 | 5 | COMPLETE |
| 7. Polish | 6 | 6 | COMPLETE |
| **Total** | **39** | **39** | **100%** |

---

## Notes

- All [P] tasks can run in parallel (different files, no dependencies)
- Each user story is independently testable after completion
- US1 is the MVP - stop there for minimum viable product
- US4 (security) should be done immediately after US1 in production
- Commit after each task or logical group
- Run tests after each phase checkpoint
