# Research: AI Chatbot Integration

**Branch**: `003-chatbot-integration` | **Date**: 2026-02-09

## R1: OpenAI Agents SDK — Tool Registration Pattern

**Decision**: Use `function_tool` decorator from `openai-agents` SDK
to define tools directly in Python. Do NOT spin up a separate MCP
server process.

**Rationale**: The OpenAI Agents SDK provides `@function_tool` which
auto-generates JSON schemas from Python type hints and docstrings.
This is the simplest integration path for a monolithic FastAPI app.
A separate MCP server (MCPServerStdio/SSE) is designed for external
tool servers, which adds process management complexity with no
benefit here.

**Alternatives considered**:
- FastMCP server (`pip install fastmcp`) running as subprocess:
  rejected because it adds IPC overhead, process lifecycle
  management, and deployment complexity for no functional gain.
- HostedMCPTool (remote MCP server): rejected because tools need
  direct DB access which is local to the FastAPI process.

**Package**: `pip install openai-agents` (includes Agent, Runner,
function_tool, ModelSettings).

## R2: Agent Runner Pattern — Sync vs Async

**Decision**: Use `await Runner.run(agent, messages)` for
non-streaming complete responses.

**Rationale**: The spec clarification confirms non-streaming
responses. `Runner.run()` is async and returns a `RunResult` with
`final_output` containing the agent's text response. This aligns
with the stateless endpoint design.

**Alternatives considered**:
- `Runner.run_streamed()` with SSE: rejected per spec clarification
  (complete responses only).

## R3: Conversation History — Message Format

**Decision**: Build a list of `{"role": "user"|"assistant",
"content": "..."}` dicts from DB Message records. Pass as the
`input` parameter to `Runner.run()`.

**Rationale**: The OpenAI Agents SDK accepts either a string or
a list of message dicts as input. Passing history as a message
list enables multi-turn context without custom prompt engineering.
Limit to most recent 50 messages per spec assumption.

**Alternatives considered**:
- SDK built-in session memory: rejected because it's in-memory and
  violates the stateless architecture principle (Constitution II).

## R4: Tool Context — Passing user_id to Tools

**Decision**: Use `RunContextWrapper` (first parameter of
function_tool) to pass `user_id` to every tool. Create a context
dataclass with `user_id` and `db_session`.

**Rationale**: The `@function_tool` decorator supports an optional
first parameter of type `RunContextWrapper[T]` where T is a custom
context type. This cleanly passes auth context without global state.

**Code pattern**:
```python
from dataclasses import dataclass
from agents import RunContextWrapper, function_tool

@dataclass
class ChatContext:
    user_id: str
    db_session: AsyncSession

@function_tool
async def add_task(
    ctx: RunContextWrapper[ChatContext],
    title: str,
    description: str | None = None,
) -> str:
    session = ctx.context.db_session
    user_id = ctx.context.user_id
    # ... DB ops
```

## R5: Frontend Chat UI — Component Architecture

**Decision**: Custom chat component using shadcn/ui Sheet (mobile)
and Dialog (desktop) with the existing `api.post()` client.

**Rationale**: OpenAI ChatKit requires a separate domain key config
and hosted infrastructure. A custom chat component using existing
shadcn/ui primitives (Sheet, Dialog, Button, Input, ScrollArea)
is simpler, fully controlled, and reuses the existing auth flow
via `api.post()`. The existing `Navbar.tsx` already has shadcn/ui
patterns to follow.

**Alternatives considered**:
- OpenAI ChatKit embedded widget: rejected because it requires
  `NEXT_PUBLIC_OPENAI_DOMAIN_KEY`, external configuration, and
  doesn't integrate with the existing `api.post()` auth pattern.
  Can be revisited later if needed.

## R6: Database — Async Session in Tools

**Decision**: Create a fresh async session per chat request and
pass it via RunContextWrapper to all tools. Commit after full
agent execution completes.

**Rationale**: The existing `get_session()` dependency yields a
session with auto-commit on success. For the chat endpoint, we
need a session that spans the full agent execution (multiple tool
calls). Use `async_session_maker()` directly in the endpoint.

## R7: get_user_info — Users Table Access

**Decision**: Query the Better Auth `user` table via raw asyncpg
(reusing the existing `_auth_pool` from dependencies.py).

**Rationale**: The Better Auth `user` table is not a SQLModel
model in our codebase — it's managed by Better Auth. Querying
it via the existing asyncpg pool avoids creating a duplicate
model and stays consistent with how `verify_session_token`
already works.
