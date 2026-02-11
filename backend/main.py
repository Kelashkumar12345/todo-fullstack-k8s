"""
FastAPI application entry point with middleware, lifespan management, and core endpoints.
"""
import os
import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator
from fastapi import FastAPI, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from dotenv import load_dotenv
from sqlalchemy import text

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

try:
    from backend.db import create_db_and_tables, close_db, engine
    from backend.dependencies import init_auth_pool, close_auth_pool
except ImportError:
    from db import create_db_and_tables, close_db, engine
    from dependencies import init_auth_pool, close_auth_pool

load_dotenv()

FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:3000")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Startup: create tables + auth pool. Shutdown: close connections."""
    await create_db_and_tables()
    await init_auth_pool()
    yield
    await close_auth_pool()
    await close_db()


app = FastAPI(
    title="Todo API",
    description="Backend API for Todo application",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
)

# Build CORS origins list
cors_origins = [
    "http://localhost:3000",
    "http://localhost:3001",
    "http://127.0.0.1:3000",
]
if FRONTEND_URL and FRONTEND_URL not in cors_origins:
    cors_origins.append(FRONTEND_URL)

# Allow extra origins via comma-separated env var
extra_origins = os.getenv("CORS_ORIGINS", "")
if extra_origins:
    for origin in extra_origins.split(","):
        origin = origin.strip()
        if origin and origin not in cors_origins:
            cors_origins.append(origin)

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)

# Add request logging middleware
@app.middleware("http")
async def log_requests(request, call_next):
    """Log all incoming HTTP requests"""
    logging.info(f"Request: {request.method} {request.url.path} from {request.client.host if request.client else 'unknown'}")
    response = await call_next(request)
    logging.info(f"Response: {request.method} {request.url.path} -> {response.status_code}")
    return response


@app.get("/", status_code=status.HTTP_200_OK, tags=["Root"])
async def root() -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={
            "service": "Todo API",
            "version": "1.0.0",
            "docs": "/api/docs",
            "health": "/health",
        },
    )


@app.get("/health", status_code=status.HTTP_200_OK, tags=["Health"])
async def health_check() -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={"status": "healthy", "service": "todo-api", "version": "1.0.0"},
    )


@app.get("/debug/auth-pool", status_code=status.HTTP_200_OK, tags=["Debug"])
async def debug_auth_pool() -> JSONResponse:
    """Temporary debug endpoint to check auth pool connectivity."""
    try:
        from dependencies import _auth_pool
    except ImportError:
        from backend.dependencies import _auth_pool

    result = {"pool_initialized": _auth_pool is not None}

    if _auth_pool:
        try:
            async with _auth_pool.acquire() as conn:
                # Test basic connectivity
                row = await conn.fetchrow("SELECT 1 as test")
                result["pool_query"] = "ok"

                # Count sessions
                count = await conn.fetchrow('SELECT COUNT(*) as cnt FROM "session"')
                result["session_count"] = count["cnt"] if count else 0
        except Exception as e:
            result["pool_query"] = f"error: {str(e)}"

    return JSONResponse(status_code=status.HTTP_200_OK, content=result)


@app.get("/ready", status_code=status.HTTP_200_OK, tags=["Health"])
async def readiness_check() -> JSONResponse:
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"status": "ready", "service": "todo-api", "database": "connected"},
        )
    except Exception as e:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "status": "not ready",
                "service": "todo-api",
                "database": "disconnected",
                "error": str(e),
            },
        )


# Import and include routers
try:
    from backend.routes.tasks import router as tasks_router
    from backend.routes.chat import router as chat_router
except ImportError:
    from routes.tasks import router as tasks_router
    from routes.chat import router as chat_router

app.include_router(tasks_router)
app.include_router(chat_router)


if __name__ == "__main__":
    import uvicorn

    port = int(os.getenv("PORT", "7860"))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True, log_level="info")
