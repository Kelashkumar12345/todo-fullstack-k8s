#!/bin/bash
# Quick setup script for E2E tests

set -e

echo "=========================================="
echo "Todo Fullstack E2E Test Setup"
echo "=========================================="

# Check if in tests directory
if [ ! -f "requirements.txt" ]; then
    echo "ERROR: Please run this script from the tests directory"
    exit 1
fi

# Step 1: Install Python dependencies
echo ""
echo "Step 1: Installing Python dependencies..."
pip install -r requirements.txt

# Step 2: Install Playwright browsers
echo ""
echo "Step 2: Installing Playwright browsers..."
playwright install chromium

# Step 3: Setup environment file
echo ""
echo "Step 3: Setting up environment file..."
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "✓ Created .env file from template"
    echo "⚠️  Please edit .env with your test credentials"
else
    echo "✓ .env file already exists"
fi

# Step 4: Verify services
echo ""
echo "Step 4: Verifying services..."
echo "Checking frontend (http://localhost:3001)..."
if curl -s -o /dev/null -w "%{http_code}" http://localhost:3001 | grep -q "200\|301\|302"; then
    echo "✓ Frontend is running"
else
    echo "⚠️  Frontend not responding. Make sure to start it with: cd ../frontend && npm run dev"
fi

echo "Checking backend (http://localhost:8000)..."
if curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/health | grep -q "200"; then
    echo "✓ Backend is running"
else
    echo "⚠️  Backend not responding. Make sure to start it with: cd ../backend && uvicorn main:app --reload"
fi

# Step 5: Final instructions
echo ""
echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Edit .env with your test credentials (if not done)"
echo "2. Ensure both frontend and backend are running"
echo "3. Run tests:"
echo ""
echo "   # All tests (headless)"
echo "   pytest e2e/"
echo ""
echo "   # Visual mode (debugging)"
echo "   pytest e2e/test_auth.py --headed --slowmo=500"
echo ""
echo "   # Specific test"
echo "   pytest e2e/test_tasks.py::TestTaskCreation::test_create_task_with_title_only"
echo ""
echo "For more details, see README.md"
echo "=========================================="
