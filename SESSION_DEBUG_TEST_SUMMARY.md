# Session Debug Test Suite - Complete Summary

## Overview

This comprehensive test suite diagnoses the session management issue where users see "session expired, please login again" immediately after successful login.

## Deliverables

### 1. Test Files Created

#### Core Test Suite
- **`tests/e2e/conftest.py`** - Pytest configuration with fixtures for browser, context, and credentials
- **`tests/e2e/test_session_debug.py`** - Main test suite with 4 comprehensive tests
- **`tests/e2e/README.md`** - Complete documentation of test structure and usage
- **`tests/requirements-e2e.txt`** - Python dependencies

#### Execution Scripts
- **`run_session_tests.bat`** - Windows batch script with pre-flight checks
- **`run_session_tests.ps1`** - PowerShell script with colored output and validation
- **`RUN_SESSION_DEBUG_TESTS.md`** - Detailed execution guide with troubleshooting

#### Documentation
- **`SESSION_DEBUG_TEST_SUMMARY.md`** - This file, complete overview
- **`pytest.ini`** - Updated with e2e marker

### 2. Test Coverage

#### Test 1: Login Flow with Cookie Capture
**Purpose:** Comprehensive login flow analysis

**What it captures:**
- Page screenshots at each step (10 screenshots)
- Cookies before and after login
- All network requests/responses
- Login API response body
- Current URL after login
- Session cookie presence verification

**Expected Results:**
- ✅ Login page loads
- ✅ Form inputs are visible
- ✅ Login returns 200 status
- ✅ Cookies `better-auth.session_token` and `better-auth.session_data` are set
- ✅ User is redirected to `/tasks` (not stuck on `/login`)
- ✅ Network log shows successful auth requests

**Failure Indicators:**
- ❌ Still on `/login` page after submit
- ❌ Missing session cookies
- ❌ Login returns 401/400
- ❌ Empty response body

#### Test 2: Session API Verification
**Purpose:** Direct testing of session validation endpoint

**What it captures:**
- Session API direct call response
- Response body with user data
- Cookie state during API call
- Presence of "session expired" messages
- Console errors

**Expected Results:**
- ✅ GET `/api/auth/get-session` returns 200
- ✅ Response contains `user` object with email
- ✅ No "session expired" message on page
- ✅ Session cookies remain set

**Failure Indicators:**
- ❌ Session API returns 401 (unauthorized)
- ❌ Response missing user data
- ❌ "Session expired" message visible
- ❌ Cookies cleared after API call

#### Test 3: Session Persistence on Navigation
**Purpose:** Test session survival across page navigation and reload

**What it captures:**
- URL immediately after login
- URL after explicit navigation to `/tasks`
- URL after page reload
- Cookie state at each step
- Network requests during navigation
- Browser console messages

**Expected Results:**
- ✅ After login: redirected to `/tasks`
- ✅ After navigation: stays on `/tasks`
- ✅ After reload: still on `/tasks`
- ✅ Session cookies persist throughout
- ✅ No redirects back to `/login`

**Failure Indicators:**
- ❌ Redirect to `/login` after navigation
- ❌ Redirect to `/login` after reload
- ❌ Cookies lost during navigation
- ❌ Repeated session API calls with failures

#### Test 4: Session Cookie Attributes
**Purpose:** Analyze cookie security and configuration

**What it captures:**
- Cookie domain
- Cookie path
- Secure flag
- HttpOnly flag
- SameSite attribute
- Cookie value length

**Expected Results:**
- ✅ Domain: `localhost` or `.localhost`
- ✅ HttpOnly: `true` (prevents XSS)
- ✅ SameSite: appropriate value (`Lax` or `Strict`)
- ✅ Path: `/` (accessible site-wide)

