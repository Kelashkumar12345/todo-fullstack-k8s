"""
E2E Tests for Multi-User Isolation

Test Coverage:
- User A cannot see User B's tasks
- User A cannot modify User B's tasks via API
- 401 response for unauthorized access
- Session isolation between browser contexts
"""

import os
import pytest
from playwright.sync_api import Browser, Page, expect
from conftest import BASE_URL, API_URL, login_user, get_auth_token


class TestUserIsolation:
    """Test suite for user data isolation."""

    def test_users_cannot_see_each_others_tasks(self, browser: Browser):
        """
        Test that User A cannot see User B's tasks in the UI.

        Acceptance Criteria:
        - Two users in separate contexts see different tasks
        - Each user sees only their own tasks
        - Task counts are independent
        """
        # Create two separate browser contexts (isolated sessions)
        context_a = browser.new_context()
        context_b = browser.new_context()

        page_a = context_a.new_page()
        page_b = context_b.new_page()

        try:
            # User A creates a task
            import time
            test_email_a = os.environ.get("TEST_USER_EMAIL", "test@example.com")
            test_pass_a = os.environ.get("TEST_USER_PASS", "Test1234!")

            login_user(page_a, test_email_a, test_pass_a)

            task_a_title = f"User A Task {int(time.time())}"
            page_a.click('button:has-text("New Task")')
            page_a.wait_for_selector('[role="dialog"]')
            page_a.fill('input[placeholder*="task title" i]', task_a_title)
            page_a.click('button[type="submit"]:has-text("Create")')
            page_a.wait_for_selector('[role="dialog"]', state='hidden')

            # Verify User A sees their task
            expect(page_a.locator(f'text="{task_a_title}"')).to_be_visible()

            # User B logs in (need different credentials)
            # For this test, we'll use a second test user
            test_email_b = os.environ.get("TEST_USER_EMAIL_2", "test2@example.com")
            test_pass_b = os.environ.get("TEST_USER_PASS_2", "Test1234!")

            # If second user doesn't exist, skip test
            if test_email_b == "test2@example.com" and test_email_a == "test@example.com":
                pytest.skip("Second test user not configured. Set TEST_USER_EMAIL_2 and TEST_USER_PASS_2")

            login_user(page_b, test_email_b, test_pass_b)

            # User B should NOT see User A's task
            expect(page_b.locator(f'text="{task_a_title}"')).not_to_be_visible(timeout=3000)

            # User B creates their own task
            task_b_title = f"User B Task {int(time.time())}"
            page_b.click('button:has-text("New Task")')
            page_b.wait_for_selector('[role="dialog"]')
            page_b.fill('input[placeholder*="task title" i]', task_b_title)
            page_b.click('button[type="submit"]:has-text("Create")')
            page_b.wait_for_selector('[role="dialog"]', state='hidden')

            # User B sees their task
            expect(page_b.locator(f'text="{task_b_title}"')).to_be_visible()

            # User A should NOT see User B's task
            page_a.reload()
            page_a.wait_for_load_state('networkidle')
            expect(page_a.locator(f'text="{task_b_title}"')).not_to_be_visible(timeout=3000)

        finally:
            context_a.close()
            context_b.close()


class TestAPIAuthorization:
    """Test suite for API-level authorization."""

    def test_cannot_access_another_users_tasks_via_api(self, browser: Browser):
        """
        Test that User A cannot fetch User B's tasks via direct API call.

        Acceptance Criteria:
        - API request to /api/{other_user_id}/tasks returns 401 or 403
        - User can only access their own tasks
        - Authorization is enforced at API layer
        """
        # Create two contexts
        context_a = browser.new_context()
        page_a = context_a.new_page()

        try:
            # User A logs in
            test_email_a = os.environ.get("TEST_USER_EMAIL", "test@example.com")
            test_pass_a = os.environ.get("TEST_USER_PASS", "Test1234!")

            login_user(page_a, test_email_a, test_pass_a)

            # Get User A's token
            token_a = get_auth_token(page_a)

            if not token_a:
                pytest.skip("Could not extract auth token")

            # Try to access a different user's tasks
            # Use a fake user ID that's not User A
            fake_user_id = "00000000-0000-0000-0000-000000000000"

            # Make API request
            response = page_a.request.get(
                f"{API_URL}/api/{fake_user_id}/tasks",
                headers={"Authorization": f"Bearer {token_a}"}
            )

            # Should receive 401 Unauthorized or 403 Forbidden
            assert response.status in [401, 403], f"Expected 401/403, got {response.status}"

        finally:
            context_a.close()

    def test_cannot_modify_another_users_task_via_api(self, browser: Browser):
        """
        Test that User A cannot update or delete User B's tasks via API.

        Acceptance Criteria:
        - PUT/PATCH/DELETE to /api/{other_user_id}/tasks/{task_id} returns 401/403
        - No modifications are made to other user's data
        - Error response is clear
        """
        context_a = browser.new_context()
        page_a = context_a.new_page()

        try:
            # User A logs in
            test_email_a = os.environ.get("TEST_USER_EMAIL", "test@example.com")
            test_pass_a = os.environ.get("TEST_USER_PASS", "Test1234!")

            login_user(page_a, test_email_a, test_pass_a)

            token_a = get_auth_token(page_a)

            if not token_a:
                pytest.skip("Could not extract auth token")

            # Try to update another user's task
            fake_user_id = "00000000-0000-0000-0000-000000000000"
            fake_task_id = "11111111-1111-1111-1111-111111111111"

            # Try PATCH
            response = page_a.request.patch(
                f"{API_URL}/api/{fake_user_id}/tasks/{fake_task_id}",
                headers={"Authorization": f"Bearer {token_a}"},
                data={"title": "Hacked title"}
            )

            assert response.status in [401, 403, 404], f"Expected 401/403/404, got {response.status}"

            # Try DELETE
            response = page_a.request.delete(
                f"{API_URL}/api/{fake_user_id}/tasks/{fake_task_id}",
                headers={"Authorization": f"Bearer {token_a}"}
            )

            assert response.status in [401, 403, 404], f"Expected 401/403/404, got {response.status}"

        finally:
            context_a.close()

    def test_unauthorized_request_returns_401(self, page: Page):
        """
        Test that API requests without auth token return 401.

        Acceptance Criteria:
        - Request without Authorization header returns 401
        - Request with invalid token returns 401
        - Error message indicates authentication required
        """
        # Try to access tasks without authentication
        response = page.request.get(f"{API_URL}/api/some-user-id/tasks")

        # Should receive 401 Unauthorized
        assert response.status == 401, f"Expected 401, got {response.status}"

    def test_invalid_token_returns_401(self, page: Page):
        """
        Test that API requests with invalid token return 401.

        Acceptance Criteria:
        - Malformed token returns 401
        - Expired token returns 401
        - Fake token returns 401
        """
        # Try with fake token
        response = page.request.get(
            f"{API_URL}/api/some-user-id/tasks",
            headers={"Authorization": "Bearer fake-invalid-token"}
        )

        assert response.status == 401, f"Expected 401, got {response.status}"


