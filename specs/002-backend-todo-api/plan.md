# Implementation Plan: Backend Todo API

**Branch**: `002-backend-todo-api` | **Date**: 2026-02-02 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/002-backend-todo-api/spec.md`

## Summary

Multi-user Todo REST API backend with FastAPI, providing secure task management with JWT authentication (Better Auth verification), user isolation, and persistent Neon PostgreSQL storage. The backend exposes CRUD endpoints under `/api/{user_id}/tasks/...` with async database operations and CORS support for the Next.js frontend.

## Technical Context

**Language/Version**: Python 3.11+
**Primary Dependencies**: FastAPI, SQLModel, python-jose[cryptography], asyncpg, uvicorn, python-dotenv
**Storage**: Neon PostgreSQL (async via asyncpg + SQLAlchemy async engine)
**Testing**: pytest, pytest-asyncio, httpx (for async test client)
**Target Platform**: Linux/Windows server (uvicorn ASGI)
**Project Type**: Web application (backend API service)
**Performance Goals**: <500ms p95 for authenticated requests, <100ms for auth rejection
**Constraints**: Must verify Better Auth JWTs, strict user isolation, CORS for localhost:3000
**Scale/Scope**: Single-user development, production-ready patterns

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Gate | Status | Notes |
|------|--------|-------|
| Test-First | PASS | Will implement tests alongside endpoints |
| Simplicity | PASS | Minimal viable backend - no over-engineering |
| Security | PASS | JWT verification, user isolation, 401/403 responses |
| Observability | PASS | Structured logging, error handling |

## Project Structure

### Documentation (this feature)

```text
specs/002-backend-todo-api/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output (OpenAPI)
└── tasks.md             # Phase 2 output (/sp.tasks command)
```

### Source Code (repository root)

```text
backend/
├── main.py              # FastAPI app, CORS, startup/shutdown
├── db.py                # Async engine, session factory, table creation
├── models.py            # SQLModel Task model
├── schemas.py           # Pydantic request/response models
├── dependencies.py      # JWT verification, get_current_user
├── routes/
│   └── tasks.py         # Task CRUD endpoints
├── .env                 # Environment variables (gitignored)
├── .env.example         # Template for environment variables
└── requirements.txt     # Python dependencies

tests/
├── backend/
│   ├── conftest.py      # Pytest fixtures, test DB setup
│   ├── test_auth.py     # JWT verification tests
│   ├── test_tasks.py    # Task CRUD tests
│   └── test_isolation.py # User isolation security tests
```

**Structure Decision**: Web application backend structure - FastAPI service with modular routes, separate concerns (db, models, dependencies, routes).

---

# IMPLEMENTATION PHASES

## Phase 1: Project Setup & Dependencies

### Task 1: Initialize Backend Directory and Requirements

**Description**: Create the backend directory structure and requirements.txt with all necessary dependencies. This establishes the foundation for the entire backend.

**Files**:
- `backend/requirements.txt` (create)
- `backend/.env.example` (create)

**Key imports/libraries**:
- fastapi
- uvicorn[standard]
- sqlmodel
- python-jose[cryptography]
- asyncpg
- sqlalchemy[asyncio]
- python-dotenv
- httpx (for testing)
- pytest
- pytest-asyncio

**Depends on**: None
**Complexity**: S

**Verification**:
```bash
cd backend && pip install -r requirements.txt
python -c "import fastapi, sqlmodel, jose; print('OK')"
```

---

### Task 2: Create Main Application Entry Point

**Description**: Create `main.py` with FastAPI app initialization, CORS middleware configuration for frontend origin, and basic health check endpoint. This is the application entry point.

**Files**:
- `backend/main.py` (create)

**Key imports/libraries**:
- fastapi.FastAPI
- fastapi.middleware.cors.CORSMiddleware
- dotenv.load_dotenv

**Depends on**: Task 1
**Complexity**: S

**Verification**:
```bash
cd backend && uvicorn main:app --reload --port 8000
# Visit http://localhost:8000/health → {"status": "ok"}
```

---

## Phase 2: Environment & Database Connection

### Task 3: Create Environment Configuration

**Description**: Set up environment variable loading with python-dotenv. Create `.env` file with DATABASE_URL and BETTER_AUTH_SECRET. Ensure secrets are never hardcoded.

**Files**:
- `backend/.env` (create, gitignored)
- `backend/.env.example` (update with placeholders)

**Environment Variables**:
```
DATABASE_URL=postgresql://neondb_owner:npg_qoOfdZh0bWP1@ep-frosty-base-a1wyhng1-pooler.ap-southeast-1.aws.neon.tech/neondb?sslmode=require
BETTER_AUTH_SECRET=1RtjgYz5V0YGDkLZWRSGgv1Kk9CZVeQD
JWKS_URL=http://localhost:3000/api/auth/jwks
FRONTEND_URL=http://localhost:3000
```

**Depends on**: Task 2
**Complexity**: S

**Verification**:
```python
from dotenv import load_dotenv
import os
load_dotenv()
assert os.getenv("DATABASE_URL") is not None
```

---

### Task 4: Create Async Database Connection Module

**Description**: Implement `db.py` with async SQLAlchemy engine using `create_async_engine`, async session factory with `async_sessionmaker`, and dependency for getting database sessions. Handle connection pooling for Neon.

**Files**:
- `backend/db.py` (create)

**Key imports/libraries**:
- sqlalchemy.ext.asyncio.create_async_engine
- sqlalchemy.ext.asyncio.async_sessionmaker
- sqlalchemy.ext.asyncio.AsyncSession
- sqlmodel.SQLModel

**Configuration Notes**:
- Use `asyncpg` driver: `postgresql+asyncpg://...`
- Remove `channel_binding=require` (not supported by asyncpg)
- Connection pool: `pool_size=5, max_overflow=10`

