# Backend Quick Start Guide

## Installation and Running

### 1. Install Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### 2. Verify Environment Variables
The `.env` file is already configured with the required values:
```bash
cat .env
```

### 3. Start the Server
```bash
python main.py
```

The server will start on http://localhost:8000

### 4. Verify Setup

Test the health endpoint:
```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "service": "todo-api",
  "version": "1.0.0"
}
```

Test the readiness endpoint (includes database check):
```bash
curl http://localhost:8000/ready
```

Expected response:
```json
{
  "status": "ready",
  "service": "todo-api",
  "database": "connected"
}
```

### 5. View API Documentation
Open your browser and navigate to:
- Swagger UI: http://localhost:8000/api/docs
- ReDoc: http://localhost:8000/api/redoc

## What Was Implemented

### Phase 1: Setup (T001-T004)
- ✅ Backend directory structure created
- ✅ requirements.txt with all dependencies
- ✅ .env.example template file
- ✅ .env with actual configuration

### Phase 2: Foundational (T005-T014)
- ✅ FastAPI app with CORS middleware (main.py)
- ✅ Async database connection module (db.py)
- ✅ Task SQLModel with proper schema (models.py)
- ✅ Pydantic schemas for validation (schemas.py)
- ✅ Lifespan context manager for DB initialization (main.py)
- ✅ JWT verification dependency with JWKS + fallback (dependencies.py)
- ✅ User isolation verification (dependencies.py)
- ✅ Routes package initialization (routes/__init__.py)
- ✅ Health check endpoint (/health)
- ✅ Readiness check endpoint (/ready)

## Key Features

### Security
- Dual-mode JWT verification (JWKS + symmetric secret)
- User isolation at the dependency level
- CORS protection
- Input validation via Pydantic

### Database
- Async PostgreSQL connection via asyncpg
- SQLModel ORM for type-safe queries
- Connection pooling
- Automatic table creation on startup

### Architecture
- Clean separation of concerns
- Reusable authentication dependencies
- Proper error handling with HTTP exceptions
- Type hints throughout

## Next Steps

To implement task endpoints (Phase 3):
1. Create `backend/routes/tasks.py`
2. Implement CRUD endpoints (GET, POST, PUT, DELETE)
3. Register the router in `main.py`
4. Add tests in `tests/backend/`

## Testing Authentication

To test JWT authentication manually:

```bash
# Replace YOUR_JWT_TOKEN with a valid token from your frontend
curl -H "Authorization: Bearer YOUR_JWT_TOKEN" \
     http://localhost:8000/api/tasks
```

## Troubleshooting

### Import Errors
Make sure you're in the backend directory:
```bash
cd backend
python main.py
```

### Database Connection Errors
1. Check the DATABASE_URL in .env
2. Verify network connectivity to Neon database
3. Check /ready endpoint for detailed error

### Port Already in Use
Change the port in main.py or kill the existing process:
```bash
# Linux/Mac
lsof -ti:8000 | xargs kill -9

# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```
