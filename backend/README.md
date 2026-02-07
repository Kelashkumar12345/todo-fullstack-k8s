# Todo API Backend

FastAPI-based REST API for the Todo application with JWT authentication and PostgreSQL database.

## Tech Stack

- **FastAPI**: Modern, fast web framework for building APIs
- **SQLModel**: SQL databases in Python with type hints (SQLAlchemy + Pydantic)
- **PostgreSQL**: Neon serverless PostgreSQL database
- **python-jose**: JWT token verification
- **asyncpg**: Async PostgreSQL driver
- **Pydantic**: Data validation and settings management

## Project Structure

```
backend/
├── main.py              # FastAPI app, middleware, lifespan, health checks
├── db.py                # Database connection and session management
├── models.py            # SQLModel database models
├── schemas.py           # Pydantic request/response schemas
├── dependencies.py      # JWT authentication dependencies
├── routes/              # API route modules
│   └── __init__.py
├── requirements.txt     # Python dependencies
├── .env                 # Environment variables (not in git)
└── .env.example         # Environment variables template
```

## Setup Instructions

### 1. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Configure Environment Variables

Copy `.env.example` to `.env` and update with your actual values:

```bash
cp .env.example .env
```

The `.env` file should contain:
```
DATABASE_URL=postgresql+asyncpg://user:pass@host:5432/dbname?sslmode=require
BETTER_AUTH_SECRET=your-jwt-secret-key
JWKS_URL=http://localhost:3000/api/auth/jwks
FRONTEND_URL=http://localhost:3000
```

### 3. Run the Application

```bash
python main.py
```

Or with uvicorn directly:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:
- API: http://localhost:8000
- Interactive docs: http://localhost:8000/api/docs
- ReDoc: http://localhost:8000/api/redoc

## API Endpoints

### Health Checks

#### GET /health
Basic health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "service": "todo-api",
  "version": "1.0.0"
}
```

#### GET /ready
Readiness check with database connectivity verification.

**Response:**
```json
{
  "status": "ready",
  "service": "todo-api",
  "database": "connected"
}
```

## Database Schema

### Task Model

```python
{
  "id": int,              # Primary key
  "user_id": str,         # User identifier (indexed)
  "title": str,           # 1-200 characters
  "description": str,     # Optional, max 1000 characters
  "completed": bool,      # Default: false
  "created_at": datetime, # UTC timestamp
  "updated_at": datetime  # UTC timestamp
}
```

## Authentication

All protected endpoints require JWT authentication via the `Authorization` header:

```
Authorization: Bearer <jwt_token>
```

The JWT token is verified using:
1. **JWKS** (JSON Web Key Set) from the auth server (RS256/ES256)
2. **Fallback**: Symmetric secret verification (HS256) using `BETTER_AUTH_SECRET`

### JWT Token Structure

The token must contain a user identifier in one of these claims:
- `sub` (standard JWT subject claim)
- `user_id`
- `userId`

### Security Dependencies

#### `get_current_user`
Dependency that extracts and validates the user ID from the JWT token.

```python
@app.get("/api/tasks")
async def get_tasks(user_id: str = Depends(get_current_user)):
    # user_id is verified and extracted from JWT
    ...
```

#### `verify_user_access`
Dependency that ensures the current user owns the requested resource.

```python
@app.delete("/api/tasks/{task_id}")
async def delete_task(
    task_id: int,
    user_id: str = Depends(get_current_user)
):
    task = await get_task_from_db(task_id)
    await verify_user_access(task.user_id, user_id)
    ...
```

## Security Features

1. **User Isolation**: All database queries are automatically scoped to the authenticated user
2. **JWT Verification**: Dual-mode verification (JWKS + secret fallback)
3. **CORS Configuration**: Restricted to allowed origins
4. **Input Validation**: Pydantic schemas for all requests
5. **SQL Injection Prevention**: ORM-based queries (SQLModel)

## Error Responses

### 401 Unauthorized
```json
{
  "detail": "Invalid or expired token"
}
```

### 403 Forbidden
```json
{
  "detail": "Not authorized to access this resource"
}
```

### 404 Not Found
```json
{
  "detail": "Task not found"
}
```

### 422 Validation Error
```json
{
  "detail": [
    {
      "loc": ["body", "title"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

## Development

### Running Tests

```bash
pytest tests/backend/
```

### Code Quality

The codebase follows these standards:
- Type hints on all function signatures
- Docstrings for all modules and complex functions
- Async/await for all I/O operations
- Snake_case for functions/variables, PascalCase for classes

### Database Migrations

Tables are automatically created on application startup via the lifespan context manager. For production, consider using Alembic for proper migration management.

## Environment Variables Reference

| Variable | Description | Example |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql+asyncpg://...` |
| `BETTER_AUTH_SECRET` | JWT secret key | `your-secret-key` |
| `JWKS_URL` | JWKS endpoint URL | `http://localhost:3000/api/auth/jwks` |
| `FRONTEND_URL` | Frontend origin for CORS | `http://localhost:3000` |

## Troubleshooting

### Database Connection Issues

1. Verify `DATABASE_URL` is correct in `.env`
2. Ensure database is accessible (firewall, network)
3. Check `/ready` endpoint for connection status

### Authentication Failures

1. Verify `BETTER_AUTH_SECRET` matches frontend configuration
2. Check JWT token format (must be `Bearer <token>`)
3. Ensure token contains user identifier claim
4. Verify JWKS_URL is accessible if using JWKS

### CORS Issues

1. Verify frontend URL in `FRONTEND_URL` environment variable
2. Check browser console for CORS errors
3. Ensure `Access-Control-Allow-Origin` header is present in responses
