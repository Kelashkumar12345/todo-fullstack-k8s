#!/bin/bash

# Test script for Phase 4 and Phase 5 endpoints
# Make sure the backend server is running before executing this script

# Configuration
BASE_URL="http://localhost:8000"
USER_ID="test_user_123"
TOKEN="your_jwt_token_here"

echo "================================"
echo "Testing Backend Phase 4 & 5"
echo "================================"
echo ""

# Helper function to make authenticated requests
function api_call() {
    local method=$1
    local endpoint=$2
    local data=$3

    if [ -z "$data" ]; then
        curl -X "$method" \
            "${BASE_URL}${endpoint}" \
            -H "Authorization: Bearer ${TOKEN}" \
            -H "Content-Type: application/json" \
            -s | jq '.'
    else
        curl -X "$method" \
            "${BASE_URL}${endpoint}" \
            -H "Authorization: Bearer ${TOKEN}" \
            -H "Content-Type: application/json" \
            -d "$data" \
            -s | jq '.'
    fi
}

echo "1. Creating test tasks..."
echo "------------------------"

TASK1=$(api_call POST "/api/${USER_ID}/tasks" '{
    "title": "Buy groceries",
    "description": "Milk, eggs, bread",
    "completed": false
}')
echo "Created Task 1: Buy groceries"

TASK2=$(api_call POST "/api/${USER_ID}/tasks" '{
    "title": "Complete project report",
    "description": "Finish the Q4 analysis",
    "completed": false
}')
echo "Created Task 2: Complete project report"

TASK3=$(api_call POST "/api/${USER_ID}/tasks" '{
    "title": "Schedule dentist appointment",
    "description": "Call on Monday",
    "completed": true
}')
echo "Created Task 3: Schedule dentist appointment (completed)"

echo ""
echo "2. Testing GET all tasks (default: all, sort by created)"
echo "---------------------------------------------------------"
api_call GET "/api/${USER_ID}/tasks"

echo ""
echo "3. Testing GET pending tasks only"
echo "----------------------------------"
api_call GET "/api/${USER_ID}/tasks?status=pending"

echo ""
echo "4. Testing GET completed tasks only"
echo "------------------------------------"
api_call GET "/api/${USER_ID}/tasks?status=completed"

echo ""
echo "5. Testing GET tasks sorted by title"
echo "--------------------------------------"
api_call GET "/api/${USER_ID}/tasks?sort=title"

echo ""
echo "6. Testing GET pending tasks sorted by title"
echo "----------------------------------------------"
api_call GET "/api/${USER_ID}/tasks?status=pending&sort=title"

echo ""
echo "7. Testing PATCH toggle complete (assuming task_id=1)"
echo "-------------------------------------------------------"
TASK_ID=1
echo "Toggling task $TASK_ID completion status..."
api_call PATCH "/api/${USER_ID}/tasks/${TASK_ID}/complete"

echo ""
echo "8. Verify toggle worked - get all tasks again"
echo "-----------------------------------------------"
api_call GET "/api/${USER_ID}/tasks"

echo ""
echo "9. Toggle again to demonstrate true->false->true"
echo "--------------------------------------------------"
api_call PATCH "/api/${USER_ID}/tasks/${TASK_ID}/complete"

echo ""
echo "10. Final verification"
echo "----------------------"
api_call GET "/api/${USER_ID}/tasks"

echo ""
echo "================================"
echo "Testing Complete!"
echo "================================"
