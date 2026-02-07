"""
Test suite for user data isolation and authorization.

Tests cover:
- Users can only access their own tasks
- Users cannot modify other users' tasks
- Users cannot delete other users' tasks
- Wrong user_id in path returns 403
"""
import pytest
from httpx import AsyncClient
from backend.models import Task


@pytest.mark.asyncio
class TestUserDataIsolation:
    """Tests to ensure users can only access their own data."""

    async def test_user_cannot_see_other_user_tasks_in_list(
        self,
        client: AsyncClient,
        test_user_id: str,
        test_user_headers: dict,
        other_user_task: Task
    ):
        """Test user's task list doesn't include other users' tasks."""
        response = await client.get(
            f"/api/{test_user_id}/tasks",
            headers=test_user_headers
        )

        assert response.status_code == 200
        data = response.json()
        # Should not see other user's task
        task_ids = [task["id"] for task in data]
        assert other_user_task.id not in task_ids
        # All tasks should belong to test_user
        assert all(task["user_id"] == test_user_id for task in data)

    async def test_user_list_shows_only_own_tasks(
        self,
        client: AsyncClient,
        test_user_id: str,
        test_user_headers: dict,
        test_task: Task,
        other_user_task: Task
    ):
        """Test user sees only their own tasks when both users have tasks."""
        response = await client.get(
            f"/api/{test_user_id}/tasks",
            headers=test_user_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["id"] == test_task.id
        assert data[0]["user_id"] == test_user_id


@pytest.mark.asyncio
class TestAccessOtherUserTasks:
    """Tests for attempting to access other users' tasks."""

    async def test_user_cannot_access_other_user_task_by_id(
        self,
        client: AsyncClient,
        test_user_id: str,
        test_user_headers: dict,
        other_user_task: Task
    ):
        """Test user cannot retrieve another user's task by ID."""
        response = await client.get(
            f"/api/{test_user_id}/tasks/{other_user_task.id}",
            headers=test_user_headers
        )

        # Should return 404 to prevent task ID enumeration
        assert response.status_code == 404
        data = response.json()
        assert "detail" in data
        assert data["detail"] == "Task not found"

    async def test_user_cannot_modify_other_user_task(
        self,
        client: AsyncClient,
        test_user_id: str,
        test_user_headers: dict,
        other_user_task: Task
    ):
        """Test user cannot update another user's task."""
        update_data = {
            "title": "Trying to modify other user's task",
            "completed": True
        }

        response = await client.put(
            f"/api/{test_user_id}/tasks/{other_user_task.id}",
            json=update_data,
            headers=test_user_headers
        )

        # Should return 404 to prevent task ID enumeration
        assert response.status_code == 404
        data = response.json()
        assert data["detail"] == "Task not found"

    async def test_user_cannot_delete_other_user_task(
        self,
        client: AsyncClient,
        test_user_id: str,
        test_user_headers: dict,
        other_user_task: Task
    ):
        """Test user cannot delete another user's task."""
        response = await client.delete(
            f"/api/{test_user_id}/tasks/{other_user_task.id}",
            headers=test_user_headers
        )

        # Should return 404 to prevent task ID enumeration
        assert response.status_code == 404
        data = response.json()
        assert data["detail"] == "Task not found"

    async def test_user_cannot_toggle_other_user_task(
        self,
        client: AsyncClient,
        test_user_id: str,
        test_user_headers: dict,
        other_user_task: Task
    ):
        """Test user cannot toggle completion of another user's task."""
        response = await client.patch(
            f"/api/{test_user_id}/tasks/{other_user_task.id}/complete",
            headers=test_user_headers
        )

        # Should return 404 to prevent task ID enumeration
        assert response.status_code == 404


@pytest.mark.asyncio
class TestWrongUserIdInPath:
    """Tests for using wrong user_id in URL path."""

    async def test_wrong_user_id_in_path_list_returns_403(
        self,
        client: AsyncClient,
        test_user_headers: dict,
        other_user_id: str
    ):
        """Test accessing tasks with wrong user_id in path returns 403."""
        response = await client.get(
            f"/api/{other_user_id}/tasks",  # Using other_user_id in path
            headers=test_user_headers  # But authenticated as test_user
        )

        assert response.status_code == 403
        data = response.json()
        assert "detail" in data
        assert data["detail"] == "Not authorized to access this resource"

    async def test_wrong_user_id_in_path_create_returns_403(
        self,
        client: AsyncClient,
        test_user_headers: dict,
        other_user_id: str
    ):
        """Test creating task with wrong user_id in path returns 403."""
        task_data = {
            "title": "Unauthorized task"
        }

        response = await client.post(
            f"/api/{other_user_id}/tasks",  # Using other_user_id
            json=task_data,
            headers=test_user_headers  # Authenticated as test_user
        )

        assert response.status_code == 403
        data = response.json()
        assert data["detail"] == "Not authorized to access this resource"

    async def test_wrong_user_id_in_path_get_returns_403(
        self,
        client: AsyncClient,
        test_user_headers: dict,
        other_user_id: str,
        test_task: Task
    ):
        """Test getting task with wrong user_id in path returns 403."""
        response = await client.get(
            f"/api/{other_user_id}/tasks/{test_task.id}",
            headers=test_user_headers
        )

        assert response.status_code == 403

    async def test_wrong_user_id_in_path_update_returns_403(
        self,
        client: AsyncClient,
        test_user_headers: dict,
        other_user_id: str,
        test_task: Task
    ):
        """Test updating task with wrong user_id in path returns 403."""
        update_data = {
            "title": "Updated"
        }

        response = await client.put(
            f"/api/{other_user_id}/tasks/{test_task.id}",
            json=update_data,
            headers=test_user_headers
        )

        assert response.status_code == 403

    async def test_wrong_user_id_in_path_delete_returns_403(
        self,
        client: AsyncClient,
        test_user_headers: dict,
        other_user_id: str,
        test_task: Task
    ):
        """Test deleting task with wrong user_id in path returns 403."""
        response = await client.delete(
            f"/api/{other_user_id}/tasks/{test_task.id}",
            headers=test_user_headers
        )

        assert response.status_code == 403

    async def test_wrong_user_id_in_path_toggle_returns_403(
        self,
        client: AsyncClient,
        test_user_headers: dict,
        other_user_id: str,
        test_task: Task
    ):
        """Test toggling task with wrong user_id in path returns 403."""
        response = await client.patch(
            f"/api/{other_user_id}/tasks/{test_task.id}/complete",
            headers=test_user_headers
        )

        assert response.status_code == 403


@pytest.mark.asyncio
class TestCrossUserScenarios:
    """Complex scenarios involving multiple users."""

    async def test_two_users_create_tasks_independently(
        self,
        client: AsyncClient,
        test_user_id: str,
        test_user_headers: dict,
        other_user_id: str,
        other_user_headers: dict
    ):
        """Test two users can independently create and manage tasks."""
        # User 1 creates a task
        task1_data = {"title": "User 1 Task"}
        response1 = await client.post(
            f"/api/{test_user_id}/tasks",
            json=task1_data,
            headers=test_user_headers
        )
        assert response1.status_code == 201
        task1_id = response1.json()["id"]

        # User 2 creates a task
        task2_data = {"title": "User 2 Task"}
        response2 = await client.post(
            f"/api/{other_user_id}/tasks",
            json=task2_data,
            headers=other_user_headers
        )
        assert response2.status_code == 201
        task2_id = response2.json()["id"]

        # User 1 lists their tasks - should only see their own
        list1 = await client.get(
            f"/api/{test_user_id}/tasks",
            headers=test_user_headers
        )
        assert list1.status_code == 200
        user1_tasks = list1.json()
        user1_task_ids = [task["id"] for task in user1_tasks]
        assert task1_id in user1_task_ids
        assert task2_id not in user1_task_ids

        # User 2 lists their tasks - should only see their own
        list2 = await client.get(
            f"/api/{other_user_id}/tasks",
            headers=other_user_headers
        )
        assert list2.status_code == 200
        user2_tasks = list2.json()
        user2_task_ids = [task["id"] for task in user2_tasks]
        assert task2_id in user2_task_ids
        assert task1_id not in user2_task_ids

    async def test_user_cannot_guess_other_task_ids(
        self,
        client: AsyncClient,
        test_user_id: str,
        test_user_headers: dict,
        other_user_task: Task
    ):
        """Test that even with knowledge of task ID, user cannot access other's tasks."""
        # Try various operations with known other user's task ID
        operations = [
            ("GET", f"/api/{test_user_id}/tasks/{other_user_task.id}"),
            ("PUT", f"/api/{test_user_id}/tasks/{other_user_task.id}"),
            ("DELETE", f"/api/{test_user_id}/tasks/{other_user_task.id}"),
            ("PATCH", f"/api/{test_user_id}/tasks/{other_user_task.id}/complete"),
        ]

        for method, url in operations:
            if method == "GET":
                response = await client.get(url, headers=test_user_headers)
            elif method == "PUT":
                response = await client.put(
                    url,
                    json={"title": "Hacked"},
                    headers=test_user_headers
                )
            elif method == "DELETE":
                response = await client.delete(url, headers=test_user_headers)
            elif method == "PATCH":
                response = await client.patch(url, headers=test_user_headers)

            # All should return 404 to prevent enumeration
            assert response.status_code == 404, f"{method} {url} should return 404"

    async def test_filter_and_sort_respect_user_isolation(
        self,
        client: AsyncClient,
        test_user_id: str,
        test_user_headers: dict,
        multiple_tasks: list[Task],
        other_user_task: Task
    ):
        """Test filtering and sorting only affect user's own tasks."""
        # List with filters
        response = await client.get(
            f"/api/{test_user_id}/tasks?status=all&sort=title",
            headers=test_user_headers
        )

        assert response.status_code == 200
        data = response.json()
        # Should only see test user's tasks (3 from multiple_tasks fixture)
        assert len(data) == 3
        assert all(task["user_id"] == test_user_id for task in data)
        # Should not include other user's task
        task_ids = [task["id"] for task in data]
        assert other_user_task.id not in task_ids
