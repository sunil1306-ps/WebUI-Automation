"""
Global pytest fixtures — browser setup, auth state reuse, screenshot on failure.
"""
import os
import pytest
from playwright.sync_api import sync_playwright, Browser, BrowserContext, Page
from utils.config import Config
from pages.login_page import LoginPage

os.makedirs("reports", exist_ok=True)
os.makedirs("screenshots", exist_ok=True)


# ── Browser ──────────────────────────────────────────────────────────────────

@pytest.fixture(scope="session")
def browser_type_launch_args():
    """Override Playwright launch args (headless, slow-mo, etc.)."""
    return {
        "headless": Config.HEADLESS,
        "slow_mo": 100,  # ms between actions — helps with visibility on debug runs
        "args": [
            "--start-maximized",          # Maximize window to fit the laptop screen
            "--disable-infobars",
            "--disable-extensions",
        ],
    }


# ── Auth state reuse (login once per session) ─────────────────────────────────

@pytest.fixture(scope="session")
def auth_state(browser: Browser):
    """
    Log in once, save browser storage state.
    All tests reuse this state to skip repeated logins.
    """
    context: BrowserContext = browser.new_context(
        base_url=Config.BASE_URL,
        no_viewport=True,   # Let the OS window size determine the viewport (maximized)
    )
    page: Page = context.new_page()
    page.goto(Config.BASE_URL)

    login = LoginPage(page)
    login.login()

    # After login — enter LANforge IP and connect to load devices
    login.connect_to_lanforge()

    # Save cookies + localStorage
    state_path = "auth_state.json"
    context.storage_state(path=state_path)
    context.close()
    yield state_path



@pytest.fixture(scope="function")
def page(browser: Browser, auth_state: str):
    """
    Provide a fresh page per test, pre-authenticated using session auth state.
    Navigates to BASE_URL and reconnects to LANforge so devices are loaded.
    NOTE: storage_state only saves cookies/localStorage — UI device connection
          state is in-memory and must be re-established on every new page.
    """
    context: BrowserContext = browser.new_context(
        base_url=Config.BASE_URL,
        storage_state=auth_state,
        no_viewport=True,   # Let the OS window size determine the viewport (maximized)
    )
    context.set_default_timeout(Config.DEFAULT_TIMEOUT)
    page: Page = context.new_page()

    # Navigate and reconnect to LANforge to load devices
    page.goto(Config.BASE_URL)
    login = LoginPage(page)
    login.connect_to_lanforge()

    yield page

    context.close()


@pytest.fixture(scope="function")
def fresh_page(browser: Browser):
    """
    Provide a fresh unauthenticated page — used for login tests that need
    to see the actual login form (not the pre-authenticated session).
    """
    context: BrowserContext = browser.new_context(
        base_url=Config.BASE_URL,
        no_viewport=True,   # Let the OS window size determine the viewport (maximized)
    )
    context.set_default_timeout(Config.DEFAULT_TIMEOUT)
    page: Page = context.new_page()

    yield page

    context.close()


# ── Screenshot on failure ─────────────────────────────────────────────────────

@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()

    if report.when == "call" and report.failed:
        page = item.funcargs.get("page")
        if page:
            test_name = item.name.replace(" ", "_").replace("/", "_")
            screenshot_path = f"screenshots/{test_name}.png"
            try:
                page.screenshot(path=screenshot_path, full_page=True)
                print(f"\n[SCREENSHOT] Saved: {screenshot_path}")
            except Exception as e:
                print(f"\n[WARNING] Could not capture screenshot: {e}")
