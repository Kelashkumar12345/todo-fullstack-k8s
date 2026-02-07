# E2E Session Debugging Tests

## Overview

This test suite is designed to debug and analyze the session management issue where users experience "session expired, please login again" messages immediately after successful login.

## Test Structure

### Test Files

- **`conftest.py`** - Pytest fixtures and configuration
  - Browser setup with video recording
  - Network HAR capture
  - Test credentials management

- **`test_session_debug.py`** - Main session debugging test suite
  - Test 1: Login flow with cookie capture
  - Test 2: Session API verification
  - Test 3: Session persistence on navigation
  - Test 4: Session cookie attributes analysis

## Prerequisites

### 1. Running Servers

Both frontend and backend must be running:

```bash
# Frontend (Port 3000)
cd frontend
npm run dev

# Backend (Port 8000)
cd backend
uvicorn main:app --reload
```

### 2. Test Account

The tests use the following credentials:

- **Email**: deewanjaswant@gmail.com
- **Password**: Set via environment variable `TEST_USER_PASS`

### 3. Python Dependencies

Install required packages:

```bash
pip install -r tests/requirements-e2e.txt
playwright install chromium
```

## Running the Tests

### Option 1: Using the Run Script (Recommended)

**Windows Batch:**
```cmd
run_session_tests.bat [password]
```

**PowerShell:**
```powershell
.\run_session_tests.ps1 -Password "your_password"
```

### Option 2: Direct pytest Command

**Set environment variables:**
```bash
# Windows CMD
set TEST_USER_EMAIL=deewanjaswant@gmail.com
set TEST_USER_PASS=your_password

# Windows PowerShell
$env:TEST_USER_EMAIL="deewanjaswant@gmail.com"
$env:TEST_USER_PASS="your_password"

# Linux/Mac
export TEST_USER_EMAIL=deewanjaswant@gmail.com
export TEST_USER_PASS=your_password
```

**Run tests (headed mode - visible browser):**
```bash
pytest tests/e2e/test_session_debug.py -v -s --headed --slowmo=500
```

**Run tests (headless mode - for CI):**
```bash
pytest tests/e2e/test_session_debug.py -v
```

**Run specific test:**
```bash
pytest tests/e2e/test_session_debug.py::TestSessionDebug::test_01_login_flow_with_cookie_capture -v -s --headed
```

## Test Artifacts

After running tests, you'll find the following artifacts:

### Screenshots
Location: `test-results/screenshots/`

- `01_login_page_loaded_*.png` - Login page initial state
- `02_credentials_filled_*.png` - Form with credentials filled
- `03_after_submit_*.png` - Page state after login submission
- `04_logged_in_before_api_test_*.png` - State before API test
- `05_after_session_api_test_*.png` - After session API call
- `06_session_expired_message_*.png` - If session expired message appears
- `07_immediately_after_login_*.png` - URL check after login
- `08_after_tasks_navigation_*.png` - After navigating to /tasks
- `09_after_reload_*.png` - After page reload
- `10_cookie_analysis_*.png` - Cookie attributes analysis

### Network Logs
Location: `test-results/`

- `session_debug_network.json` - Full network request/response log from Test 1
- `session_persistence_network.json` - Network log from Test 3
- `session_persistence_console.json` - Browser console messages from Test 3
- `network.har` - HAR file with all network traffic

### Videos
Location: `test-results/videos/`

- Playwright automatically records videos of test execution

## What Each Test Does

### Test 1: Login Flow with Cookie Capture

**Purpose**: Verify the complete login flow and capture all authentication cookies.

**Steps**:
1. Navigate to login page
2. Fill in email and password
3. Submit form
4. Capture cookies before and after login
5. Verify session cookies exist
6. Check current URL (login vs tasks page)
7. Log all auth-related network requests

**Expected Results**:
- Login returns 200 status
- Session cookies (`better-auth.session_token`, `better-auth.session_data`) are set
- User is redirected to /tasks page (not stuck on /login)

### Test 2: Session API Verification

**Purpose**: Verify the session API endpoint returns valid session data.

**Steps**:
1. Login
2. Navigate to /tasks page
3. Call GET /api/auth/get-session directly
4. Verify response contains user data
5. Check for "session expired" messages on page

**Expected Results**:
- Session API returns 200 status
- Response includes user object with email
- No "session expired" message appears

### Test 3: Session Persistence on Navigation

**Purpose**: Verify session persists when navigating between pages.

**Steps**:
1. Login
2. Record URL after login
3. Navigate to /tasks explicitly
4. Check if redirected back to /login
5. Reload page
6. Verify session still valid after reload

