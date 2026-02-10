# API Contract: Chat Endpoint

## POST /api/{user_id}/chat

**Auth**: Bearer token (JWT or session token)
**Content-Type**: application/json

### Path Parameters

| Param   | Type | Required | Notes                              |
|---------|------|----------|------------------------------------|
| user_id | str  | Yes      | Must match authenticated user's ID |

### Request Body

```json
{
  "message": "Add a task to buy groceries",
  "conversation_id": 42
}
```

| Field           | Type   | Required | Constraints           |
|-----------------|--------|----------|-----------------------|
| message         | str    | Yes      | 1-2000 characters     |
| conversation_id | int    | No       | Existing conversation |

### Response 200

```json
{
  "conversation_id": 42,
  "response": "Task 'buy groceries' created successfully!",
  "tool_calls": [
    {
      "tool": "add_task",
      "result": {
        "task_id": 15,
        "status": "created",
        "title": "buy groceries"
      }
    }
  ]
}
```

| Field           | Type   | Notes                          |
|-----------------|--------|--------------------------------|
| conversation_id | int    | New or existing ID             |
| response        | str    | Agent's natural language reply |
| tool_calls      | list   | Tool executions (may be empty) |

### Error Responses

| Status | Detail                       | Condition                    |
|--------|------------------------------|------------------------------|
| 401    | Invalid or expired token     | Bad/expired auth token       |
| 403    | User ID mismatch             | Path user_id != token sub    |
| 422    | Message required / too long  | Validation failure           |
| 500    | Internal error               | Agent/DB failure (sanitized) |

## GET /api/{user_id}/conversations/{conversation_id}/messages

**Auth**: Bearer token
**Purpose**: Load conversation history for the chat UI

### Response 200

```json
{
  "conversation_id": 42,
  "messages": [
    {"role": "user", "content": "Hi", "created_at": "2026-02-09T12:00:00Z"},
    {"role": "assistant", "content": "Hello! How can I help?", "created_at": "2026-02-09T12:00:01Z"}
  ]
}
```

## GET /api/{user_id}/conversations

**Auth**: Bearer token
**Purpose**: Get the user's most recent conversation ID

### Response 200

```json
{
  "conversation_id": 42,
  "created_at": "2026-02-09T12:00:00Z",
  "updated_at": "2026-02-09T12:30:00Z"
}
```

Returns the most recent conversation or `null` if none exists.
