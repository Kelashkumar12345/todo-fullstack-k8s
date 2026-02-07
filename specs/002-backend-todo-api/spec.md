# Feature Specification: Backend Todo API

**Feature Branch**: `002-backend-todo-api`
**Created**: 2026-02-02
**Status**: Draft
**Input**: User description: "Multi-user Todo app backend with FastAPI, JWT auth, Neon PostgreSQL - REST API with user isolation, Better Auth JWT verification, async database operations"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Authenticated Task Management (Priority: P1)

As an authenticated user, I want to create, read, update, and delete my own tasks so that I can manage my personal todo list securely.

**Why this priority**: Core functionality - without CRUD operations, the application has no value. This is the fundamental feature that everything else depends on.

**Independent Test**: Can be fully tested by authenticating a user, creating a task, retrieving it, updating it, and deleting it - delivers complete task management value.

**Acceptance Scenarios**:

1. **Given** an authenticated user with valid JWT, **When** they create a task with title "Buy groceries", **Then** the task is persisted with their user_id and returned with id and timestamps
2. **Given** an authenticated user with 3 existing tasks, **When** they request their task list, **Then** only their 3 tasks are returned (not other users' tasks)
3. **Given** an authenticated user with an existing task, **When** they update the task title, **Then** the task is updated and updated_at timestamp changes
4. **Given** an authenticated user with an existing task, **When** they delete the task, **Then** the task is removed and no longer retrievable

---

### User Story 2 - Task Completion Toggle (Priority: P2)

As a user, I want to mark tasks as complete or incomplete so that I can track my progress on my todo list.

**Why this priority**: Task completion tracking is essential for a todo app to be useful, but depends on basic CRUD being functional first.

**Independent Test**: Can be tested by creating a task, toggling its completion status, and verifying the status changed.

**Acceptance Scenarios**:

1. **Given** an authenticated user with a pending task, **When** they toggle the task complete, **Then** the task's completed field becomes true
2. **Given** an authenticated user with a completed task, **When** they toggle the task incomplete, **Then** the task's completed field becomes false

---

### User Story 3 - Filtered Task Retrieval (Priority: P3)

As a user, I want to filter my tasks by status and sort them so that I can focus on what needs attention.

**Why this priority**: Filtering and sorting enhance usability but are not required for basic functionality.

**Independent Test**: Can be tested by creating multiple tasks with different statuses, then filtering/sorting and verifying correct results.

**Acceptance Scenarios**:

1. **Given** an authenticated user with both pending and completed tasks, **When** they filter by status=pending, **Then** only pending tasks are returned
2. **Given** an authenticated user with both pending and completed tasks, **When** they filter by status=completed, **Then** only completed tasks are returned
3. **Given** an authenticated user with multiple tasks, **When** they sort by title, **Then** tasks are returned in alphabetical order by title
4. **Given** an authenticated user with multiple tasks, **When** they sort by created, **Then** tasks are returned ordered by creation date

---

### User Story 4 - User Isolation Security (Priority: P1)

As a user, I want assurance that my tasks are private and cannot be accessed by other users.

**Why this priority**: Security is critical - users must trust that their data is protected. This is a P1 alongside basic CRUD.

**Independent Test**: Can be tested by attempting to access another user's task via URL manipulation and verifying 403 response.

**Acceptance Scenarios**:

1. **Given** User A has a task with id=5, **When** User B (different user_id) tries to access /api/{user_a_id}/tasks/5, **Then** a 403 Forbidden error is returned
2. **Given** User A's JWT token, **When** a request is made to /api/{user_b_id}/tasks, **Then** a 403 Forbidden error is returned
3. **Given** an expired or invalid JWT, **When** any API request is made, **Then** a 401 Unauthorized error is returned

---

### Edge Cases

- What happens when a user tries to create a task with empty title? → 422 Validation Error with message
- What happens when a user tries to access a non-existent task? → 404 Not Found
- What happens when the JWT token is missing from request? → 401 Unauthorized
- What happens when title exceeds 200 characters? → 422 Validation Error
- What happens when description exceeds 1000 characters? → 422 Validation Error
- What happens when database connection fails? → 500 Internal Server Error with appropriate message

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST verify JWT tokens from Better Auth using JWKS endpoint (primary) or shared secret (fallback)
- **FR-002**: System MUST extract user_id from JWT 'sub' claim and use it for all data isolation
- **FR-003**: System MUST reject requests where URL {user_id} does not match token user_id with 403 Forbidden
- **FR-004**: System MUST support creating tasks with required title (1-200 chars) and optional description (max 1000 chars)
- **FR-005**: System MUST persist all task data to Neon PostgreSQL with proper timestamps
- **FR-006**: System MUST return 401 Unauthorized for missing, expired, or invalid JWT tokens
- **FR-007**: System MUST support filtering tasks by status (all, pending, completed)
- **FR-008**: System MUST support sorting tasks by created date or title
- **FR-009**: System MUST support toggling task completion status via PATCH endpoint
- **FR-010**: System MUST use async database operations for all data access
- **FR-011**: System MUST allow CORS requests from frontend origin (http://localhost:3000) with credentials
- **FR-012**: System MUST auto-create database tables on application startup

### Key Entities

- **Task**: Represents a user's todo item
  - id: Unique identifier (auto-generated)
  - user_id: Owner reference (from JWT sub claim)
  - title: Short description of the task (required, 1-200 chars)
  - description: Detailed information (optional, max 1000 chars)
  - completed: Completion status (default: false)
  - created_at: When task was created
  - updated_at: When task was last modified

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: All authenticated API requests complete within 500ms under normal load
- **SC-002**: Users can only access their own tasks - 100% of cross-user access attempts result in 403
- **SC-003**: Invalid authentication attempts result in 401 response within 100ms
- **SC-004**: Task creation, retrieval, update, and deletion work correctly for authenticated users
- **SC-005**: Filtering by status returns only matching tasks with 100% accuracy
- **SC-006**: Sorting returns tasks in correct order (ascending) for specified field
- **SC-007**: All data persists across server restarts (Neon PostgreSQL persistence)
- **SC-008**: Frontend can successfully make authenticated requests via CORS

## Assumptions

- Better Auth is configured on the frontend and issues JWTs with 'sub' claim containing user.id
- The JWKS endpoint is available at http://localhost:3000/api/auth/jwks when frontend is running
- If JWKS is unavailable, the shared BETTER_AUTH_SECRET can be used for HMAC verification
- The frontend handles all user registration and login flows
- Database connection string includes SSL and connection pooling parameters
- Tasks do not need categories, tags, or due dates in this version
- No pagination is required for task lists in this version
- No real-time updates (WebSocket) are required

## Constraints

- Must use specified tech stack: FastAPI, SQLModel, python-jose, asyncpg
- Must match exact API endpoint structure: /api/{user_id}/tasks/...
- Must use environment variables for all secrets (DATABASE_URL, BETTER_AUTH_SECRET)
- Frontend origin fixed at http://localhost:3000 for CORS

## Non-Goals (Out of Scope)

- User management (handled by Better Auth on frontend)
- Email notifications
- Task sharing between users
- Task categories, tags, or labels
- Due dates or reminders
- Pagination of task lists
- Rate limiting
- API versioning
