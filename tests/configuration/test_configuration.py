"""
Test Area: Configuration
Test File: tests/configuration/test_configuration.py

Verifies that WPA2 Wi-Fi configuration can be applied to:
- configure_android
- configure_windows
- configure_linux
- configure_mac
- configure_all

(iOS configuration is currently not automated / pending per QA sheet).

Handsfree Configuration loaded automatically from test_data/test_config.yaml.
"""
import pytest
from pages.configuration_page import ConfigurationPage
from utils.config import Config


@pytest.mark.configuration
class TestConfiguration:

    @pytest.mark.p0
    def test_configure_android(self, page):
        """
        Verify WPA2 Wi-Fi configuration can be applied to all Android devices.
        """
        config_page = ConfigurationPage(page)
        config_page.apply_config_to_os(
            os_type="Android",
            ssid=Config.SSID,
            security=Config.SECURITY,
            password=Config.WIFI_PASSWORD,
        )

    @pytest.mark.p0
    def test_configure_windows(self, page):
        """
        Verify WPA2 Wi-Fi configuration can be applied to all Windows devices.
        """
        config_page = ConfigurationPage(page)
        config_page.apply_config_to_os(
            os_type="Windows",
            ssid=Config.SSID,
            security=Config.SECURITY,
            password=Config.WIFI_PASSWORD,
        )

    @pytest.mark.p0
    def test_configure_linux(self, page):
        """
        Verify WPA2 Wi-Fi configuration can be applied to all Linux devices.
        """
        config_page = ConfigurationPage(page)
        config_page.apply_config_to_os(
            os_type="Linux",
            ssid=Config.SSID,
            security=Config.SECURITY,
            password=Config.WIFI_PASSWORD,
        )

    @pytest.mark.p0
    def test_configure_mac(self, page):
        """
        Verify WPA2 Wi-Fi configuration can be applied to all MacBook devices.
        """
        config_page = ConfigurationPage(page)
        config_page.apply_config_to_os(
            os_type="Mac",
            ssid=Config.SSID,
            security=Config.SECURITY,
            password=Config.WIFI_PASSWORD,
        )

    @pytest.mark.p0
    def test_configure_all(self, page):
        """
        Verify WPA2 Wi-Fi configuration can be applied to all OS type devices at once.
        """
        config_page = ConfigurationPage(page)
        config_page.apply_config_to_all(
            ssid=Config.SSID,
            security=Config.SECURITY,
            password=Config.WIFI_PASSWORD,
        )
