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


# ── Test Report Enhancements (Screenshots, PDF links, and Logs in report.html) ─

@pytest.fixture(autouse=True)
def attach_report_extras(request):
    """Autouse fixture to populate pytest-html extras for every throughput test."""
    yield
    # Teardown phase: After test function finishes execution
    page = request.node.funcargs.get("page") if hasattr(request.node, "funcargs") else None
    pdf_path = getattr(request.node, "_pdf_report_path", None) or (getattr(page, "_pdf_report_path", None) if page else None)
    test_logs = getattr(request.node, "_test_logs", None) or (getattr(page, "_test_logs", None) if page else None)

    if not test_logs and page:
        cli_logs = getattr(page, "_cli_logs", [])
        if cli_logs:
            test_logs = "\n".join(cli_logs)

    if "extras" in request.fixturenames:
        try:
            extras_item = request.getfixturevalue("extras")
            import os
            from pytest_html import extras

            if pdf_path:
                rel_pdf = os.path.relpath(pdf_path, start="reports").replace("\\", "/")
                extras_item.append(extras.url(rel_pdf, name="PDF Throughput Report"))
                extras_item.append(extras.html(
                    f"<div style='margin:10px 0;padding:10px;background:#eef6ff;border:1px solid #b6d4fe;border-radius:4px;'>"
                    f"<b>📄 PDF Report: </b><a href='{rel_pdf}' target='_blank' style='font-weight:bold;color:#0d6efd;font-size:14px;'>Open {os.path.basename(pdf_path)}</a>"
                    f"</div>"
                ))

            if test_logs:
                extras_item.append(extras.text(test_logs, name="Test Execution Logs"))
                extras_item.append(extras.html(
                    f"<details open style='margin:10px 0;border:1px solid #333;padding:8px;border-radius:4px;background:#1e1e1e;color:#dcdcdc;'>"
                    f"<summary style='cursor:pointer;font-weight:bold;color:#4da6ff;'>📋 View Test Execution & WebUI Logs</summary>"
                    f"<pre style='white-space:pre-wrap;word-break:break-word;font-size:12px;margin-top:8px;max-height:400px;overflow-y:auto;background:#121212;padding:10px;border-radius:4px;'>{test_logs}</pre>"
                    f"</details>"
                ))
            print(f"[PASS] Successfully attached PDF report & logs to pytest-html report.")
        except Exception as e:
            print(f"[WARNING] Fixture extras attachment error: {e}")


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()

    if report.when == "call":
        page = item.funcargs.get("page")
        if page:
            extra = getattr(report, "extra", [])
            from pytest_html import extras

            # Screenshot on Failure
            if report.failed:
                test_name = item.name.replace(" ", "_").replace("/", "_")
                screenshot_path = f"screenshots/{test_name}.png"
                try:
                    page.screenshot(path=screenshot_path, full_page=True)
                    print(f"\n[SCREENSHOT] Saved: {screenshot_path}")
                    extra.append(extras.image(screenshot_path))
                except Exception as e:
                    print(f"\n[WARNING] Could not capture screenshot: {e}")

            pdf_path = getattr(item, "_pdf_report_path", None) or getattr(page, "_pdf_report_path", None)
            if pdf_path:
                try:
                    rel_pdf = os.path.relpath(pdf_path, start="reports").replace("\\", "/")
                    extra.append(extras.url(rel_pdf, name="PDF Throughput Report"))
                    extra.append(extras.html(
                        f"<div style='margin-top:8px;margin-bottom:8px;padding:8px;background:#eef6ff;border:1px solid #b6d4fe;border-radius:4px;'>"
                        f"<b>📄 PDF Report: </b> <a href='{rel_pdf}' target='_blank' style='font-weight:bold;color:#0d6efd;'>Open {os.path.basename(pdf_path)}</a>"
                        f"</div>"
                    ))
                except Exception as e:
                    print(f"[WARNING] Could not attach PDF link to report.extra: {e}")

            test_logs = getattr(item, "_test_logs", None) or getattr(page, "_test_logs", None)
            if not test_logs:
                cli_logs = getattr(page, "_cli_logs", [])
                if cli_logs:
                    test_logs = "\n".join(cli_logs)

            if test_logs:
                try:
                    extra.append(extras.text(test_logs, name="Test Execution Logs"))
                    extra.append(extras.html(
                        f"<details open style='margin-top:8px;border:1px solid #ccc;padding:6px;border-radius:4px;background:#1e1e1e;color:#dcdcdc;'>"
                        f"<summary style='cursor:pointer;font-weight:bold;color:#4da6ff;'>📋 View Test Execution & WebUI Logs</summary>"
                        f"<pre style='white-space:pre-wrap;word-break:break-word;font-size:12px;margin-top:8px;max-height:350px;overflow-y:auto;'>{test_logs}</pre>"
                        f"</details>"
                    ))
                except Exception as e:
                    print(f"[WARNING] Could not attach test logs to report.extra: {e}")

            report.extra = extra
