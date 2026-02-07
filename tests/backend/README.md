# Backend API Test Suite

Comprehensive test suite for the Backend Todo API with JWT authentication.

## Test Structure

```
tests/backend/
├── conftest.py          # Pytest fixtures and test configuration
├── test_tasks.py        # Task CRUD and filtering/sorting tests
├── test_auth.py         # Authentication and JWT token tests
├── test_isolation.py    # User data isolation tests
├── pytest.ini           # Pytest configuration
└── README.md            # This file
```

## Test Coverage

### 1. Task CRUD Operations (`test_tasks.py`)

**Creation Tests:**
- ✅ Successful task creation with all fields
- ✅ Task creation with minimal fields
- ✅ Validation error: empty title
- ✅ Validation error: missing title
- ✅ Validation error: title too long

**Listing Tests:**
- ✅ Empty list when no tasks exist
- ✅ Returns only authenticated user's tasks
- ✅ Returns multiple tasks

**Retrieval Tests:**
- ✅ Successfully get task by ID
- ✅ 404 when task doesn't exist

**Update Tests:**
- ✅ Full update (all fields)
- ✅ Partial update (some fields)
- ✅ Update only completed status
- ✅ 404 when task doesn't exist

**Deletion Tests:**
- ✅ Successfully delete task
- ✅ 404 when task doesn't exist

**Toggle Completion:**
- ✅ Toggle from incomplete to complete
- ✅ Toggle from complete to incomplete
- ✅ Multiple toggles

**Filtering Tests:**
- ✅ Filter by "all" status
- ✅ Filter by "pending" (incomplete)
- ✅ Filter by "completed"

**Sorting Tests:**
- ✅ Sort by title (alphabetical)
- ✅ Sort by created date
- ✅ Default sort is by created date
- ✅ Combined filter and sort

### 2. Authentication Tests (`test_auth.py`)

**Missing Token:**
- ✅ List tasks without token returns 401
- ✅ Create task without token returns 401
- ✅ Get task without token returns 401
- ✅ Update task without token returns 401
- ✅ Delete task without token returns 401

**Invalid Token:**
- ✅ Malformed token returns 401
- ✅ Expired token returns 401
- ✅ Wrong signature returns 401
- ✅ Missing Bearer prefix returns 403

**Valid Token:**
- ✅ Valid token succeeds for all endpoints
- ✅ Token without user_id claim returns 401

**Token Variations:**
- ✅ Token with "sub" claim works
- ✅ Token with "user_id" claim works
- ✅ Token with "userId" claim works

### 3. User Isolation Tests (`test_isolation.py`)

**Data Isolation:**
- ✅ User cannot see other users' tasks in list
- ✅ List shows only own tasks
- ✅ User cannot access other user's task by ID
- ✅ User cannot modify other user's task
- ✅ User cannot delete other user's task
- ✅ User cannot toggle other user's task

**Path Authorization:**
- ✅ Wrong user_id in path returns 403 (list)
- ✅ Wrong user_id in path returns 403 (create)
- ✅ Wrong user_id in path returns 403 (get)
- ✅ Wrong user_id in path returns 403 (update)
- ✅ Wrong user_id in path returns 403 (delete)
- ✅ Wrong user_id in path returns 403 (toggle)

**Cross-User Scenarios:**
- ✅ Two users create tasks independently
- ✅ User cannot guess other task IDs
- ✅ Filters and sorts respect user isolation

## Prerequisites

1. **Install dependencies:**
   ```bash
   # From the tests/ directory
   pip install -r requirements.txt
   ```

2. **Backend dependencies should be installed:**
   ```bash
   # From the backend/ directory
   pip install -r requirements.txt
   ```

## Running Tests

### Run All Backend Tests

```bash
# From tests/backend/ directory
pytest

# Or from tests/ directory
pytest backend/
```

### Run Specific Test File

