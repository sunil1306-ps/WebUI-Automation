"""
Test Area: Throughput Performance Testing
Test File: tests/throughput/test_throughput.py

Verifies Throughput performance execution across device platforms:
- test_throughput_android
- test_throughput_windows
- test_throughput_linux
- test_throughput_mac
- test_throughput_all
"""
import pytest
from pages.throughput_page import ThroughputPage
from utils.config import Config


@pytest.fixture(autouse=True)
def skip_if_disabled(request):
    """Automatically skip tests if the throughput configuration scenario is disabled."""
    if "tp_cfg" in request.fixturenames:
        tp_cfg = request.getfixturevalue("tp_cfg")
        if tp_cfg and isinstance(tp_cfg, dict) and tp_cfg.get("dummy"):
            pytest.skip("Throughput scenario is disabled in configuration.")


def _attach_report_extras(page, extras):
    """Helper to attach PDF report link and test logs directly to pytest-html extras fixture."""
    if not extras:
        return

    # Add Backend validation status banner
    backend_status = getattr(page, "_backend_validation_status", "UNKNOWN")
    bg_color = "#d1e7dd" if backend_status == "PASS" else "#f8d7da"
    border_color = "#badbcc" if backend_status == "PASS" else "#f5c2c7"
    text_color = "#0f5132" if backend_status == "PASS" else "#842029"
    try:
        extras.append(extras.html(
            f"<div style='margin:10px 0;padding:10px;background:{bg_color};border:1px solid {border_color};border-radius:4px;color:{text_color};font-weight:bold;'>"
            f"🖥️ Backend Cross-Connect Validation: {backend_status}"
            f"</div>"
        ))
    except Exception as e:
        print(f"[WARNING] Could not attach Backend Status to extras: {e}")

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


# ── Scenario 1: Per-Client Load Throughput Tests (e.g. 10 Mbps Per Client) ─────

