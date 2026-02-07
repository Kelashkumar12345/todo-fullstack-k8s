"""
Task CRUD operations with JWT authentication and user-scoped data access.
"""
from datetime import datetime
from typing import List, Literal
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select
try:
    from backend.db import get_session
    from backend.dependencies import get_current_user
    from backend.models import Task
    from backend.schemas import TaskCreate, TaskUpdate, TaskResponse
except ImportError:
    from db import get_session
    from dependencies import get_current_user
    from models import Task
    from schemas import TaskCreate, TaskUpdate, TaskResponse


router = APIRouter()


@router.get(
    "/api/{user_id}/tasks",
    response_model=List[TaskResponse],
    status_code=status.HTTP_200_OK,
    summary="List all tasks for user",
    description="Retrieve all tasks belonging to the authenticated user with optional filtering and sorting. Returns empty list if no tasks exist.",
    response_description="List of user's tasks",
    tags=["Tasks"]
)
async def list_tasks(
    user_id: str,
    status_filter: Literal["all", "pending", "completed"] = Query(
        default="all",
        alias="status",
        description="Filter tasks by completion status: 'all' (default), 'pending' (completed=False), or 'completed' (completed=True)"
    ),
    sort: Literal["created", "title"] = Query(
        default="created",
        description="Sort tasks by field: 'created' (created_at ascending, default) or 'title' (title ascending)"
    ),
    session: AsyncSession = Depends(get_session),
    current_user_id: str = Depends(get_current_user)
) -> List[TaskResponse]:
    """
    List all tasks for the authenticated user with filtering and sorting.

    Args:
        user_id: User ID from URL path (verified against JWT token)
        status_filter: Filter by completion status ('all', 'pending', 'completed')
        sort: Sort field ('created' for created_at, 'title' for title)
        session: Database session
        current_user_id: Authenticated user ID from JWT token

    Returns:
        List[TaskResponse]: List of tasks belonging to the user, filtered and sorted

    Raises:
        HTTPException 401: If JWT token is invalid
        HTTPException 403: If user_id doesn't match token user_id
    """
    # Verify the path user_id matches the authenticated user
    if user_id != current_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this resource"
        )

    # Build base query for this user
    statement = select(Task).where(Task.user_id == current_user_id)

    # Apply status filter
    if status_filter == "pending":
        statement = statement.where(Task.completed == False)
    elif status_filter == "completed":
        statement = statement.where(Task.completed == True)
    # "all" requires no additional filter

    # Apply sorting
    if sort == "title":
        statement = statement.order_by(Task.title.asc())
    else:  # default to "created"
        statement = statement.order_by(Task.created_at.asc())

    result = await session.execute(statement)
    tasks = result.scalars().all()

    return [TaskResponse.model_validate(task) for task in tasks]


@router.post(
    "/api/{user_id}/tasks",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new task",
    description="Create a new task for the authenticated user. The user_id is automatically set from the JWT token.",
    response_description="Created task",
    tags=["Tasks"]
)
async def create_task(
    user_id: str,
    task_data: TaskCreate,
    session: AsyncSession = Depends(get_session),
    current_user_id: str = Depends(get_current_user)
) -> TaskResponse:
    """
    Create a new task for the authenticated user.

    Args:
        user_id: User ID from URL path (verified against JWT token)
        task_data: Task creation data
        session: Database session
        current_user_id: Authenticated user ID from JWT token

    Returns:
        TaskResponse: The created task with generated ID and timestamps

    Raises:
        HTTPException 401: If JWT token is invalid
        HTTPException 403: If user_id doesn't match token user_id
        HTTPException 422: If validation fails
    """
    # Verify the path user_id matches the authenticated user
    if user_id != current_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this resource"
        )

    # Create new task with user_id from JWT token
    new_task = Task(
        user_id=current_user_id,
        title=task_data.title,
        description=task_data.description,
        completed=task_data.completed
    )

    session.add(new_task)
    await session.commit()
    await session.refresh(new_task)

    return TaskResponse.model_validate(new_task)


@router.get(
    "/api/{user_id}/tasks/{task_id}",
    response_model=TaskResponse,
    status_code=status.HTTP_200_OK,
    summary="Get a single task",
    description="Retrieve a specific task by ID. Task must belong to the authenticated user.",
    response_description="Task details",
    tags=["Tasks"]
)
async def get_task(
    user_id: str,
    task_id: int,
    session: AsyncSession = Depends(get_session),
    current_user_id: str = Depends(get_current_user)
) -> TaskResponse:
    """
    Get a specific task by ID.

    Args:
        user_id: User ID from URL path (verified against JWT token)
        task_id: Task ID to retrieve
        session: Database session
        current_user_id: Authenticated user ID from JWT token

    Returns:
        TaskResponse: The requested task

    Raises:
        HTTPException 401: If JWT token is invalid
        HTTPException 403: If user_id doesn't match token user_id
        HTTPException 404: If task doesn't exist or doesn't belong to user
    """
    # Verify the path user_id matches the authenticated user
    if user_id != current_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this resource"
        )

    # Query task by ID and user_id (prevents enumeration)
    statement = select(Task).where(
        Task.id == task_id,
        Task.user_id == current_user_id
    )
    result = await session.execute(statement)
    task = result.scalar_one_or_none()

    # Return 404 instead of 403 to prevent task ID enumeration
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    return TaskResponse.model_validate(task)


