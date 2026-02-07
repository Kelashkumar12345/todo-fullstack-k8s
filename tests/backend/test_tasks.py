"""
Test suite for Task CRUD operations and filtering/sorting.

Tests cover:
- Task creation (success and validation errors)
- Task listing (empty, with data, filtering, sorting)
- Task retrieval (success and not found)
- Task updates (full and partial)
- Task deletion (success and not found)
- Task completion toggle
"""
import pytest
from httpx import AsyncClient
from backend.models import Task


@pytest.mark.asyncio
class TestTaskCreation:
    """Tests for creating tasks."""

    async def test_create_task_success(
        self,
        client: AsyncClient,
        test_user_id: str,
        test_user_headers: dict
    ):
        """Test successful task creation with all fields."""
        task_data = {
            "title": "New Task",
            "description": "Task description",
            "completed": False
        }

        response = await client.post(
            f"/api/{test_user_id}/tasks",
            json=task_data,
            headers=test_user_headers
        )

        assert response.status_code == 201
        data = response.json()
        assert data["title"] == task_data["title"]
        assert data["description"] == task_data["description"]
        assert data["completed"] == task_data["completed"]
        assert data["user_id"] == test_user_id
        assert "id" in data
        assert "created_at" in data
        assert "updated_at" in data

    async def test_create_task_minimal(
        self,
        client: AsyncClient,
        test_user_id: str,
        test_user_headers: dict
    ):
        """Test task creation with only required fields."""
        task_data = {
            "title": "Minimal Task"
        }

        response = await client.post(
            f"/api/{test_user_id}/tasks",
            json=task_data,
            headers=test_user_headers
        )

        assert response.status_code == 201
        data = response.json()
        assert data["title"] == task_data["title"]
        assert data["description"] is None
        assert data["completed"] is False

    async def test_create_task_validation_error_empty_title(
        self,
        client: AsyncClient,
        test_user_id: str,
        test_user_headers: dict
    ):
        """Test task creation fails with empty title."""
        task_data = {
            "title": "",
            "description": "Valid description"
        }

        response = await client.post(
            f"/api/{test_user_id}/tasks",
            json=task_data,
            headers=test_user_headers
        )

        assert response.status_code == 422
        data = response.json()
        assert "detail" in data

    async def test_create_task_validation_error_missing_title(
        self,
        client: AsyncClient,
        test_user_id: str,
        test_user_headers: dict
    ):
        """Test task creation fails without title field."""
        task_data = {
            "description": "Valid description"
        }

        response = await client.post(
            f"/api/{test_user_id}/tasks",
            json=task_data,
            headers=test_user_headers
        )

        assert response.status_code == 422

    async def test_create_task_validation_error_title_too_long(
        self,
        client: AsyncClient,
        test_user_id: str,
        test_user_headers: dict
    ):
        """Test task creation fails with title exceeding max length."""
        task_data = {
            "title": "x" * 201  # Max is 200
        }

        response = await client.post(
            f"/api/{test_user_id}/tasks",
            json=task_data,
            headers=test_user_headers
        )

        assert response.status_code == 422


@pytest.mark.asyncio
class TestTaskListing:
    """Tests for listing tasks."""

    async def test_list_tasks_empty(
        self,
        client: AsyncClient,
        test_user_id: str,
        test_user_headers: dict
    ):
        """Test listing tasks returns empty array when user has no tasks."""
        response = await client.get(
            f"/api/{test_user_id}/tasks",
            headers=test_user_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) == 0

    async def test_list_tasks_returns_user_tasks(
        self,
        client: AsyncClient,
        test_user_id: str,
        test_user_headers: dict,
        test_task: Task
    ):
        """Test listing tasks returns only the authenticated user's tasks."""
        response = await client.get(
            f"/api/{test_user_id}/tasks",
            headers=test_user_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) == 1
        assert data[0]["id"] == test_task.id
        assert data[0]["title"] == test_task.title
        assert data[0]["user_id"] == test_user_id

    async def test_list_tasks_multiple(
        self,
        client: AsyncClient,
        test_user_id: str,
        test_user_headers: dict,
        multiple_tasks: list[Task]
    ):
        """Test listing multiple tasks."""
        response = await client.get(
            f"/api/{test_user_id}/tasks",
            headers=test_user_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data) == 3
        assert all(task["user_id"] == test_user_id for task in data)


