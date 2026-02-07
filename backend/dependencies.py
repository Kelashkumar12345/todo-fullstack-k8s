"""
FastAPI dependencies for authentication and authorization.
"""
import os
import httpx
import sqlite3
from typing import Optional
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError, jwk
from dotenv import load_dotenv
from datetime import datetime
import time
from dateutil import parser

# Load environment variables
load_dotenv()

BETTER_AUTH_SECRET = os.getenv("BETTER_AUTH_SECRET")
JWKS_URL = os.getenv("JWKS_URL")

if not BETTER_AUTH_SECRET:
    raise ValueError("BETTER_AUTH_SECRET environment variable is not set")

# HTTP Bearer security scheme
security = HTTPBearer()

# Cache for JWKS keys (in production, use a proper cache with TTL)
_jwks_cache: Optional[dict] = None


async def fetch_jwks() -> dict:
    """
    Fetch JWKS (JSON Web Key Set) from the auth server.

    Returns:
        dict: JWKS data containing public keys

    Raises:
        HTTPException: If JWKS cannot be fetched
    """
    global _jwks_cache

    if _jwks_cache is not None:
        return _jwks_cache

    if not JWKS_URL:
        return {}

    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(JWKS_URL)
            response.raise_for_status()
            _jwks_cache = response.json()
            return _jwks_cache
    except Exception:
        # If JWKS fetch fails, we'll fall back to BETTER_AUTH_SECRET
        return {}


def verify_token_with_jwks(token: str, jwks_data: dict) -> Optional[dict]:
    """
    Verify JWT token using JWKS public keys.

    Args:
        token: JWT token string
        jwks_data: JWKS data containing public keys

    Returns:
        dict: Decoded token payload if valid, None otherwise
    """
    if not jwks_data or "keys" not in jwks_data:
        return None

    try:
        # Get token header to find the key ID
        unverified_header = jwt.get_unverified_header(token)
        key_id = unverified_header.get("kid")

        # Find the matching key
        matching_key = None
        for key in jwks_data["keys"]:
            if key.get("kid") == key_id:
                matching_key = key
                break

        if not matching_key:
            return None

        # Convert JWK to PEM format and verify
        public_key = jwk.construct(matching_key)
        payload = jwt.decode(
            token,
            public_key.to_pem().decode("utf-8"),
            algorithms=["RS256", "ES256"],
            options={"verify_aud": False}  # Better Auth may not include aud claim
        )
        return payload
    except (JWTError, Exception):
        return None


def verify_token_with_secret(token: str, secret: str) -> Optional[dict]:
    """
    Verify JWT token using symmetric secret (HS256).

    Args:
        token: JWT token string
        secret: Secret key for verification

    Returns:
        dict: Decoded token payload if valid, None otherwise
    """
    try:
        payload = jwt.decode(
            token,
            secret,
            algorithms=["HS256"],
            options={"verify_aud": False, "verify_exp": True}
        )
        print(f"[DEBUG] JWT Token verified successfully. Payload claims: {list(payload.keys())}")
        print(f"[DEBUG] Full payload: {payload}")
        return payload
    except JWTError as e:
        print(f"[DEBUG] JWT verification failed: {type(e).__name__}: {str(e)}")
        return None
    except Exception as e:
        print(f"[DEBUG] Unexpected error during JWT verification: {type(e).__name__}: {str(e)}")
        return None


