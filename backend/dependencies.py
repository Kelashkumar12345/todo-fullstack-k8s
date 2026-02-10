"""
FastAPI dependencies for authentication and authorization.
Verifies Better Auth session tokens against PostgreSQL database.
"""
import os
from typing import Optional
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from datetime import datetime, timezone

import asyncpg

load_dotenv()

BETTER_AUTH_SECRET = os.getenv("BETTER_AUTH_SECRET")
AUTH_DATABASE_URL = os.getenv("AUTH_DATABASE_URL", os.getenv("DATABASE_URL"))

if not BETTER_AUTH_SECRET:
    raise ValueError("BETTER_AUTH_SECRET environment variable is not set")

security = HTTPBearer()

# Auth DB connection pool
_auth_pool: Optional[asyncpg.Pool] = None


def _normalize_pg_url(url: str) -> str:
    """Convert any PostgreSQL URL variant to plain postgresql:// for asyncpg."""
    if url.startswith("postgresql+asyncpg://"):
        url = url.replace("postgresql+asyncpg://", "postgresql://", 1)
    # asyncpg expects sslmode= (standard libpq param), not ssl=
    url = url.replace("ssl=require", "sslmode=require")
    url = url.replace("ssl=prefer", "sslmode=prefer")
    url = url.replace("ssl=disable", "sslmode=disable")
    return url


async def init_auth_pool() -> None:
    """Initialize the asyncpg connection pool for auth session verification."""
    global _auth_pool
    if not AUTH_DATABASE_URL:
        raise ValueError("AUTH_DATABASE_URL or DATABASE_URL must be set for session verification")
    db_url = _normalize_pg_url(AUTH_DATABASE_URL)
    _auth_pool = await asyncpg.create_pool(db_url, min_size=1, max_size=5)


async def close_auth_pool() -> None:
    """Close the auth database connection pool."""
    global _auth_pool
    if _auth_pool:
        await _auth_pool.close()
        _auth_pool = None


async def verify_session_token(token: str) -> Optional[str]:
    """
    Verify a Better Auth session token against the PostgreSQL session table.

    Args:
        token: Session token string from Authorization header

    Returns:
        User ID if session is valid and not expired, None otherwise
    """
    if not _auth_pool:
        return None

    try:
        async with _auth_pool.acquire() as conn:
            row = await conn.fetchrow(
                'SELECT "userId", "expiresAt" FROM "session" WHERE "token" = $1',
                token,
            )

            if not row:
                return None

            expires_at = row["expiresAt"]
            if isinstance(expires_at, datetime):
                exp = expires_at if expires_at.tzinfo else expires_at.replace(tzinfo=timezone.utc)
                if exp < datetime.now(timezone.utc):
                    return None

            return str(row["userId"])
    except Exception:
        return None


async def get_current_user(
    request: Request,
    credentials: HTTPAuthorizationCredentials = Depends(security),
) -> str:
    """
    Dependency that extracts and verifies the user from the Authorization header.
    Tries JWT verification first, then falls back to session token lookup.

    Returns:
        str: Authenticated user ID

    Raises:
        HTTPException 401: If token is invalid or expired
    """
    token = credentials.credentials

    # Try JWT verification first (HS256 with BETTER_AUTH_SECRET)
    try:
        from jose import jwt, JWTError

        payload = jwt.decode(
            token,
            BETTER_AUTH_SECRET,
            algorithms=["HS256"],
            options={"verify_aud": False, "verify_exp": True},
        )
        user_id = payload.get("sub") or payload.get("user_id") or payload.get("userId")
        if user_id:
            request.state.user_id = user_id
            return str(user_id)
    except Exception:
        pass

    # Fall back to Better Auth session token verification (PostgreSQL lookup)
    user_id = await verify_session_token(token)
    if user_id:
        request.state.user_id = user_id
        return str(user_id)

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired token",
        headers={"WWW-Authenticate": "Bearer"},
    )
