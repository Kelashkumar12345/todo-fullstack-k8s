# E2E Tests - Quick Start Guide

## Pre-flight Checklist

Before running tests, ensure:

- [ ] **Python 3.8+** installed
- [ ] **Frontend running** on http://localhost:3001
- [ ] **Backend running** on http://localhost:8000
- [ ] **Test users created** in database
- [ ] **Environment configured** (.env file)

## 5-Minute Setup

### Step 1: Navigate to tests directory

```bash
cd D:/todo-fullstack/tests
```

### Step 2: Install dependencies

```bash
pip install -r requirements.txt
playwright install chromium
```

### Step 3: Configure environment

```bash
# Copy template
cp .env.example .env

# Edit with your credentials
notepad .env  # Windows
# OR
nano .env     # Linux/Mac
```

Required values:
```env
BASE_URL=http://localhost:3001
API_URL=http://localhost:8000
TEST_USER_EMAIL=test@example.com
TEST_USER_PASS=Test1234!
```

### Step 4: Verify services

```bash
# Frontend check
curl http://localhost:3001

# Backend check
curl http://localhost:8000/health
```

If services are not running:

```bash
# Terminal 1: Start Frontend
cd D:/todo-fullstack/frontend
npm run dev

# Terminal 2: Start Backend
cd D:/todo-fullstack/backend
uvicorn main:app --reload
```

### Step 5: Run first test

```bash
# Single test to verify setup
pytest e2e/test_auth.py::TestLogin::test_login_with_valid_credentials --headed
```

Expected: Browser opens, logs in, navigates to tasks, test passes ✅

## Common Commands

### Run All Tests (Production Mode)

```bash
pytest e2e/
```

### Run Tests Visually (Debug Mode)

```bash
# With visible browser
pytest e2e/ --headed

# Slow motion for debugging
pytest e2e/test_auth.py --headed --slowmo=1000
```

### Run Specific Test Suite

```bash
# Authentication tests
pytest e2e/test_auth.py

# Task tests
pytest e2e/test_tasks.py

# Filter tests
pytest e2e/test_filters.py

# Isolation tests
pytest e2e/test_isolation.py

# Theme tests
pytest e2e/test_theme.py
```

### Run Single Test

```bash
pytest e2e/test_tasks.py::TestTaskCreation::test_create_task_with_title_only --headed
```

### Generate HTML Report

```bash
pytest e2e/ --html=reports/test-report.html
open reports/test-report.html  # Mac
start reports/test-report.html  # Windows
```

## Troubleshooting

### Problem: Tests fail with "Navigation timeout"

**Solution:**
```bash
# Check if frontend is running
curl http://localhost:3001

# If not, start it
cd D:/todo-fullstack/frontend
npm run dev
```

### Problem: "401 Unauthorized" errors

**Solution:**
```bash
# Check if backend is running
curl http://localhost:8000/health

# Verify test user exists in database
# Check .env has correct credentials
```

### Problem: "Element not found" errors

**Solution:**
```bash
# Run in headed mode to inspect UI
pytest e2e/test_tasks.py --headed --slowmo=1000

# Check if selectors match actual UI
```

### Problem: Multi-user isolation tests failing

**Solution:**
```bash
# Add second test user to .env
TEST_USER_EMAIL_2=test2@example.com
TEST_USER_PASS_2=Test1234!

# Create second user in database
```

## Test Results Interpretation

### Success Output

```
tests/e2e/test_auth.py::TestLogin::test_login_with_valid_credentials PASSED [100%]

========================== 1 passed in 5.23s ===========================
```

### Failure Output

```
tests/e2e/test_auth.py::TestLogin::test_login_with_valid_credentials FAILED [100%]

E   AssertionError: Expected URL to be http://localhost:3001/tasks
E   Actual: http://localhost:3001/login

FAILED - tests/test-results/screenshots/screenshot.png saved
```

**Action:** Check screenshot in `tests/test-results/` directory

## Test Coverage Overview

| Suite | Tests | Coverage |
|-------|-------|----------|
| Authentication | 9 | Signup, login, logout, protected routes |
| Tasks | 11 | Create, read, update, delete, toggle |
| Filters | 8 | Status filters, date sorting, persistence |
| Isolation | 8 | Multi-user data privacy, API auth |
| Theme | 9 | Light/dark toggle, persistence, a11y |
| **Total** | **45+** | **Comprehensive E2E coverage** |

## Next Steps

1. **Run full suite** to verify all tests pass:
   ```bash
   pytest e2e/
   ```

2. **Set up CI/CD** integration (see README.md)

3. **Add new tests** as features are developed

4. **Review coverage** regularly

## Getting Help

- Full documentation: `tests/README.md`
- Test summary: `E2E_TEST_SUMMARY.md`
- Configuration: `tests/pytest.ini`
- Helpers: `tests/e2e/conftest.py`

## Useful Resources

- Playwright Docs: https://playwright.dev/python/
- Pytest Docs: https://docs.pytest.org/
- Project README: `tests/README.md`
