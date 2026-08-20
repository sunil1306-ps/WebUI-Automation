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
from pages.interop_page import InteropPage
from utils.config import Config


def _attach_report_extras(page, extras):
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


@pytest.mark.interop
class TestInterop:
    """Validate DUT interoperability performance across real devices running different supported OS types."""

    @pytest.mark.p0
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
