"""
Test Area: Port Reset Testing
Test File: tests/port_reset/test_port_reset.py

Verifies DUT behavior when real-device ports are reset and verify that the devices recover to expected operational state:
- test_port_reset_android
- test_port_reset_windows
- test_port_reset_linux
- test_port_reset_mac
- test_port_reset_all (all real devices across supported OS types)
"""
import pytest
import allure
from pages.port_reset_page import PortResetPage
from utils.config import Config


def _attach_report_extras(page, extras=None):
    """Helper to attach PDF report link and test logs directly to pytest-html extras fixture."""
    if not extras:
        return
    pdf_path = getattr(page, "_pdf_report_path", None)
    if pdf_path:
        import os
        rel_pdf = os.path.relpath(pdf_path, start="reports").replace("\\", "/")
        try:
            extras.append(extras.url(rel_pdf, name="PDF Report"))
            extras.append(extras.html(
                f"<div style='margin:10px 0;padding:10px;background:#eef6ff;border:1px solid #b6d4fe;border-radius:4px;'>"
                f"<b>📄 PDF Report: </b><a href='{rel_pdf}' target='_blank' style='font-weight:bold;color:#0d6efd;font-size:14px;'>Open {os.path.basename(pdf_path)}</a>"
                f"</div>"
            ))
        except Exception as e:
            print(f"[WARNING] Could not attach PDF link to extras: {e}")

    test_logs = getattr(page, "_test_logs", None)
    if not test_logs:
        cli_logs = getattr(page, "_cli_logs", [])
        if cli_logs:
            test_logs = "\n".join(cli_logs)

    if test_logs:
        try:
            extras.append(extras.text(test_logs, name="Test Execution Logs"))
            extras.append(extras.html(
                f"<details open style='margin:10px 0;border:1px solid #333;padding:8px;border-radius:4px;background:#1e1e1e;color:#dcdcdc;'>"
                f"<summary style='cursor:pointer;font-weight:bold;color:#4da6ff;'>📋 View Test Execution & WebUI Logs</summary>"
                f"<pre style='white-space:pre-wrap;word-break:break-word;font-size:12px;margin-top:8px;max-height:400px;overflow-y:auto;background:#121212;padding:10px;border-radius:4px;'>{test_logs}</pre>"
                f"</details>"
            ))
        except Exception as e:
            print(f"[WARNING] Could not attach logs to extras: {e}")


