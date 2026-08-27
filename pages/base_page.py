"""
Base Page Object — all page classes inherit from this.
Provides common helpers: navigation, waits, screenshots, assertions.
"""
from playwright.sync_api import Page, expect


class BasePage:
    def __init__(self, page: Page):
        self.page = page

    def log(self, msg: str):
        """Print log message to terminal stdout and append to page._cli_logs."""
        print(msg)
        if not hasattr(self.page, "_cli_logs"):
            self.page._cli_logs = []
        self.page._cli_logs.append(str(msg))

    def navigate(self, path: str = ""):
        """Navigate to a path relative to BASE_URL."""
        from utils.config import Config
        url = f"{Config.BASE_URL}/{path}".rstrip("/")
        self.page.goto(url)
        self.page.wait_for_load_state("networkidle")

    def wait_for_element(self, selector: str, timeout: int = 30000):
        """Wait for an element to be visible."""
        return self.page.wait_for_selector(selector, state="visible", timeout=timeout)

    def click(self, selector: str):
        """Click an element after waiting for it."""
        self.wait_for_element(selector)
        self.page.locator(selector).click()

    def fill(self, selector: str, value: str):
        """Clear and fill a text input."""
        self.wait_for_element(selector)
        self.page.locator(selector).fill(value)

    def get_text(self, selector: str) -> str:
        """Return inner text of an element."""
        return self.page.locator(selector).inner_text()

    def is_visible(self, selector: str) -> bool:
        """Return True if the element is visible on page."""
        return self.page.locator(selector).is_visible()

    def take_screenshot(self, name: str):
        """Save a screenshot to the screenshots folder."""
        import os
        os.makedirs("screenshots", exist_ok=True)
        self.page.screenshot(path=f"screenshots/{name}.png", full_page=True)

    def assert_url_contains(self, fragment: str):
        """Assert current URL contains the given fragment."""
        expect(self.page).to_have_url(f"**{fragment}**")

    def assert_visible(self, selector: str, message: str = ""):
        """Assert an element is visible."""
        expect(self.page.locator(selector)).to_be_visible(
            timeout=30000
        )

    def assert_text(self, selector: str, expected: str):
        """Assert element contains expected text."""
        expect(self.page.locator(selector)).to_contain_text(expected)

    def select_dropdown(self, selector: str, value: str):
        """Select an option from a dropdown."""
        self.page.locator(selector).select_option(value)

    def wait_for_toast(self, message: str = "", timeout: int = 15000):
        """Wait for a toast/notification to appear."""
        # Adjust selector to match your actual toast component
        toast = self.page.locator(".toast, .alert, .notification, [class*='toast'], [class*='alert']")
        toast.wait_for(state="visible", timeout=timeout)
        if message:
            expect(toast).to_contain_text(message)
        return toast

    def wait_for_spinner_to_disappear(self, timeout: int = 60000):
        """Wait until loading spinners are gone."""
        spinner = self.page.locator(".spinner, .loading, [class*='spinner'], [class*='loading']")
        try:
            spinner.wait_for(state="hidden", timeout=timeout)
        except Exception:
            pass  # No spinner present — that's fine

    def close_all_non_running_tabs(self):
        """
        Scans all open test instance tabs (`button.tabsbutton`) on the page.
        If a tab is not currently running (i.e. has a checkmark icon or is not actively spinning),
        closes and removes it by clicking its close icon (`i.close_tab_button`).
        """
        self.log("[INFO] Scanning for leftover non-running test instance tabs to clean up...")
        
        # Setup dialog listener to auto-accept tab deletion confirm alert
        handler = lambda dialog: dialog.accept()
        self.page.on("dialog", handler)

        try:
            # Locate all tab buttons with data-div attribute
            tabs = self.page.locator("button.tabsbutton[data-div]")
            count = tabs.count()
            if count == 0:
                self.log("[INFO] No open test instance tabs found.")
                return

            closed_count = 0
            # Iterate backwards so index shifting doesn't break loop
            for i in range(count - 1, -1, -1):
                tab = tabs.nth(i)
                try:
                    if not tab.is_visible():
                        continue
                    
                    instance_name = tab.get_attribute("data-div")
                    if not instance_name:
                        continue

                    # Check if tab is currently running
                    is_running = False
                    spinner = tab.locator("i.fa-spinner, i.spinner-border, i.fa-spin")
                    if spinner.count() > 0 and spinner.first.is_visible():
                        is_running = True

                    # If not running, close it
                    if not is_running:
                        close_btn = tab.locator("i.close_tab_button")
                        if close_btn.count() > 0:
                            self.log(f"[INFO] Closing leftover non-running tab: '{instance_name}'...")
                            close_btn.first.click(force=True)
                            closed_count += 1
                            self.page.wait_for_timeout(500)
                except Exception as e:
                    self.log(f"[WARNING] Could not close tab index {i}: {e}")

            if closed_count > 0:
                self.log(f"[PASS] Successfully cleaned up {closed_count} leftover non-running test tab(s). Re-opening testing page...")
                self.page.wait_for_timeout(1000)
                try:
                    test_tab_btn = self.page.locator("#dashboard_test")
                    if test_tab_btn.count() > 0:
                        test_tab_btn.first.click(force=True)
                        self.page.wait_for_timeout(1500)
                except Exception as e:
                    self.log(f"[WARNING] Could not re-click testing page tab: {e}")
            else:
                self.log("[INFO] All open tabs are active or clean.")
        finally:
            try:
                self.page.remove_listener("dialog", handler)
            except Exception:
                pass
