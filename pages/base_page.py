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

    def attach_test_logs(self, name: str = "Execution Logs"):
        """Attach collected execution logs to Allure report."""
        if hasattr(self.page, "_cli_logs") and self.page._cli_logs:
            try:
                from utils.allure_helper import AllureHelper
                logs_text = "\n".join(self.page._cli_logs)
                AllureHelper.attach_text(name, logs_text)
            except Exception as e:
                print(f"[WARNING] Failed to attach logs to Allure: {e}")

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
        try:
            tabs = self.page.locator("button.tabsbutton[data-div]")
            count = tabs.count()
            if count == 0:
                return

            handler = lambda dialog: dialog.accept()
            self.page.on("dialog", handler)

            for i in range(count - 1, -1, -1):
                tab = tabs.nth(i)
                try:
                    if not tab.is_visible():
                        continue
                    
                    instance_name = tab.get_attribute("data-div")
                    if not instance_name:
                        continue

                    is_running = False
                    spinner = tab.locator("i.fa-spinner, i.spinner-border, i.fa-spin")
                    if spinner.count() > 0 and spinner.first.is_visible():
                        is_running = True

                    if not is_running:
                        close_btn = tab.locator("i.close_tab_button")
                        if close_btn.count() > 0:
                            print(f"[INFO] Closing leftover non-running tab: '{instance_name}'...")
                            close_btn.first.click(force=True)
                            self.page.wait_for_timeout(300)
                except Exception:
                    pass
        except Exception:
            pass

    def switch_to_test_tab(self, instance_name: str) -> bool:
        """Switch to the test instance tab for instance_name."""
        try:
            selectors = [
                f"button.tabsbutton[data-div='{instance_name}']",
                f"button[data-div='{instance_name}']",
                f"[data-instance_name='{instance_name}']",
                f"button.tabsbutton:has-text('{instance_name}')",
                f"li:has-text('{instance_name}')"
            ]
            for sel in selectors:
                tab = self.page.locator(sel)
                if tab.count() > 0 and tab.first.is_visible():
                    tab.first.click(force=True)
                    self.page.wait_for_timeout(300)
                    return True
        except Exception:
            pass
        return False

    def get_selected_device_names(self) -> list:
        """Returns names of devices selected on the testing page."""
        try:
            names = []
            ignore_tokens = {
                "VO", "VI", "BE", "BK", "TCP", "UDP", "DL", "UL", "BI", 
                "CLEAR FORM", "RUN TEST", "STOP TEST", "DOWNLOAD", "UPLOAD",
                "INTENDED", "PER-CLIENT", "PING", "QOS", "THROUGHPUT", "SELECT ALL", "ALL"
            }
            selectors = [
                "#mobiles_list .device_card.selected",
                "#mobiles_list .mobile_card.selected",
                "#mobiles_list div[data-device_name].selected",
                "#mobiles_list tr.selected_device",
                "#mobiles_list label:has(input[type='checkbox']:checked)",
                ".device_card.selected",
                ".mobile_card.selected"
            ]
            for sel in selectors:
                elems = self.page.locator(sel)
                for i in range(elems.count()):
                    txt = elems.nth(i).inner_text().strip()
                    if txt:
                        clean_name = txt.split('\n')[0].strip()
                        if clean_name.upper() in ignore_tokens:
                            continue
                        if len(clean_name) > 1 and clean_name not in names:
                            names.append(clean_name)
            return names
        except Exception:
            return []

    def get_selected_device_counts(self) -> dict:
        """
        Parses live selected device counts from header counter elements:
        #AND (Total), #ANdroid (Android), #IOS (iOS), #WindoW (Windows), #linux (Linux), #macc (Mac).
        Returns a dict: {"total": int, "android": int, "ios": int, "windows": int, "linux": int, "mac": int}
        """
        import re

        def parse_num(selector: str) -> int:
            try:
                el = self.page.locator(selector)
                if el.count() > 0:
                    text = el.first.inner_text().strip()
                    m = re.search(r"\(?\s*(\d+)\s*\)?", text)
                    if m:
                        return int(m.group(1))
            except Exception:
                pass
            return 0

        counts = {
            "total": parse_num("#AND"),
            "android": parse_num("#ANdroid"),
            "ios": parse_num("#IOS"),
            "windows": parse_num("#WindoW"),
            "linux": parse_num("#linux"),
            "mac": parse_num("#macc"),
        }
        return counts

    def get_testing_page_device_counts(self) -> dict:
        """
        Parses live selected device counts from Testing Page counter elements:
        #Test_ALL (Total), #Test_ANdroid (Android), #Test_Iphone (iOS/iPhone), #Test_WindoW (Windows), #Test_linux (Linux), #Test_macc (Mac).
        Returns a dict: {"total": int, "android": int, "ios": int, "windows": int, "linux": int, "mac": int}
        """
        import re

        def parse_num(selector: str) -> int:
            try:
                el = self.page.locator(selector)
                if el.count() > 0:
                    text = el.first.inner_text().strip()
                    m = re.search(r"\(?\s*(\d+)\s*\)?", text)
                    if m:
                        return int(m.group(1))
            except Exception:
                pass
            return 0

        counts = {
            "total": parse_num("#Test_ALL"),
            "android": parse_num("#Test_ANdroid"),
            "ios": parse_num("#Test_Iphone"),
            "windows": parse_num("#Test_WindoW"),
            "linux": parse_num("#Test_linux"),
            "mac": parse_num("#Test_macc"),
        }

        # Fallback to header counts if #Test_ALL is 0 or missing
        if counts["total"] == 0:
            header_c = self.get_selected_device_counts()
            if header_c["total"] > 0:
                return header_c

        return counts

    def is_card_participating(self, card, card_json: dict = None) -> bool:
        """
        Determines whether a device card is a real participating card vs a Phantom / Unselectable card.
        Only true phantom cards (station_phantom/timed-out or disabled selection button) are excluded.
        Real devices whose Wi-Fi is disconnected/down are participating devices (evaluated as Failed if not connected).
        """
        try:
            # 1. Check if hidden checkbox input or select button is explicitly disabled
            chk = card.locator("input.btn-check, input[type='checkbox']")
            if chk.count() > 0 and chk.first.get_attribute("disabled") is not None:
                return False

            select_label = card.locator("label.btn[disabled], button.btn[disabled], label.btn-disabled")
            if select_label.count() > 0:
                return False

            # 2. Check JSON payload phantom / timed-out flags (NOT station_down)
            if card_json:
                if card_json.get("phantom") in [True, "true"] or card_json.get("station_phantom") in [True, "true"] or card_json.get("timed-out") in [True, "true"]:
                    return False
        except Exception:
            pass
        return True

    def _get_device_name(self, card) -> str:
        """
        Extract full untruncated device name from card span[title] attribute or text.
        Prefers title attribute (e.g. title="DESKTOP-OEUBGLL") over truncated text ("DESKTO...").
        """
        try:
            spans = card.locator(".card_text_content span[title], p span[title], span[title]")
            for i in range(spans.count()):
                span = spans.nth(i)
                title = (span.get_attribute("title") or "").strip()
                if title and title.lower() not in ["loading", "undefined", "null"]:
                    return title

            spans_text = card.locator(".card_text_content span, p span, span")
            for i in range(spans_text.count()):
                text = (spans_text.nth(i).text_content() or "").strip()
                if text and text.lower() not in ["loading", "undefined", "null"]:
                    return text
        except Exception:
            pass
        return "Unknown Device"
