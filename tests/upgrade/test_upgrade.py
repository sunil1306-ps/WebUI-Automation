"""
Test Area: Upgrade
Tests: UP-01, UP-02, UP-03

Verifies that the WebUI correctly reflects the device upgrade process
for Windows, Linux, and MacBook devices.
"""
import pytest
import allure
from playwright.sync_api import expect
from pages.interop_page import InteropPage
from utils.config import Config


@pytest.mark.upgrade
@allure.epic("System Setup & Configuration")
@allure.feature("Device Firmware & Software Upgrade")
class TestUpgrade:

    # Selectors for the upgrade workflow — update these to match actual WebUI
    UPGRADE_TAB = "a:has-text('Upgrade'), [href*='upgrade'], #upgrade-tab"
    OS_FILTER = "select#upgrade-os-filter, [data-filter='os-type']"
    UPGRADE_BUTTON = "button:has-text('Upgrade'), #btn-upgrade"
    UPGRADE_SUCCESS = ".upgrade-success, .toast-success, [class*='upgrade-complete']"
    UPGRADE_STATUS_COL = "[data-col='upgrade-status'], td.upgrade-status"

    def _navigate_to_upgrade(self, page):
        page.locator(self.UPGRADE_TAB).click()
        page.wait_for_load_state("networkidle")

    def _select_device_and_upgrade(self, page, resource_id: str):
        """Select a specific device by resource ID and click Upgrade."""
        device_row = page.locator(f"tr:has-text('{resource_id}'), [data-resource='{resource_id}']")
        expect(device_row).to_be_visible(timeout=10000)

        # Check the device's checkbox
        device_row.locator("input[type='checkbox']").check()

        # Click Upgrade
        page.locator(self.UPGRADE_BUTTON).click()
        page.wait_for_load_state("networkidle")

        # Wait for upgrade to complete (may take time)
        page.wait_for_selector(self.UPGRADE_SUCCESS, timeout=120000)

    @pytest.mark.p0
    def test_UP_01_upgrade_windows_device(self, page):
        """
        UP-01: Verify Windows device can be upgraded successfully via the WebGUI.
        """
        self._navigate_to_upgrade(page)
        self._select_device_and_upgrade(page, Config.WINDOWS_RESOURCE)

        # Verify device is still shown as connected after upgrade
        interop = InteropPage(page)
        interop.verify_device_in_resource_manager(Config.WINDOWS_RESOURCE)

    @pytest.mark.p0
    def test_UP_02_upgrade_linux_device(self, page):
        """
        UP-02: Verify Linux device can be upgraded successfully via the WebGUI.
        """
        self._navigate_to_upgrade(page)
        self._select_device_and_upgrade(page, Config.LINUX_RESOURCE)

        interop = InteropPage(page)
        interop.verify_device_in_resource_manager(Config.LINUX_RESOURCE)

    @pytest.mark.p0
    def test_UP_03_upgrade_mac_device(self, page):
        """
        UP-03: Verify MacBook device can be upgraded successfully via the WebGUI.
        """
        self._navigate_to_upgrade(page)
        self._select_device_and_upgrade(page, Config.MAC_RESOURCE)

        interop = InteropPage(page)
        interop.verify_device_in_resource_manager(Config.MAC_RESOURCE)
