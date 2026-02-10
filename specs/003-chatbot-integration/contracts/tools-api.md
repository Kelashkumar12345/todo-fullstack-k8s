# API Contract: Agent Tools (function_tool)

All tools receive `user_id` via `RunContextWrapper[ChatContext]`.
All tools return JSON-serializable strings for the agent.

## add_task

**Params**: `title: str`, `description: str | None = None`
**Returns**: `{"task_id": int, "status": "created", "title": str}`
**Errors**: DB failure → "Failed to create task"

## list_tasks

**Params**: `status: str | None = None` (values: "all", "pending",
"completed")
**Returns**: List of task dicts `[{"id": int, "title": str,
"completed": bool, "created_at": str}]` — max 10 tasks.
If more exist: appends "(X more tasks. Ask to filter or see more.)"
**Errors**: None expected (empty list is valid)

## complete_task

**Params**: `task_id: int`
**Returns**: `{"task_id": int, "status": "completed", "title": str}`
**Errors**: Task not found → "Task not found"

## delete_task

**Params**: `task_id: int`
**Returns**: `{"task_id": int, "status": "deleted", "title": str}`
**Errors**: Task not found → "Task not found"

## update_task

**Params**: `task_id: int`, `title: str | None = None`,
`description: str | None = None`
**Returns**: `{"task_id": int, "status": "updated", "title": str}`
**Errors**: Task not found → "Task not found",
No updates provided → "No updates provided"

## get_user_info

**Params**: None (user_id from context)
**Returns**: `{"email": str, "name": str | None}`
**Errors**: User not found → "User info not available"
