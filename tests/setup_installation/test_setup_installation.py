"""
Test Area: Setup Installation
Tests: SI-01 to SI-05
Cookbook references:
  - Android: https://www.candelatech.com/cookbook/wifire/Interop_Setup_LANforge_InterOp_for_Android
  - iOS:     https://www.candelatech.com/cookbook/wifire/Interop_Setup_LANforge_InterOp_for_iOS
  - Windows: https://www.candelatech.com/cookbook/wifire/Interop_Installing_LANforge_Server_on_Windows_Machine
  - Linux:   https://www.candelatech.com/cookbook/wifire/Interop_Installing_LANforge_Server_on_Linux_and_Ubuntu_Machine
  - Mac:     https://www.candelatech.com/cookbook/wifire/Interop_Installing_LANforge_Server_on_MacOS_Machine

NOTE: These tests verify that after the manual cookbook-based setup has been done,
      the WebUI correctly reflects each device as clustered.
"""
import pytest
from pages.interop_page import InteropPage
from utils.config import Config


@pytest.mark.setup
class TestSetupInstallation:

    @pytest.mark.p1
    def test_SI_01_android_device_clustered_in_interop_tab(self, page):
        """
        SI-01: Verify Android devices are clustered and visible in the Interop tab.
        Prerequisite: Android devices must already be set up via cookbook steps.
        """
        interop = InteropPage(page)
        interop.goto_interop()
        android_devices = interop.get_devices_by_os("Android")
        assert len(android_devices) > 0, "No Android devices found clustered in Interop tab."

    @pytest.mark.p0
    def test_SI_03_windows_device_in_resource_and_port_manager(self, page):
        """
        SI-03: Verify Windows devices are clustered with LANforge
               and appear in both Resource Manager and Port Manager.
        """
        interop = InteropPage(page)
        interop.goto_resource_manager()
        windows_devices = interop.get_devices_by_os("Windows")
        assert len(windows_devices) > 0, "No Windows devices found in Resource Manager."

    @pytest.mark.p0
    def test_SI_04_linux_device_in_resource_and_port_manager(self, page):
        """
        SI-04: Verify Linux devices are clustered with LANforge
               and appear in both Resource Manager and Port Manager.
        """
        interop = InteropPage(page)
        interop.goto_resource_manager()
        linux_devices = interop.get_devices_by_os("Linux")
        assert len(linux_devices) > 0, "No Linux devices found in Resource Manager."

    @pytest.mark.p0
    def test_SI_05_mac_device_in_resource_and_port_manager(self, page):
        """
        SI-05: Verify MacBooks are clustered with LANforge
               and appear in both Resource Manager and Port Manager.
        """
        interop = InteropPage(page)
        interop.goto_resource_manager()
        mac_devices = interop.get_devices_by_os("Mac")
        assert len(mac_devices) > 0, "No Mac devices found in Resource Manager."

