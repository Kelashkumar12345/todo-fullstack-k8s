# E2E Test Suite for Todo Fullstack Application

Comprehensive Playwright-based end-to-end tests for the Next.js + FastAPI Todo application.

## Overview

This test suite provides full coverage of:
- **Authentication flows** (signup, login, logout, protected routes)
- **Task CRUD operations** (create, read, update, delete)
- **Filtering and sorting** (status filters, date sorting, persistence)
- **Multi-user isolation** (data privacy, API authorization)
- **Theme functionality** (light/dark mode, persistence)

## Prerequisites

### 1. Install Python Dependencies

```bash
cd tests
pip install -r requirements.txt
```

### 2. Install Playwright Browsers

```bash
playwright install chromium
```

### 3. Configure Environment Variables

Copy `.env.example` to `.env` and configure:

```bash
cp .env.example .env
```

Edit `.env` with your test credentials:
```env
BASE_URL=http://localhost:3001
API_URL=http://localhost:8000
TEST_USER_EMAIL=test@example.com
TEST_USER_PASS=Test1234!
```

### 4. Ensure Services are Running

**Before running tests**, ensure both frontend and backend are running:

```bash
# Terminal 1: Start Frontend (from frontend directory)
cd frontend
npm run dev

# Terminal 2: Start Backend (from backend directory)
cd backend
uvicorn main:app --reload

# Verify services
curl http://localhost:3001  # Frontend should respond
curl http://localhost:8000/health  # Backend should respond
```

## Running Tests

### All Tests (Headless)

```bash
# From tests directory
pytest e2e/

# With coverage report
pytest e2e/ --html=reports/test-report.html
```

### Specific Test Suites

```bash
# Authentication tests only
pytest e2e/test_auth.py

# Task CRUD tests
pytest e2e/test_tasks.py

# Filter tests
pytest e2e/test_filters.py

# Multi-user isolation tests
pytest e2e/test_isolation.py

# Theme tests
pytest e2e/test_theme.py
```

### Visual/Debug Mode (Headed)

```bash
# Run with visible browser (slow motion for debugging)
pytest e2e/test_auth.py --headed --slowmo=500

# Run specific test with browser visible
pytest e2e/test_tasks.py::TestTaskCreation::test_create_task_with_title_only --headed
```

### Parallel Execution

```bash
# Run tests in parallel (faster)
pytest e2e/ -n 4  # 4 parallel workers
```

### Run with Different Browsers

```bash
# Run with Firefox
pytest e2e/ --browser=firefox

# Run with WebKit (Safari)
pytest e2e/ --browser=webkit

# Run with all browsers
pytest e2e/ --browser=chromium --browser=firefox --browser=webkit
```

## Test Structure

```
tests/
├── e2e/
│   ├── conftest.py           # Shared fixtures and helpers
│   ├── test_auth.py          # Authentication tests
│   ├── test_tasks.py         # Task CRUD tests
│   ├── test_filters.py       # Filter/sort tests
│   ├── test_isolation.py     # Multi-user isolation tests
│   └── test_theme.py         # Theme toggle tests
├── requirements.txt          # Python dependencies
├── pytest.ini                # Pytest configuration
├── .env.example              # Environment template
└── README.md                 # This file
```

## Test Coverage

### 1. Authentication Tests (`test_auth.py`)

| Test | Description |
|------|-------------|
| `test_signup_with_valid_data` | Successful user registration |
| `test_signup_with_invalid_email` | Email validation |
| `test_signup_with_weak_password` | Password strength validation |
| `test_signup_with_mismatched_passwords` | Password confirmation |
| `test_login_with_valid_credentials` | Successful login |
| `test_login_with_wrong_password` | Invalid password handling |
| `test_login_with_nonexistent_user` | Non-existent user handling |
| `test_logout_functionality` | Logout flow |
| `test_unauthenticated_redirect_to_login` | Protected route access |

### 2. Task CRUD Tests (`test_tasks.py`)

| Test | Description |
|------|-------------|
| `test_create_task_with_title_only` | Create task (title only) |
| `test_create_task_with_title_and_description` | Create task (full) |
| `test_create_task_validation_empty_title` | Title validation |
| `test_view_task_list` | View task list |
| `test_empty_state_when_no_tasks` | Empty state display |
| `test_edit_task_title` | Update task title |
| `test_edit_task_description` | Update task description |
| `test_toggle_task_complete` | Mark as complete |
| `test_toggle_task_incomplete` | Mark as incomplete |
| `test_delete_task_with_confirmation` | Delete with confirmation |
| `test_cancel_task_deletion` | Cancel deletion |

### 3. Filter & Sort Tests (`test_filters.py`)

| Test | Description |
|------|-------------|
| `test_filter_all_tasks` | Show all tasks |
| `test_filter_pending_tasks` | Filter pending only |
| `test_filter_completed_tasks` | Filter completed only |
| `test_sort_by_newest_first` | Sort by date (desc) |
| `test_sort_by_oldest_first` | Sort by date (asc) |
| `test_filter_and_sort_together` | Combined filter + sort |
| `test_filter_persists_on_refresh` | Filter persistence |
| `test_sort_persists_on_refresh` | Sort persistence |

