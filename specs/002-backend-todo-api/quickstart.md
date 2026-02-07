# Quickstart: Backend Todo API

**Branch**: `002-backend-todo-api` | **Date**: 2026-02-02

## Prerequisites

- Python 3.11+
- pip or uv package manager
- Access to Neon PostgreSQL database
- Frontend running on http://localhost:3000 (for JWT tokens)

---

## Backend Setup

### 1. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Configure Environment

Create `.env` file in `backend/` directory:

```env
DATABASE_URL=postgresql://neondb_owner:npg_qoOfdZh0bWP1@ep-frosty-base-a1wyhng1-pooler.ap-southeast-1.aws.neon.tech/neondb?sslmode=require
BETTER_AUTH_SECRET=1RtjgYz5V0YGDkLZWRSGgv1Kk9CZVeQD
JWKS_URL=http://localhost:3000/api/auth/jwks
FRONTEND_URL=http://localhost:3000
```

### 3. Start the Server

```bash
cd backend
uvicorn main:app --reload --port 8000
```

Server runs at: `http://localhost:8000`

### 4. Verify Health

```bash
curl http://localhost:8000/health
# {"status": "ok"}

curl http://localhost:8000/ready
# {"status": "ready", "database": "connected"}
```

---

## API Documentation

Once server is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

---

## Frontend Integration

### Getting a JWT Token

1. User logs in via Better Auth on frontend
2. Better Auth issues a JWT with `sub` claim = user.id
3. Frontend stores token (typically in httpOnly cookie or memory)

### Making Authenticated Requests

Include the JWT in the `Authorization` header:

```typescript
const response = await fetch(`http://localhost:8000/api/${userId}/tasks`, {
  method: 'GET',
  headers: {
    'Authorization': `Bearer ${token}`,
    'Content-Type': 'application/json',
  },
});
```

### Example: Create a Task

```typescript
const response = await fetch(`http://localhost:8000/api/${userId}/tasks`, {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${token}`,
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    title: 'Buy groceries',
    description: 'Milk, eggs, bread',
  }),
});

const task = await response.json();
// { id: 1, user_id: "abc123", title: "Buy groceries", ... }
```

### Example: Toggle Task Complete

```typescript
const response = await fetch(
  `http://localhost:8000/api/${userId}/tasks/${taskId}/complete`,
  {
    method: 'PATCH',
    headers: {
      'Authorization': `Bearer ${token}`,
    },
  }
);

const task = await response.json();
// { id: 1, completed: true, ... }
```

---

## API Endpoints

### Tasks Resource: `/api/{user_id}/tasks`

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/{user_id}/tasks` | List user's tasks |
| POST | `/api/{user_id}/tasks` | Create new task |
| GET | `/api/{user_id}/tasks/{id}` | Get single task |
| PUT | `/api/{user_id}/tasks/{id}` | Update task |
| DELETE | `/api/{user_id}/tasks/{id}` | Delete task |
| PATCH | `/api/{user_id}/tasks/{id}/complete` | Toggle completion |

### Query Parameters (GET list)

| Parameter | Values | Default |
|-----------|--------|---------|
| `status` | `all`, `pending`, `completed` | `all` |
| `sort` | `created`, `title` | `created` |

Example: `GET /api/{user_id}/tasks?status=pending&sort=title`

---

## Request/Response Formats

### TaskCreate (POST body)

```json
{
  "title": "Task title (1-200 chars, required)",
  "description": "Optional description (max 1000 chars)"
}
```

### TaskUpdate (PUT body)

```json
{
  "title": "New title (optional)",
  "description": "New description (optional)"
}
```

### TaskResponse

```json
{
  "id": 1,
  "user_id": "abc123",
  "title": "Task title",
  "description": "Task description or null",
  "completed": false,
  "created_at": "2026-02-02T10:30:00Z",
  "updated_at": "2026-02-02T10:30:00Z"
}
```

---

## Error Responses

### 401 Unauthorized
Missing or invalid JWT token.

```json
{
  "detail": "Not authenticated"
}
```

### 403 Forbidden
Attempting to access another user's resources.

```json
{
  "detail": "Access denied"
}
```

### 404 Not Found
Task does not exist or belongs to another user.

```json
{
  "detail": "Task not found"
}
```

### 422 Validation Error
Invalid request body.

```json
{
  "detail": [
    {
      "loc": ["body", "title"],
      "msg": "String should have at least 1 character",
      "type": "string_too_short"
    }
  ]
}
```

---

## Testing with curl

### Create Task
```bash
curl -X POST http://localhost:8000/api/<user_id>/tasks \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"title": "Test task"}'
```

### List Tasks
```bash
curl http://localhost:8000/api/<user_id>/tasks \
  -H "Authorization: Bearer <token>"
```

### Update Task
```bash
curl -X PUT http://localhost:8000/api/<user_id>/tasks/1 \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"title": "Updated title"}'
```

### Toggle Complete
```bash
curl -X PATCH http://localhost:8000/api/<user_id>/tasks/1/complete \
  -H "Authorization: Bearer <token>"
```

### Delete Task
```bash
curl -X DELETE http://localhost:8000/api/<user_id>/tasks/1 \
  -H "Authorization: Bearer <token>"
```

---

## Common Issues

### CORS Errors
Ensure frontend is running on `http://localhost:3000`. Backend only allows this origin.

### 401 Errors
- Check token is valid and not expired
- Ensure `Authorization: Bearer <token>` header format
- If JWKS unavailable, backend uses BETTER_AUTH_SECRET for verification

### Slow First Request
Neon PostgreSQL has cold starts. First request may take 1-3 seconds.

### Database Connection Errors
- Check `DATABASE_URL` format uses `postgresql://` (not `postgresql+asyncpg://`; the backend handles driver prefix internally).
- Note: `sslmode=require` in the URL is automatically converted to `ssl=require` for asyncpg compatibility.