**Expected Results**:
- No redirect to /login after navigation
- Session cookies persist
- Page reload maintains session

### Test 4: Session Cookie Attributes

**Purpose**: Analyze cookie security attributes to identify misconfigurations.

**Steps**:
1. Login
2. Extract all session-related cookies
3. Analyze attributes (domain, secure, httpOnly, sameSite)
4. Flag potential security issues

**Expected Results**:
- Cookies have correct domain (localhost)
- HttpOnly flag set (prevents XSS)
- Secure flag appropriate for protocol
- SameSite attribute properly configured

## Debugging Tips

### If Tests Fail to Find Elements

The test uses flexible selectors:
- Email: `input[type="email"], input[name="email"], input[placeholder*="email" i]`
- Password: `input[type="password"], input[name="password"]`
- Submit: `button[type="submit"], button:has-text("Sign in"), button:has-text("Login")`

If elements aren't found, check the frontend HTML structure.

### If Servers Aren't Running

The run scripts check server status. Ensure:
- Frontend: `http://localhost:3000` returns 200
- Backend: `http://localhost:8000/health` returns 200

### If Cookies Aren't Set

Check the network log JSON files for:
- POST /api/auth/sign-in/email response
- Set-Cookie headers in response
- Cookie domain matches current domain

### If Session Expires Immediately

Look for:
1. **Cookie expiration**: Check cookie attributes
2. **Backend session validation**: Check backend logs
3. **CORS issues**: Check network HAR file for blocked requests
4. **Token parsing**: Check if frontend correctly reads cookies

## Common Issues

### Issue 1: "Session expired" after successful login

**Symptoms**:
- Login returns 200
- Cookies are set
- Still get "session expired" message

**Debug**:
1. Check Test 2 output - does session API return valid data?
2. Compare cookies before/after navigation
3. Check console logs for JavaScript errors

### Issue 2: Redirect loop (stuck on /login)

**Symptoms**:
- Login submits but stays on /login page
- Network log shows repeated redirects

**Debug**:
1. Check login response status and body
2. Verify cookies are actually set (not just returned)
3. Check for redirect headers in response

### Issue 3: Cookie domain mismatch

**Symptoms**:
- Cookies set but not sent with subsequent requests
- Session API fails with 401

**Debug**:
1. Check Test 4 output - cookie domain should be "localhost" or ".localhost"
2. Verify SameSite attribute doesn't block cookies

## Modifying Tests

### Adding More Debug Output

Add logging to `log_network_request` or `log_console_message` methods:

```python
def log_network_request(self, response: Response):
    # Add custom logging here
    if "specific-endpoint" in response.url:
        print(f"[DEBUG] Special endpoint called: {response.url}")
```

### Adding New Test Scenarios

Follow the existing pattern:

```python
def test_05_your_new_test(
    self,
    page: Page,
    context: BrowserContext,
    test_credentials: Dict[str, str]
):
    """
    Description of what this test does.

    Acceptance Criteria:
    - Criterion 1
    - Criterion 2
    """
    print("\n" + "="*80)
    print("TEST 5: YOUR TEST NAME")
    print("="*80)

    # Test implementation
```

### Changing Timeouts

Modify `conftest.py`:

```python
@pytest.fixture
def context(browser: Browser):
    context = browser.new_context(
        viewport={"width": 1280, "height": 720},
        # Increase default timeout
    )
    context.set_default_timeout(30000)  # 30 seconds
    yield context
    context.close()
```

## Integration with CI/CD

For automated testing in CI:

```yaml
# Example GitHub Actions workflow
- name: Install dependencies
  run: |
    pip install -r tests/requirements-e2e.txt
    playwright install chromium

- name: Run E2E tests
  env:
    TEST_USER_EMAIL: ${{ secrets.TEST_USER_EMAIL }}
    TEST_USER_PASS: ${{ secrets.TEST_USER_PASS }}
  run: |
    pytest tests/e2e/test_session_debug.py -v --video=retain-on-failure
```

## Troubleshooting

### Playwright Not Found

```bash
pip install playwright
python -m playwright install chromium
```

### Permission Errors on Windows

Run as administrator or adjust user permissions.

### Screenshots Not Saving

Ensure `test-results/screenshots/` directory exists:

```bash
mkdir -p test-results/screenshots
```

## Next Steps

After identifying the root cause:

1. Document findings in test output
2. Create fix in appropriate component (frontend/backend)
3. Re-run tests to verify fix
4. Add regression tests for the specific issue

## Contact

For issues or questions about these tests, refer to the project documentation or create an issue in the repository.
