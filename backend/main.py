"""
FastAPI application entry point with middleware, lifespan management, and core endpoints.
"""
import os
from contextlib import asynccontextmanager
from typing import AsyncGenerator
from fastapi import FastAPI, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from dotenv import load_dotenv
from sqlalchemy import text
try:
    from backend.db import create_db_and_tables, close_db, engine
except ImportError:
    from db import create_db_and_tables, close_db, engine

# Load environment variables
load_dotenv()

FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:3000")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    Lifespan context manager for application startup and shutdown events.

    Startup:
        - Creates database tables if they don't exist

    Shutdown:
        - Closes database connections
    """
    # Startup: Create database tables
    await create_db_and_tables()
    print("Database tables created successfully")

    yield

    # Shutdown: Close database connections
    await close_db()
    print("Database connections closed")


# Initialize FastAPI application
app = FastAPI(
    title="Todo API",
    description="Backend API for Todo application with JWT authentication",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json"
)

# Configure CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        FRONTEND_URL,
        "http://localhost:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:3001",
        "http://localhost:8000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"]
)


@app.get(
    "/health",
    status_code=status.HTTP_200_OK,
    summary="Health Check",
    description="Basic health check endpoint that returns service status",
    response_description="Service health status",
    tags=["Health"]
)
async def health_check() -> JSONResponse:
    """
    Health check endpoint.

    Returns:
        JSONResponse: Service status and version information
    """
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={
            "status": "healthy",
            "service": "todo-api",
            "version": "1.0.0"
        }
    )


@app.get(
    "/ready",
    status_code=status.HTTP_200_OK,
    summary="Readiness Check",
    description="Readiness check endpoint that verifies database connectivity",
    response_description="Service readiness status",
    tags=["Health"]
)
async def readiness_check() -> JSONResponse:
    """
    Readiness check endpoint that verifies database connectivity.

    Returns:
        JSONResponse: Service readiness status with database connection info

    Raises:
        HTTPException: 503 if database is not accessible
    """
    try:
        # Test database connection
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))

        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "status": "ready",
                "service": "todo-api",
                "database": "connected"
            }
        )
    except Exception as e:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "status": "not ready",
                "service": "todo-api",
                "database": "disconnected",
                "error": str(e)
            }
        )


# Import and include routers
try:
    from backend.routes.tasks import router as tasks_router
except ImportError:
    from routes.tasks import router as tasks_router

# Register tasks router (routes already include /api prefix, so no prefix here)
app.include_router(tasks_router)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
