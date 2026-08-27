"""
Test Area: Quality of Service (QoS) Performance Testing
Test File: tests/qos/test_qos.py

Verifies DUT QoS handling for TCP/UDP Download, Upload, and Bidirectional traffic using Voice (VO), Video (VI), Best Effort (BE), Background (BK) classification:
- test_qos_android
- test_qos_windows
- test_qos_linux
- test_qos_mac
- test_qos_all (all real devices across supported OS types)
"""
import pytest
import allure
from pages.qos_page import QosPage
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


@pytest.mark.qos
@allure.epic("Performance & Traffic Analysis")
@allure.feature("Quality of Service (QoS)")
class TestQoS:
    """Validate DUT QoS handling for TCP/UDP Download, Upload, and Bidirectional traffic using VO, VI, BE, BK classification."""

    @pytest.mark.p0
    @allure.story("QoS Android Devices")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.parametrize("qos_cfg", Config.get_qos_test_combinations(), ids=lambda c: c["label"])
    def test_qos_android(self, page, request, qos_cfg, extras=None):
        """Verify QoS performance on all Android real devices for configured scenario."""
        qos_page = QosPage(page)
        instance_name = qos_page.execute_qos_flow(
            os_type="Android",
            duration=qos_cfg["duration"],
            traffic_type=qos_cfg["traffic_type"],
            direction=qos_cfg["direction"],
            rate=qos_cfg["rate"],
            upstream_ip=Config.UPSTREAM,
            tos_list=qos_cfg["tos_list"],
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_qos_android [{qos_cfg['label']}] completed instance: {instance_name}")

    @pytest.mark.p0
    @pytest.mark.parametrize("qos_cfg", Config.get_qos_test_combinations(), ids=lambda c: c["label"])
    def test_qos_windows(self, page, request, qos_cfg, extras=None):
        """Verify QoS performance on all Windows real devices for configured scenario."""
        qos_page = QosPage(page)
        instance_name = qos_page.execute_qos_flow(
            os_type="Windows",
            duration=qos_cfg["duration"],
            traffic_type=qos_cfg["traffic_type"],
            direction=qos_cfg["direction"],
            rate=qos_cfg["rate"],
            upstream_ip=Config.UPSTREAM,
            tos_list=qos_cfg["tos_list"],
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_qos_windows [{qos_cfg['label']}] completed instance: {instance_name}")

    @pytest.mark.p0
    @pytest.mark.parametrize("qos_cfg", Config.get_qos_test_combinations(), ids=lambda c: c["label"])
    def test_qos_linux(self, page, request, qos_cfg, extras=None):
        """Verify QoS performance on all Linux real devices for configured scenario."""
        qos_page = QosPage(page)
        instance_name = qos_page.execute_qos_flow(
            os_type="Linux",
            duration=qos_cfg["duration"],
            traffic_type=qos_cfg["traffic_type"],
            direction=qos_cfg["direction"],
            rate=qos_cfg["rate"],
            upstream_ip=Config.UPSTREAM,
            tos_list=qos_cfg["tos_list"],
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_qos_linux [{qos_cfg['label']}] completed instance: {instance_name}")

    @pytest.mark.p0
    @pytest.mark.parametrize("qos_cfg", Config.get_qos_test_combinations(), ids=lambda c: c["label"])
    def test_qos_mac(self, page, request, qos_cfg, extras=None):
        """Verify QoS performance on all Mac real devices for configured scenario."""
        qos_page = QosPage(page)
        instance_name = qos_page.execute_qos_flow(
            os_type="Mac",
            duration=qos_cfg["duration"],
            traffic_type=qos_cfg["traffic_type"],
            direction=qos_cfg["direction"],
            rate=qos_cfg["rate"],
            upstream_ip=Config.UPSTREAM,
            tos_list=qos_cfg["tos_list"],
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_qos_mac [{qos_cfg['label']}] completed instance: {instance_name}")

    @pytest.mark.p0
    @pytest.mark.parametrize("qos_cfg", Config.get_qos_test_combinations(), ids=lambda c: c["label"])
    def test_qos_all(self, page, request, qos_cfg, extras=None):
        """Verify QoS performance across real devices running different supported OS types."""
        qos_page = QosPage(page)
        instance_name = qos_page.execute_qos_flow(
            os_type="All Devices",
            duration=qos_cfg["duration"],
            traffic_type=qos_cfg["traffic_type"],
            direction=qos_cfg["direction"],
            rate=qos_cfg["rate"],
            upstream_ip=Config.UPSTREAM,
            tos_list=qos_cfg["tos_list"],
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_qos_all [{qos_cfg['label']}] completed instance: {instance_name}")

    @pytest.mark.p0
    @pytest.mark.parametrize("qos_cfg", Config.get_qos_test_combinations(), ids=lambda c: c["label"])
    def test_qos_all_devices(self, page, request, qos_cfg, extras=None):
        """Alias for test_qos_all."""
        qos_page = QosPage(page)
        instance_name = qos_page.execute_qos_flow(
            os_type="All Devices",
            duration=qos_cfg["duration"],
            traffic_type=qos_cfg["traffic_type"],
            direction=qos_cfg["direction"],
            rate=qos_cfg["rate"],
            upstream_ip=Config.UPSTREAM,
            tos_list=qos_cfg["tos_list"],
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_qos_all_devices [{qos_cfg['label']}] completed instance: {instance_name}")
