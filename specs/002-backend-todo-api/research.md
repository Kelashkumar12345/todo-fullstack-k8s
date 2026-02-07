# Research: Backend Todo API

**Branch**: `002-backend-todo-api` | **Date**: 2026-02-02

## Research Summary

All technical decisions have been resolved with no outstanding clarifications needed.

---

## Decision 1: Async Database Driver for Neon PostgreSQL

**Decision**: Use `asyncpg` with SQLAlchemy async engine

**Rationale**:
- Neon PostgreSQL is fully compatible with asyncpg
- SQLAlchemy 2.0+ provides excellent async support via `create_async_engine`
- SQLModel integrates seamlessly with SQLAlchemy async
- Connection pooling handled automatically

**Alternatives Considered**:
- `psycopg3` (async mode): Also viable, but asyncpg is more mature for async workloads
- `databases` library: Adds abstraction layer, unnecessary complexity

**Configuration Notes**:
- Connection string must use `postgresql+asyncpg://` scheme
- Remove `channel_binding=require` parameter (not supported by asyncpg)
- Keep `sslmode=require` for security

---

## Decision 2: JWT Verification Strategy

**Decision**: Try JWKS first, fallback to HMAC with shared secret

**Rationale**:
- JWKS (JSON Web Key Set) is the standard for public key verification
- Better Auth exposes JWKS at `/api/auth/jwks` when JWT plugin is configured
- Fallback to BETTER_AUTH_SECRET (HS256) ensures backend works even if frontend not running
- python-jose supports both EdDSA (for JWKS) and HS256 algorithms

**Alternatives Considered**:
- JWKS only: Would fail if frontend not running during backend development
- Shared secret only: Works but less secure than asymmetric verification

**Implementation Pattern**:
```python
async def verify_jwt(token: str) -> dict:
    # Try JWKS first
    try:
        jwks = await fetch_jwks()
        return jwt.decode(token, jwks, algorithms=["EdDSA"])
    except:
        # Fallback to shared secret
        return jwt.decode(token, BETTER_AUTH_SECRET, algorithms=["HS256"])
```

---

## Decision 3: SQLModel vs Pure Pydantic for Schemas

**Decision**: Use SQLModel for database models, separate Pydantic for API schemas

**Rationale**:
- SQLModel combines SQLAlchemy ORM + Pydantic validation
- Separating API schemas (TaskCreate, TaskUpdate) from DB model (Task) provides:
  - Clear API contracts independent of DB structure
  - Flexibility to evolve API without DB changes
  - Explicit control over what's exposed in responses
- FastAPI works seamlessly with both

**Alternatives Considered**:
- SQLModel for everything: Couples API to DB schema too tightly
- Pure Pydantic + SQLAlchemy: More boilerplate, loses SQLModel convenience

---

## Decision 4: User Isolation Pattern

**Decision**: Double verification - URL path AND task ownership check

**Rationale**:
- URL-level check (`verify_user_access`): Fast-fail for obvious mismatches
- Task-level check: Defense-in-depth against IDOR vulnerabilities
- Return 404 (not 403) when task not found OR wrong user to prevent enumeration

**Security Pattern**:
```python
# URL verification (dependency)
if current_user["user_id"] != path_user_id:
    raise HTTPException(403, "Access denied")

# Task ownership (in endpoint)
if task.user_id != current_user["user_id"]:
    raise HTTPException(404, "Task not found")
```

---

## Decision 5: Error Response Format

**Decision**: Consistent JSON error format with appropriate HTTP status codes

**Rationale**:
- Frontend needs predictable error structure
- FastAPI's default error format is sufficient
- Log detailed errors server-side, return generic messages client-side

**Error Mapping**:
| Scenario | Status | Response |
|----------|--------|----------|
| Missing/invalid JWT | 401 | `{"detail": "Not authenticated"}` |
| Wrong user access | 403 | `{"detail": "Access denied"}` |
| Task not found | 404 | `{"detail": "Task not found"}` |
| Validation error | 422 | `{"detail": [...validation errors...]}` |
| Server error | 500 | `{"detail": "Internal server error"}` |

---

## Decision 6: CORS Configuration

**Decision**: Allow http://localhost:3000 with credentials

**Rationale**:
- Frontend runs on localhost:3000 during development
- Credentials needed for cookies/auth headers
- Production will need environment-based origin configuration

**Configuration**:
```python
CORSMiddleware(
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## No Outstanding Clarifications

All technical decisions have been resolved. The implementation can proceed.
