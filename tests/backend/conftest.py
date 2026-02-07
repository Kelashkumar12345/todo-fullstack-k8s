"""
Pytest fixtures for Backend API testing.

Provides test database, HTTP client, authentication mocks, and test user fixtures.
"""
import sys
from pathlib import Path

# Add project root to Python path FIRST (before any backend imports)
project_root = Path(__file__).resolve().parent.parent.parent
print(f"\n========== CONFTEST DEBUG ==========")
print(f"Current working directory: {Path.cwd()}")
print(f"__file__: {__file__}")
print(f"Resolved project_root: {project_root}")
print(f"sys.path before insert: {sys.path[:3]}")
sys.path.insert(0, str(project_root))
print(f"sys.path after insert: {sys.path[:3]}")
print(f"backend dir exists: {(project_root / 'backend').exists()}")
print("====================================\n")

import os
from typing import AsyncGenerator, Dict
from datetime import datetime, timedelta
import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlmodel import SQLModel
from httpx import AsyncClient, ASGITransport
from jose import jwt

# Set test environment variable before importing app
os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///:memory:"
os.environ["BETTER_AUTH_SECRET"] = "test-secret-key-for-testing-only"
os.environ["JWKS_URL"] = ""  # Disable JWKS for testing

# Import after setting environment variables
from backend.main import app
from backend.db import get_session
from backend.models import Task


# Test JWT configuration
TEST_JWT_SECRET = "test-secret-key-for-testing-only"
TEST_JWT_ALGORITHM = "HS256"


@pytest.fixture(scope="session")
def anyio_backend():
    """Configure async backend for pytest-asyncio."""
    return "asyncio"


@pytest_asyncio.fixture
async def test_engine():
    """
    Create an in-memory SQLite database engine for testing.

    Yields:
        AsyncEngine: Test database engine
    """
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        echo=False,
        future=True,
    )

    # Create all tables
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)

    yield engine

    # Cleanup
    await engine.dispose()


@pytest_asyncio.fixture
async def test_session(test_engine) -> AsyncGenerator[AsyncSession, None]:
    """
    Create a test database session.

    Args:
        test_engine: Test database engine

    Yields:
        AsyncSession: Test database session
    """
    async_session_maker = async_sessionmaker(
        test_engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autocommit=False,
        autoflush=False,
    )

    async with async_session_maker() as session:
        yield session
        await session.rollback()


@pytest_asyncio.fixture
async def client(test_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """
    Create an async HTTP client for testing FastAPI endpoints.

    Args:
        test_session: Test database session

    Yields:
        AsyncClient: HTTP client with overridden database dependency
    """
    # Override the get_session dependency to use test session
    async def override_get_session():
        yield test_session

    app.dependency_overrides[get_session] = override_get_session

    # Create client with AsyncClient and ASGITransport
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac

    # Clear overrides
    app.dependency_overrides.clear()


def create_test_token(user_id: str, expires_delta: timedelta = None) -> str:
    """
    Create a test JWT token for authentication.

    Args:
        user_id: User identifier to encode in token
        expires_delta: Optional expiration time delta

    Returns:
        str: Encoded JWT token
    """
    if expires_delta is None:
        expires_delta = timedelta(hours=1)

    expire = datetime.utcnow() + expires_delta
    payload = {
        "sub": user_id,
        "exp": expire,
        "iat": datetime.utcnow()
    }

    token = jwt.encode(payload, TEST_JWT_SECRET, algorithm=TEST_JWT_ALGORITHM)
    return token


def create_auth_headers(user_id: str) -> Dict[str, str]:
    """
    Create authentication headers with Bearer token.

    Args:
        user_id: User identifier

    Returns:
        Dict[str, str]: Headers dictionary with Authorization header
    """
    token = create_test_token(user_id)
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def test_user_id() -> str:
    """
    Fixture providing a test user ID.

    Returns:
        str: Test user ID
    """
    return "test_user_123"


@pytest.fixture
def test_user_headers(test_user_id: str) -> Dict[str, str]:
    """
    Fixture providing authentication headers for test user.

    Args:
        test_user_id: Test user ID fixture

    Returns:
        Dict[str, str]: Authentication headers
    """
    return create_auth_headers(test_user_id)


@pytest.fixture
def other_user_id() -> str:
    """
    Fixture providing a different user ID for isolation testing.

    Returns:
        str: Other user ID
    """
    return "other_user_456"


@pytest.fixture
def other_user_headers(other_user_id: str) -> Dict[str, str]:
    """
    Fixture providing authentication headers for other user.

    Args:
        other_user_id: Other user ID fixture

    Returns:
        Dict[str, str]: Authentication headers
    """
    return create_auth_headers(other_user_id)


@pytest_asyncio.fixture
async def test_task(test_session: AsyncSession, test_user_id: str) -> Task:
    """
    Create a test task in the database.

    Args:
        test_session: Test database session
        test_user_id: Test user ID

    Returns:
        Task: Created test task
    """
    task = Task(
        user_id=test_user_id,
        title="Test Task",
        description="This is a test task",
        completed=False
    )
    test_session.add(task)
    await test_session.commit()
    await test_session.refresh(task)
    return task


@pytest_asyncio.fixture
async def completed_task(test_session: AsyncSession, test_user_id: str) -> Task:
    """
    Create a completed test task in the database.

    Args:
        test_session: Test database session
        test_user_id: Test user ID

    Returns:
        Task: Created completed task
    """
    task = Task(
        user_id=test_user_id,
        title="Completed Task",
        description="This task is completed",
        completed=True
    )
    test_session.add(task)
    await test_session.commit()
    await test_session.refresh(task)
    return task


@pytest_asyncio.fixture
async def other_user_task(test_session: AsyncSession, other_user_id: str) -> Task:
    """
    Create a task belonging to a different user for isolation testing.

    Args:
        test_session: Test database session
        other_user_id: Other user ID

    Returns:
        Task: Created task for other user
    """
    task = Task(
        user_id=other_user_id,
        title="Other User's Task",
        description="This task belongs to another user",
        completed=False
    )
    test_session.add(task)
    await test_session.commit()
    await test_session.refresh(task)
    return task


@pytest_asyncio.fixture
async def multiple_tasks(test_session: AsyncSession, test_user_id: str) -> list[Task]:
    """
    Create multiple test tasks with different properties for filter/sort testing.

    Args:
        test_session: Test database session
        test_user_id: Test user ID

    Returns:
        list[Task]: List of created tasks
    """
    tasks = [
        Task(
            user_id=test_user_id,
            title="Z Last Title",
            description="Task with last alphabetical title",
            completed=False
        ),
        Task(
            user_id=test_user_id,
            title="A First Title",
            description="Task with first alphabetical title",
            completed=True
        ),
        Task(
            user_id=test_user_id,
            title="M Middle Title",
            description="Task with middle alphabetical title",
            completed=False
        ),
    ]

    for task in tasks:
        test_session.add(task)

    await test_session.commit()

    # Refresh all tasks to get their IDs
    for task in tasks:
        await test_session.refresh(task)

    return tasks
