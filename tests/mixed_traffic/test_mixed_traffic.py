"""
Test Area: Mixed Traffic Performance Testing
Test File: tests/mixed_traffic/test_mixed_traffic.py

Verifies DUT performance when all supported traffic types are executed sequentially or concurrently across real devices:
- test_mixed_traffic_android
- test_mixed_traffic_windows
- test_mixed_traffic_linux
- test_mixed_traffic_mac
- test_mixed_traffic_all
"""
import allure
import pytest
from pages.mixed_traffic_page import MixedTrafficPage
from utils.config import Config
from utils.allure_helper import AllureHelper


def _attach_report_extras(page, extras=None):
    """Helper to attach PDF report link and test logs directly to pytest-html extras fixture and Allure."""
    pdf_path = getattr(page, "_pdf_report_path", None)
    if pdf_path:
        import os
        rel_pdf = os.path.relpath(pdf_path, start="reports").replace("\\", "/")
        if extras:
            try:
                extras.append(extras.url(rel_pdf, name="PDF Report"))
                extras.append(extras.html(
                    f"<div style='margin:10px 0;padding:10px;background:#eef6ff;border:1px solid #b6d4fe;border-radius:4px;'>"
                    f"<b>📄 PDF Report: </b><a href='{rel_pdf}' target='_blank' style='font-weight:bold;color:#0d6efd;font-size:14px;'>Open {os.path.basename(pdf_path)}</a>"
                    f"</div>"
                ))
            except Exception as e:
                print(f"[WARNING] Could not attach PDF link to extras: {e}")

        # Attach to Allure Report
        AllureHelper.attach_file(pdf_path, name=f"LANforge Instance Report ({os.path.basename(pdf_path)})")

    test_logs = getattr(page, "_test_logs", None)
    if not test_logs:
        cli_logs = getattr(page, "_cli_logs", [])
        if cli_logs:
            test_logs = "\n".join(cli_logs)

    if test_logs:
        if extras:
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

        # Attach to Allure Report
        AllureHelper.attach_text("Test Execution & WebUI Logs", test_logs)


