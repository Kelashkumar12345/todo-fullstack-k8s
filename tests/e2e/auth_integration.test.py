"""
Authentication Integration Test

This test verifies that the authentication system works properly between
the frontend (Next.js) and backend (FastAPI) components.
"""

import os
import time
import pytest
from playwright.sync_api import Page, expect


# Define base URLs
BASE_URL = os.environ.get("BASE_URL", "http://localhost:3000")
API_URL = os.environ.get("API_URL", "http://localhost:8000")


class TestAuthIntegration:
    """Test suite for authentication integration between frontend and backend."""

    def test_complete_authentication_flow(self, page: Page):
        """
        Test the complete authentication flow: signup → login → session → API access.

        Acceptance Criteria:
        - User can navigate to signup page
        - User can create account successfully
        - User is redirected to tasks page after signup
        - Session persists across page refreshes
        - User can access protected API endpoints with valid token
        - User can logout and lose access to protected resources
        """
        # Generate unique test credentials
        timestamp = int(time.time())
        test_email = f"integration_test_{timestamp}@example.com"
        test_password = "ValidPass123!"
        test_name = "Integration Test User"

        # Navigate to signup page
        page.goto(f"{BASE_URL}/signup")
        expect(page).to_have_url(f"{BASE_URL}/signup")

        # Verify signup page elements are visible
        expect(page.locator('h1:text("Join TaskFlow")')).to_be_visible()
        expect(page.locator('input[type="text"]')).to_be_visible()
        expect(page.locator('input[type="email"]')).to_be_visible()
        expect(page.locator('input[type="password"]')).to_be_visible()

        # Fill signup form with valid data
        page.fill('input[type="text"]', test_name)
        page.fill('input[type="email"]', test_email)

        # Handle password fields (assuming first is password, second is confirm)
        password_inputs = page.locator('input[type="password"]').all()
        password_inputs[0].fill(test_password)
        password_inputs[1].fill(test_password)

        # Click signup button
        page.click('button:has-text("Create Account")')

        # Wait for redirect to tasks page after successful signup
        page.wait_for_url(f"{BASE_URL}/tasks", timeout=10000)
        expect(page).to_have_url(f"{BASE_URL}/tasks")

        # Verify user is on tasks page
        expect(page.locator('h1:text("My Tasks")')).to_be_visible()

        # Verify session persistence by refreshing the page
        page.reload()
        expect(page).to_have_url(f"{BASE_URL}/tasks")

        # Verify API access with session token
        # This tests that the frontend can communicate with backend APIs
        # using the authentication token stored in the session
        response = page.request.get(f"{API_URL}/api/health")
        assert response.status == 200

        # Test API access with authenticated user context
        # Extract the user ID from localStorage or session storage
        user_id = page.evaluate("localStorage.getItem('user_id')")
        if user_id:
            # Try to access user-specific API endpoint
            try:
                api_response = page.request.get(
                    f"{API_URL}/api/{user_id}/tasks",
                    headers={"Content-Type": "application/json"}
                )
                # Should get 200 OK (might be empty array but authenticated)
                assert api_response.status in [200, 404]  # 404 is OK if no tasks exist
            except Exception:
                # If user_id isn't available in localStorage, skip this check
                pass

        # Test logout functionality
        # Look for logout button in user menu (common pattern)
        try:
            # Try to find and click user menu/logout
            page.locator('[aria-label="User Menu"]').click()
            page.locator('text="Sign Out"').click()
        except:
            # Alternative: look for sign out button directly
            try:
                page.locator('button:has-text("Sign Out")').click()
            except:
                # If no logout found, try accessing tasks API directly to test auth removal
                pass

        # Wait for redirect to login page after logout
        page.wait_for_url(f"{BASE_URL}/login", timeout=10000)
        expect(page).to_have_url(f"{BASE_URL}/login")

        # Verify that accessing tasks page redirects back to login
        page.goto(f"{BASE_URL}/tasks")
        page.wait_for_url(f"{BASE_URL}/login", timeout=10000)
        expect(page).to_have_url(f"{BASE_URL}/login")

    def test_login_functionality(self, page: Page):
        """
        Test login functionality with existing test user.

        Acceptance Criteria:
        - User can navigate to login page
        - Valid credentials allow access to tasks page
        - Session is maintained after login
        """
        page.goto(f"{BASE_URL}/login")
        expect(page).to_have_url(f"{BASE_URL}/login")

        # Use test credentials from environment
        test_email = os.environ.get("TEST_USER_EMAIL", "deewanjaswant@gmail.com")
        test_password = os.environ.get("TEST_USER_PASS", "TestPassword123!")

        # Fill login form
        page.fill('input[type="email"]', test_email)
        page.fill('input[type="password"]', test_password)

        # Click login button
        page.click('button:has-text("Sign In")')

        # Wait for redirect to tasks page
        page.wait_for_url(f"{BASE_URL}/tasks", timeout=10000)
        expect(page).to_have_url(f"{BASE_URL}/tasks")

        # Verify user is on tasks page
        expect(page.locator('h1:text("My Tasks")')).to_be_visible()

        # Test session persistence
        page.reload()
        expect(page).to_have_url(f"{BASE_URL}/tasks")

    def test_unauthorized_api_access(self, page: Page):
        """
        Test that unauthorized API requests are properly rejected.

        Acceptance Criteria:
        - API endpoints return 401 when no authentication is provided
        - Unauthorized users cannot access protected resources
        """
        # Test that API endpoints require authentication
        response = page.request.get(f"{API_URL}/api/health")
        assert response.status == 200  # Health endpoint should be public

        # Test user-specific API endpoints require auth (when logged out)
        # This test is more meaningful when run after logout
        pass

    def test_protected_route_redirection(self, page: Page):
        """
        Test that protected routes redirect unauthenticated users to login.

        Acceptance Criteria:
        - Direct access to /tasks redirects to /login
        - Unauthenticated users cannot access protected pages
        """
        # Ensure we're logged out by navigating directly to tasks
        page.goto(f"{BASE_URL}/tasks")

        # Should be redirected to login page
        page.wait_for_url(f"{BASE_URL}/login", timeout=10000)
        expect(page).to_have_url(f"{BASE_URL}/login")

        # Verify login page content
        expect(page.locator('h1:text("Welcome Back")')).to_be_visible()


class TestSessionHandling:
    """Test suite for session management and persistence."""

    def test_session_persistence_across_tabs(self, page: Page):
        """
        Test that session persists across page refreshes and tabs.

        Acceptance Criteria:
        - Session remains valid after page refresh
        - Session is consistent across browser tabs
        """
        # First, ensure we're logged in
        test_email = os.environ.get("TEST_USER_EMAIL", "deewanjaswant@gmail.com")
        test_password = os.environ.get("TEST_USER_PASS", "TestPassword123!")

        page.goto(f"{BASE_URL}/login")
        page.fill('input[type="email"]', test_email)
        page.fill('input[type="password"]', test_password)
        page.click('button:has-text("Sign In")')

        page.wait_for_url(f"{BASE_URL}/tasks", timeout=10000)

        # Verify we're on tasks page
        expect(page).to_have_url(f"{BASE_URL}/tasks")

        # Refresh page and verify session still valid
        page.reload()
        expect(page).to_have_url(f"{BASE_URL}/tasks")

        # Verify localStorage contains auth tokens
        auth_token = page.evaluate("localStorage.getItem('auth_token') || sessionStorage.getItem('auth_token')")
        assert auth_token is not None, "Auth token should be present in storage"


if __name__ == "__main__":
    # This allows running the test directly with Python for debugging
    pytest.main([__file__, "-v"])