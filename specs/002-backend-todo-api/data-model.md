# Data Model: Backend Todo API

**Branch**: `002-backend-todo-api` | **Date**: 2026-02-02

## Entity Overview

```
┌─────────────────────────────────────────────────────────────┐
│                          Task                                │
├─────────────────────────────────────────────────────────────┤
│ id: int (PK, auto-increment)                                │
│ user_id: str (indexed, not null)                            │
│ title: str (1-200 chars, not null)                          │
│ description: str (max 1000 chars, nullable)                 │
│ completed: bool (default: false, indexed)                   │
│ created_at: datetime (default: now)                         │
│ updated_at: datetime (default: now, auto-update)            │
└─────────────────────────────────────────────────────────────┘
```

## Entity: Task

### Description
Represents a user's todo item. Each task belongs to exactly one user (identified by user_id from JWT sub claim). Tasks are isolated per user - no cross-user access is permitted.

### Fields

| Field | Type | Constraints | Default | Description |
|-------|------|-------------|---------|-------------|
| `id` | int | Primary Key, Auto-increment | Generated | Unique task identifier |
| `user_id` | str | Not Null, Indexed | - | Owner's user ID (from JWT 'sub' claim) |
| `title` | str | Not Null, 1-200 chars | - | Short description of the task |
| `description` | str | Max 1000 chars | null | Optional detailed description |
| `completed` | bool | Indexed | false | Task completion status |
| `created_at` | datetime | - | UTC now | When task was created |
| `updated_at` | datetime | - | UTC now | When task was last modified |

### Indexes

| Index Name | Columns | Purpose |
|------------|---------|---------|
| `ix_tasks_user_id` | user_id | Fast lookup of user's tasks |
| `ix_tasks_completed` | completed | Filter by completion status |

### Validation Rules

1. **Title**:
   - Required (not null, not empty)
   - Minimum length: 1 character
   - Maximum length: 200 characters
   - Validation error: 422 with field details

2. **Description**:
   - Optional (nullable)
   - Maximum length: 1000 characters
   - Validation error: 422 with field details

3. **User ID**:
   - Must match JWT 'sub' claim
   - Automatically set from token on create
   - Cannot be modified after creation

### State Transitions

```
                    toggle complete
        ┌───────────────────────────────────────┐
        │                                       │
        ▼                                       │
┌──────────────┐                      ┌──────────────┐
│   Pending    │ ──────────────────►  │  Completed   │
│ (completed:  │    toggle complete   │ (completed:  │
│   false)     │ ◄──────────────────  │    true)     │
└──────────────┘                      └──────────────┘
```

- Tasks start as `pending` (completed = false)
- PATCH `/complete` toggles between states
- No other states exist (no "in progress", "archived", etc.)

### Relationships

**User (external)**:
- Task.user_id references user.id in Better Auth's user table
- No foreign key constraint (Better Auth manages users separately)
- One User → Many Tasks relationship

---

## SQLModel Definition

```python
from datetime import datetime
from typing import Optional
from sqlmodel import SQLModel, Field

class Task(SQLModel, table=True):
    __tablename__ = "tasks"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str = Field(index=True, nullable=False)
    title: str = Field(min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=1000)
    completed: bool = Field(default=False, index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
```

---

## API Schemas (Pydantic)

### TaskCreate
```python
class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=1000)
```

### TaskUpdate
```python
class TaskUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=1000)
```

### TaskResponse
```python
class TaskResponse(BaseModel):
    id: int
    user_id: str
    title: str
    description: Optional[str]
    completed: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
```

---

## Database Schema (DDL)

```sql
CREATE TABLE tasks (
    id SERIAL PRIMARY KEY,
    user_id VARCHAR NOT NULL,
    title VARCHAR(200) NOT NULL,
    description VARCHAR(1000),
    completed BOOLEAN DEFAULT FALSE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL
);

CREATE INDEX ix_tasks_user_id ON tasks(user_id);
CREATE INDEX ix_tasks_completed ON tasks(completed);
```

*Note: Table is auto-created by SQLModel on application startup.*
