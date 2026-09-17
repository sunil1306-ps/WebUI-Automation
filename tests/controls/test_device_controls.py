"""
Test Area: Device General Controls
Test File: tests/controls/test_device_controls.py

Verifies general device controls across all OS types:
- reboot_all
- disable_wifi
- enable_wifi
- clear_wifi
"""
import pytest
import allure
from pages.controls_page import ControlsPage
from utils.config import Config


@pytest.mark.controls
@allure.epic("Device Control & Management")
@allure.feature("General Device Controls")
class TestDeviceControls:

    @pytest.mark.p0
    @allure.story("Device Connectivity Validation")
    @allure.severity(allure.severity_level.BLOCKER)
    def test_device_connectivity(self, page):
        """
        Verify all expected testbed devices are loaded and active (e.g. connected devices).
        """
        controls = ControlsPage(page)
        expected = getattr(Config, "EXPECTED_DEVICE_COUNT", None)
        controls.validate_connectivity(expected_count=expected)

    @pytest.mark.p0
    @allure.story("Reboot All Devices")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_reboot_all_devices(self, page):
        """
        Verify all devices across all OS types can be rebooted at once.
        """
        controls = ControlsPage(page)
        controls.select_all()
        controls.reboot_devices(os_type="All Devices")
        controls.validate_reboot(os_type="All Devices")

    @pytest.mark.p0
    def test_disable_wifi(self, page):
        """
        Verify Wi-Fi can be disabled on all OS type devices at once.
        """
        controls = ControlsPage(page)
        controls.select_all()
        controls.disable_wifi(os_type="All Devices")
        controls.wait_for_stabilization(10)
        assert controls.validate_wifi_disabled(os_type="All Devices"), "Wi-Fi disable validation failed!"

    @pytest.mark.p0
    def test_enable_wifi(self, page):
        """
        Verify Wi-Fi can be enabled on all OS type devices at once.
        """
        controls = ControlsPage(page)
        controls.select_all()
        controls.enable_wifi(os_type="All Devices")
        controls.wait_for_stabilization(10)
        assert controls.validate_wifi_enabled(os_type="All Devices"), "Wi-Fi enable validation failed!"

    @pytest.mark.p0
    def test_clear_wifi(self, page):
        """
        Verify Wi-Fi credentials can be cleared/forgotten on all OS type devices at once.
        """
        controls = ControlsPage(page)
        controls.select_all()
        controls.forget_network(os_type="All Devices")
        controls.validate_network_forgotten(os_type="All Devices")