@router.put(
    "/api/{user_id}/tasks/{task_id}",
    response_model=TaskResponse,
    status_code=status.HTTP_200_OK,
    summary="Update a task",
    description="Update an existing task. All fields are optional (partial update). The updated_at timestamp is automatically set.",
    response_description="Updated task",
    tags=["Tasks"]
)
async def update_task(
    user_id: str,
    task_id: int,
    task_data: TaskUpdate,
    session: AsyncSession = Depends(get_session),
    current_user_id: str = Depends(get_current_user)
) -> TaskResponse:
    """
    Update an existing task.

    Args:
        user_id: User ID from URL path (verified against JWT token)
        task_id: Task ID to update
        task_data: Task update data (all fields optional)
        session: Database session
        current_user_id: Authenticated user ID from JWT token

    Returns:
        TaskResponse: The updated task

    Raises:
        HTTPException 401: If JWT token is invalid
        HTTPException 403: If user_id doesn't match token user_id
        HTTPException 404: If task doesn't exist or doesn't belong to user
        HTTPException 422: If validation fails
    """
    # Verify the path user_id matches the authenticated user
    if user_id != current_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this resource"
        )

    # Query task by ID and user_id (prevents enumeration)
    statement = select(Task).where(
        Task.id == task_id,
        Task.user_id == current_user_id
    )
    result = await session.execute(statement)
    task = result.scalar_one_or_none()

    # Return 404 instead of 403 to prevent task ID enumeration
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    # Update only provided fields (partial update)
    update_data = task_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(task, field, value)

    # Always update the updated_at timestamp
    task.updated_at = datetime.utcnow()

    session.add(task)
    await session.commit()
    await session.refresh(task)

    return TaskResponse.model_validate(task)


@router.patch(
    "/api/{user_id}/tasks/{task_id}/complete",
    response_model=TaskResponse,
    status_code=status.HTTP_200_OK,
    summary="Toggle task completion status",
    description="Toggle the completed field of a task (true->false, false->true). The updated_at timestamp is automatically set.",
    response_description="Updated task with toggled completion status",
    tags=["Tasks"]
)
async def toggle_task_complete(
    user_id: str,
    task_id: int,
    session: AsyncSession = Depends(get_session),
    current_user_id: str = Depends(get_current_user)
) -> TaskResponse:
    """
    Toggle the completion status of a task.

    Args:
        user_id: User ID from URL path (verified against JWT token)
        task_id: Task ID to toggle
        session: Database session
        current_user_id: Authenticated user ID from JWT token

    Returns:
        TaskResponse: The updated task with toggled completion status

    Raises:
        HTTPException 401: If JWT token is invalid
        HTTPException 403: If user_id doesn't match token user_id
        HTTPException 404: If task doesn't exist or doesn't belong to user
    """
    # Verify the path user_id matches the authenticated user
    if user_id != current_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this resource"
        )

    # Query task by ID and user_id (prevents enumeration)
    statement = select(Task).where(
        Task.id == task_id,
        Task.user_id == current_user_id
    )
    result = await session.execute(statement)
    task = result.scalar_one_or_none()

    # Return 404 instead of 403 to prevent task ID enumeration
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    # Toggle the completed field
    task.completed = not task.completed

    # Update the updated_at timestamp
    task.updated_at = datetime.utcnow()

    session.add(task)
    await session.commit()
    await session.refresh(task)

    return TaskResponse.model_validate(task)


@router.delete(
    "/api/{user_id}/tasks/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a task",
    description="Delete a task by ID. Task must belong to the authenticated user.",
    response_description="Task successfully deleted (no content returned)",
    tags=["Tasks"]
)
async def delete_task(
    user_id: str,
    task_id: int,
    session: AsyncSession = Depends(get_session),
    current_user_id: str = Depends(get_current_user)
) -> None:
    """
    Delete a task by ID.

    Args:
        user_id: User ID from URL path (verified against JWT token)
        task_id: Task ID to delete
        session: Database session
        current_user_id: Authenticated user ID from JWT token

    Returns:
        None: 204 No Content on success

    Raises:
        HTTPException 401: If JWT token is invalid
        HTTPException 403: If user_id doesn't match token user_id
        HTTPException 404: If task doesn't exist or doesn't belong to user
    """
    # Verify the path user_id matches the authenticated user
    if user_id != current_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this resource"
        )

    # Query task by ID and user_id (prevents enumeration)
    statement = select(Task).where(
        Task.id == task_id,
        Task.user_id == current_user_id
    )
    result = await session.execute(statement)
    task = result.scalar_one_or_none()

    # Return 404 instead of 403 to prevent task ID enumeration
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    await session.delete(task)
    await session.commit()

    # FastAPI automatically returns 204 No Content with None return
    return None
