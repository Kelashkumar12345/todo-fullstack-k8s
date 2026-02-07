# Session Debug Test Execution Guide

## Quick Start

### Prerequisites Completed ✓
- [x] Both servers are running (Frontend: localhost:3000, Backend: localhost:8000)
- [x] Playwright installed
- [x] Test suite created at `tests/e2e/test_session_debug.py`
- [x] Test artifacts directory created at `test-results/`

## Running the Tests

### Method 1: PowerShell Script (Recommended)

```powershell
# Run with password prompt
.\run_session_tests.ps1

# Or provide password directly
.\run_session_tests.ps1 -Password "YourActualPassword"
```

### Method 2: Batch Script

```cmd
# Run with password argument
run_session_tests.bat YourActualPassword

# Or set environment variable first
set TEST_USER_PASS=YourActualPassword
run_session_tests.bat
```

### Method 3: Direct pytest (Manual)

**Step 1: Set environment variables**

```powershell
# PowerShell
$env:TEST_USER_EMAIL = "deewanjaswant@gmail.com"
$env:TEST_USER_PASS = "YourActualPassword"
```

Or

```cmd
REM Command Prompt
set TEST_USER_EMAIL=deewanjaswant@gmail.com
set TEST_USER_PASS=YourActualPassword
```

**Step 2: Run tests**

```bash
# Run all tests (visible browser, slow motion)
pytest tests/e2e/test_session_debug.py -v -s --headed --slowmo=500

# Run specific test
pytest tests/e2e/test_session_debug.py::TestSessionDebug::test_01_login_flow_with_cookie_capture -v -s --headed --slowmo=500

# Run in headless mode (no visible browser)
pytest tests/e2e/test_session_debug.py -v

# Run with different browser
pytest tests/e2e/test_session_debug.py --browser=chromium --headed
```

## Test Execution Order

The tests will run in this order:

1. **test_01_login_flow_with_cookie_capture** (3-5 minutes)
   - Comprehensive login flow analysis
   - Cookie capture before/after login
   - Network request logging
   - Screenshot at each step

2. **test_02_session_api_verification** (2-3 minutes)
   - Direct session API testing
   - Response validation
   - Session expired message detection

3. **test_03_session_persistence_on_navigation** (3-4 minutes)
   - Navigation testing
   - Page reload testing
   - Cookie persistence verification

4. **test_04_session_cookie_attributes** (1-2 minutes)
   - Cookie security analysis
   - Attribute validation
   - Configuration warnings

**Total estimated time: 10-15 minutes**

## What You'll See

### During Test Execution

1. **Browser Window Opens** - You'll see Chromium browser open in slow motion
2. **Console Output** - Detailed logging of each step
3. **Network Requests** - All auth-related requests logged
4. **Screenshots** - Taken at critical points
5. **Cookies** - Captured and displayed in console

### Example Console Output

```
========================================
TEST 1: LOGIN FLOW WITH COOKIE CAPTURE
========================================

[STEP 1] Navigating to login page...
[SUCCESS] Login page loaded

[STEP 2] Locating form inputs...
[SUCCESS] Form inputs found

[STEP 3] Cookies BEFORE login:
{}

[STEP 4] Filling credentials for deewanjaswant@gmail.com...
[SUCCESS] Credentials filled

[STEP 5] Submitting login form...
[LOGIN RESPONSE] Status: 200
[LOGIN RESPONSE] Body: {
  "user": {...},
  "session": {...}
}

[STEP 6] Cookies AFTER login:
{
  "better-auth.session_token": {...},
  "better-auth.session_data": {...}
}

[STEP 7] Verifying session cookies...
[SUCCESS] All expected cookies present

[STEP 8] Current URL after login: http://localhost:3000/tasks
[SUCCESS] Redirected to tasks page
```

## After Test Completion

### 1. Check Test Results

```bash
# View test summary
# Look for PASSED/FAILED status in console

# Example successful output:
# tests/e2e/test_session_debug.py::TestSessionDebug::test_01_login_flow_with_cookie_capture PASSED
# tests/e2e/test_session_debug.py::TestSessionDebug::test_02_session_api_verification PASSED
# tests/e2e/test_session_debug.py::TestSessionDebug::test_03_session_persistence_on_navigation PASSED
# tests/e2e/test_session_debug.py::TestSessionDebug::test_04_session_cookie_attributes PASSED
```

### 2. Review Artifacts

**Screenshots:**
```
test-results/screenshots/
├── 01_login_page_loaded_<timestamp>.png
├── 02_credentials_filled_<timestamp>.png
├── 03_after_submit_<timestamp>.png
├── 04_logged_in_before_api_test_<timestamp>.png
├── 05_after_session_api_test_<timestamp>.png
├── 06_session_expired_message_<timestamp>.png (if error occurs)
├── 07_immediately_after_login_<timestamp>.png
├── 08_after_tasks_navigation_<timestamp>.png
├── 09_after_reload_<timestamp>.png
└── 10_cookie_analysis_<timestamp>.png
```