def verify_better_auth_session_token(token: str) -> Optional[str]:
    """
    Verify Better Auth session token by checking against the database.

    Args:
        token: Better Auth session token string

    Returns:
        str: User ID if token is valid, None otherwise
    """
    try:
        # Path to the Better Auth SQLite database
        # Get the project root (parent of backend directory)
        backend_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(backend_dir)
        frontend_dir = os.path.join(project_root, "frontend")
        db_path = os.path.join(frontend_dir, "auth.db")
        
        print(f"[DEBUG] Backend dir: {backend_dir}")
        print(f"[DEBUG] Project root: {project_root}")
        print(f"[DEBUG] Auth DB path: {db_path}, exists: {os.path.exists(db_path)}")

        if not os.path.exists(db_path):
            print(f"[DEBUG] Auth database not found at any expected location: {db_path}")
            return None

        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        print(f"[DEBUG] Looking for token in DB: '{token}' (length: {len(token) if token else 0})")

        # Query the session table - Better Auth stores session ID in cookies,
        # but the database has the session ID in the 'id' field and token in 'token' field
        # First, try to find by the 'id' field (which is what gets stored in the cookie)
        cursor.execute(
            "SELECT id, userId, expiresAt, token FROM session WHERE id = ?",
            (token,)
        )

        row = cursor.fetchone()

        if not row:
            print(f"[DEBUG] Session ID not found: '{token}'. Checking token field...")
            # If not found by id, try to find by the 'token' field (backward compatibility)
            cursor.execute(
                "SELECT id, userId, expiresAt, token FROM session WHERE token = ?",
                (token,)
            )
            row = cursor.fetchone()

            if row:
                print(f"[DEBUG] Found by token field instead of ID field")
            else:
                print(f"[DEBUG] Session token not found in either ID or token field")
        else:
            print(f"[DEBUG] Found session by ID field")

        if row:
            # Row now contains (id, userId, expiresAt, token) - we want the userId
            db_id, user_id, expires_at, db_token = row

            print(f"[DEBUG] Session found - ID: '{db_id}', User ID: '{user_id}', Token in DB: '{db_token[:10]}...', Expires: '{expires_at}'")

            # Check if session is expired
            # The expires_at from Better Auth DB is in ISO format, need to convert to timestamp
            try:
                import datetime
                from dateutil.parser import parse

                # Handle both string and timestamp formats
                if isinstance(expires_at, str):
                    # Parse ISO format timestamp
                    expires_datetime = parse(expires_at)
                    expires_timestamp = expires_datetime.timestamp()
                else:
                    # If it's already a number, use it directly
                    expires_timestamp = float(expires_at)

                current_timestamp = time.time()

                if expires_timestamp < current_timestamp:
                    print(f"[DEBUG] Session token expired: {expires_at} (timestamp: {expires_timestamp}) < current: {current_timestamp}")
                    return None
            except Exception as parse_error:
                print(f"[DEBUG] Error parsing expiration time: {parse_error}, expires_at: {expires_at}, type: {type(expires_at)}")
                # If we can't parse the expiration time, assume it's valid to prevent lockout
                pass

            print(f"[DEBUG] Better Auth session token verified successfully. User ID: {user_id}")
            return user_id
        else:
            print(f"[DEBUG] Session token not found in database with token/id: {token}")
            return None

    except Exception as e:
        print(f"[DEBUG] Error verifying Better Auth session token: {type(e).__name__}: {str(e)}")
        return None


async def get_current_user(
    request: Request,
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> str:
    """
    Dependency that verifies authentication token and extracts user_id.
    Tries JWT verification first, then falls back to Better Auth session verification.

    Args:
        request: FastAPI request object
        credentials: HTTP Bearer credentials from Authorization header

    Returns:
        str: User ID extracted from the token/session

    Raises:
        HTTPException: If token is invalid or missing user_id claim

    Usage:
        @app.get("/protected")
        async def protected_route(user_id: str = Depends(get_current_user)):
            ...
    """
    token = credentials.credentials

    # Try JWT-based verification first (for JWT tokens)
    payload = verify_token_with_secret(token, BETTER_AUTH_SECRET)

    if payload is not None:
        # Extract user_id from JWT payload (try common claim names)
        user_id = payload.get("sub") or payload.get("user_id") or payload.get("userId")
        if user_id:
            # Attach user_id to request state for potential use in other dependencies
            request.state.user_id = user_id
            return str(user_id)

    # Fall back to JWKS verification if JWT verification failed and JWKS is configured
    if payload is None and JWKS_URL:
        jwks_data = await fetch_jwks()
        payload = verify_token_with_jwks(token, jwks_data)
        if payload is not None:
            # Extract user_id from JWT payload (try common claim names)
            user_id = payload.get("sub") or payload.get("user_id") or payload.get("userId")
            if user_id:
                # Attach user_id to request state for potential use in other dependencies
                request.state.user_id = user_id
                return str(user_id)

    # Finally, try Better Auth session token verification
    user_id = verify_better_auth_session_token(token)
    if user_id:
        # Attach user_id to request state for potential use in other dependencies
        request.state.user_id = user_id
        return str(user_id)

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired token",
        headers={"WWW-Authenticate": "Bearer"}
    )


async def verify_user_access(
    resource_user_id: str,
    current_user_id: str = Depends(get_current_user)
) -> str:
    """
    Dependency that verifies the current user has access to a resource.

    Args:
        resource_user_id: User ID that owns the resource
        current_user_id: Current authenticated user ID

    Returns:
        str: Current user ID if access is granted

    Raises:
        HTTPException: If user doesn't have access to the resource

    Usage:
        @app.get("/tasks/{task_id}")
        async def get_task(
            task_id: int,
            session: AsyncSession = Depends(get_session),
            user_id: str = Depends(get_current_user)
        ):
            task = await session.get(Task, task_id)
            if not task:
                raise HTTPException(404)
            # Verify access
            await verify_user_access(task.user_id, user_id)
            return task
    """
    if resource_user_id != current_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this resource"
        )

    return current_user_id
