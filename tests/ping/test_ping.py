"""
Test Area: Ping Latency & Packet Delivery Performance Testing
Test File: tests/ping/test_ping.py

Verifies DUT latency and packet delivery using ping traffic to an IP address or DNS hostname at a 1-second interval:
- test_ping_android
- test_ping_windows
- test_ping_linux
- test_ping_mac
- test_ping_all (all real devices across supported OS types)
"""
import pytest
import allure
from pages.ping_page import PingPage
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


@pytest.mark.ping
@allure.epic("Performance & Traffic Analysis")
@allure.feature("Ping Latency & Packet Loss")
class TestPing:
    """Validate DUT latency and packet delivery using ping traffic to an IP address or DNS hostname at a 1-second interval."""

    @pytest.mark.p0
    @allure.story("Ping Latency - Android Devices")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.parametrize("ping_cfg", Config.get_ping_test_combinations(), ids=lambda c: c["label"])
    def test_ping_android(self, page, request, ping_cfg, extras=None):
        """Verify Ping latency and packet delivery on all Android real devices."""
        ping_page = PingPage(page)
        instance_name = ping_page.execute_ping_flow(
            os_type="Android",
            duration=ping_cfg["duration"],
            delay_seconds=ping_cfg["delay_seconds"],
            target_type=ping_cfg["target_type"],
            target_value=ping_cfg["target_value"],
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_ping_android [{ping_cfg['label']}] completed instance: {instance_name}")

    @pytest.mark.p0
    @pytest.mark.parametrize("ping_cfg", Config.get_ping_test_combinations(), ids=lambda c: c["label"])
    def test_ping_windows(self, page, request, ping_cfg, extras=None):
        """Verify Ping latency and packet delivery on all Windows real devices."""
        ping_page = PingPage(page)
        instance_name = ping_page.execute_ping_flow(
            os_type="Windows",
            duration=ping_cfg["duration"],
            delay_seconds=ping_cfg["delay_seconds"],
            target_type=ping_cfg["target_type"],
            target_value=ping_cfg["target_value"],
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_ping_windows [{ping_cfg['label']}] completed instance: {instance_name}")

    @pytest.mark.p0
    @pytest.mark.parametrize("ping_cfg", Config.get_ping_test_combinations(), ids=lambda c: c["label"])
    def test_ping_linux(self, page, request, ping_cfg, extras=None):
        """Verify Ping latency and packet delivery on all Linux real devices."""
        ping_page = PingPage(page)
        instance_name = ping_page.execute_ping_flow(
            os_type="Linux",
            duration=ping_cfg["duration"],
            delay_seconds=ping_cfg["delay_seconds"],
            target_type=ping_cfg["target_type"],
            target_value=ping_cfg["target_value"],
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_ping_linux [{ping_cfg['label']}] completed instance: {instance_name}")

    @pytest.mark.p0
    @pytest.mark.parametrize("ping_cfg", Config.get_ping_test_combinations(), ids=lambda c: c["label"])
    def test_ping_mac(self, page, request, ping_cfg, extras=None):
        """Verify Ping latency and packet delivery on all Mac real devices."""
        ping_page = PingPage(page)
        instance_name = ping_page.execute_ping_flow(
            os_type="Mac",
            duration=ping_cfg["duration"],
            delay_seconds=ping_cfg["delay_seconds"],
            target_type=ping_cfg["target_type"],
            target_value=ping_cfg["target_value"],
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_ping_mac [{ping_cfg['label']}] completed instance: {instance_name}")

    @pytest.mark.p0
    @pytest.mark.parametrize("ping_cfg", Config.get_ping_test_combinations(), ids=lambda c: c["label"])
    def test_ping_all(self, page, request, ping_cfg, extras=None):
        """Verify Ping latency and packet delivery across real devices running different supported OS types."""
        ping_page = PingPage(page)
        instance_name = ping_page.execute_ping_flow(
            os_type="All Devices",
            duration=ping_cfg["duration"],
            delay_seconds=ping_cfg["delay_seconds"],
            target_type=ping_cfg["target_type"],
            target_value=ping_cfg["target_value"],
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_ping_all [{ping_cfg['label']}] completed instance: {instance_name}")

    @pytest.mark.p0
    @pytest.mark.parametrize("ping_cfg", Config.get_ping_test_combinations(), ids=lambda c: c["label"])
    def test_ping_all_devices(self, page, request, ping_cfg, extras=None):
        """Alias for test_ping_all."""
        ping_page = PingPage(page)
        instance_name = ping_page.execute_ping_flow(
            os_type="All Devices",
            duration=ping_cfg["duration"],
            delay_seconds=ping_cfg["delay_seconds"],
            target_type=ping_cfg["target_type"],
            target_value=ping_cfg["target_value"],
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_ping_all_devices [{ping_cfg['label']}] completed instance: {instance_name}")
