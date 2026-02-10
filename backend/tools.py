"""
Tool implementations for the AI chatbot using function_tool decorator.
"""
from dataclasses import dataclass
from typing import TYPE_CHECKING
import json
import logging

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession

# Import function_tool and RunContextWrapper at the top
from agents import RunContextWrapper, function_tool
from sqlmodel import select
from datetime import datetime

try:
    from backend.models import Task, Conversation, Message
except ImportError:
    from models import Task, Conversation, Message


@dataclass
class ChatContext:
    """
    Context passed to all agent tools containing user identity and database session.
    """
    user_id: str
    db_session: 'AsyncSession'


@function_tool
async def add_task(
    ctx: RunContextWrapper[ChatContext],
    title: str,
    description: str | None = None,
) -> str:
    """
    Create a new task for the authenticated user.

    Args:
        ctx: Context wrapper containing user_id and db_session
        title: Task title (required)
        description: Task description (optional)

    Returns:
        JSON string with task creation confirmation
    """
    session = ctx.context.db_session
    user_id = ctx.context.user_id

    logging.info(f"Tool:add_task called - user_id: {user_id}, title: {title[:50]}")

    try:
        # Validate inputs
        if not title or title.strip() == "":
            return json.dumps({
                "error": "Task title cannot be empty"
            })

        # Create new task
        task = Task(
            user_id=user_id,
            title=title.strip(),
            description=description.strip() if description else None,
            completed=False,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )

        session.add(task)
        await session.commit()
        await session.refresh(task)

        result = {
            "task_id": task.id,
            "status": "created",
            "title": task.title
        }

        return json.dumps(result)
    except Exception as e:
        return json.dumps({
            "error": f"Failed to create task: {str(e)}"
        })


@function_tool
async def list_tasks(
    ctx: RunContextWrapper[ChatContext],
    status: str | None = None
) -> str:
    """
    List tasks for the authenticated user with optional filtering.

    Args:
        ctx: Context wrapper containing user_id and db_session
        status: Optional status filter ("all", "pending", "completed")

    Returns:
        JSON string with task list and count information
    """
    session = ctx.context.db_session
    user_id = ctx.context.user_id

    logging.info(f"Tool:list_tasks called - user_id: {user_id}, status: {status}")

    try:
        # Build query based on status filter
        query = select(Task).where(Task.user_id == user_id)

        if status == "pending":
            query = query.where(Task.completed == False)
        elif status == "completed":
            query = query.where(Task.completed == True)
        # If status is "all" or None, return all tasks

        # Execute query and get all results
        result = await session.execute(query)
        tasks = result.scalars().all()

        # Convert tasks to dict format
        task_list = []
        for task in tasks:
            task_dict = {
                "id": task.id,
                "title": task.title,
                "description": task.description,
                "completed": task.completed,
                "created_at": task.created_at.isoformat() if task.created_at else None,
                "updated_at": task.updated_at.isoformat() if task.updated_at else None
            }
            task_list.append(task_dict)

        # Sort by ID for consistent ordering
        task_list.sort(key=lambda x: x['id'])

        # Limit to first 10 tasks and add note if more exist
        if len(task_list) > 10:
            limited_tasks = task_list[:10]
            remaining_count = len(task_list) - 10
            result = {
                "tasks": limited_tasks,
                "more_tasks_note": f"You have {remaining_count} more tasks. Ask to filter or see more."
            }
        else:
            result = {
                "tasks": task_list,
                "more_tasks_note": None
            }

        return json.dumps(result)
    except Exception as e:
        return json.dumps({
            "error": f"Failed to list tasks: {str(e)}"
        })


