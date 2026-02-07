"""
Pytest configuration and fixtures for E2E tests.
"""
import os
import pytest
from playwright.sync_api import Browser, BrowserContext, Page, Playwright
from typing import Generator


@pytest.fixture(scope="session")
def browser(playwright: Playwright) -> Generator[Browser, None, None]:
    """Launch browser for the test session."""
    browser = playwright.chromium.launch(
        headless=False,
        slow_mo=500  # Slow down actions for debugging
    )
    yield browser
    browser.close()


@pytest.fixture
def context(browser: Browser) -> Generator[BrowserContext, None, None]:
    """Create a new browser context for each test."""
    context = browser.new_context(
        viewport={"width": 1280, "height": 720},
        record_video_dir="D:/todo-fullstack/test-results/videos",
        record_har_path="D:/todo-fullstack/test-results/network.har"
    )
    yield context
    context.close()


@pytest.fixture
def page(context: BrowserContext) -> Generator[Page, None, None]:
    """Create a new page for each test."""
    page = context.new_page()
    yield page
    page.close()


@pytest.fixture
def test_credentials():
    """Provide test user credentials from environment."""
    return {
        "email": os.environ.get("TEST_USER_EMAIL", "deewanjaswant@gmail.com"),
        "password": os.environ.get("TEST_USER_PASS", "TestPassword123!")
    }