### 4. Multi-User Isolation Tests (`test_isolation.py`)

| Test | Description |
|------|-------------|
| `test_users_cannot_see_each_others_tasks` | UI task isolation |
| `test_cannot_access_another_users_tasks_via_api` | API read protection |
| `test_cannot_modify_another_users_task_via_api` | API write protection |
| `test_unauthorized_request_returns_401` | Missing auth handling |
| `test_invalid_token_returns_401` | Invalid token handling |
| `test_logout_in_one_tab_affects_other_tabs` | Session invalidation |
| `test_separate_contexts_have_separate_sessions` | Context isolation |

### 5. Theme Tests (`test_theme.py`)

| Test | Description |
|------|-------------|
| `test_toggle_light_to_dark` | Light to dark switch |
| `test_toggle_dark_to_light` | Dark to light switch |
| `test_theme_persistence_across_refresh` | Theme persistence |
| `test_system_theme_preference` | System theme detection |
| `test_dark_theme_visual_changes` | Dark theme visuals |
| `test_light_theme_visual_changes` | Light theme visuals |
| `test_theme_toggle_button_icons` | Icon changes |
| `test_theme_toggle_has_aria_label` | Accessibility labels |
| `test_keyboard_navigation_theme_menu` | Keyboard navigation |

## Expected Results

### Pass Criteria

All tests should pass with:
- Status: PASSED (green)
- No failures or errors
- All assertions validated
- Proper cleanup (no leftover test data)

### Sample Output

```
tests/e2e/test_auth.py::TestSignup::test_signup_with_valid_data PASSED     [  4%]
tests/e2e/test_auth.py::TestSignup::test_signup_with_invalid_email PASSED  [  8%]
tests/e2e/test_auth.py::TestLogin::test_login_with_valid_credentials PASSED [ 12%]
...
================================ 45 passed in 120.50s ================================
```

### Screenshots and Traces

On test failure, screenshots are automatically captured:
```
tests/test-results/
├── test_auth.py-test_login_with_wrong_password/
│   ├── screenshot.png
│   └── trace.zip
```

## Debugging Tips

### 1. Run with Browser Visible

```bash
pytest e2e/test_tasks.py --headed --slowmo=1000
```

### 2. Pause on Failure

Add `page.pause()` in test to open Playwright Inspector:
```python
def test_my_test(page: Page):
    page.goto("http://localhost:3001")
    page.pause()  # Opens inspector
```

### 3. Check Console Logs

```python
page.on("console", lambda msg: print(f"CONSOLE: {msg.text}"))
```

### 4. Enable Verbose Logging

```bash
pytest e2e/ -vv --log-cli-level=DEBUG
```

### 5. Save Video Recording

```python
# In conftest.py, update context fixture:
context = browser.new_context(
    record_video_dir="videos/",
    record_video_size={"width": 1280, "height": 720}
)
```

## Common Issues

### Issue: Tests fail with "Navigation timeout"
**Solution**: Ensure frontend is running on correct port (3001)
```bash
curl http://localhost:3001
```

### Issue: "401 Unauthorized" errors
**Solution**: Check backend is running and API_URL is correct
```bash
curl http://localhost:8000/health
```

### Issue: "Element not found" errors
**Solution**: Run in headed mode to inspect UI selectors
```bash
pytest e2e/test_tasks.py::test_create_task --headed
```

### Issue: Flaky tests (intermittent failures)
**Solution**: Increase timeouts or add explicit waits
```python
page.wait_for_selector('[role="dialog"]', timeout=10000)
```

## CI/CD Integration

### GitHub Actions Example

```yaml
name: E2E Tests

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
          cd tests
          pip install -r requirements.txt
          playwright install --with-deps chromium
      - name: Start services
        run: |
          docker-compose up -d
          sleep 10
      - name: Run E2E tests
        run: |
          cd tests
          pytest e2e/ --html=reports/test-report.html
        env:
          TEST_USER_EMAIL: ${{ secrets.TEST_USER_EMAIL }}
          TEST_USER_PASS: ${{ secrets.TEST_USER_PASS }}
      - name: Upload test results
        if: always()
        uses: actions/upload-artifact@v3
        with:
          name: test-results
          path: tests/reports/
```

## Best Practices

1. **Isolation**: Each test should be independent and not rely on others
2. **Cleanup**: Create unique test data and clean up after tests
3. **Waits**: Use explicit waits (`wait_for_selector`) instead of `sleep()`
4. **Selectors**: Prefer semantic selectors (aria-labels, roles) over CSS classes
5. **Assertions**: Use Playwright's `expect()` for better error messages
6. **Screenshots**: Capture screenshots on failure for debugging
7. **Parallelization**: Run tests in parallel for faster execution

## Contributing

When adding new tests:
1. Follow existing naming conventions (`test_*`)
2. Add docstrings with acceptance criteria
3. Use fixtures from `conftest.py` for common setup
4. Add test to appropriate file based on feature
5. Update this README with new test coverage

## License

MIT
