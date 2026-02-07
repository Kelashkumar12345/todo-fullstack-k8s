"""
Test suite for JWT authentication and authorization.

Tests cover:
- Missing authentication tokens
- Invalid/expired tokens
- Valid token authentication
- Token with missing user claims
"""
import pytest
from datetime import timedelta
from httpx import AsyncClient
from jose import jwt
from backend.models import Task


# Import test configuration
from conftest import TEST_JWT_SECRET, TEST_JWT_ALGORITHM


@pytest.mark.asyncio
class TestMissingToken:
    """Tests for requests without authentication tokens."""

    async def test_list_tasks_missing_token_returns_401(
        self,
        client: AsyncClient,
        test_user_id: str
    ):
        """Test listing tasks without token returns 401."""
        response = await client.get(
            f"/api/{test_user_id}/tasks"
            # No headers provided
        )

        assert response.status_code == 401
        data = response.json()
        assert "detail" in data

    async def test_create_task_missing_token_returns_401(
        self,
        client: AsyncClient,
        test_user_id: str
    ):
        """Test creating task without token returns 401."""
        task_data = {
            "title": "New Task"
        }

        response = await client.post(
            f"/api/{test_user_id}/tasks",
            json=task_data
            # No headers provided
        )

        assert response.status_code == 401

    async def test_get_task_missing_token_returns_401(
        self,
        client: AsyncClient,
        test_user_id: str,
        test_task: Task
    ):
        """Test getting task without token returns 401."""
        response = await client.get(
            f"/api/{test_user_id}/tasks/{test_task.id}"
            # No headers provided
        )

        assert response.status_code == 401

    async def test_update_task_missing_token_returns_401(
        self,
        client: AsyncClient,
        test_user_id: str,
        test_task: Task
    ):
        """Test updating task without token returns 401."""
        update_data = {
            "title": "Updated"
        }

        response = await client.put(
            f"/api/{test_user_id}/tasks/{test_task.id}",
            json=update_data
            # No headers provided
        )

        assert response.status_code == 401

    async def test_delete_task_missing_token_returns_401(
        self,
        client: AsyncClient,
        test_user_id: str,
        test_task: Task
    ):
        """Test deleting task without token returns 401."""
        response = await client.delete(
            f"/api/{test_user_id}/tasks/{test_task.id}"
            # No headers provided
        )

        assert response.status_code == 401


@pytest.mark.asyncio
class TestInvalidToken:
    """Tests for invalid or malformed tokens."""

    async def test_invalid_token_format_returns_401(
        self,
        client: AsyncClient,
        test_user_id: str
    ):
        """Test request with malformed token returns 401."""
        headers = {
            "Authorization": "Bearer invalid_token_format"
        }

        response = await client.get(
            f"/api/{test_user_id}/tasks",
            headers=headers
        )

        assert response.status_code == 401
        data = response.json()
        assert "detail" in data

    async def test_expired_token_returns_401(
        self,
        client: AsyncClient,
        test_user_id: str
    ):
        """Test request with expired token returns 401."""
        # Create expired token (expired 1 hour ago)
        from datetime import datetime
        payload = {
            "sub": test_user_id,
            "exp": datetime.utcnow() - timedelta(hours=1),
            "iat": datetime.utcnow() - timedelta(hours=2)
        }
        expired_token = jwt.encode(payload, TEST_JWT_SECRET, algorithm=TEST_JWT_ALGORITHM)

        headers = {
            "Authorization": f"Bearer {expired_token}"
        }

        response = await client.get(
            f"/api/{test_user_id}/tasks",
            headers=headers
        )

        assert response.status_code == 401

    async def test_token_with_wrong_signature_returns_401(
        self,
        client: AsyncClient,
        test_user_id: str
    ):
        """Test token signed with wrong secret returns 401."""
        from datetime import datetime
        payload = {
            "sub": test_user_id,
            "exp": datetime.utcnow() + timedelta(hours=1),
            "iat": datetime.utcnow()
        }
        # Sign with different secret
        wrong_token = jwt.encode(payload, "wrong-secret-key", algorithm=TEST_JWT_ALGORITHM)

        headers = {
            "Authorization": f"Bearer {wrong_token}"
        }

        response = await client.get(
            f"/api/{test_user_id}/tasks",
            headers=headers
        )

        assert response.status_code == 401

    async def test_token_missing_bearer_prefix_returns_401(
        self,
        client: AsyncClient,
        test_user_id: str
    ):
        """Test token without 'Bearer' prefix returns 401."""
        from datetime import datetime
        payload = {
            "sub": test_user_id,
            "exp": datetime.utcnow() + timedelta(hours=1),
            "iat": datetime.utcnow()
        }
        token = jwt.encode(payload, TEST_JWT_SECRET, algorithm=TEST_JWT_ALGORITHM)

        headers = {
            "Authorization": token  # Missing "Bearer " prefix
        }

        response = await client.get(
            f"/api/{test_user_id}/tasks",
            headers=headers
        )

        assert response.status_code == 401  # Missing Bearer prefix returns 401 Unauthorized


