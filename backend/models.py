"""
Database models using SQLModel.
"""
from datetime import datetime
from typing import Optional
from sqlmodel import SQLModel, Field, Index


class Task(SQLModel, table=True):
    """
    Task model representing a user's todo item.

    Fields:
        id: Primary key
        user_id: User identifier from JWT token (indexed for performance)
        title: Task title (1-200 characters)
        description: Optional detailed description (max 1000 characters)
        completed: Completion status (default: False)
        created_at: Timestamp when task was created
        updated_at: Timestamp when task was last updated
    """
    __tablename__ = "tasks"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str = Field(index=True, nullable=False, max_length=255)
    title: str = Field(min_length=1, max_length=200, nullable=False)
    description: Optional[str] = Field(default=None, max_length=1000)
    completed: bool = Field(default=False, nullable=False)
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    updated_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