```bash
# Task CRUD tests
pytest test_tasks.py

# Authentication tests
pytest test_auth.py

# Isolation tests
pytest test_isolation.py
```

### Run Specific Test Class

```bash
pytest test_tasks.py::TestTaskCreation
pytest test_auth.py::TestInvalidToken
pytest test_isolation.py::TestUserDataIsolation
```

### Run Specific Test

```bash
pytest test_tasks.py::TestTaskCreation::test_create_task_success
pytest test_auth.py::TestValidToken::test_valid_token_succeeds
```

### Run with Markers

```bash
# Run only auth tests
pytest -m auth

# Run only task tests
pytest -m tasks

# Run only isolation tests
pytest -m isolation
```

### Verbose Output

```bash
pytest -v
pytest -vv  # Extra verbose
```

### Show Print Statements

```bash
pytest -s
```

### Stop on First Failure

```bash
pytest -x
```

### Run with Coverage

```bash
pytest --cov=backend --cov-report=html
pytest --cov=backend --cov-report=term-missing
```

### Parallel Execution

```bash
pytest -n auto  # Use all CPU cores
pytest -n 4     # Use 4 workers
```

## Test Architecture

### Fixtures (`conftest.py`)

**Database Fixtures:**
- `test_engine`: In-memory SQLite database engine
- `test_session`: Database session with automatic rollback

**HTTP Client:**
- `client`: AsyncClient for making HTTP requests to the API

**Authentication:**
- `create_test_token(user_id)`: Generate JWT tokens for testing
- `create_auth_headers(user_id)`: Create Authorization headers
- `test_user_headers`: Pre-configured headers for test user
- `other_user_headers`: Pre-configured headers for another user

**Test Data:**
- `test_user_id`: Default test user ID
- `other_user_id`: Second user ID for isolation testing
- `test_task`: Single task fixture
- `completed_task`: Completed task fixture
- `other_user_task`: Task belonging to other user
- `multiple_tasks`: Multiple tasks for filter/sort testing

### Test Database

Tests use an **in-memory SQLite database** that:
- Is created fresh for each test
- Automatically rolls back after each test
- Doesn't require external database setup
- Runs fast and isolated

### Authentication Mocking

JWT tokens are generated with:
- Secret: `test-secret-key-for-testing-only`
- Algorithm: `HS256`
- Configurable user_id and expiration

The test suite overrides the `BETTER_AUTH_SECRET` environment variable to use the test secret.

## CI/CD Integration

### GitHub Actions Example

```yaml
name: Backend Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - name: Install dependencies
        run: |
          pip install -r backend/requirements.txt
          pip install -r tests/requirements.txt
      - name: Run tests
        run: pytest tests/backend/ -v --cov=backend
```

## Troubleshooting

### Import Errors

If you see import errors:
```bash
# Add backend to PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:$(pwd)/backend"

# Or run from project root
pytest tests/backend/ --rootdir=.
```

### Async Warnings

The test suite uses `pytest-asyncio` with `asyncio-mode=auto`. If you see asyncio warnings, ensure pytest.ini is being loaded.

### Database Errors

If tests fail with database errors, ensure:
- `aiosqlite` is installed
- No conflicting `DATABASE_URL` environment variable
- Test fixtures are used correctly

## Test Quality Standards

✅ **All tests:**
- Use descriptive names explaining what is tested
- Have clear assertions with meaningful messages
- Test one behavior per test function
- Use fixtures for setup/teardown
- Are independent and can run in any order
- Clean up their own data

✅ **Coverage:**
- All CRUD operations tested
- All authentication scenarios covered
- All authorization checks validated
- Edge cases and error paths tested
- Filter and sort combinations verified

## Next Steps

- [ ] Add performance benchmarks
- [ ] Add load testing scenarios
- [ ] Add API contract tests
- [ ] Add schema validation tests
- [ ] Add rate limiting tests (if implemented)
- [ ] Integrate with CI/CD pipeline