**Depends on**: Task 3
**Complexity**: M

**Verification**:
```python
# In Python REPL or test
from backend.db import engine
import asyncio
async def test():
    async with engine.connect() as conn:
        result = await conn.execute(text("SELECT 1"))
        print(result.scalar())
asyncio.run(test())
```

---

### Task 5: Implement Database Table Creation on Startup

**Description**: Add lifespan context manager to `main.py` that creates database tables on startup using SQLModel metadata. Ensure tables are created before handling requests.

**Files**:
- `backend/main.py` (modify - add lifespan)
- `backend/db.py` (modify - add init_db function)

**Key imports/libraries**:
- contextlib.asynccontextmanager
- sqlmodel.SQLModel.metadata.create_all

**Depends on**: Task 4
**Complexity**: S

**Verification**:
```bash
cd backend && uvicorn main:app --reload
# Check Neon console for 'tasks' table creation
```

---

## Phase 3: Models & Schema

### Task 6: Create Task SQLModel

**Description**: Implement `models.py` with Task SQLModel that maps to the `tasks` table. Include all fields: id (auto PK), user_id (str, indexed), title (1-200 chars), description (optional, max 1000), completed (bool, default False), created_at, updated_at with proper defaults.

**Files**:
- `backend/models.py` (create)

**Key imports/libraries**:
- sqlmodel.SQLModel, Field
- datetime.datetime
- typing.Optional
- pydantic.field_validator (for validation)

**Schema**:
```python
class Task(SQLModel, table=True):
    __tablename__ = "tasks"
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str = Field(index=True, nullable=False)
    title: str = Field(min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=1000)
    completed: bool = Field(default=False, index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
```

**Depends on**: Task 4
**Complexity**: M

**Verification**:
```python
from backend.models import Task
t = Task(user_id="123", title="Test")
assert t.completed == False
```

---

### Task 7: Create Pydantic Request/Response Schemas

**Description**: Implement `schemas.py` with Pydantic models for API request/response: TaskCreate (title required, description optional), TaskUpdate (all optional), TaskResponse (full task with id and timestamps). Separate from SQLModel for clean API contracts.

**Files**:
- `backend/schemas.py` (create)

**Key imports/libraries**:
- pydantic.BaseModel
- typing.Optional
- datetime.datetime

**Schemas**:
- `TaskCreate`: title (str, 1-200), description (Optional[str], max 1000)
- `TaskUpdate`: title (Optional), description (Optional)
- `TaskResponse`: id, user_id, title, description, completed, created_at, updated_at

**Depends on**: Task 6
**Complexity**: S

**Verification**:
```python
from backend.schemas import TaskCreate
t = TaskCreate(title="Buy milk")
assert t.title == "Buy milk"
```

---

## Phase 4: JWT Authentication Dependency

### Task 8: Implement JWT Verification Dependency

**Description**: Create `dependencies.py` with `get_current_user` dependency that extracts Bearer token from Authorization header, verifies JWT using python-jose. Try JWKS first (if frontend running), fallback to BETTER_AUTH_SECRET with HS256. Extract user_id from 'sub' claim. Raise HTTPException 401 for invalid/missing tokens.

**Files**:
- `backend/dependencies.py` (create)

**Key imports/libraries**:
- fastapi.Depends, HTTPException, status
- fastapi.security.HTTPBearer, HTTPAuthorizationCredentials
- jose.jwt, JWTError
- httpx (for JWKS fetch)

