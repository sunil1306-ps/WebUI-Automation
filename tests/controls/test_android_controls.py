"""
Test Area: Android Specific Controls
Test File: tests/controls/test_android_controls.py

Verifies Android device operations:
- screen_mirror
- install_app
- remove_app
- start_app
- stop_app
"""
import pytest
import allure
from pages.controls_page import ControlsPage
from utils.config import Config


@pytest.mark.controls
@allure.epic("Device Control & Management")
@allure.feature("Android Device Controls")
class TestAndroidControls:

    @pytest.mark.p0
    @allure.story("Android Screen Mirroring")
    @allure.severity(allure.severity_level.NORMAL)
    def test_screen_mirror(self, page):
        """
        Verify Screen Mirror functionality for Android mobile devices.
        Flow: Filter OS -> Select All -> Open Screen Mirror Panel -> Select Mobile from Dropdown -> Verify Stream
        """
        controls = ControlsPage(page)
        controls.select_os_filter("Android")
        controls.select_all()
        controls.open_screen_mirror()
        controls.page.wait_for_timeout(10000) # Wait 10 seconds for all devices to load stream
        controls.verify_screen_mirror_stream()

    @pytest.mark.p0
    def test_remove_app(self, page):
        """
        Verify the client application can be uninstalled from Android devices.
        """
        controls = ControlsPage(page)
        controls.select_os_filter("Android")
        controls.select_all()
        controls.uninstall_app(os_type="Android")
        controls.wait_for_stabilization(5)
        controls.validate_app_uninstalled(Config.PACKAGE_NAME)

    @pytest.mark.p0
    def test_install_app(self, page):
        """
        Verify the client application can be installed on Android devices.
        Each iteration: Uninstall first (clean state) → then Install → validate via ADB package check.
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
    def test_stop_app(self, page):
        """
        Verify the client application can be stopped on Android devices.
        """
        controls = ControlsPage(page)
        controls.select_os_filter("Android")
        controls.select_all()
        controls.stop_app(os_type="Android")
        controls.validate_app_stopped()

    @pytest.mark.p0
    def test_start_app(self, page):
        """
        Verify the client application can be started on Android devices.
        """
        controls = ControlsPage(page)
        controls.select_os_filter("Android")
        controls.select_all()
        controls.start_app(os_type="Android")
        controls.validate_app_started()
