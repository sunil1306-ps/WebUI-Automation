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
import allure
from pages.configuration_page import ConfigurationPage
from utils.config import Config


@pytest.mark.configuration
@allure.epic("System Setup & Configuration")
@allure.feature("Wi-Fi Security Configuration")
class TestConfiguration:

    @pytest.mark.p0
    @allure.story("Wi-Fi Security Profile Provisioning")
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.parametrize("security", Config.SECURITIES)
    @pytest.mark.parametrize("os_type", Config.TARGET_OS_LIST)
    def test_configure_securities_across_os(self, page, os_type, security):
        """
        Verify Wi-Fi configuration across all target OS types and security profiles
        (Open, WPA2, WPA3, OWE, WPA2/WPA3) configured in test_config.yaml.
        """
        sec_data = {}
        if isinstance(Config.SECURITY_PROFILES, dict):
            for k, v in Config.SECURITY_PROFILES.items():
                if k.lower() == security.lower() or v.get("security", "").lower() == security.lower():
                    sec_data = v
                    break

        ssid = sec_data.get("ssid", Config.SSID)
        # Password is omitted or empty for Open and OWE security profiles
        if security.upper() in ["OPEN", "OWE"]:
            password = ""
        else:
            password = sec_data.get("password", Config.WIFI_PASSWORD)

        config_page = ConfigurationPage(page)
        wait_sec = getattr(Config, "POST_CONFIG_CONNECTION_WAIT_SEC", 90)
        if os_type.strip().lower() in ["all", "all devices"]:
            config_page.apply_config_to_all(
                ssid=ssid,
                security=security,
                password=password,
                wait_seconds=wait_sec,
            )
        else:
            config_page.apply_config_to_os(
                os_type=os_type,
                ssid=ssid,
                security=security,
                password=password,
                wait_seconds=wait_sec,
            )

    @pytest.mark.p0
    @pytest.mark.parametrize("sec_cfg", Config.get_security_configs(), ids=lambda cfg: cfg["security"])
    def test_configure_android(self, page, sec_cfg):
        """
        Verify Wi-Fi configuration can be applied to all Android devices across configured security profiles.
        """
        config_page = ConfigurationPage(page)
        config_page.apply_config_to_os(
            os_type="Android",
            ssid=sec_cfg["ssid"],
            security=sec_cfg["security"],
            password=sec_cfg["password"],
            wait_seconds=getattr(Config, "POST_CONFIG_CONNECTION_WAIT_SEC", 90),
        )

    @pytest.mark.p0
    @pytest.mark.parametrize("sec_cfg", Config.get_security_configs(), ids=lambda cfg: cfg["security"])
    def test_configure_windows(self, page, sec_cfg):
        """
        Verify Wi-Fi configuration can be applied to all Windows devices across configured security profiles.
        """
        config_page = ConfigurationPage(page)
        config_page.apply_config_to_os(
            os_type="Windows",
            ssid=sec_cfg["ssid"],
            security=sec_cfg["security"],
            password=sec_cfg["password"],
            wait_seconds=getattr(Config, "POST_CONFIG_CONNECTION_WAIT_SEC", 90),
        )

    @pytest.mark.p0
    @pytest.mark.parametrize("sec_cfg", Config.get_security_configs(), ids=lambda cfg: cfg["security"])
    def test_configure_linux(self, page, sec_cfg):
        """
        Verify Wi-Fi configuration can be applied to all Linux devices across configured security profiles.
        """
        config_page = ConfigurationPage(page)
        config_page.apply_config_to_os(
            os_type="Linux",
            ssid=sec_cfg["ssid"],
            security=sec_cfg["security"],
            password=sec_cfg["password"],
            wait_seconds=getattr(Config, "POST_CONFIG_CONNECTION_WAIT_SEC", 90),
        )

    @pytest.mark.p0
    @pytest.mark.parametrize("sec_cfg", Config.get_security_configs(), ids=lambda cfg: cfg["security"])
    def test_configure_mac(self, page, sec_cfg):
        """
        Verify Wi-Fi configuration can be applied to all MacBook devices across configured security profiles.
        """
        config_page = ConfigurationPage(page)
        config_page.apply_config_to_os(
            os_type="Mac",
            ssid=sec_cfg["ssid"],
            security=sec_cfg["security"],
            password=sec_cfg["password"],
            wait_seconds=getattr(Config, "POST_CONFIG_CONNECTION_WAIT_SEC", 90),
        )

    @pytest.mark.p0
    @pytest.mark.parametrize("sec_cfg", Config.get_security_configs(), ids=lambda cfg: cfg["security"])
    def test_configure_all_devices(self, page, sec_cfg):
        """
        Verify Wi-Fi configuration can be applied to all OS type devices at once across configured security profiles.
        """
        config_page = ConfigurationPage(page)
        config_page.apply_config_to_all(
            ssid=sec_cfg["ssid"],
            security=sec_cfg["security"],
            password=sec_cfg["password"],
            wait_seconds=getattr(Config, "POST_CONFIG_CONNECTION_WAIT_SEC", 90),
        )
