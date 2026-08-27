"""
Test Area: Real Browser Performance Testing
Test File: tests/real_browser/test_real_browser.py

Verifies DUT performance when real devices access websites (e.g. Google) using real browser traffic:
- test_real_browser_android
- test_real_browser_windows
- test_real_browser_linux
- test_real_browser_mac
- test_real_browser_all_devices (all real devices across supported OS types)
"""
import pytest
import allure
from pages.real_browser_page import RealBrowserPage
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


@pytest.mark.real_browser
@allure.epic("Application & Browser Performance")
@allure.feature("Real Browser Web Traffic")
class TestRealBrowser:
    """Validate DUT performance when real devices access websites using real browser traffic."""

    @pytest.mark.p0
    @allure.story("Real Browser - Android Devices")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.parametrize("rb_cfg", Config.get_real_browser_test_combinations(), ids=lambda c: c["label"])
    def test_real_browser_android(self, page, request, extras, rb_cfg):
        """Verify Real Browser performance on all Android real devices accessing target URL."""
        rb_page = RealBrowserPage(page)
        instance_name = rb_page.execute_real_browser_flow(
            os_type="Android",
            target_url=rb_cfg["target_url"],
            count=rb_cfg["count"],
            duration=rb_cfg["duration"],
            upstream_ip=Config.UPSTREAM,
            epfv=rb_cfg["epfv"],
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_real_browser_android [{rb_cfg['label']}] completed instance: {instance_name}")

    @pytest.mark.p0
    @pytest.mark.parametrize("rb_cfg", Config.get_real_browser_test_combinations(), ids=lambda c: c["label"])
    def test_real_browser_windows(self, page, request, extras, rb_cfg):
        """Verify Real Browser performance on all Windows real devices accessing target URL."""
        rb_page = RealBrowserPage(page)
        instance_name = rb_page.execute_real_browser_flow(
            os_type="Windows",
            target_url=rb_cfg["target_url"],
            count=rb_cfg["count"],
            duration=rb_cfg["duration"],
            upstream_ip=Config.UPSTREAM,
            epfv=rb_cfg["epfv"],
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_real_browser_windows [{rb_cfg['label']}] completed instance: {instance_name}")

    @pytest.mark.p0
    @pytest.mark.parametrize("rb_cfg", Config.get_real_browser_test_combinations(), ids=lambda c: c["label"])
    def test_real_browser_linux(self, page, request, extras, rb_cfg):
        """Verify Real Browser performance on all Linux real devices accessing target URL."""
        rb_page = RealBrowserPage(page)
        instance_name = rb_page.execute_real_browser_flow(
            os_type="Linux",
            target_url=rb_cfg["target_url"],
            count=rb_cfg["count"],
            duration=rb_cfg["duration"],
            upstream_ip=Config.UPSTREAM,
            epfv=rb_cfg["epfv"],
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_real_browser_linux [{rb_cfg['label']}] completed instance: {instance_name}")

    @pytest.mark.p0
    @pytest.mark.parametrize("rb_cfg", Config.get_real_browser_test_combinations(), ids=lambda c: c["label"])
    def test_real_browser_mac(self, page, request, extras, rb_cfg):
        """Verify Real Browser performance on all Mac real devices accessing target URL."""
        rb_page = RealBrowserPage(page)
        instance_name = rb_page.execute_real_browser_flow(
            os_type="Mac",
            target_url=rb_cfg["target_url"],
            count=rb_cfg["count"],
            duration=rb_cfg["duration"],
            upstream_ip=Config.UPSTREAM,
            epfv=rb_cfg["epfv"],
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_real_browser_mac [{rb_cfg['label']}] completed instance: {instance_name}")

    @pytest.mark.p0
    @pytest.mark.parametrize("rb_cfg", Config.get_real_browser_test_combinations(), ids=lambda c: c["label"])
    def test_real_browser_all_devices(self, page, request, extras, rb_cfg):
        """Verify Real Browser performance across real devices running different supported OS types simultaneously."""
        rb_page = RealBrowserPage(page)
        instance_name = rb_page.execute_real_browser_flow(
            os_type="All Devices",
            target_url=rb_cfg["target_url"],
            count=rb_cfg["count"],
            duration=rb_cfg["duration"],
            upstream_ip=Config.UPSTREAM,
            epfv=rb_cfg["epfv"],
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_real_browser_all_devices [{rb_cfg['label']}] completed instance: {instance_name}")
