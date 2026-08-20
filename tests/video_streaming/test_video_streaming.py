"""
Test Area: Video Streaming Performance Testing
Test File: tests/video_streaming/test_video_streaming.py

Verifies DUT performance with real devices streaming video:
- DASH streaming (TestVideoStreamingDash)
- Progressive streaming (TestVideoStreamingProgressive)
- HLS streaming (TestVideoStreamingHls)
"""
import pytest
from pages.video_streaming_page import VideoStreamingPage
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


# ── 1. DASH Video Streaming Scenario ──────────────────────────────────────────

@pytest.mark.video_streaming
@pytest.mark.dash
class TestVideoStreamingDash:
    """Validate DUT performance with real devices streaming video using DASH streaming."""

    @pytest.mark.p0
    @pytest.mark.parametrize("vs_cfg", Config.get_video_streaming_dash_combinations(), ids=lambda c: c["label"])
    def test_video_streaming_dash_android(self, page, request, extras, vs_cfg):
        """Verify DASH video streaming performance on all Android real devices."""
        vs_page = VideoStreamingPage(page)
        instance_name = vs_page.execute_video_streaming_flow(
            os_type="Android",
            video_url=vs_cfg["video_url"],
            media_source="dash",
            media_quality=vs_cfg["media_quality"],
            duration=vs_cfg["duration"],
            upstream_ip=Config.UPSTREAM,
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_video_streaming_dash_android [{vs_cfg['label']}] completed instance: {instance_name}")

    @pytest.mark.p0
    @pytest.mark.parametrize("vs_cfg", Config.get_video_streaming_dash_combinations(), ids=lambda c: c["label"])
    def test_video_streaming_dash_windows(self, page, request, extras, vs_cfg):
        """Verify DASH video streaming performance on all Windows real devices."""
        vs_page = VideoStreamingPage(page)
        instance_name = vs_page.execute_video_streaming_flow(
            os_type="Windows",
            video_url=vs_cfg["video_url"],
            media_source="dash",
            media_quality=vs_cfg["media_quality"],
            duration=vs_cfg["duration"],
            upstream_ip=Config.UPSTREAM,
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_video_streaming_dash_windows [{vs_cfg['label']}] completed instance: {instance_name}")

    @pytest.mark.p0
    @pytest.mark.parametrize("vs_cfg", Config.get_video_streaming_dash_combinations(), ids=lambda c: c["label"])
    def test_video_streaming_dash_linux(self, page, request, extras, vs_cfg):
        """Verify DASH video streaming performance on all Linux real devices."""
        vs_page = VideoStreamingPage(page)
        instance_name = vs_page.execute_video_streaming_flow(
            os_type="Linux",
            video_url=vs_cfg["video_url"],
            media_source="dash",
            media_quality=vs_cfg["media_quality"],
            duration=vs_cfg["duration"],
            upstream_ip=Config.UPSTREAM,
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_video_streaming_dash_linux [{vs_cfg['label']}] completed instance: {instance_name}")

    @pytest.mark.p0
    @pytest.mark.parametrize("vs_cfg", Config.get_video_streaming_dash_combinations(), ids=lambda c: c["label"])
    def test_video_streaming_dash_mac(self, page, request, extras, vs_cfg):
        """Verify DASH video streaming performance on all Mac real devices."""
        vs_page = VideoStreamingPage(page)
        instance_name = vs_page.execute_video_streaming_flow(
            os_type="Mac",
            video_url=vs_cfg["video_url"],
            media_source="dash",
            media_quality=vs_cfg["media_quality"],
            duration=vs_cfg["duration"],
            upstream_ip=Config.UPSTREAM,
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_video_streaming_dash_mac [{vs_cfg['label']}] completed instance: {instance_name}")

    @pytest.mark.p0
    @pytest.mark.parametrize("vs_cfg", Config.get_video_streaming_dash_combinations(), ids=lambda c: c["label"])
    def test_video_streaming_dash_all_devices(self, page, request, extras, vs_cfg):
        """Verify DASH video streaming performance across real devices running different supported OS types."""
        vs_page = VideoStreamingPage(page)
        instance_name = vs_page.execute_video_streaming_flow(
            os_type="All Devices",
            video_url=vs_cfg["video_url"],
            media_source="dash",
            media_quality=vs_cfg["media_quality"],
            duration=vs_cfg["duration"],
            upstream_ip=Config.UPSTREAM,
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_video_streaming_dash_all_devices [{vs_cfg['label']}] completed instance: {instance_name}")


# ── 2. Progressive Video Streaming Scenario ────────────────────────────────────

@pytest.mark.video_streaming
@pytest.mark.progressive
class TestVideoStreamingProgressive:
    """Validate DUT performance with real devices streaming video using Progressive streaming."""

    @pytest.mark.p0
    @pytest.mark.parametrize("vs_cfg", Config.get_video_streaming_progressive_combinations(), ids=lambda c: c["label"])
    def test_video_streaming_progressive_android(self, page, request, extras, vs_cfg):
        """Verify Progressive video streaming performance on all Android real devices."""
        vs_page = VideoStreamingPage(page)
        instance_name = vs_page.execute_video_streaming_flow(
            os_type="Android",
            video_url=vs_cfg["video_url"],
            media_source="progressive",
            media_quality=vs_cfg["media_quality"],
            duration=vs_cfg["duration"],
            upstream_ip=Config.UPSTREAM,
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_video_streaming_progressive_android [{vs_cfg['label']}] completed instance: {instance_name}")

    @pytest.mark.p0
    @pytest.mark.parametrize("vs_cfg", Config.get_video_streaming_progressive_combinations(), ids=lambda c: c["label"])
    def test_video_streaming_progressive_windows(self, page, request, extras, vs_cfg):
        """Verify Progressive video streaming performance on all Windows real devices."""
        vs_page = VideoStreamingPage(page)
        instance_name = vs_page.execute_video_streaming_flow(
            os_type="Windows",
            video_url=vs_cfg["video_url"],
            media_source="progressive",
            media_quality=vs_cfg["media_quality"],
            duration=vs_cfg["duration"],
            upstream_ip=Config.UPSTREAM,
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_video_streaming_progressive_windows [{vs_cfg['label']}] completed instance: {instance_name}")

    @pytest.mark.p0
    @pytest.mark.parametrize("vs_cfg", Config.get_video_streaming_progressive_combinations(), ids=lambda c: c["label"])
    def test_video_streaming_progressive_linux(self, page, request, extras, vs_cfg):
        """Verify Progressive video streaming performance on all Linux real devices."""
        vs_page = VideoStreamingPage(page)
        instance_name = vs_page.execute_video_streaming_flow(
            os_type="Linux",
            video_url=vs_cfg["video_url"],
            media_source="progressive",
            media_quality=vs_cfg["media_quality"],
            duration=vs_cfg["duration"],
            upstream_ip=Config.UPSTREAM,
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_video_streaming_progressive_linux [{vs_cfg['label']}] completed instance: {instance_name}")

    @pytest.mark.p0
    @pytest.mark.parametrize("vs_cfg", Config.get_video_streaming_progressive_combinations(), ids=lambda c: c["label"])
    def test_video_streaming_progressive_mac(self, page, request, extras, vs_cfg):
        """Verify Progressive video streaming performance on all Mac real devices."""
        vs_page = VideoStreamingPage(page)
        instance_name = vs_page.execute_video_streaming_flow(
            os_type="Mac",
            video_url=vs_cfg["video_url"],
            media_source="progressive",
            media_quality=vs_cfg["media_quality"],
            duration=vs_cfg["duration"],
            upstream_ip=Config.UPSTREAM,
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_video_streaming_progressive_mac [{vs_cfg['label']}] completed instance: {instance_name}")

    @pytest.mark.p0
    @pytest.mark.parametrize("vs_cfg", Config.get_video_streaming_progressive_combinations(), ids=lambda c: c["label"])
    def test_video_streaming_progressive_all_devices(self, page, request, extras, vs_cfg):
        """Verify Progressive video streaming performance across real devices running different supported OS types."""
        vs_page = VideoStreamingPage(page)
        instance_name = vs_page.execute_video_streaming_flow(
            os_type="All Devices",
            video_url=vs_cfg["video_url"],
            media_source="progressive",
            media_quality=vs_cfg["media_quality"],
            duration=vs_cfg["duration"],
            upstream_ip=Config.UPSTREAM,
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_video_streaming_progressive_all_devices [{vs_cfg['label']}] completed instance: {instance_name}")


# ── 3. HLS Video Streaming Scenario ───────────────────────────────────────────

@pytest.mark.video_streaming
@pytest.mark.hls
class TestVideoStreamingHls:
    """Validate DUT performance with real devices streaming video using HLS streaming."""

    @pytest.mark.p0
    @pytest.mark.parametrize("vs_cfg", Config.get_video_streaming_hls_combinations(), ids=lambda c: c["label"])
    def test_video_streaming_hls_android(self, page, request, extras, vs_cfg):
        """Verify HLS video streaming performance on all Android real devices."""
        vs_page = VideoStreamingPage(page)
        instance_name = vs_page.execute_video_streaming_flow(
            os_type="Android",
            video_url=vs_cfg["video_url"],
            media_source="hls",
            media_quality=vs_cfg["media_quality"],
            duration=vs_cfg["duration"],
            upstream_ip=Config.UPSTREAM,
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_video_streaming_hls_android [{vs_cfg['label']}] completed instance: {instance_name}")

    @pytest.mark.p0
    @pytest.mark.parametrize("vs_cfg", Config.get_video_streaming_hls_combinations(), ids=lambda c: c["label"])
    def test_video_streaming_hls_windows(self, page, request, extras, vs_cfg):
        """Verify HLS video streaming performance on all Windows real devices."""
        vs_page = VideoStreamingPage(page)
        instance_name = vs_page.execute_video_streaming_flow(
            os_type="Windows",
            video_url=vs_cfg["video_url"],
            media_source="hls",
            media_quality=vs_cfg["media_quality"],
            duration=vs_cfg["duration"],
            upstream_ip=Config.UPSTREAM,
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_video_streaming_hls_windows [{vs_cfg['label']}] completed instance: {instance_name}")

    @pytest.mark.p0
    @pytest.mark.parametrize("vs_cfg", Config.get_video_streaming_hls_combinations(), ids=lambda c: c["label"])
    def test_video_streaming_hls_linux(self, page, request, extras, vs_cfg):
        """Verify HLS video streaming performance on all Linux real devices."""
        vs_page = VideoStreamingPage(page)
        instance_name = vs_page.execute_video_streaming_flow(
            os_type="Linux",
            video_url=vs_cfg["video_url"],
            media_source="hls",
            media_quality=vs_cfg["media_quality"],
            duration=vs_cfg["duration"],
            upstream_ip=Config.UPSTREAM,
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_video_streaming_hls_linux [{vs_cfg['label']}] completed instance: {instance_name}")

    @pytest.mark.p0
    @pytest.mark.parametrize("vs_cfg", Config.get_video_streaming_hls_combinations(), ids=lambda c: c["label"])
    def test_video_streaming_hls_mac(self, page, request, extras, vs_cfg):
        """Verify HLS video streaming performance on all Mac real devices."""
        vs_page = VideoStreamingPage(page)
        instance_name = vs_page.execute_video_streaming_flow(
            os_type="Mac",
            video_url=vs_cfg["video_url"],
            media_source="hls",
            media_quality=vs_cfg["media_quality"],
            duration=vs_cfg["duration"],
            upstream_ip=Config.UPSTREAM,
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_video_streaming_hls_mac [{vs_cfg['label']}] completed instance: {instance_name}")

    @pytest.mark.p0
    @pytest.mark.parametrize("vs_cfg", Config.get_video_streaming_hls_combinations(), ids=lambda c: c["label"])
    def test_video_streaming_hls_all_devices(self, page, request, extras, vs_cfg):
        """Verify HLS video streaming performance across real devices running different supported OS types."""
        vs_page = VideoStreamingPage(page)
        instance_name = vs_page.execute_video_streaming_flow(
            os_type="All Devices",
            video_url=vs_cfg["video_url"],
            media_source="hls",
            media_quality=vs_cfg["media_quality"],
            duration=vs_cfg["duration"],
            upstream_ip=Config.UPSTREAM,
            request=request,
        )
        _attach_report_extras(page, extras)
        print(f"[PASS] test_video_streaming_hls_all_devices [{vs_cfg['label']}] completed instance: {instance_name}")