@pytest.mark.asyncio
class TestValidToken:
    """Tests for valid token authentication."""

    async def test_valid_token_succeeds(
        self,
        client: AsyncClient,
        test_user_id: str,
        test_user_headers: dict
    ):
        """Test request with valid token succeeds."""
        response = await client.get(
            f"/api/{test_user_id}/tasks",
            headers=test_user_headers
        )

        assert response.status_code == 200

    async def test_valid_token_all_endpoints(
        self,
        client: AsyncClient,
        test_user_id: str,
        test_user_headers: dict
    ):
        """Test valid token works for all task endpoints."""
        # List tasks
        list_response = await client.get(
            f"/api/{test_user_id}/tasks",
            headers=test_user_headers
        )
        assert list_response.status_code == 200

        # Create task
        create_response = await client.post(
            f"/api/{test_user_id}/tasks",
            json={"title": "Test Task"},
            headers=test_user_headers
        )
        assert create_response.status_code == 201
        task_id = create_response.json()["id"]

        # Get task
        get_response = await client.get(
            f"/api/{test_user_id}/tasks/{task_id}",
            headers=test_user_headers
        )
        assert get_response.status_code == 200

        # Update task
        update_response = await client.put(
            f"/api/{test_user_id}/tasks/{task_id}",
            json={"title": "Updated"},
            headers=test_user_headers
        )
        assert update_response.status_code == 200

        # Toggle complete
        toggle_response = await client.patch(
            f"/api/{test_user_id}/tasks/{task_id}/complete",
            headers=test_user_headers
        )
        assert toggle_response.status_code == 200

        # Delete task
        delete_response = await client.delete(
            f"/api/{test_user_id}/tasks/{task_id}",
            headers=test_user_headers
        )
        assert delete_response.status_code == 204


@pytest.mark.asyncio
class TestTokenWithMissingClaims:
    """Tests for tokens missing required claims."""

    async def test_token_without_user_id_returns_401(
        self,
        client: AsyncClient,
        test_user_id: str
    ):
        """Test token without user identifier claim returns 401."""
        from datetime import datetime
        # Create token without 'sub', 'user_id', or 'userId'
        payload = {
            "exp": datetime.utcnow() + timedelta(hours=1),
            "iat": datetime.utcnow(),
            "some_other_claim": "value"
        }
        token = jwt.encode(payload, TEST_JWT_SECRET, algorithm=TEST_JWT_ALGORITHM)

        headers = {
            "Authorization": f"Bearer {token}"
        }

        response = await client.get(
            f"/api/{test_user_id}/tasks",
            headers=headers
        )

        assert response.status_code == 401
        data = response.json()
        assert "detail" in data
        assert "user identifier" in data["detail"].lower()


@pytest.mark.asyncio
class TestTokenVariations:
    """Tests for different valid token claim formats."""

    async def test_token_with_sub_claim(
        self,
        client: AsyncClient,
        test_user_id: str
    ):
        """Test token with 'sub' claim for user_id works."""
        from datetime import datetime
        payload = {
            "sub": test_user_id,  # Standard JWT subject claim
            "exp": datetime.utcnow() + timedelta(hours=1),
            "iat": datetime.utcnow()
        }
        token = jwt.encode(payload, TEST_JWT_SECRET, algorithm=TEST_JWT_ALGORITHM)

        headers = {
            "Authorization": f"Bearer {token}"
        }

        response = await client.get(
            f"/api/{test_user_id}/tasks",
            headers=headers
        )

        assert response.status_code == 200

    async def test_token_with_user_id_claim(
        self,
        client: AsyncClient,
        test_user_id: str
    ):
        """Test token with 'user_id' claim works."""
        from datetime import datetime
        payload = {
            "user_id": test_user_id,
            "exp": datetime.utcnow() + timedelta(hours=1),
            "iat": datetime.utcnow()
        }
        token = jwt.encode(payload, TEST_JWT_SECRET, algorithm=TEST_JWT_ALGORITHM)

        headers = {
            "Authorization": f"Bearer {token}"
        }

        response = await client.get(
            f"/api/{test_user_id}/tasks",
            headers=headers
        )

        assert response.status_code == 200

    async def test_token_with_userId_claim(
        self,
        client: AsyncClient,
        test_user_id: str
    ):
        """Test token with 'userId' claim (camelCase) works."""
        from datetime import datetime
        payload = {
            "userId": test_user_id,
            "exp": datetime.utcnow() + timedelta(hours=1),
            "iat": datetime.utcnow()
        }
        token = jwt.encode(payload, TEST_JWT_SECRET, algorithm=TEST_JWT_ALGORITHM)

        headers = {
            "Authorization": f"Bearer {token}"
        }

        response = await client.get(
            f"/api/{test_user_id}/tasks",
            headers=headers
        )

        assert response.status_code == 200