**Failure Indicators:**
- ❌ Domain mismatch (cookie won't be sent)
- ❌ HttpOnly: `false` (security risk)
- ❌ SameSite: `None` without Secure flag
- ❌ Empty or invalid cookie values

### 3. Test Artifacts

After running tests, you'll have:

#### Screenshots (test-results/screenshots/)
1. `01_login_page_loaded_*.png` - Initial login page
2. `02_credentials_filled_*.png` - Form with credentials
3. `03_after_submit_*.png` - Immediately after login submit
4. `04_logged_in_before_api_test_*.png` - Before session API test
5. `05_after_session_api_test_*.png` - After session API call
6. `06_session_expired_message_*.png` - Only if error message appears
7. `07_immediately_after_login_*.png` - URL verification
8. `08_after_tasks_navigation_*.png` - After /tasks navigation
9. `09_after_reload_*.png` - After page reload
10. `10_cookie_analysis_*.png` - Cookie attributes view

#### Network Logs (test-results/)
- `session_debug_network.json` - Complete network log from Test 1
  - All HTTP requests with method, URL, status
  - Auth endpoint responses with full body
  - Set-Cookie headers

- `session_persistence_network.json` - Network log from Test 3
  - Navigation-related requests
  - Session validation calls

- `session_persistence_console.json` - Browser console messages
  - JavaScript errors
  - Console.log output
  - Warnings

- `network.har` - HAR archive with ALL network traffic
  - Can be imported into Chrome DevTools
  - Contains request/response headers
  - Timing information

#### Videos (test-results/videos/)
- Full test execution recordings in WebM format
- Automatically saved for failed tests
- Can be enabled for all tests if needed

### 4. Execution Options

#### Quick Start (Recommended)
```powershell
.\run_session_tests.ps1 -Password "your_password"
```

#### Manual Execution
```bash
# Set credentials
$env:TEST_USER_EMAIL = "deewanjaswant@gmail.com"
$env:TEST_USER_PASS = "your_password"

# Run tests
pytest tests/e2e/test_session_debug.py -v -s --headed --slowmo=500
```

#### Single Test Execution
```bash
# Run only Test 1
pytest tests/e2e/test_session_debug.py::TestSessionDebug::test_01_login_flow_with_cookie_capture -v -s --headed --slowmo=500
```

#### Headless Mode (CI/CD)
```bash
pytest tests/e2e/test_session_debug.py -v
```

### 5. Root Cause Analysis Framework

Based on test results, the issue likely falls into one of these categories:

#### Category A: Cookie Not Set
**Tests:** Test 1 fails at cookie verification

**Indicators:**
- Login returns 200, but cookies are empty
- Network log shows no Set-Cookie headers
- Backend response missing cookie instructions

**Likely Causes:**
1. Backend not configured to send cookies
2. CORS blocking cookie setting
3. SameSite attribute too restrictive
4. Domain mismatch in cookie config

**Fix Location:** Backend (cookie configuration)

#### Category B: Cookie Set But Not Sent
**Tests:** Test 1 passes, Test 2 fails

**Indicators:**
- Cookies exist in browser after login
- Session API request doesn't include cookies
- 401 error on session validation

**Likely Causes:**
1. Cookie domain doesn't match request domain
2. SameSite attribute blocks cross-site sending
3. Path attribute too restrictive
4. Cookie not marked for HTTP requests

**Fix Location:** Cookie attributes configuration

#### Category C: Session Invalid Immediately
**Tests:** Test 1 passes, Test 2 returns 200 but no user data

**Indicators:**
- Cookies sent with session API call
- Backend returns 200 but session object is null
- Backend logs show session not found

**Likely Causes:**
1. Session not created in database
2. Session token not matching stored value
3. Session expiration set to 0
4. Token signing/verification mismatch

**Fix Location:** Backend (session creation/validation logic)

#### Category D: Frontend Auth State Issue
**Tests:** Test 1 & 2 pass, Test 3 fails

**Indicators:**
- Cookies and session API work correctly
- Navigation still triggers redirect to login
- useSession() hook returns null despite valid session

**Likely Causes:**
1. Frontend auth state not updated after login
2. useSession() not reading cookies correctly
3. Auth context provider not wrapping routes
4. Race condition in session check

**Fix Location:** Frontend (authentication hook/provider)

### 6. Common Fix Patterns

Based on category identification:

#### Fix A: Backend Cookie Configuration
```python
# backend/auth.py
response.set_cookie(
    key="better-auth.session_token",
    value=session_token,
    httponly=True,
    secure=False,  # False for localhost, True for HTTPS
    samesite="lax",  # or "strict"
    domain="localhost",  # or None for same-domain
    path="/"
)
```

#### Fix B: Cookie Attributes
```python
# Ensure cookies work cross-domain (if needed)
response.set_cookie(
    key="better-auth.session_token",
    value=session_token,
    httponly=True,
    secure=False,
    samesite="none" if secure else "lax",  # None requires Secure
    domain=".localhost"  # Leading dot for subdomains
)
```

#### Fix C: Session Persistence
```python
# backend/auth.py - Ensure session is saved to database
async def create_session(user_id: str):
    session = Session(
        user_id=user_id,
        token=generate_token(),
        expires_at=datetime.now() + timedelta(days=7)  # Not 0!
    )
    await db.save(session)
    return session
```

#### Fix D: Frontend Auth State
```typescript
// frontend/hooks/useSession.ts
export function useSession() {
  const [session, setSession] = useState(null);

  useEffect(() => {
    // Read from cookies on mount
    const sessionToken = Cookies.get('better-auth.session_token');
    if (sessionToken) {
      fetchSession().then(setSession);
    }
  }, []);

  return session;
}
```

### 7. Verification Checklist

After implementing fix:

- [ ] Re-run all 4 tests
- [ ] All tests pass
- [ ] No "session expired" messages in screenshots
- [ ] Cookies persist across navigation
- [ ] Session API returns valid user data
- [ ] Page reload maintains session
- [ ] Console logs show no errors

### 8. Expected Test Output (Success)

```
========================================
SESSION DEBUG TEST SUITE
========================================

tests/e2e/test_session_debug.py::TestSessionDebug::test_01_login_flow_with_cookie_capture
[SUCCESS] Login page loaded
[SUCCESS] Form inputs found
[SUCCESS] Credentials filled
[LOGIN RESPONSE] Status: 200
[SUCCESS] All expected cookies present
[SUCCESS] Redirected to tasks page
[SUCCESS] Network log saved
PASSED [25%]

tests/e2e/test_session_debug.py::TestSessionDebug::test_02_session_api_verification
[SESSION API] Status: 200
[SUCCESS] Session valid - User: deewanjaswant@gmail.com
[SUCCESS] No 'session expired' message visible
PASSED [50%]

tests/e2e/test_session_debug.py::TestSessionDebug::test_03_session_persistence_on_navigation
[SUCCESS] Stayed on tasks page
[SUCCESS] Session persisted after reload
[SUCCESS] Logs saved to test-results/
PASSED [75%]

tests/e2e/test_session_debug.py::TestSessionDebug::test_04_session_cookie_attributes
[COOKIE] better-auth.session_token
  Domain: localhost
  HttpOnly: True
  SameSite: Lax
  Secure: False (OK for localhost)
PASSED [100%]

========================================
4 passed in 10.23s
========================================
```

### 9. Test Maintenance

#### Adding New Scenarios
Add new test methods to `TestSessionDebug` class following the pattern:
1. Descriptive docstring with acceptance criteria
2. Step-by-step logging with `[STEP N]` format
3. Screenshots at critical points
4. Explicit assertions at the end

#### Updating Selectors
If frontend HTML changes, update selectors in the test:
```python
# Current flexible selectors
email_input = page.locator('input[type="email"], input[name="email"], input[placeholder*="email" i]').first
```

#### Adjusting Timeouts
Modify `page.wait_for_timeout()` values or add explicit waits:
```python
page.wait_for_selector('button[type="submit"]', timeout=10000)
```

### 10. Integration with Development Workflow

#### Daily Development
```bash
# Quick smoke test (headless)
pytest tests/e2e/test_session_debug.py::TestSessionDebug::test_01_login_flow_with_cookie_capture
```

#### Before PR/Commit
```bash
# Full suite
pytest tests/e2e/test_session_debug.py -v
```

#### CI/CD Pipeline
```yaml
- name: E2E Session Tests
  run: pytest tests/e2e/test_session_debug.py --video=retain-on-failure
  env:
    TEST_USER_EMAIL: ${{ secrets.TEST_USER_EMAIL }}
    TEST_USER_PASS: ${{ secrets.TEST_USER_PASS }}
```

#### Debugging Session Issues
```bash
# Run in visible browser with maximum debug output
pytest tests/e2e/test_session_debug.py -v -s --headed --slowmo=1000 --capture=no
```

## File Locations Reference

All files created with absolute paths:

```
D:\todo-fullstack\
├── tests\
│   ├── e2e\
│   │   ├── conftest.py               # Pytest fixtures
│   │   ├── test_session_debug.py     # Main test suite
│   │   └── README.md                 # Test documentation
│   └── requirements-e2e.txt          # Python dependencies
│
├── test-results\
│   ├── screenshots\                  # Test screenshots
│   ├── videos\                       # Test recordings
│   ├── session_debug_network.json    # Network log (Test 1)
│   ├── session_persistence_network.json
│   ├── session_persistence_console.json
│   └── network.har                   # HAR archive
│
├── run_session_tests.bat             # Windows batch script
├── run_session_tests.ps1             # PowerShell script
├── RUN_SESSION_DEBUG_TESTS.md        # Execution guide
├── SESSION_DEBUG_TEST_SUMMARY.md     # This file
└── pytest.ini                        # Updated pytest config
```

## Next Steps

1. **Set your test password** as environment variable or pass to script
2. **Run the test suite** using one of the execution methods
3. **Review artifacts** - screenshots, network logs, videos
4. **Identify root cause** using the analysis framework above
5. **Implement fix** in appropriate location (frontend/backend)
6. **Re-run tests** to verify fix
7. **Document findings** for future reference

## Support

For detailed information on specific aspects:
- **Test execution:** See `RUN_SESSION_DEBUG_TESTS.md`
- **Test structure:** See `tests/e2e/README.md`
- **Troubleshooting:** See sections in this document

---

**Status:** Test suite ready to run. Waiting for test password to execute.