**Network Logs:**
```
test-results/
├── session_debug_network.json
├── session_persistence_network.json
├── session_persistence_console.json
└── network.har
```

**Videos:**
```
test-results/videos/
└── <test-name>-<timestamp>.webm
```

### 3. Analyze Results

Open the JSON files to see detailed network logs:

```powershell
# PowerShell
code test-results/session_debug_network.json

# Or open in browser
start test-results/session_debug_network.json
```

## Interpreting Results

### Success Scenario

All tests pass with output showing:
- ✅ Login returns 200
- ✅ Session cookies set
- ✅ Redirect to /tasks successful
- ✅ Session API returns user data
- ✅ No "session expired" message
- ✅ Navigation maintains session
- ✅ Page reload preserves session

### Failure Scenarios

#### Scenario 1: Login Succeeds, But Session Expires

**Symptoms:**
- Test 1 PASSED (login works)
- Test 2 FAILED (session API fails)
- Test 3 FAILED (redirects to /login)

**Look for:**
- Cookie expiration times in `test_04` output
- Session API response in `session_debug_network.json`
- Redirect chains in HAR file

**Root Cause Likely:**
- Backend session validation issue
- Token parsing problem
- Cookie expiration too short

#### Scenario 2: Cookies Not Set

**Symptoms:**
- Test 1 FAILED
- Warning: "Missing expected cookies"
- Empty cookies in STEP 6 output

**Look for:**
- Login response in network log
- Set-Cookie headers
- CORS errors in console log

**Root Cause Likely:**
- Backend not sending cookies
- Domain mismatch
- SameSite attribute blocking

#### Scenario 3: Redirect Loop

**Symptoms:**
- Test 1 shows: "Still on login page"
- Test 3 FAILED
- Multiple redirects in network log

**Look for:**
- 302 redirect responses
- Location headers
- Session validation logic

**Root Cause Likely:**
- Frontend routing issue
- Session check too aggressive
- Auth state not updated

## Troubleshooting

### Test Hangs or Times Out

```bash
# Increase timeout
pytest tests/e2e/test_session_debug.py -v -s --headed --slowmo=1000 --timeout=300
```

### Can't See What's Happening

```bash
# Run in headed mode with slower animation
pytest tests/e2e/test_session_debug.py -v -s --headed --slowmo=1000
```

### Want to Debug Specific Step

Add breakpoint in test file:

```python
# In test_session_debug.py
def test_01_login_flow_with_cookie_capture(self, page, context, test_credentials):
    # ... existing code ...

    # Add this line where you want to pause
    page.pause()  # Browser will pause here for manual inspection
```

### Need More Logging

Edit `conftest.py` to enable trace recording:

```python
@pytest.fixture
def context(browser: Browser):
    context = browser.new_context(
        viewport={"width": 1280, "height": 720},
        record_video_dir="D:/todo-fullstack/test-results/videos",
        record_har_path="D:/todo-fullstack/test-results/network.har",
        record_trace_dir="D:/todo-fullstack/test-results/traces"  # Add this
    )
    yield context
    context.close()
```

Then view traces:

```bash
playwright show-trace test-results/traces/trace.zip
```

## Root Cause Analysis Template

After running tests, fill in this template:

### Issue Observed
[Describe what's happening - e.g., "Login succeeds but immediately shows session expired"]

### Test Results
- Test 1: [PASSED/FAILED]
- Test 2: [PASSED/FAILED]
- Test 3: [PASSED/FAILED]
- Test 4: [PASSED/FAILED]

### Evidence
1. **Cookies Set:** [YES/NO]
   - Session token: [PRESENT/MISSING]
   - Session data: [PRESENT/MISSING]

2. **Session API Response:** [200/401/other]
   - User data returned: [YES/NO]

3. **Navigation Behavior:** [STAYS ON TASKS/REDIRECTS TO LOGIN]

4. **Console Errors:** [LIST ANY ERRORS]

5. **Network Issues:** [LIST FAILED REQUESTS]

### Root Cause
[Based on evidence above, identify the root cause]

### Recommended Fix
[Suggest the fix location and approach]

## Next Steps After Diagnosis

1. **Document Findings**
   - Save console output
   - Keep screenshots for reference
   - Export network logs

2. **Implement Fix**
   - Frontend: Check `useSession` hook implementation
   - Backend: Verify session creation/validation
   - Cookies: Adjust cookie settings

3. **Verify Fix**
   - Re-run tests
   - All tests should pass
   - No session expired messages

4. **Add Regression Test**
   - Create specific test for the identified issue
   - Add to test suite for future CI runs

## Questions or Issues?

If tests reveal unexpected behavior or you need help interpreting results:

1. Check the detailed README: `tests/e2e/README.md`
2. Review screenshot sequence for visual confirmation
3. Examine network JSON files for request/response details
4. Compare cookie attributes between working and non-working scenarios

---

**Ready to run?** Execute one of the commands above with your test password.
