# Quickstart: AI Chatbot Integration

**Branch**: `003-chatbot-integration`

## Prerequisites

- Python 3.11+ with pip
- Node.js 18+ with npm
- Neon PostgreSQL database (from Phase 2)
- OpenAI API key with GPT-4o access

## 1. Backend Setup

```bash
cd backend
# Add new dependencies
pip install openai-agents

# Add OPENAI_API_KEY to .env
echo "OPENAI_API_KEY=sk-..." >> .env

# Start backend
python main.py
```

## 2. Frontend Setup

```bash
cd frontend
npm install  # No new frontend deps needed
npm run dev
```

## 3. Verify

```bash
# Health check
curl http://localhost:8000/health

# Test chat (replace TOKEN and USER_ID)
curl -X POST http://localhost:8000/api/{USER_ID}/chat \
  -H "Authorization: Bearer {TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{"message": "Add a task to buy groceries"}'

# Expected response:
# {"conversation_id": 1, "response": "Task 'buy groceries' created!", "tool_calls": [...]}
```

## 4. Test Scenarios

1. **Add task**: "Add a task to buy milk" → task appears in DB
2. **List tasks**: "Show my tasks" → returns task list
3. **Complete task**: "Mark task 1 as done" → task.completed=True
4. **User info**: "What's my email?" → returns email
5. **Error**: "Delete task 999" → "Sorry, I couldn't find that task"

## Environment Variables (New for Phase 3)

| Variable         | Required | Example               |
|------------------|----------|-----------------------|
| OPENAI_API_KEY   | Yes      | sk-proj-...           |
