"""
Pydantic schemas for request validation and response serialization.
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


class TaskCreate(BaseModel):
    """
    Schema for creating a new task.
    """
    title: str = Field(min_length=1, max_length=200, description="Task title")
    description: Optional[str] = Field(
        default=None,
        max_length=1000,
        description="Optional task description"
    )
    completed: bool = Field(default=False, description="Completion status")

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "title": "Complete project documentation",
                "description": "Write comprehensive docs for the API",
                "completed": False
            }
        }
    )


class TaskUpdate(BaseModel):
    """
    Schema for updating an existing task. All fields are optional.
    """
    title: Optional[str] = Field(
        default=None,
        min_length=1,
        max_length=200,
        description="Task title"
    )
    description: Optional[str] = Field(
        default=None,
        max_length=1000,
        description="Optional task description"
    )
    completed: Optional[bool] = Field(default=None, description="Completion status")

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "title": "Updated task title",
                "completed": True
            }
        }
    )


class TaskResponse(BaseModel):
    """
    Schema for task responses. Includes all task fields.
    """
    id: int = Field(description="Unique task identifier")
    user_id: str = Field(description="User identifier")
    title: str = Field(description="Task title")
    description: Optional[str] = Field(description="Optional task description")
    completed: bool = Field(description="Completion status")
    created_at: datetime = Field(description="Creation timestamp")
    updated_at: datetime = Field(description="Last update timestamp")

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "user_id": "user_123",
                "title": "Complete project documentation",
                "description": "Write comprehensive docs for the API",
                "completed": False,
                "created_at": "2024-01-15T10:30:00Z",
                "updated_at": "2024-01-15T10:30:00Z"
            }
        }
    )