**JWT Verification Flow**:
1. Extract token from `Authorization: Bearer <token>`
2. Try decode with JWKS (EdDSA algorithm) from JWKS_URL
3. If JWKS fails, fallback to BETTER_AUTH_SECRET (HS256)
4. Return `{"user_id": payload["sub"]}` on success
5. Raise 401 on any error

**Security Checkpoint**: This is the primary authentication gate.

**Depends on**: Task 3
**Complexity**: L

**Verification**:
```bash
# Start frontend with Better Auth, get a valid JWT
curl -H "Authorization: Bearer <token>" http://localhost:8000/api/test-auth
# Should return user info or 401
```

---

### Task 9: Implement User Isolation Verification

**Description**: Add `verify_user_access` dependency that compares URL `{user_id}` parameter against token's user_id. Raise 403 Forbidden if mismatch. This ensures users can only access their own resources.

**Files**:
- `backend/dependencies.py` (modify - add verify_user_access)

**Key imports/libraries**:
- fastapi.Path
- fastapi.HTTPException with status_code=403

**Logic**:
```python
def verify_user_access(
    user_id: str = Path(...),
    current_user: dict = Depends(get_current_user)
):
    if current_user["user_id"] != user_id:
        raise HTTPException(status_code=403, detail="Access denied")
    return current_user
```

**Security Checkpoint**: This prevents URL manipulation attacks.

**Depends on**: Task 8
**Complexity**: S

**Verification**:
```bash
# With User A's token, try accessing User B's tasks
curl -H "Authorization: Bearer <user_a_token>" \
  http://localhost:8000/api/user_b_id/tasks
# Should return 403 Forbidden
```

---

## Phase 5: Core API Router & Endpoints

### Task 10: Create Tasks Router with List Endpoint

**Description**: Create `routes/tasks.py` with APIRouter. Implement GET `/api/{user_id}/tasks` endpoint that returns user's tasks with optional filtering (status: all/pending/completed) and sorting (created/title, ascending).

**Files**:
- `backend/routes/__init__.py` (create)
- `backend/routes/tasks.py` (create)

**Key imports/libraries**:
- fastapi.APIRouter, Query, Path
- sqlmodel.select
- sqlalchemy.asc

**Endpoint**:
```
GET /api/{user_id}/tasks?status=all|pending|completed&sort=created|title
```

**Query Logic**:
1. Filter by user_id (from token, already verified)
2. Apply status filter if not 'all'
3. Apply sort order
4. Return list of TaskResponse

**Depends on**: Task 9, Task 6, Task 7
**Complexity**: M

**Verification**:
```bash
curl -H "Authorization: Bearer <token>" \
  "http://localhost:8000/api/<user_id>/tasks?status=pending&sort=title"
```

---

### Task 11: Implement Create Task Endpoint

**Description**: Implement POST `/api/{user_id}/tasks` endpoint that creates a new task for the authenticated user. Validate input with TaskCreate schema, set user_id from token, return created task with 201 status.

**Files**:
- `backend/routes/tasks.py` (modify)

**Key imports/libraries**:
- fastapi.status.HTTP_201_CREATED
- sqlmodel.Session.add, Session.commit, Session.refresh

**Endpoint**:
```
POST /api/{user_id}/tasks
Body: {"title": "...", "description": "..."}
Response: TaskResponse (201 Created)
```

**Depends on**: Task 10
**Complexity**: M

**Verification**:
```bash
curl -X POST -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"title": "Buy groceries"}' \
  http://localhost:8000/api/<user_id>/tasks
```

---

### Task 12: Implement Get Single Task Endpoint

**Description**: Implement GET `/api/{user_id}/tasks/{task_id}` endpoint that returns a single task. Verify task belongs to user, return 404 if not found.

**Files**:
- `backend/routes/tasks.py` (modify)

**Key imports/libraries**:
- sqlmodel.Session.get

**Endpoint**:
```
GET /api/{user_id}/tasks/{task_id}
Response: TaskResponse or 404
```

**Depends on**: Task 11
**Complexity**: S

**Verification**:
```bash
curl -H "Authorization: Bearer <token>" \
  http://localhost:8000/api/<user_id>/tasks/1
```

---

### Task 13: Implement Update Task Endpoint

**Description**: Implement PUT `/api/{user_id}/tasks/{task_id}` endpoint that updates task fields. Accept partial updates via TaskUpdate schema. Update `updated_at` timestamp. Return 404 if task not found.

**Files**:
- `backend/routes/tasks.py` (modify)

