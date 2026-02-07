"""
Session Debugging Test Suite
============================

Tests the complete login flow and session persistence to diagnose
the "session expired, please login again" issue.

Test scenarios:
1. Login flow with cookie capture
2. Session cookie verification
3. Session API validation
4. Page navigation with session persistence
5. Network request analysis
"""
import json
import time
from typing import Dict, Any
from playwright.sync_api import Page, BrowserContext, expect, Response


class TestSessionDebug:
    """Comprehensive session debugging test suite."""

    def setup_method(self):
        """Setup before each test."""
        self.network_log = []
        self.console_log = []

    def log_network_request(self, response: Response):
        """Log network requests for debugging."""
        try:
            request = response.request
            log_entry = {
                "method": request.method,
                "url": request.url,
                "status": response.status,
                "headers": dict(response.headers),
            }

            # Try to capture response body for auth endpoints
            if "/api/auth/" in request.url:
                try:
                    log_entry["response_body"] = response.json()
                except:
                    log_entry["response_body"] = response.text()[:500]

            self.network_log.append(log_entry)
            print(f"\n[NETWORK] {request.method} {request.url} -> {response.status}")
        except Exception as e:
            print(f"[NETWORK ERROR] {str(e)}")

    def log_console_message(self, msg):
        """Log console messages from browser."""
        try:
            log_entry = {
                "type": msg.type,
                "text": msg.text,
                "location": msg.location
            }
            self.console_log.append(log_entry)
            print(f"\n[CONSOLE {msg.type.upper()}] {msg.text}")
        except Exception as e:
            print(f"[CONSOLE ERROR] {str(e)}")

    def get_all_cookies(self, context: BrowserContext) -> Dict[str, Any]:
        """Extract all cookies from browser context."""
        cookies = context.cookies()
        cookie_dict = {}
        for cookie in cookies:
            cookie_dict[cookie['name']] = {
                'value': cookie['value'],
                'domain': cookie['domain'],
                'path': cookie['path'],
                'secure': cookie.get('secure', False),
                'httpOnly': cookie.get('httpOnly', False),
                'sameSite': cookie.get('sameSite', 'None')
            }
        return cookie_dict

    def take_screenshot(self, page: Page, name: str):
        """Take a screenshot with timestamp."""
        timestamp = int(time.time())
        path = f"D:/todo-fullstack/test-results/screenshots/{name}_{timestamp}.png"
        page.screenshot(path=path, full_page=True)
        print(f"\n[SCREENSHOT] Saved to {path}")
        return path

    def test_01_login_flow_with_cookie_capture(
        self,
        page: Page,
        context: BrowserContext,
        test_credentials: Dict[str, str]
    ):
        """
        Test complete login flow and capture all cookies.

        Acceptance Criteria:
        - Login form loads correctly
        - Credentials can be submitted
        - Login response returns 200
        - Session cookies are set
        - User is redirected (or stays on expected page)
        """
        print("\n" + "="*80)
        print("TEST 1: LOGIN FLOW WITH COOKIE CAPTURE")
        print("="*80)

        # Setup network logging
        page.on("response", self.log_network_request)
        page.on("console", self.log_console_message)

        # Step 1: Navigate to login page
        print("\n[STEP 1] Navigating to login page...")
        page.goto("http://localhost:3000/login", wait_until="networkidle")
        self.take_screenshot(page, "01_login_page_loaded")

        # Verify login page loaded
        expect(page).to_have_url("http://localhost:3000/login")
        print("[SUCCESS] Login page loaded")

        # Step 2: Check for email and password inputs
        print("\n[STEP 2] Locating form inputs...")
        email_input = page.locator('input[type="email"], input[name="email"], input[placeholder*="email" i]').first
        password_input = page.locator('input[type="password"], input[name="password"], input[placeholder*="password" i]').first

        expect(email_input).to_be_visible(timeout=5000)
        expect(password_input).to_be_visible(timeout=5000)
        print("[SUCCESS] Form inputs found")

        # Step 3: Capture cookies before login
        print("\n[STEP 3] Cookies BEFORE login:")
        cookies_before = self.get_all_cookies(context)
        print(json.dumps(cookies_before, indent=2))

        # Step 4: Fill in credentials
        print(f"\n[STEP 4] Filling credentials for {test_credentials['email']}...")
        email_input.fill(test_credentials['email'])
        password_input.fill(test_credentials['password'])
        self.take_screenshot(page, "02_credentials_filled")
        print("[SUCCESS] Credentials filled")

        # Step 5: Submit login form
        print("\n[STEP 5] Submitting login form...")
        submit_button = page.locator('button[type="submit"], button:has-text("Sign in"), button:has-text("Login")').first
        expect(submit_button).to_be_visible(timeout=5000)

        # Wait for navigation or response after clicking submit
        with page.expect_response(lambda response: "/api/auth/sign-in" in response.url) as response_info:
            submit_button.click()

        login_response = response_info.value
        print(f"[LOGIN RESPONSE] Status: {login_response.status}")

        try:
            response_body = login_response.json()
            print(f"[LOGIN RESPONSE] Body: {json.dumps(response_body, indent=2)}")
        except:
            response_text = login_response.text()
            print(f"[LOGIN RESPONSE] Text: {response_text[:500]}")

        # Wait for any navigation or state changes
        page.wait_for_timeout(2000)
        self.take_screenshot(page, "03_after_submit")

        # Step 6: Capture cookies after login
        print("\n[STEP 6] Cookies AFTER login:")
        cookies_after = self.get_all_cookies(context)
        print(json.dumps(cookies_after, indent=2))

        # Step 7: Verify session cookies exist
        print("\n[STEP 7] Verifying session cookies...")
        session_cookies = {
            k: v for k, v in cookies_after.items()
            if 'session' in k.lower() or 'auth' in k.lower()
        }

        print(f"[SESSION COOKIES] Found {len(session_cookies)} session-related cookies:")
        print(json.dumps(session_cookies, indent=2))

        # Check for Better Auth cookies
        expected_cookies = ['better-auth.session_token', 'better-auth.session_data']
        missing_cookies = [c for c in expected_cookies if c not in cookies_after]

        if missing_cookies:
            print(f"\n[WARNING] Missing expected cookies: {missing_cookies}")
        else:
            print(f"\n[SUCCESS] All expected cookies present: {expected_cookies}")

        # Step 8: Check current URL
        current_url = page.url
        print(f"\n[STEP 8] Current URL after login: {current_url}")

        if "/login" in current_url:
            print("[WARNING] Still on login page - possible redirect loop!")
        elif "/tasks" in current_url:
            print("[SUCCESS] Redirected to tasks page")
        else:
            print(f"[INFO] Redirected to unexpected page: {current_url}")

        # Step 9: Save network log
        print("\n[STEP 9] Network log summary:")
        auth_requests = [r for r in self.network_log if '/api/auth/' in r['url']]
        print(f"Found {len(auth_requests)} auth-related requests:")
        for req in auth_requests:
            print(f"  - {req['method']} {req['url']} -> {req['status']}")

        # Save full logs to file
        with open("D:/todo-fullstack/test-results/session_debug_network.json", "w") as f:
            json.dump(self.network_log, f, indent=2)
        print("[SUCCESS] Network log saved to test-results/session_debug_network.json")

        # Assertions
        assert login_response.status in [200, 302], f"Expected 200 or 302, got {login_response.status}"
        assert len(session_cookies) > 0, "No session cookies found after login"

    def test_02_session_api_verification(
        self,
        page: Page,
        context: BrowserContext,
        test_credentials: Dict[str, str]
    ):
        """
        Test session API endpoint after login.

        Acceptance Criteria:
        - GET /api/auth/get-session returns 200
        - Response contains valid user data
        - Session is recognized by backend
        """
        print("\n" + "="*80)
        print("TEST 2: SESSION API VERIFICATION")
        print("="*80)

        # Setup logging
        page.on("response", self.log_network_request)
        page.on("console", self.log_console_message)

        # Step 1: Login first
        print("\n[STEP 1] Logging in...")
        page.goto("http://localhost:3000/login", wait_until="networkidle")

        email_input = page.locator('input[type="email"], input[name="email"]').first
        password_input = page.locator('input[type="password"], input[name="password"]').first
        submit_button = page.locator('button[type="submit"]').first

        email_input.fill(test_credentials['email'])
        password_input.fill(test_credentials['password'])
        submit_button.click()

        page.wait_for_timeout(2000)
        self.take_screenshot(page, "04_logged_in_before_api_test")

        # Step 2: Test session API directly
        print("\n[STEP 2] Testing GET /api/auth/get-session...")

        # Navigate to a page that might call the session API
        page.goto("http://localhost:3000/tasks", wait_until="networkidle")
        page.wait_for_timeout(1000)

        # Step 3: Make direct API call using page.request
        print("\n[STEP 3] Making direct session API call...")
        try:
            session_response = page.request.get("http://localhost:3000/api/auth/get-session")
            print(f"[SESSION API] Status: {session_response.status}")

            if session_response.ok:
                session_data = session_response.json()
                print(f"[SESSION API] Response: {json.dumps(session_data, indent=2)}")

                # Check if user data exists
                if session_data and 'user' in session_data:
                    print(f"[SUCCESS] Session valid - User: {session_data['user'].get('email', 'unknown')}")
                else:
                    print(f"[WARNING] Session response missing user data")
            else:
                response_text = session_response.text()
                print(f"[ERROR] Session API failed: {response_text[:500]}")

        except Exception as e:
            print(f"[ERROR] Session API call failed: {str(e)}")

        self.take_screenshot(page, "05_after_session_api_test")

        # Step 4: Check cookies again
        print("\n[STEP 4] Cookies after session API call:")
        cookies = self.get_all_cookies(context)
        session_cookies = {k: v for k, v in cookies.items() if 'session' in k.lower() or 'auth' in k.lower()}
        print(json.dumps(session_cookies, indent=2))

        # Step 5: Check current page state
        current_url = page.url
        print(f"\n[STEP 5] Current URL: {current_url}")

        # Look for session expired message
        session_expired_text = page.locator('text=/session expired/i, text=/please login again/i')
        if session_expired_text.is_visible():
            print("[WARNING] 'Session expired' message found on page!")
            self.take_screenshot(page, "06_session_expired_message")
        else:
            print("[SUCCESS] No 'session expired' message visible")

    def test_03_session_persistence_on_navigation(
        self,
        page: Page,
        context: BrowserContext,
        test_credentials: Dict[str, str]
    ):
        """
        Test if session persists when navigating to /tasks.

        Acceptance Criteria:
        - After login, can navigate to /tasks
        - Session remains valid on /tasks page
        - No redirect back to /login
        - Page content loads correctly
        """
        print("\n" + "="*80)
        print("TEST 3: SESSION PERSISTENCE ON NAVIGATION")
        print("="*80)

        # Setup logging
        page.on("response", self.log_network_request)
        page.on("console", self.log_console_message)

        # Step 1: Login
        print("\n[STEP 1] Logging in...")
        page.goto("http://localhost:3000/login", wait_until="networkidle")

        email_input = page.locator('input[type="email"], input[name="email"]').first
        password_input = page.locator('input[type="password"], input[name="password"]').first
        submit_button = page.locator('button[type="submit"]').first

        email_input.fill(test_credentials['email'])
        password_input.fill(test_credentials['password'])
        submit_button.click()

        page.wait_for_timeout(2000)

        # Step 2: Record URL after login
        url_after_login = page.url
        print(f"\n[STEP 2] URL immediately after login: {url_after_login}")
        self.take_screenshot(page, "07_immediately_after_login")

        # Step 3: Navigate to /tasks explicitly
        print("\n[STEP 3] Navigating to /tasks...")
        page.goto("http://localhost:3000/tasks", wait_until="networkidle")
        page.wait_for_timeout(2000)

        url_after_navigation = page.url
        print(f"[STEP 3] URL after navigating to /tasks: {url_after_navigation}")
        self.take_screenshot(page, "08_after_tasks_navigation")

        # Step 4: Check if redirected back to login
        if "/login" in url_after_navigation:
            print("[FAILURE] Redirected back to login page!")

            # Look for error messages
            error_message = page.locator('text=/session expired/i, text=/please login again/i, text=/unauthorized/i')
            if error_message.is_visible():
                print(f"[ERROR MESSAGE] {error_message.first.text_content()}")
        else:
            print("[SUCCESS] Stayed on tasks page")

        # Step 5: Reload page and check session persistence
        print("\n[STEP 5] Reloading page to test session persistence...")
        page.reload(wait_until="networkidle")
        page.wait_for_timeout(2000)

        url_after_reload = page.url
        print(f"[STEP 5] URL after reload: {url_after_reload}")
        self.take_screenshot(page, "09_after_reload")

        if "/login" in url_after_reload:
            print("[FAILURE] Redirected to login after reload!")
        else:
            print("[SUCCESS] Session persisted after reload")

        # Step 6: Check final cookies
        print("\n[STEP 6] Final cookies:")
        cookies = self.get_all_cookies(context)
        session_cookies = {k: v for k, v in cookies.items() if 'session' in k.lower() or 'auth' in k.lower()}
        print(json.dumps(session_cookies, indent=2))

        # Step 7: Network log analysis
        print("\n[STEP 7] Auth-related network requests during test:")
        auth_requests = [r for r in self.network_log if '/api/auth/' in r['url']]
        for req in auth_requests:
            print(f"  - {req['method']} {req['url']} -> {req['status']}")

        # Save logs
        with open("D:/todo-fullstack/test-results/session_persistence_network.json", "w") as f:
            json.dump(self.network_log, f, indent=2)

        with open("D:/todo-fullstack/test-results/session_persistence_console.json", "w") as f:
            json.dump(self.console_log, f, indent=2)

        print("[SUCCESS] Logs saved to test-results/")

        # Assertions
        assert "/login" not in url_after_navigation, "Should not redirect to login after successful login"
        assert len(session_cookies) > 0, "Session cookies should persist"

    def test_04_session_cookie_attributes(
        self,
        page: Page,
        context: BrowserContext,
        test_credentials: Dict[str, str]
    ):
        """
        Verify session cookie attributes are set correctly.

        Acceptance Criteria:
        - Cookies have correct domain
        - Cookies have appropriate SameSite attribute
        - Cookies have correct httpOnly setting
        - Cookies have appropriate secure flag
        """
        print("\n" + "="*80)
        print("TEST 4: SESSION COOKIE ATTRIBUTES")
        print("="*80)

        # Step 1: Login
        print("\n[STEP 1] Logging in...")
        page.goto("http://localhost:3000/login", wait_until="networkidle")

        email_input = page.locator('input[type="email"], input[name="email"]').first
        password_input = page.locator('input[type="password"], input[name="password"]').first
        submit_button = page.locator('button[type="submit"]').first

        email_input.fill(test_credentials['email'])
        password_input.fill(test_credentials['password'])
        submit_button.click()

        page.wait_for_timeout(2000)

        # Step 2: Analyze cookie attributes
        print("\n[STEP 2] Analyzing cookie attributes...")
        cookies = context.cookies()

        for cookie in cookies:
            if 'session' in cookie['name'].lower() or 'auth' in cookie['name'].lower():
                print(f"\n[COOKIE] {cookie['name']}")
                print(f"  Domain: {cookie.get('domain', 'not set')}")
                print(f"  Path: {cookie.get('path', '/')}")
                print(f"  Secure: {cookie.get('secure', False)}")
                print(f"  HttpOnly: {cookie.get('httpOnly', False)}")
                print(f"  SameSite: {cookie.get('sameSite', 'None')}")
                print(f"  Value length: {len(cookie.get('value', ''))} chars")

                # Warnings for potential issues
                if not cookie.get('httpOnly'):
                    print(f"  [WARNING] Cookie is not HttpOnly - vulnerable to XSS")

                if cookie.get('sameSite') == 'None' and not cookie.get('secure'):
                    print(f"  [WARNING] SameSite=None requires Secure flag in production")

                if 'localhost' not in cookie.get('domain', '') and not cookie.get('secure'):
                    print(f"  [WARNING] Cookie should be Secure for non-localhost domains")

        self.take_screenshot(page, "10_cookie_analysis")
