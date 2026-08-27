"""
Test Area: Logs
Tests: LG-01 to LG-04

Verifies LANforge-side log retrieval (journalctl, lflogs)
and per-device log retrieval (WiFi messages, Probe messages).
"""
import pytest
import allure
from pages.logs_page import LogsPage
from utils.config import Config


@pytest.mark.logs
@allure.epic("Diagnostics & Logging")
@allure.feature("Log Retrieval")
class TestLogs:

    @pytest.mark.p1
    @allure.story("LANforge Journalctl Logs")
    @allure.severity(allure.severity_level.NORMAL)
    def test_LG_01_get_lanforge_journalctl_logs(self, page):
        """
        LG-01: Verify that LANforge-side journalctl logs can be retrieved
               and displayed in the WebUI log viewer.
        """
        logs = LogsPage(page)
        logs.goto_logs()
        logs.get_journalctl_logs()

    @pytest.mark.p1
    def test_LG_02_get_lanforge_lflogs(self, page):
        """
        LG-02: Verify that LANforge lflogs can be retrieved
               and displayed in the WebUI log viewer.
        """
        logs = LogsPage(page)
        logs.goto_logs()
        logs.get_lflogs()

    @pytest.mark.p1
    def test_LG_03_get_individual_device_wifi_messages(self, page):
        """
        LG-03: Verify that per-device WiFi messages can be retrieved
               for a specific device in the log viewer.
        Tests against the configured Android resource by default.
        """
        logs = LogsPage(page)
        logs.goto_logs()
        logs.get_device_wifi_messages(device_resource_id=Config.ANDROID_RESOURCE)

    @pytest.mark.p1
    def test_LG_04_get_individual_device_probe_messages(self, page):
        """
        LG-04: Verify that per-device Probe messages can be retrieved
               for a specific device in the log viewer.
        Tests against the configured Android resource by default.
        """
        logs = LogsPage(page)
        logs.goto_logs()
        logs.get_device_probe_messages(device_resource_id=Config.ANDROID_RESOURCE)
