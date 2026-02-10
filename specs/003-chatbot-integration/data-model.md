# Data Model: AI Chatbot Integration

**Branch**: `003-chatbot-integration` | **Date**: 2026-02-09

## New Entities

### Conversation

| Field      | Type     | Constraints                          |
|------------|----------|--------------------------------------|
| id         | int      | PK, auto-increment                   |
| user_id    | str      | NOT NULL, indexed, max 255 chars     |
| created_at | datetime | NOT NULL, default=utcnow             |
| updated_at | datetime | NOT NULL, default=utcnow, on-update  |

**Table name**: `conversations`
**Indexes**: `conversations.user_id`
**Relationships**: Has many Messages

### Message

| Field           | Type     | Constraints                         |
|-----------------|----------|-------------------------------------|
| id              | int      | PK, auto-increment                  |
| conversation_id | int      | NOT NULL, FK → conversations.id     |
| role            | str      | NOT NULL, enum: 'user', 'assistant' |
| content         | str      | NOT NULL, text                      |
| created_at      | datetime | NOT NULL, default=utcnow            |

**Table name**: `messages`
**Indexes**: `messages.conversation_id`
**Relationships**: Belongs to one Conversation

## Existing Entities (Referenced, Not Modified)

### Task (backend/models.py)

| Field       | Type     | Constraints                       |
|-------------|----------|-----------------------------------|
| id          | int      | PK                                |
| user_id     | str      | NOT NULL, indexed                 |
| title       | str      | NOT NULL, 1-200 chars             |
| description | str?     | max 1000 chars                    |
| completed   | bool     | NOT NULL, default=False           |
| created_at  | datetime | NOT NULL, default=utcnow          |
| updated_at  | datetime | NOT NULL, default=utcnow          |

### User (Better Auth managed, `user` table)

| Field | Type | Notes                           |
|-------|------|---------------------------------|
| id    | str  | PK, UUID                        |
| email | str  | Unique                          |
| name  | str? | May be null                     |

**Access**: Via asyncpg pool (not SQLModel), read-only.

## State Transitions

### Conversation Lifecycle

```
[New Request, no conversation_id]
    → CREATE conversation (user_id)
    → conversation_id assigned

[Request with conversation_id]
    → FETCH conversation WHERE id=conversation_id AND user_id=user_id
    → UPDATE updated_at
    → If not found → CREATE new conversation

[User says "start over"]
    → Agent creates new conversation internally
    → Old conversation preserved in DB
```

### Message Lifecycle

```
[User sends message]
    → Store Message(role='user', content=message)
    → Run agent with history
    → Store Message(role='assistant', content=response)
```

## Validation Rules

- `Conversation.user_id` MUST match authenticated user's ID
- `Message.role` MUST be one of: 'user', 'assistant'
- `Message.content` MUST NOT be empty
- User message content MUST NOT exceed 2000 characters
- Conversation history queries MUST be limited to 50 most
  recent messages (ordered by created_at ASC)