@function_tool
async def complete_task(
    ctx: RunContextWrapper[ChatContext],
    task_id: int
) -> str:
    """
    Mark a task as completed for the authenticated user.

    Args:
        ctx: Context wrapper containing user_id and db_session
        task_id: ID of the task to complete

    Returns:
        JSON string with completion confirmation or error
    """
    session = ctx.context.db_session
    user_id = ctx.context.user_id

    try:
        # Find task belonging to user
        query = select(Task).where(Task.id == task_id).where(Task.user_id == user_id)
        result = await session.execute(query)
        task = result.scalar_one_or_none()

        if not task:
            return json.dumps({
                "status": "error",
                "message": "Task not found"
            })

        # Update task as completed
        task.completed = True
        task.updated_at = datetime.utcnow()
        await session.commit()
        await session.refresh(task)

        result = {
            "status": "completed",
            "title": task.title,
            "task_id": task.id
        }

        return json.dumps(result)
    except Exception as e:
        return json.dumps({
            "error": f"Failed to complete task: {str(e)}"
        })


@function_tool
async def delete_task(
    ctx: RunContextWrapper[ChatContext],
    task_id: int
) -> str:
    """
    Delete a task for the authenticated user.

    Args:
        ctx: Context wrapper containing user_id and db_session
        task_id: ID of the task to delete

    Returns:
        JSON string with deletion confirmation or error
    """
    session = ctx.context.db_session
    user_id = ctx.context.user_id

    try:
        # Find task belonging to user
        query = select(Task).where(Task.id == task_id).where(Task.user_id == user_id)
        result = await session.execute(query)
        task = result.scalar_one_or_none()

        if not task:
            return json.dumps({
                "status": "error",
                "message": "Task not found"
            })

        # Delete the task
        await session.delete(task)
        await session.commit()

        result = {
            "status": "deleted",
            "title": task.title,
            "task_id": task.id
        }

        return json.dumps(result)
    except Exception as e:
        return json.dumps({
            "error": f"Failed to delete task: {str(e)}"
        })


@function_tool
async def update_task(
    ctx: RunContextWrapper[ChatContext],
    task_id: int,
    title: str | None = None,
    description: str | None = None
) -> str:
    """
    Update a task for the authenticated user.

    Args:
        ctx: Context wrapper containing user_id and db_session
        task_id: ID of the task to update
        title: New title (optional)
        description: New description (optional)

    Returns:
        JSON string with update confirmation or error
    """
    session = ctx.context.db_session
    user_id = ctx.context.user_id

    try:
        # Find task belonging to user
        query = select(Task).where(Task.id == task_id).where(Task.user_id == user_id)
        result = await session.execute(query)
        task = result.scalar_one_or_none()

        if not task:
            return json.dumps({
                "status": "error",
                "message": "Task not found"
            })

        # Update fields if provided
        if title is not None:
            task.title = title
        if description is not None:
            task.description = description

        task.updated_at = datetime.utcnow()
        await session.commit()
        await session.refresh(task)

        result = {
            "status": "updated",
            "title": task.title,
            "task_id": task.id
        }

        return json.dumps(result)
    except Exception as e:
        return json.dumps({
            "error": f"Failed to update task: {str(e)}"
        })


@function_tool
async def get_user_info(
    ctx: RunContextWrapper[ChatContext]
) -> str:
    """
    Get information about the authenticated user.

    Args:
        ctx: Context wrapper containing user_id and db_session

    Returns:
        JSON string with user information
    """
    user_id = ctx.context.user_id

    try:
        # Import dependencies for accessing Better Auth user table
        try:
            from backend.dependencies import _auth_pool
        except ImportError:
            from dependencies import _auth_pool
        import asyncio

        # Query Better Auth user table via asyncpg
        async def fetch_user_info():
            conn = await _auth_pool.acquire()
            try:
                query = 'SELECT email, name FROM "user" WHERE id = $1'
                row = await conn.fetchrow(query, user_id)

                if row:
                    return {
                        "email": row['email'],
                        "name": row['name']
                    }
                else:
                    return {
                        "error": "User not found"
                    }
            finally:
                await _auth_pool.release(conn)

        user_info = await fetch_user_info()
        return json.dumps(user_info)
    except Exception as e:
        return json.dumps({
            "error": f"Failed to get user info: {str(e)}"
        })