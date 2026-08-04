"""
Logs Page Object.
Handles: retrieving LANforge journalctl/lflogs, individual device WiFi/Probe messages.
"""
from playwright.sync_api import Page, expect
from pages.base_page import BasePage


class LogsPage(BasePage):
    # --- Navigation ---
    LOGS_TAB = "a:has-text('Logs'), [href*='logs'], #logs-tab"

    # --- Log type selectors ---
    JOURNALCTL_BTN = "button:has-text('journalctl'), #btn-journalctl, [data-log='journalctl']"
    LFLOGS_BTN = "button:has-text('lflogs'), #btn-lflogs, [data-log='lflogs']"
    WIFI_MESSAGES_BTN = "button:has-text('WiFi Messages'), #btn-wifi-messages, [data-log='wifi']"
    PROBE_MESSAGES_BTN = "button:has-text('Probe Messages'), #btn-probe-messages, [data-log='probe']"

    # --- Device selector for per-device logs ---
    DEVICE_SELECT = "select#device-select, [data-field='device']"

    # --- Log output area ---
    LOG_OUTPUT = "pre.log-output, textarea#log-content, [class*='log-viewer'], .log-container"
    DOWNLOAD_LOG_BTN = "button:has-text('Download'), #btn-download-log"

    def __init__(self, page: Page):
        super().__init__(page)

    def goto_logs(self):
        """Navigate to the Logs tab."""
        self.click(self.LOGS_TAB)
        self.page.wait_for_load_state("networkidle")
        self.wait_for_spinner_to_disappear()

    def get_journalctl_logs(self):
        """Click to fetch LANforge journalctl logs and verify output appears."""
        self.click(self.JOURNALCTL_BTN)
        self.wait_for_spinner_to_disappear()
        self._verify_log_output()

    def get_lflogs(self):
        """Click to fetch LANforge lflogs and verify output appears."""
        self.click(self.LFLOGS_BTN)
        self.wait_for_spinner_to_disappear()
        self._verify_log_output()

    def get_device_wifi_messages(self, device_resource_id: str = None):
        """Select a device and retrieve WiFi messages."""
        if device_resource_id:
            self.select_dropdown(self.DEVICE_SELECT, device_resource_id)
        self.click(self.WIFI_MESSAGES_BTN)
        self.wait_for_spinner_to_disappear()
        self._verify_log_output()

    def get_device_probe_messages(self, device_resource_id: str = None):
        """Select a device and retrieve Probe messages."""
        if device_resource_id:
            self.select_dropdown(self.DEVICE_SELECT, device_resource_id)
        self.click(self.PROBE_MESSAGES_BTN)
        self.wait_for_spinner_to_disappear()
        self._verify_log_output()

    def _verify_log_output(self):
        """Assert that the log output area is visible and contains content."""
        log_area = self.page.locator(self.LOG_OUTPUT)
        expect(log_area).to_be_visible(timeout=20000)
        # Verify log area has some content (not empty)
        log_text = log_area.inner_text()
        assert len(log_text.strip()) > 0, "Log output is empty — expected log content."

    def download_log(self):
        """Trigger log download and verify download starts."""
        with self.page.expect_download() as download_info:
            self.click(self.DOWNLOAD_LOG_BTN)
        download = download_info.value
        assert download.suggested_filename != "", "Download did not start."
        return download
