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
    """No-op as attachments are handled automatically by conftest.py hook."""
    pass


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
    def test_throughput_all_devices(self, page, request, extras, tp_cfg):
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
    def test_throughput_all_devices(self, page, request, extras, tp_cfg):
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
