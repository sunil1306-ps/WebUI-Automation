"""
Test Area: Interoperability Performance Testing
Test File: tests/interop/test_interop.py

Verifies DUT interoperability performance execution across device platforms:
- test_interop_android
- test_interop_windows
- test_interop_linux
- test_interop_mac
- test_interop_all (all real devices running different supported OS types)
"""
import pytest
import allure
from pages.interop_page import InteropPage
from utils.config import Config


def _attach_report_extras(page, extras):
    """No-op as attachments are handled automatically by conftest.py hook."""
    pass


@pytest.mark.interop
@allure.epic("Interoperability & Cross-Platform")
@allure.feature("Interoperability Performance")
class TestInterop:
    """Validate DUT interoperability performance across real devices running different supported OS types."""

    @pytest.mark.p0
    @allure.story("Interop - Android Devices")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.parametrize("ia_cfg", Config.get_interop_test_combinations(), ids=lambda c: c["label"])
    def test_interoperability_android(self, page, request, extras, ia_cfg):
        """Verify DUT interoperability performance on all Android real devices."""
        ia_page = InteropPage(page)
        instance_name = ia_page.execute_interop_flow(
            os_type="Android",
            duration=ia_cfg.get("duration", 1),
            traffic_type=ia_cfg["traffic_type"],
            direction=ia_cfg["direction"],
            rate=ia_cfg["rate"],
            upstream_ip=Config.UPSTREAM,
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_interoperability_android [{ia_cfg['label']}] completed instance: {instance_name}")

    @pytest.mark.p0
    @pytest.mark.parametrize("ia_cfg", Config.get_interop_test_combinations(), ids=lambda c: c["label"])
    def test_interoperability_windows(self, page, request, extras, ia_cfg):
        """Verify DUT interoperability performance on all Windows real devices."""
        ia_page = InteropPage(page)
        instance_name = ia_page.execute_interop_flow(
            os_type="Windows",
            duration=ia_cfg.get("duration", 1),
            traffic_type=ia_cfg["traffic_type"],
            direction=ia_cfg["direction"],
            rate=ia_cfg["rate"],
            upstream_ip=Config.UPSTREAM,
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_interoperability_windows [{ia_cfg['label']}] completed instance: {instance_name}")

    @pytest.mark.p0
    @pytest.mark.parametrize("ia_cfg", Config.get_interop_test_combinations(), ids=lambda c: c["label"])
    def test_interoperability_linux(self, page, request, extras, ia_cfg):
        """Verify DUT interoperability performance on all Linux real devices."""
        ia_page = InteropPage(page)
        instance_name = ia_page.execute_interop_flow(
            os_type="Linux",
            duration=ia_cfg.get("duration", 1),
            traffic_type=ia_cfg["traffic_type"],
            direction=ia_cfg["direction"],
            rate=ia_cfg["rate"],
            upstream_ip=Config.UPSTREAM,
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_interoperability_linux [{ia_cfg['label']}] completed instance: {instance_name}")

    @pytest.mark.p0
    @pytest.mark.parametrize("ia_cfg", Config.get_interop_test_combinations(), ids=lambda c: c["label"])
    def test_interoperability_mac(self, page, request, extras, ia_cfg):
        """Verify DUT interoperability performance on all Mac real devices."""
        ia_page = InteropPage(page)
        instance_name = ia_page.execute_interop_flow(
            os_type="Mac",
            duration=ia_cfg.get("duration", 1),
            traffic_type=ia_cfg["traffic_type"],
            direction=ia_cfg["direction"],
            rate=ia_cfg["rate"],
            upstream_ip=Config.UPSTREAM,
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_interoperability_mac [{ia_cfg['label']}] completed instance: {instance_name}")

    @pytest.mark.p0
    @pytest.mark.parametrize("ia_cfg", Config.get_interop_test_combinations(), ids=lambda c: c["label"])
    def test_interoperability_all_devices(self, page, request, extras, ia_cfg):
        """Verify DUT interoperability performance across real devices running different supported OS types."""
        ia_page = InteropPage(page)
        instance_name = ia_page.execute_interop_flow(
            os_type="All Devices",
            duration=ia_cfg.get("duration", 1),
            traffic_type=ia_cfg["traffic_type"],
            direction=ia_cfg["direction"],
            rate=ia_cfg["rate"],
            upstream_ip=Config.UPSTREAM,
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_interoperability_all_devices [{ia_cfg['label']}] completed instance: {instance_name}")