**Key imports/libraries**:
- datetime.datetime.utcnow

**Endpoint**:
```
PUT /api/{user_id}/tasks/{task_id}
Body: {"title": "...", "description": "..."}  # all optional
Response: TaskResponse or 404
```

**Depends on**: Task 12
**Complexity**: M

**Verification**:
```bash
curl -X PUT -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"title": "Updated title"}' \
  http://localhost:8000/api/<user_id>/tasks/1
```

---

### Task 14: Implement Delete Task Endpoint

**Description**: Implement DELETE `/api/{user_id}/tasks/{task_id}` endpoint that deletes a task. Return 204 No Content on success, 404 if not found.

**Files**:
- `backend/routes/tasks.py` (modify)

**Key imports/libraries**:
- fastapi.status.HTTP_204_NO_CONTENT
- fastapi.Response

**Endpoint**:
```
DELETE /api/{user_id}/tasks/{task_id}
Response: 204 No Content or 404
```

**Depends on**: Task 13
**Complexity**: S

**Verification**:
```bash
curl -X DELETE -H "Authorization: Bearer <token>" \
  http://localhost:8000/api/<user_id>/tasks/1
# Should return 204
```

---

### Task 15: Implement Toggle Complete Endpoint

**Description**: Implement PATCH `/api/{user_id}/tasks/{task_id}/complete` endpoint that toggles the `completed` status of a task. Flip current boolean value, update `updated_at`, return updated task.

**Files**:
- `backend/routes/tasks.py` (modify)

**Endpoint**:
```
PATCH /api/{user_id}/tasks/{task_id}/complete
Response: TaskResponse with toggled completed status
```

**Depends on**: Task 14
**Complexity**: S

**Verification**:
```bash
curl -X PATCH -H "Authorization: Bearer <token>" \
  http://localhost:8000/api/<user_id>/tasks/1/complete
# completed should flip from false to true
```

---

## Phase 6: User Isolation & Security Enforcement

### Task 16: Add Task Ownership Verification to All Endpoints

**Description**: Ensure all task endpoints verify task.user_id matches the authenticated user. Even with URL verification, add defense-in-depth by checking task ownership before any operation. Prevents IDOR if task IDs are guessable.

**Files**:
- `backend/routes/tasks.py` (modify all endpoints)

**Security Pattern**:
```python
task = session.get(Task, task_id)
if not task or task.user_id != current_user["user_id"]:
    raise HTTPException(status_code=404, detail="Task not found")
```

**Security Checkpoint**: Defense-in-depth against IDOR vulnerabilities.

**Depends on**: Task 15
**Complexity**: S

**Verification**:
```bash
# Create task as User A, try to access with User B's token
# Should return 404 (not 403, to avoid enumeration)
```

---

## Phase 7: Error Handling, Validation & CORS

### Task 17: Add Global Exception Handlers

**Description**: Add exception handlers in `main.py` for common errors: RequestValidationError (422), HTTPException passthrough, generic Exception (500 with safe message). Log errors appropriately.

**Files**:
- `backend/main.py` (modify)

**Key imports/libraries**:
- fastapi.Request
- fastapi.responses.JSONResponse
- fastapi.exceptions.RequestValidationError
- logging

**Handlers**:
- `RequestValidationError` → 422 with field errors
- `Exception` → 500 with generic message (log full error)

**Depends on**: Task 16
**Complexity**: M

**Verification**:
```bash
# Send invalid data
curl -X POST -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"title": ""}' \
  http://localhost:8000/api/<user_id>/tasks
# Should return 422 with validation details
```

---

### Task 18: Configure CORS Middleware

