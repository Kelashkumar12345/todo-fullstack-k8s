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


class Conversation(SQLModel, table=True):
    """
    Conversation model representing a chat session between a user and the AI chatbot.

    Fields:
        id: Primary key
        user_id: User identifier from JWT token (indexed for performance)
        created_at: Timestamp when conversation was created
        updated_at: Timestamp when conversation was last updated
    """
    __tablename__ = "conversations"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str = Field(index=True, nullable=False, max_length=255)
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    updated_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)


class Message(SQLModel, table=True):
    """
    Message model representing a single message in a conversation.

    Fields:
        id: Primary key
        conversation_id: Foreign key to conversation (indexed for performance)
        role: Sender role ('user' or 'assistant')
        content: Message text content
        created_at: Timestamp when message was created
    """
    __tablename__ = "messages"

    id: Optional[int] = Field(default=None, primary_key=True)
    conversation_id: int = Field(foreign_key="conversations.id", index=True, nullable=False)
    role: str = Field(nullable=False, max_length=20)  # 'user' or 'assistant'
    content: str = Field(nullable=False)
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