@pytest.mark.throughput
@pytest.mark.per_client
class TestThroughputPerClient:
    """Per-Client Load Scenario (wc_per_client_load)."""

    @pytest.mark.p0
    @pytest.mark.parametrize("tp_cfg", Config.get_per_client_combinations(), ids=lambda c: c["label"])
    def test_throughput_android(self, page, request, extras, tp_cfg):
        tp_page = ThroughputPage(page)
        instance_name = tp_page.execute_throughput_flow(
            os_type="Android",
            duration=tp_cfg.get("duration", 1),
            traffic_type=tp_cfg["traffic_type"],
            direction=tp_cfg["direction"],
            rate=tp_cfg["rate"],
            packet_size=Config.THROUGHPUT_PACKET_SIZE,
            load_type="per-client",
            upstream_ip=Config.UPSTREAM,
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_throughput_per_client_android [{tp_cfg['label']}] completed: {instance_name}")

    @pytest.mark.p0
    @pytest.mark.parametrize("tp_cfg", Config.get_per_client_combinations(), ids=lambda c: c["label"])
    def test_throughput_windows(self, page, request, extras, tp_cfg):
        tp_page = ThroughputPage(page)
        instance_name = tp_page.execute_throughput_flow(
            os_type="Windows",
            duration=tp_cfg.get("duration", 1),
            traffic_type=tp_cfg["traffic_type"],
            direction=tp_cfg["direction"],
            rate=tp_cfg["rate"],
            packet_size=Config.THROUGHPUT_PACKET_SIZE,
            load_type="per-client",
            upstream_ip=Config.UPSTREAM,
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_throughput_per_client_windows [{tp_cfg['label']}] completed: {instance_name}")

    @pytest.mark.p0
    @pytest.mark.parametrize("tp_cfg", Config.get_per_client_combinations(), ids=lambda c: c["label"])
    def test_throughput_linux(self, page, request, extras, tp_cfg):
        tp_page = ThroughputPage(page)
        instance_name = tp_page.execute_throughput_flow(
            os_type="Linux",
            duration=tp_cfg.get("duration", 1),
            traffic_type=tp_cfg["traffic_type"],
            direction=tp_cfg["direction"],
            rate=tp_cfg["rate"],
            packet_size=Config.THROUGHPUT_PACKET_SIZE,
            load_type="per-client",
            upstream_ip=Config.UPSTREAM,
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_throughput_per_client_linux [{tp_cfg['label']}] completed: {instance_name}")

    @pytest.mark.p0
    @pytest.mark.parametrize("tp_cfg", Config.get_per_client_combinations(), ids=lambda c: c["label"])
    def test_throughput_mac(self, page, request, extras, tp_cfg):
        tp_page = ThroughputPage(page)
        instance_name = tp_page.execute_throughput_flow(
            os_type="Mac",
            duration=tp_cfg.get("duration", 1),
            traffic_type=tp_cfg["traffic_type"],
            direction=tp_cfg["direction"],
            rate=tp_cfg["rate"],
            packet_size=Config.THROUGHPUT_PACKET_SIZE,
            load_type="per-client",
            upstream_ip=Config.UPSTREAM,
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_throughput_per_client_mac [{tp_cfg['label']}] completed: {instance_name}")

    @pytest.mark.p0
    @pytest.mark.parametrize("tp_cfg", Config.get_per_client_combinations(), ids=lambda c: c["label"])
    def test_throughput_all(self, page, request, extras, tp_cfg):
        tp_page = ThroughputPage(page)
        instance_name = tp_page.execute_throughput_flow(
            os_type="All Devices",
            duration=tp_cfg.get("duration", 1),
            traffic_type=tp_cfg["traffic_type"],
            direction=tp_cfg["direction"],
            rate=tp_cfg["rate"],
            packet_size=Config.THROUGHPUT_PACKET_SIZE,
            load_type="per-client",
            upstream_ip=Config.UPSTREAM,
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_throughput_per_client_all [{tp_cfg['label']}] completed: {instance_name}")


# ── Scenario 2: Intended Load Throughput Tests (e.g. 1 Gbps / 1000 Mbps Load) ──

@pytest.mark.throughput
@pytest.mark.intended
class TestThroughputIntended:
    """Intended Load Scenario (wc_intended_load)."""

    @pytest.mark.p0
    @pytest.mark.parametrize("tp_cfg", Config.get_intended_combinations(), ids=lambda c: c["label"])
    def test_throughput_android(self, page, request, extras, tp_cfg):
        tp_page = ThroughputPage(page)
        instance_name = tp_page.execute_throughput_flow(
            os_type="Android",
            duration=tp_cfg.get("duration", 1),
            traffic_type=tp_cfg["traffic_type"],
            direction=tp_cfg["direction"],
            rate=tp_cfg["rate"],
            packet_size=Config.THROUGHPUT_PACKET_SIZE,
            load_type="intended",
            upstream_ip=Config.UPSTREAM,
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_throughput_intended_android [{tp_cfg['label']}] completed: {instance_name}")

    @pytest.mark.p0
    @pytest.mark.parametrize("tp_cfg", Config.get_intended_combinations(), ids=lambda c: c["label"])
    def test_throughput_windows(self, page, request, extras, tp_cfg):
        tp_page = ThroughputPage(page)
        instance_name = tp_page.execute_throughput_flow(
            os_type="Windows",
            duration=tp_cfg.get("duration", 1),
            traffic_type=tp_cfg["traffic_type"],
            direction=tp_cfg["direction"],
            rate=tp_cfg["rate"],
            packet_size=Config.THROUGHPUT_PACKET_SIZE,
            load_type="intended",
            upstream_ip=Config.UPSTREAM,
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_throughput_intended_windows [{tp_cfg['label']}] completed: {instance_name}")

    @pytest.mark.p0
    @pytest.mark.parametrize("tp_cfg", Config.get_intended_combinations(), ids=lambda c: c["label"])
    def test_throughput_linux(self, page, request, extras, tp_cfg):
        tp_page = ThroughputPage(page)
        instance_name = tp_page.execute_throughput_flow(
            os_type="Linux",
            duration=tp_cfg.get("duration", 1),
            traffic_type=tp_cfg["traffic_type"],
            direction=tp_cfg["direction"],
            rate=tp_cfg["rate"],
            packet_size=Config.THROUGHPUT_PACKET_SIZE,
            load_type="intended",
            upstream_ip=Config.UPSTREAM,
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_throughput_intended_linux [{tp_cfg['label']}] completed: {instance_name}")

    @pytest.mark.p0
    @pytest.mark.parametrize("tp_cfg", Config.get_intended_combinations(), ids=lambda c: c["label"])
    def test_throughput_mac(self, page, request, extras, tp_cfg):
        tp_page = ThroughputPage(page)
        instance_name = tp_page.execute_throughput_flow(
            os_type="Mac",
            duration=tp_cfg.get("duration", 1),
            traffic_type=tp_cfg["traffic_type"],
            direction=tp_cfg["direction"],
            rate=tp_cfg["rate"],
            packet_size=Config.THROUGHPUT_PACKET_SIZE,
            load_type="intended",
            upstream_ip=Config.UPSTREAM,
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_throughput_intended_mac [{tp_cfg['label']}] completed: {instance_name}")

    @pytest.mark.p0
    @pytest.mark.parametrize("tp_cfg", Config.get_intended_combinations(), ids=lambda c: c["label"])
    def test_throughput_all(self, page, request, extras, tp_cfg):
        tp_page = ThroughputPage(page)
        instance_name = tp_page.execute_throughput_flow(
            os_type="All Devices",
            duration=tp_cfg.get("duration", 1),
            traffic_type=tp_cfg["traffic_type"],
            direction=tp_cfg["direction"],
            rate=tp_cfg["rate"],
            packet_size=Config.THROUGHPUT_PACKET_SIZE,
            load_type="intended",
            upstream_ip=Config.UPSTREAM,
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_throughput_intended_all [{tp_cfg['label']}] completed: {instance_name}")