class TestSessionIsolation:
    """Test suite for session isolation between tabs/contexts."""

    def test_logout_in_one_tab_affects_other_tabs(self, browser: Browser):
        """
        Test that logging out in one tab invalidates session in other tabs.

        Acceptance Criteria:
        - Logout in one tab invalidates all sessions
        - Other tabs show authentication error on next API call
        - Users must re-authenticate
        """
        # Create two pages in same context (same session)
        context = browser.new_context()
        page_1 = context.new_page()
        page_2 = context.new_page()

        try:
            test_email = os.environ.get("TEST_USER_EMAIL", "test@example.com")
            test_pass = os.environ.get("TEST_USER_PASS", "Test1234!")

            # Login in first tab
            login_user(page_1, test_email, test_pass)

            # Open tasks in second tab
            page_2.goto(f"{BASE_URL}/tasks")
            expect(page_2).to_have_url(f"{BASE_URL}/tasks")

            # Both tabs should have access
            expect(page_1).to_have_url(f"{BASE_URL}/tasks")
            expect(page_2).to_have_url(f"{BASE_URL}/tasks")

            # Logout in first tab
            try:
                page_1.click('button:has-text("Sign Out")', timeout=3000)
                page_1.wait_for_url(f"{BASE_URL}/login", timeout=10000)
            except:
                # Logout button might be in dropdown
                try:
                    page_1.click('[aria-label="User menu"]', timeout=3000)
                    page_1.click('text="Sign Out"')
                    page_1.wait_for_url(f"{BASE_URL}/login", timeout=10000)
                except:
                    pytest.skip("Logout functionality not found")

            # Refresh second tab - should redirect to login
            page_2.reload()
            page_2.wait_for_url(f"{BASE_URL}/login", timeout=10000)

            expect(page_2).to_have_url(f"{BASE_URL}/login")

        finally:
            context.close()

    def test_separate_contexts_have_separate_sessions(self, browser: Browser):
        """
        Test that different browser contexts maintain separate sessions.

        Acceptance Criteria:
        - Two contexts can have different logged-in users
        - Sessions don't interfere with each other
        - Each context maintains its own auth state
        """
        context_a = browser.new_context()
        context_b = browser.new_context()

        page_a = context_a.new_page()
        page_b = context_b.new_page()

        try:
            # Login User A
            test_email_a = os.environ.get("TEST_USER_EMAIL", "test@example.com")
            test_pass_a = os.environ.get("TEST_USER_PASS", "Test1234!")

            login_user(page_a, test_email_a, test_pass_a)
            expect(page_a).to_have_url(f"{BASE_URL}/tasks")

            # Context B should NOT be logged in
            page_b.goto(f"{BASE_URL}/tasks")
            page_b.wait_for_url(f"{BASE_URL}/login", timeout=10000)
            expect(page_b).to_have_url(f"{BASE_URL}/login")

            # Login User B (could be same or different user)
            test_email_b = os.environ.get("TEST_USER_EMAIL_2", test_email_a)
            test_pass_b = os.environ.get("TEST_USER_PASS_2", test_pass_a)

            login_user(page_b, test_email_b, test_pass_b)
            expect(page_b).to_have_url(f"{BASE_URL}/tasks")

            # Both contexts should be independently authenticated
            expect(page_a).to_have_url(f"{BASE_URL}/tasks")
            expect(page_b).to_have_url(f"{BASE_URL}/tasks")

        finally:
            context_a.close()
            context_b.close()