@pytest.mark.port_reset
@allure.epic("Device Control & Robustness")
@allure.feature("Port Reset & Interface Recovery")
class TestPortReset:
    """Validate DUT behavior when real-device ports are reset and verify that devices recover to expected operational state."""

    @pytest.mark.p0
    @allure.story("Port Reset - Android Devices")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.parametrize("pr_cfg", Config.get_port_reset_test_combinations(), ids=lambda c: c["label"])
    def test_port_reset_android(self, page, request, pr_cfg, extras=None):
        """Verify Port Reset behavior on all Android real devices."""
        pr_page = PortResetPage(page)
        instance_name = pr_page.execute_port_reset_flow(
            os_type="Android",
            upstream_ip=Config.UPSTREAM,
            resets_count=pr_cfg["resets_count"],
            reset_interval=pr_cfg["reset_interval"],
            dut_name=pr_cfg["dut_name"],
            releases_list=pr_cfg["releases_list"],
            ssid=pr_cfg["ssid"],
            security=pr_cfg["security"],
            password=pr_cfg["password"],
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_port_reset_android [{pr_cfg['label']}] completed instance: {instance_name}")

    @pytest.mark.p0
    @pytest.mark.parametrize("pr_cfg", Config.get_port_reset_test_combinations(), ids=lambda c: c["label"])
    def test_port_reset_windows(self, page, request, pr_cfg, extras=None):
        """Verify Port Reset behavior on all Windows real devices."""
        pr_page = PortResetPage(page)
        instance_name = pr_page.execute_port_reset_flow(
            os_type="Windows",
            upstream_ip=Config.UPSTREAM,
            resets_count=pr_cfg["resets_count"],
            reset_interval=pr_cfg["reset_interval"],
            dut_name=pr_cfg["dut_name"],
            releases_list=pr_cfg["releases_list"],
            ssid=pr_cfg["ssid"],
            security=pr_cfg["security"],
            password=pr_cfg["password"],
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_port_reset_windows [{pr_cfg['label']}] completed instance: {instance_name}")

    @pytest.mark.p0
    @pytest.mark.parametrize("pr_cfg", Config.get_port_reset_test_combinations(), ids=lambda c: c["label"])
    def test_port_reset_linux(self, page, request, pr_cfg, extras=None):
        """Verify Port Reset behavior on all Linux real devices."""
        pr_page = PortResetPage(page)
        instance_name = pr_page.execute_port_reset_flow(
            os_type="Linux",
            upstream_ip=Config.UPSTREAM,
            resets_count=pr_cfg["resets_count"],
            reset_interval=pr_cfg["reset_interval"],
            dut_name=pr_cfg["dut_name"],
            releases_list=pr_cfg["releases_list"],
            ssid=pr_cfg["ssid"],
            security=pr_cfg["security"],
            password=pr_cfg["password"],
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_port_reset_linux [{pr_cfg['label']}] completed instance: {instance_name}")

    @pytest.mark.p0
    @pytest.mark.parametrize("pr_cfg", Config.get_port_reset_test_combinations(), ids=lambda c: c["label"])
    def test_port_reset_mac(self, page, request, pr_cfg, extras=None):
        """Verify Port Reset behavior on all Mac real devices."""
        pr_page = PortResetPage(page)
        instance_name = pr_page.execute_port_reset_flow(
            os_type="Mac",
            upstream_ip=Config.UPSTREAM,
            resets_count=pr_cfg["resets_count"],
            reset_interval=pr_cfg["reset_interval"],
            dut_name=pr_cfg["dut_name"],
            releases_list=pr_cfg["releases_list"],
            ssid=pr_cfg["ssid"],
            security=pr_cfg["security"],
            password=pr_cfg["password"],
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_port_reset_mac [{pr_cfg['label']}] completed instance: {instance_name}")

    @pytest.mark.p0
    @pytest.mark.parametrize("pr_cfg", Config.get_port_reset_test_combinations(), ids=lambda c: c["label"])
    def test_port_reset_all(self, page, request, pr_cfg, extras=None):
        """Verify Port Reset behavior across real devices running different supported OS types."""
        pr_page = PortResetPage(page)
        instance_name = pr_page.execute_port_reset_flow(
            os_type="All Devices",
            upstream_ip=Config.UPSTREAM,
            resets_count=pr_cfg["resets_count"],
            reset_interval=pr_cfg["reset_interval"],
            dut_name=pr_cfg["dut_name"],
            releases_list=pr_cfg["releases_list"],
            ssid=pr_cfg["ssid"],
            security=pr_cfg["security"],
            password=pr_cfg["password"],
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_port_reset_all [{pr_cfg['label']}] completed instance: {instance_name}")

    @pytest.mark.p0
    @pytest.mark.parametrize("pr_cfg", Config.get_port_reset_test_combinations(), ids=lambda c: c["label"])
    def test_port_reset_all_devices(self, page, request, pr_cfg, extras=None):
        """Alias for test_port_reset_all."""
        pr_page = PortResetPage(page)
        instance_name = pr_page.execute_port_reset_flow(
            os_type="All Devices",
            upstream_ip=Config.UPSTREAM,
            resets_count=pr_cfg["resets_count"],
            reset_interval=pr_cfg["reset_interval"],
            dut_name=pr_cfg["dut_name"],
            releases_list=pr_cfg["releases_list"],
            ssid=pr_cfg["ssid"],
            security=pr_cfg["security"],
            password=pr_cfg["password"],
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_port_reset_all_devices [{pr_cfg['label']}] completed instance: {instance_name}")
