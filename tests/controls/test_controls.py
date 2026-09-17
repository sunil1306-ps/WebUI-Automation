"""
Test Area: Controls
Tests: CT-01 to CT-09

Verifies all device control operations:
screen mirror, app install/uninstall/start/stop, reboot,
and WiFi enable/disable/clear across all OS types.
"""
import pytest
import allure
from pages.controls_page import ControlsPage
from utils.config import Config


@pytest.mark.controls
@allure.epic("Device Control & Management")
@allure.feature("Device Controls")
class TestControls:

    @pytest.mark.p0
    @allure.story("Device Connectivity Validation")
    @allure.severity(allure.severity_level.BLOCKER)
    def test_CT_00_device_connectivity_all_devices(self, page):
        """
        CT-00: Verify all expected testbed devices are loaded and active (e.g. 3/3 connected).
        """
        controls = ControlsPage(page)
        expected = getattr(Config, "EXPECTED_DEVICE_COUNT", None)
        controls.validate_connectivity(expected_count=expected)

    @pytest.mark.p0
    @allure.story("Screen Mirroring")
    @allure.severity(allure.severity_level.NORMAL)
    def test_CT_01_screen_mirror_android(self, page):
        """
        CT-01: Verify Screen Mirror works for Android mobile devices.
        """
        controls = ControlsPage(page)
        controls.select_os_filter("Android")
        controls.select_all()
        controls.open_screen_mirror()
        controls.page.wait_for_timeout(10000) # Wait 10 seconds for all devices to load stream
        controls.verify_screen_mirror_stream()

    @pytest.mark.p0
    def test_CT_02_remove_app_on_android(self, page):
        """
        CT-02: Verify the client application can be uninstalled from Android devices.
        """
        controls = ControlsPage(page)
        controls.select_os_filter("Android")
        controls.select_all()
        controls.uninstall_app(os_type="Android")
        controls.wait_for_stabilization(5)
        controls.validate_app_uninstalled(Config.PACKAGE_NAME)

    @pytest.mark.p0
    def test_CT_03_install_app_on_android(self, page):
        """
        CT-03: Verify the client application can be installed on Android devices.
        Each iteration: Uninstall first (clean state) → then Install.
        """
        controls = ControlsPage(page)
        controls.select_os_filter("Android")
        controls.select_all()
        # Uninstall first to ensure clean state before install
        controls.uninstall_app(os_type="Android")
        controls.wait_for_stabilization(5)
        # Now install
        controls.install_app(version=Config.APP_VERSION, os_type="Android")
        controls.wait_for_stabilization(5)
        controls.validate_app_installed(Config.PACKAGE_NAME)

    @pytest.mark.p0
    def test_CT_04_stop_app_on_android(self, page):
        """
        CT-04: Verify the client application can be stopped on Android devices.
        """
        controls = ControlsPage(page)
        controls.select_os_filter("Android")
        controls.select_all()
        controls.stop_app(os_type="Android")
        controls.validate_app_stopped()

    @pytest.mark.p0
    def test_CT_05_start_app_on_android(self, page):
        """
        CT-05: Verify the client application can be started on Android devices.
        """
        controls = ControlsPage(page)
        controls.select_os_filter("Android")
        controls.select_all()
        controls.start_app(os_type="Android")
        controls.validate_app_started()

    @pytest.mark.p0
    def test_CT_06_reboot_all_devices(self, page):
        """
        CT-06: Verify all devices can be rebooted at once.
        """
        controls = ControlsPage(page)
        controls.select_all()
        controls.reboot_devices(os_type="All Devices")
        controls.validate_reboot(os_type="All Devices")

    @pytest.mark.p0
    def test_CT_07_disable_wifi_all_os_types(self, page):
        """
        CT-07: Verify WiFi can be disabled on all OS type devices at once.
        """
        controls = ControlsPage(page)
        controls.select_all()
        controls.disable_wifi(os_type="All Devices")
        controls.wait_for_stabilization(10)
        assert controls.validate_wifi_disabled(os_type="All Devices"), "Wi-Fi disable validation failed!"

    @pytest.mark.p0
    def test_CT_08_enable_wifi_all_os_types(self, page):
        """
        CT-08: Verify WiFi can be enabled on all OS type devices at once.
        """
        controls = ControlsPage(page)
        controls.select_all()
        controls.enable_wifi(os_type="All Devices")
        controls.wait_for_stabilization(10)
        assert controls.validate_wifi_enabled(os_type="All Devices"), "Wi-Fi enable validation failed!"

    @pytest.mark.p0
    def test_CT_09_clear_wifi_all_os_types(self, page):
        """
        CT-09: Verify WiFi can be cleared on all OS type devices at once.
        """
        controls = ControlsPage(page)
        controls.select_all()
        controls.forget_network(os_type="All Devices")
        controls.validate_network_forgotten(os_type="All Devices")