**Description**: Configure CORS middleware in `main.py` to allow requests from frontend origin (http://localhost:3000). Enable credentials, allow all methods and headers for API endpoints.

**Files**:
- `backend/main.py` (modify CORS config)

**CORS Settings**:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

**Depends on**: Task 2
**Complexity**: S

**Verification**:
```bash
curl -I -X OPTIONS \
  -H "Origin: http://localhost:3000" \
  -H "Access-Control-Request-Method: POST" \
  http://localhost:8000/api/test/tasks
# Check for Access-Control-Allow-Origin header
```

---

## Phase 8: Startup/Shutdown & Testing Hooks

### Task 19: Add Health Check and Ready Endpoints

**Description**: Add `/health` (simple liveness) and `/ready` (checks DB connection) endpoints for operational monitoring. These are unauthenticated.

**Files**:
- `backend/main.py` (modify)

**Endpoints**:
- `GET /health` → `{"status": "ok"}` (always)
- `GET /ready` → `{"status": "ready", "database": "connected"}` (checks DB)

**Depends on**: Task 5
**Complexity**: S

**Verification**:
```bash
curl http://localhost:8000/health
curl http://localhost:8000/ready
```

---

### Task 20: Register Tasks Router

**Description**: Include the tasks router in main app with prefix `/api`. Ensure all task endpoints are accessible under the correct path structure.

**Files**:
- `backend/main.py` (modify - include router)

**Router Registration**:
```python
from backend.routes.tasks import router as tasks_router
app.include_router(tasks_router)
```

**Depends on**: Task 15, Task 2
**Complexity**: S

**Verification**:
```bash
# All endpoints should work
curl http://localhost:8000/docs
# OpenAPI docs should show all /api/{user_id}/tasks endpoints
```

---

## Phase 9: Frontend Integration & Verification

### Task 21: Create Integration Test Suite

**Description**: Create pytest test suite with fixtures for test database, mock JWT, and httpx async client. Test all CRUD operations, user isolation, and error cases.

**Files**:
- `tests/backend/conftest.py` (create)
- `tests/backend/test_tasks.py` (create)
- `tests/backend/test_auth.py` (create)
- `tests/backend/test_isolation.py` (create)

**Key imports/libraries**:
- pytest, pytest-asyncio
- httpx.AsyncClient
- sqlmodel.create_engine (for test DB)

**Test Categories**:
1. Auth tests: valid token, invalid token, missing token, expired token
2. CRUD tests: create, read, update, delete, toggle complete
3. Isolation tests: cross-user access denied, URL manipulation blocked
4. Validation tests: empty title, long title, long description

**Depends on**: Task 20
**Complexity**: L

**Verification**:
```bash
cd backend && pytest tests/ -v
```

---

### Task 22: Document Frontend Integration

**Description**: Create `quickstart.md` with instructions for frontend developers: how to obtain JWT from Better Auth, how to make authenticated requests, expected response formats, error handling.

**Files**:
- `specs/002-backend-todo-api/quickstart.md` (create)

**Content**:
- Backend startup instructions
- JWT token format and how frontend obtains it
- Example fetch calls with Authorization header
- Response schemas
- Error response formats

**Depends on**: Task 20
**Complexity**: S

**Verification**: Manual review of documentation accuracy.

---

# Critical Path & Next Steps

## Critical Path (Must-Do-First 5 Tasks)

1. **Task 1**: Initialize Backend Directory and Requirements
2. **Task 2**: Create Main Application Entry Point
3. **Task 4**: Create Async Database Connection Module
4. **Task 6**: Create Task SQLModel
5. **Task 8**: Implement JWT Verification Dependency

These 5 tasks establish the foundation: dependencies, app entry, database, data model, and authentication.

## Suggested First 4 Tasks to Implement Now

1. **Task 1** - Requirements and directory structure
2. **Task 2** - FastAPI app with health endpoint
3. **Task 3** - Environment variables
4. **Task 4** - Database connection

This gives you a running server that connects to Neon PostgreSQL.

## Recommended Testing Sequence

1. **Unit Tests** (during development):
   - Schema validation tests
   - JWT decode function tests
   - Model instantiation tests

2. **Integration Tests** (after endpoints complete):
   - Full CRUD flow with test database
   - User isolation scenarios
   - Error handling verification

3. **Manual curl Tests** (for quick verification):
   - Health/ready endpoints
   - Create → Read → Update → Delete flow
   - Cross-user access denial

4. **Frontend Integration Tests**:
   - Login via Better Auth
   - Full task management flow
   - Token refresh scenarios

## Potential Pitfalls & Mitigations

| Pitfall | Mitigation |
|---------|------------|
| Async session leaks | Use `async with session` context manager, not bare session |
| JWT decode errors | Log full error, return generic 401 to avoid info leak |
| asyncpg connection string | Remove `channel_binding=require` parameter |
| CORS preflight failures | Ensure OPTIONS method allowed, check headers |
| SQLModel/Pydantic confusion | Use SQLModel for DB, Pydantic for API schemas |
| Better Auth JWKS unavailable | Implement fallback to BETTER_AUTH_SECRET immediately |
| Neon cold starts | First request may be slow, document this behavior |

## Final Run Command

```bash
cd backend && uvicorn main:app --reload --port 8000
```

Frontend will connect to `http://localhost:8000/api/{user_id}/tasks/...`

---

## Complexity Tracking

No constitution violations requiring justification. Design follows simplicity principles with minimal viable backend.

---

**Plan Status**: Complete
**Next Command**: `/sp.tasks` to generate implementation task list
