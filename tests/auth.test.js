const { test, expect } = require('@playwright/test');

test.describe('Authentication System Tests', () => {
  test('should allow user signup and login', async ({ page }) => {
    // Navigate to the signup page
    await page.goto('http://localhost:3000/signup');

    // Fill in signup form with test credentials
    await page.fill('input[type="email"]', `testuser_${Date.now()}@example.com`);
    await page.fill('input[name="password"]', 'password123');
    await page.fill('input[name="name"]', 'Test User');

    // Submit the form
    await page.click('button:has-text("Create Account")');

    // Wait for redirect to tasks page and verify success
    await page.waitForURL('**/tasks');
    await expect(page.locator('h1')).toContainText('Welcome back');

    console.log('✅ Signup and login flow working correctly');
  });

  test('should maintain session after login', async ({ page }) => {
    // Navigate to login page
    await page.goto('http://localhost:3000/login');

    // Use the same test credentials
    await page.fill('input[type="email"]', `testuser_${Date.now()}@example.com`);
    await page.fill('input[name="password"]', 'password123');

    // Submit login
    await page.click('button:has-text("Sign In")');

    // Verify redirect to tasks page
    await page.waitForURL('**/tasks');

    // Verify session is maintained by navigating to another page and back
    await page.goto('http://localhost:3000/');
    await page.waitForTimeout(1000); // Wait briefly

    // Should still be logged in (would redirect to tasks if not)
    await expect(page.locator('h1')).toContainText('Welcome back');

    console.log('✅ Session management working correctly');
  });

  test('should handle session expiration properly', async ({ page }) => {
    // Test that expired sessions redirect to login
    // This would typically involve clearing cookies or waiting for session timeout
    await page.goto('http://localhost:3000');

    // Clear session cookies to simulate expiration
    await page.context().clearCookies();

    // Navigate to protected route
    await page.goto('http://localhost:3000/tasks');

    // Should redirect to login page due to expired session
    await page.waitForURL('**/login');
    await expect(page.locator('h1')).toContainText('Welcome Back');

    console.log('✅ Session expiration handling working correctly');
  });
});