@pytest.mark.asyncio
class TestTaskRetrieval:
    """Tests for retrieving a single task."""

    async def test_get_task_success(
        self,
        client: AsyncClient,
        test_user_id: str,
        test_user_headers: dict,
        test_task: Task
    ):
        """Test successfully retrieving a task by ID."""
        response = await client.get(
            f"/api/{test_user_id}/tasks/{test_task.id}",
            headers=test_user_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == test_task.id
        assert data["title"] == test_task.title
        assert data["description"] == test_task.description
        assert data["completed"] == test_task.completed
        assert data["user_id"] == test_user_id

    async def test_get_task_not_found(
        self,
        client: AsyncClient,
        test_user_id: str,
        test_user_headers: dict
    ):
        """Test retrieving non-existent task returns 404."""
        non_existent_id = 99999

        response = await client.get(
            f"/api/{test_user_id}/tasks/{non_existent_id}",
            headers=test_user_headers
        )

        assert response.status_code == 404
        data = response.json()
        assert "detail" in data
        assert data["detail"] == "Task not found"


@pytest.mark.asyncio
class TestTaskUpdate:
    """Tests for updating tasks."""

    async def test_update_task_success(
        self,
        client: AsyncClient,
        test_user_id: str,
        test_user_headers: dict,
        test_task: Task
    ):
        """Test successfully updating all task fields."""
        update_data = {
            "title": "Updated Title",
            "description": "Updated description",
            "completed": True
        }

        response = await client.put(
            f"/api/{test_user_id}/tasks/{test_task.id}",
            json=update_data,
            headers=test_user_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == test_task.id
        assert data["title"] == update_data["title"]
        assert data["description"] == update_data["description"]
        assert data["completed"] == update_data["completed"]
        assert data["updated_at"] is not None  # updated_at is set

    async def test_update_task_partial(
        self,
        client: AsyncClient,
        test_user_id: str,
        test_user_headers: dict,
        test_task: Task
    ):
        """Test partial update (only some fields)."""
        update_data = {
            "title": "Only Title Updated"
        }

        response = await client.put(
            f"/api/{test_user_id}/tasks/{test_task.id}",
            json=update_data,
            headers=test_user_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert data["title"] == update_data["title"]
        # Other fields should remain unchanged
        assert data["description"] == test_task.description
        assert data["completed"] == test_task.completed

    async def test_update_task_only_completed(
        self,
        client: AsyncClient,
        test_user_id: str,
        test_user_headers: dict,
        test_task: Task
    ):
        """Test updating only the completed status."""
        update_data = {
            "completed": True
        }

        response = await client.put(
            f"/api/{test_user_id}/tasks/{test_task.id}",
            json=update_data,
            headers=test_user_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert data["completed"] is True
        assert data["title"] == test_task.title

    async def test_update_task_not_found(
        self,
        client: AsyncClient,
        test_user_id: str,
        test_user_headers: dict
    ):
        """Test updating non-existent task returns 404."""
        non_existent_id = 99999
        update_data = {
            "title": "This won't work"
        }

        response = await client.put(
            f"/api/{test_user_id}/tasks/{non_existent_id}",
            json=update_data,
            headers=test_user_headers
        )

        assert response.status_code == 404


@pytest.mark.asyncio
class TestTaskDeletion:
    """Tests for deleting tasks."""

    async def test_delete_task_success(
        self,
        client: AsyncClient,
        test_user_id: str,
        test_user_headers: dict,
        test_task: Task
    ):
        """Test successfully deleting a task."""
        response = await client.delete(
            f"/api/{test_user_id}/tasks/{test_task.id}",
            headers=test_user_headers
        )

        assert response.status_code == 204

        # Verify task is deleted
        get_response = await client.get(
            f"/api/{test_user_id}/tasks/{test_task.id}",
            headers=test_user_headers
        )
        assert get_response.status_code == 404

    async def test_delete_task_not_found(
        self,
        client: AsyncClient,
        test_user_id: str,
        test_user_headers: dict
    ):
        """Test deleting non-existent task returns 404."""
        non_existent_id = 99999

        response = await client.delete(
            f"/api/{test_user_id}/tasks/{non_existent_id}",
            headers=test_user_headers
        )

        assert response.status_code == 404


@pytest.mark.asyncio
class TestTaskToggleComplete:
    """Tests for toggling task completion status."""

    async def test_toggle_complete_false_to_true(
        self,
        client: AsyncClient,
        test_user_id: str,
        test_user_headers: dict,
        test_task: Task
    ):
        """Test toggling task from incomplete to complete."""
        assert test_task.completed is False

        response = await client.patch(
            f"/api/{test_user_id}/tasks/{test_task.id}/complete",
            headers=test_user_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert data["completed"] is True
        assert data["id"] == test_task.id

    async def test_toggle_complete_true_to_false(
        self,
        client: AsyncClient,
        test_user_id: str,
        test_user_headers: dict,
        completed_task: Task
    ):
        """Test toggling task from complete to incomplete."""
        assert completed_task.completed is True

        response = await client.patch(
            f"/api/{test_user_id}/tasks/{completed_task.id}/complete",
            headers=test_user_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert data["completed"] is False
        assert data["id"] == completed_task.id

    async def test_toggle_complete_twice(
        self,
        client: AsyncClient,
        test_user_id: str,
        test_user_headers: dict,
        test_task: Task
    ):
        """Test toggling completion status multiple times."""
        # First toggle: false -> true
        response1 = await client.patch(
            f"/api/{test_user_id}/tasks/{test_task.id}/complete",
            headers=test_user_headers
        )
        assert response1.json()["completed"] is True

        # Second toggle: true -> false
        response2 = await client.patch(
            f"/api/{test_user_id}/tasks/{test_task.id}/complete",
            headers=test_user_headers
        )
        assert response2.json()["completed"] is False


@pytest.mark.asyncio
class TestTaskFiltering:
    """Tests for filtering tasks by status."""

    async def test_filter_by_all(
        self,
        client: AsyncClient,
        test_user_id: str,
        test_user_headers: dict,
        multiple_tasks: list[Task]
    ):
        """Test filtering with 'all' returns all tasks."""
        response = await client.get(
            f"/api/{test_user_id}/tasks?status=all",
            headers=test_user_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data) == 3

    async def test_filter_by_pending(
        self,
        client: AsyncClient,
        test_user_id: str,
        test_user_headers: dict,
        multiple_tasks: list[Task]
    ):
        """Test filtering returns only pending (incomplete) tasks."""
        response = await client.get(
            f"/api/{test_user_id}/tasks?status=pending",
            headers=test_user_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2
        assert all(task["completed"] is False for task in data)

    async def test_filter_by_completed(
        self,
        client: AsyncClient,
        test_user_id: str,
        test_user_headers: dict,
        multiple_tasks: list[Task]
    ):
        """Test filtering returns only completed tasks."""
        response = await client.get(
            f"/api/{test_user_id}/tasks?status=completed",
            headers=test_user_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert all(task["completed"] is True for task in data)


@pytest.mark.asyncio
class TestTaskSorting:
    """Tests for sorting tasks."""

    async def test_sort_by_title(
        self,
        client: AsyncClient,
        test_user_id: str,
        test_user_headers: dict,
        multiple_tasks: list[Task]
    ):
        """Test sorting tasks by title alphabetically."""
        response = await client.get(
            f"/api/{test_user_id}/tasks?sort=title",
            headers=test_user_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data) == 3
        # Check alphabetical order
        assert data[0]["title"] == "A First Title"
        assert data[1]["title"] == "M Middle Title"
        assert data[2]["title"] == "Z Last Title"

    async def test_sort_by_created(
        self,
        client: AsyncClient,
        test_user_id: str,
        test_user_headers: dict,
        multiple_tasks: list[Task]
    ):
        """Test sorting tasks by creation date (default)."""
        response = await client.get(
            f"/api/{test_user_id}/tasks?sort=created",
            headers=test_user_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data) == 3
        # Verify chronological order (tasks created in fixture order)
        created_times = [task["created_at"] for task in data]
        assert created_times == sorted(created_times)

    async def test_default_sort_is_created(
        self,
        client: AsyncClient,
        test_user_id: str,
        test_user_headers: dict,
        multiple_tasks: list[Task]
    ):
        """Test that default sort order is by creation date."""
        response = await client.get(
            f"/api/{test_user_id}/tasks",
            headers=test_user_headers
        )

        assert response.status_code == 200
        data = response.json()
        created_times = [task["created_at"] for task in data]
        assert created_times == sorted(created_times)


@pytest.mark.asyncio
class TestCombinedFilterAndSort:
    """Tests for combining filtering and sorting."""

    async def test_filter_pending_sort_by_title(
        self,
        client: AsyncClient,
        test_user_id: str,
        test_user_headers: dict,
        multiple_tasks: list[Task]
    ):
        """Test filtering by pending and sorting by title."""
        response = await client.get(
            f"/api/{test_user_id}/tasks?status=pending&sort=title",
            headers=test_user_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2
        assert all(task["completed"] is False for task in data)
        # Check alphabetical order
        assert data[0]["title"] == "M Middle Title"
        assert data[1]["title"] == "Z Last Title"