@allure.epic("LANforge WebUI Automation Suite")
@allure.feature("Mixed Traffic Performance Testing")
@pytest.mark.mixed_traffic
class TestMixedTraffic:
    """Validate DUT performance when supported traffic types are executed sequentially or concurrently across real devices."""

    @allure.story("Mixed Traffic - Android Real Devices")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.p0
    @pytest.mark.parametrize("mt_cfg", Config.get_mixed_traffic_test_combinations(), ids=lambda c: c["label"])
    def test_mixed_traffic_android(self, page, request, mt_cfg, extras=None):
        """Verify Mixed Traffic performance on all Android real devices."""
        mt_page = MixedTrafficPage(page)
        instance_name = mt_page.execute_mixed_traffic_flow(
            os_type="Android",
            upstream_ip=Config.UPSTREAM,
            exec_type=mt_cfg["exec_type"],
            parallel_duration=mt_cfg["parallel_duration"],
            tests_list=mt_cfg["tests_list"],
            ping_params=mt_cfg["ping_params"],
            qos_params=mt_cfg["qos_params"],
            ftp_params=mt_cfg["ftp_params"],
            http_params=mt_cfg["http_params"],
            mc_params=mt_cfg["mc_params"],
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_mixed_traffic_android [{mt_cfg['label']}] completed instance: {instance_name}")

    @pytest.mark.p0
    @pytest.mark.parametrize("mt_cfg", Config.get_mixed_traffic_test_combinations(), ids=lambda c: c["label"])
    def test_mixed_traffic_windows(self, page, request, mt_cfg, extras=None):
        """Verify Mixed Traffic performance on all Windows real devices."""
        mt_page = MixedTrafficPage(page)
        instance_name = mt_page.execute_mixed_traffic_flow(
            os_type="Windows",
            upstream_ip=Config.UPSTREAM,
            exec_type=mt_cfg["exec_type"],
            parallel_duration=mt_cfg["parallel_duration"],
            tests_list=mt_cfg["tests_list"],
            ping_params=mt_cfg["ping_params"],
            qos_params=mt_cfg["qos_params"],
            ftp_params=mt_cfg["ftp_params"],
            http_params=mt_cfg["http_params"],
            mc_params=mt_cfg["mc_params"],
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_mixed_traffic_windows [{mt_cfg['label']}] completed instance: {instance_name}")

    @pytest.mark.p0
    @pytest.mark.parametrize("mt_cfg", Config.get_mixed_traffic_test_combinations(), ids=lambda c: c["label"])
    def test_mixed_traffic_linux(self, page, request, mt_cfg, extras=None):
        """Verify Mixed Traffic performance on all Linux real devices."""
        mt_page = MixedTrafficPage(page)
        instance_name = mt_page.execute_mixed_traffic_flow(
            os_type="Linux",
            upstream_ip=Config.UPSTREAM,
            exec_type=mt_cfg["exec_type"],
            parallel_duration=mt_cfg["parallel_duration"],
            tests_list=mt_cfg["tests_list"],
            ping_params=mt_cfg["ping_params"],
            qos_params=mt_cfg["qos_params"],
            ftp_params=mt_cfg["ftp_params"],
            http_params=mt_cfg["http_params"],
            mc_params=mt_cfg["mc_params"],
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_mixed_traffic_linux [{mt_cfg['label']}] completed instance: {instance_name}")

    @pytest.mark.p0
    @pytest.mark.parametrize("mt_cfg", Config.get_mixed_traffic_test_combinations(), ids=lambda c: c["label"])
    def test_mixed_traffic_mac(self, page, request, mt_cfg, extras=None):
        """Verify Mixed Traffic performance on all Mac real devices."""
        mt_page = MixedTrafficPage(page)
        instance_name = mt_page.execute_mixed_traffic_flow(
            os_type="Mac",
            upstream_ip=Config.UPSTREAM,
            exec_type=mt_cfg["exec_type"],
            parallel_duration=mt_cfg["parallel_duration"],
            tests_list=mt_cfg["tests_list"],
            ping_params=mt_cfg["ping_params"],
            qos_params=mt_cfg["qos_params"],
            ftp_params=mt_cfg["ftp_params"],
            http_params=mt_cfg["http_params"],
            mc_params=mt_cfg["mc_params"],
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_mixed_traffic_mac [{mt_cfg['label']}] completed instance: {instance_name}")

    @pytest.mark.p0
    @pytest.mark.parametrize("mt_cfg", Config.get_mixed_traffic_test_combinations(), ids=lambda c: c["label"])
    def test_mixed_traffic_all(self, page, request, mt_cfg, extras=None):
        """Verify Mixed Traffic performance across real devices running different supported OS types."""
        mt_page = MixedTrafficPage(page)
        instance_name = mt_page.execute_mixed_traffic_flow(
            os_type="All Devices",
            upstream_ip=Config.UPSTREAM,
            exec_type=mt_cfg["exec_type"],
            parallel_duration=mt_cfg["parallel_duration"],
            tests_list=mt_cfg["tests_list"],
            ping_params=mt_cfg["ping_params"],
            qos_params=mt_cfg["qos_params"],
            ftp_params=mt_cfg["ftp_params"],
            http_params=mt_cfg["http_params"],
            mc_params=mt_cfg["mc_params"],
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_mixed_traffic_all [{mt_cfg['label']}] completed instance: {instance_name}")

    @pytest.mark.p0
    @pytest.mark.parametrize("mt_cfg", Config.get_mixed_traffic_test_combinations(), ids=lambda c: c["label"])
    def test_mixed_traffic_all_devices(self, page, request, mt_cfg, extras=None):
        """Alias for test_mixed_traffic_all."""
        mt_page = MixedTrafficPage(page)
        instance_name = mt_page.execute_mixed_traffic_flow(
            os_type="All Devices",
            upstream_ip=Config.UPSTREAM,
            exec_type=mt_cfg["exec_type"],
            parallel_duration=mt_cfg["parallel_duration"],
            tests_list=mt_cfg["tests_list"],
            ping_params=mt_cfg["ping_params"],
            qos_params=mt_cfg["qos_params"],
            ftp_params=mt_cfg["ftp_params"],
            http_params=mt_cfg["http_params"],
            mc_params=mt_cfg["mc_params"],
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_mixed_traffic_all_devices [{mt_cfg['label']}] completed instance: {instance_name}")
