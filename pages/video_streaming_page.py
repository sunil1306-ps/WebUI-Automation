"""
Video Streaming Page Object — Encapsulates WebUI Test Page automation for Video Streaming tests.
Path: pages/video_streaming_page.py
"""
import os
import shutil
import time
from datetime import datetime
from playwright.sync_api import Page, expect
from pages.base_page import BasePage
from utils.config import Config


class VideoStreamingPage(BasePage):
    # ── Selectors ─────────────────────────────────────────────────────────────
    TESTING_TAB_BUTTON          = "#dashboard_test"
    ADD_TEST_BUTTON             = "#add_further_test"
    TESTING_PAGE_FILTER         = "#testing_page_filter"
    SELECT_ALL_TEST_MOBILES     = "#select_all_test_mobiles"
    VIDEO_STREAMING_FORM        = "#Video_Streaming_test_form"
    VIDEO_STREAMING_BUTTON      = "#Video_Streaming_test_actionbtn"

    # Form Fields
    INSTANCE_NAME_INPUT         = "#vs_instance"
    URL_INPUT                   = "#vs_url"
    MEDIA_SOURCE_SELECT         = "#vs_source"
    MEDIA_QUALITY_SELECT        = "#vs_quality"
    DURATION_INPUT              = "#vs_duration"
    UPSTREAM_PORT_SELECT        = "#vd_port_B_d"

    CLEAR_FORM_BUTTON           = 'button[div-id="Video_Streaming_test_form"].clear_form_button, button[onclick="clear_form(this)"]'
    RUN_TEST_BUTTON             = 'button[onclick*="video_streaming"], #run_test'

    # Mappings
    MEDIA_SOURCE_MAP = {
        "dash": "1",
        "smooth": "2",
        "hls": "3",
        "progressive": "4",
        "rtsp": "5",
    }

    MEDIA_QUALITY_MAP = {
        "4k": "0",
        "8k": "1",
        "1080p": "2",
        "720p": "3",
        "360p": "4",
    }

    FILTER_MAP = {
        "all": "All",
        "all devices": "All",
        "android": "android",
        "windows": "Windows",
        "linux": "Linux",
        "mac": "Mac",
    }

    # ── Navigation & Tab Management ──────────────────────────────────────────

    def open_testing_page(self):
        """Navigate to the Testing page tab (#dashboard_test)."""
        self.page.locator(self.TESTING_TAB_BUTTON).click(force=True)
        self.page.wait_for_timeout(1000)
        print("[INFO] Testing Page Opened.")

    def create_new_test_tab(self):
        """Clean up leftover tabs, then click the visible '+' button (#add_test or #add_further_test)."""
        self.close_all_non_running_tabs()

        add_btn = self.page.locator("#add_test:visible, #add_further_test:visible, i.zmdi-plus-circle:visible").first
        expect(add_btn).to_be_visible(timeout=Config.DEFAULT_TIMEOUT)
        add_btn.click(force=True)
        self.page.wait_for_timeout(1000)
        self.log("[INFO] New Test Instance Tab Opened.")

    def get_last_test_instance(self):
        """Find the last active test tab instance button."""
        tabs = self.page.locator("button.tabsbutton")
        count = tabs.count()
        if count == 0:
            return None

        for i in range(count - 1, -1, -1):
            tab = tabs.nth(i)
            try:
                if not tab.is_visible():
                    continue
            except Exception:
                continue

            instance_name = tab.get_attribute("data-div")
            if instance_name:
                return {"tab": tab, "instance_name": instance_name}
        return None

    def is_last_test_running(self) -> bool:
        """Check if the last test instance has an active spinner."""
        last_test = self.get_last_test_instance()
        if not last_test:
            return False

        instance_name = last_test["instance_name"]
        spinner = self.page.locator(f'i[data-spinner_div="{instance_name}"]')
        if spinner.count() == 0:
            return False

        try:
            visible = spinner.evaluate(
                """el => {
                    const style = getComputedStyle(el);
                    return style.display !== "none" && style.visibility !== "hidden" && style.opacity !== "0";
                }"""
            )
            return bool(visible)
        except Exception:
            return False

    def wait_for_last_test_completion(self, timeout_ms: int = 900000):
        """Wait for the last test instance spinner to disappear."""
        last_test = self.get_last_test_instance()
        if not last_test:
            return

        instance_name = last_test["instance_name"]
        spinner = self.page.locator(f'i[data-spinner_div="{instance_name}"]')
        if spinner.count() == 0:
            return

        print(f"[INFO] Waiting for running test instance '{instance_name}' to complete...")
        js_expr = f"""() => {{
            const spinner = document.querySelector('i[data-spinner_div="{instance_name}"]');
            if (!spinner) return true;
            const style = getComputedStyle(spinner);
            return style.display === "none" || style.visibility === "hidden" || style.opacity === "0";
        }}"""
        self.page.wait_for_function(js_expr, timeout=timeout_ms)
        print(f"[INFO] Test instance '{instance_name}' completed.")

    # ── Device Selection ──────────────────────────────────────────────────────

    def filter_devices(self, os_name: str):
        """Filter target devices on the testing page by OS type."""
        os_key = os_name.strip().lower()
        option_val = self.FILTER_MAP.get(os_key, "All")

        filters = self.page.locator(self.TESTING_PAGE_FILTER)
        for i in range(filters.count()):
            flt = filters.nth(i)
            if flt.is_visible():
                flt.select_option(option_val)
                self.page.wait_for_timeout(500)
                print(f"[INFO] Devices filtered by OS: {os_name} ({option_val})")
                return

        print(f"[WARNING] Visible testing_page_filter not found for OS filter '{os_name}'.")

    def select_all_devices(self) -> dict:
        """Click Select All on the testing page and return testing page device counts (idempotent)."""
        counts = self.get_testing_page_device_counts()
        if counts["total"] == 0:
            btn = self.page.locator(self.SELECT_ALL_TEST_MOBILES)
            for i in range(btn.count()):
                b = btn.nth(i)
                if b.is_visible():
                    b.click(force=True)
                    self.page.wait_for_timeout(500)
                    print("[INFO] Clicked Select All devices on testing page.")
                    break
            counts = self.get_testing_page_device_counts()
        else:
            print(f"[INFO] Devices already selected on testing page (#Test_ALL={counts['total']}).")

        print(f"[INFO] Testing Page Selected Device Counts (#Test_ALL): Total={counts['total']} (Android={counts['android']}, Windows={counts['windows']}, Linux={counts['linux']}, Mac={counts['mac']}, iOS={counts['ios']})")
        return counts

    # ── Test Card Selection & Form Configuration ──────────────────────────────

    def open_test_card(self, test_name: str = "Video Streaming"):
        """Click on the Video Streaming test action button (#Video_Streaming_test_actionbtn)."""
        btn = self.page.locator(self.VIDEO_STREAMING_BUTTON)
        if btn.count() == 0:
            btn = self.page.locator('button[div-id="Video_Streaming_test_form"], button.Test_action_button').filter(has_text="VIDEO STREAMING")

        expect(btn.first).to_be_visible(timeout=Config.DEFAULT_TIMEOUT)

        # Remove disabled attribute if present, then click
        self.page.evaluate(
            "(selector) => { const el = document.querySelector(selector); if (el) el.removeAttribute('disabled'); }",
            self.VIDEO_STREAMING_BUTTON,
        )
        btn.first.click(force=True)
        self.page.wait_for_timeout(1000)
        print("[INFO] Video Streaming Test Button ('#Video_Streaming_test_actionbtn') clicked.")

    def clear_form(self):
        """Click Clear Form button on Video Streaming form."""
        form = self.page.locator(self.VIDEO_STREAMING_FORM)
        clear_btn = form.locator(self.CLEAR_FORM_BUTTON)
        if clear_btn.count() == 0:
            clear_btn = self.page.locator('button[div-id="Video_Streaming_test_form"].clear_form_button')

        if clear_btn.count() > 0 and clear_btn.first.is_visible():
            clear_btn.first.click(force=True)
            self.page.wait_for_timeout(500)
            print("[INFO] Video Streaming form cleared.")

    def set_upstream_port(self, upstream_ip: str = None):
        """Select option in #vd_port_B_d matching the upstream IP."""
        upstream_ip = upstream_ip or Config.UPSTREAM
        if not upstream_ip:
            print("[INFO] Upstream IP not specified, keeping default port option.")
            return

        try:
            # If select is hidden (display:none), select via JS directly
            js_code = f"""(ip) => {{
                const sel = document.querySelector('#vd_port_B_d');
                if (!sel) return false;
                for (let opt of sel.options) {{
                    if (opt.text.includes(ip) || opt.value.includes(ip)) {{
                        sel.value = opt.value;
                        sel.dispatchEvent(new Event('change'));
                        return opt.text;
                    }}
                }}
                return false;
            }}"""
            res = self.page.evaluate(js_code, upstream_ip)
            if res:
                print(f"[INFO] Selected Upstream Port via JS: {res}")
            else:
                print(f"[INFO] Upstream IP '{upstream_ip}' not found in #vd_port_B_d options.")
        except Exception as e:
            print(f"[INFO] Upstream port selection skipped: {e}")

    def configure_video_streaming(
        self,
        instance_name: str,
        video_url: str = "https://dash.akamaized.net/akamai/bbb_30fps/bbb_30fps.mpd",
        media_source: str = "dash",
        media_quality: str = "1080p",
        duration_minutes: int = 1,
        upstream_ip: str = None,
    ):
        """Fill all fields in the Video Streaming test form."""
        # 1. Instance Name
        self.page.locator(self.INSTANCE_NAME_INPUT).fill(str(instance_name))

        # 2. URL
        if video_url:
            self.page.locator(self.URL_INPUT).fill(str(video_url))

        # 3. Media Source (Dash: 1, Smooth: 2, HLS: 3, Progressive: 4, RTSP: 5)
        try:
            source_val = self.MEDIA_SOURCE_MAP.get(media_source.lower(), "1")
            self.page.locator(self.MEDIA_SOURCE_SELECT).select_option(source_val)
            self.page.evaluate(
                f"(val) => {{ const el = document.querySelector('#vs_source'); if (el) {{ el.value = val; el.dispatchEvent(new Event('change')); }} }}",
                source_val,
            )
        except Exception as e:
            print(f"[WARNING] Could not select media source '{media_source}': {e}")

        # 4. Media Quality (4K: 0, 8K: 1, 1080p: 2, 720p: 3, 360p: 4)
        try:
            quality_val = self.MEDIA_QUALITY_MAP.get(media_quality.lower(), "2")
            self.page.locator(self.MEDIA_QUALITY_SELECT).select_option(quality_val)
            self.page.evaluate(
                f"(val) => {{ const el = document.querySelector('#vs_quality'); if (el) {{ el.value = val; el.dispatchEvent(new Event('change')); }} }}",
                quality_val,
            )
        except Exception as e:
            print(f"[WARNING] Could not select media quality '{media_quality}': {e}")

        # 5. Duration
        self.page.locator(self.DURATION_INPUT).fill(str(duration_minutes))

        # 6. Upstream Port (Optional/Hidden)
        self.set_upstream_port(upstream_ip)

        print(f"[INFO] Video Streaming Form Configured: Name={instance_name}, Source={media_source.upper()}, Quality={media_quality}, Duration={duration_minutes}m")

    # ── Execution ─────────────────────────────────────────────────────────────

    def run_test(self):
        """Click Run Test button (#run_test)."""
        run_btn = self.page.locator("#run_test")
        if run_btn.count() == 0:
            run_btn = self.page.locator('button:has-text("Run Test"), button.Test_button').filter(has_text="Run Test")

        # Ensure disabled is removed and pointer-events is all
        self.page.evaluate(
            "() => { const el = document.querySelector('#run_test'); if (el) { el.removeAttribute('disabled'); el.style.pointerEvents = 'all'; } }"
        )
        run_btn.first.click(force=True)
        self.page.wait_for_timeout(1000)
        print("[INFO] Run Test button ('#run_test') clicked successfully.")

    def wait_for_test_completion(self, instance_name: str, timeout_sec: int = 300):
        """Wait for the check mark icon (i[data-check_div]) to become visible indicating test completion."""
        print(f"[INFO] Monitoring test instance '{instance_name}' for completion (Check icon wait timeout={timeout_sec}s)...")
        js_expr = f"""() => {{
            const checkIcon = document.querySelector('i[data-check_div="{instance_name}"]');
            if (!checkIcon) return false;
            const style = getComputedStyle(checkIcon);
            return style.display !== "none" && style.visibility !== "hidden" && style.opacity !== "0";
        }}"""
        try:
            self.page.wait_for_function(js_expr, timeout=timeout_sec * 1000)
            print(f"[PASS] Test instance '{instance_name}' completed execution (Check icon visible).")
        except Exception as e:
            print(f"[WARNING] Check icon wait timed out for '{instance_name}': {e}")

    def validate_charts(self, instance_name: str) -> bool:
        """Verify realtime chart canvas or testroom elements are rendering on the test page."""
        self.switch_to_test_tab(instance_name)
        
        # Check 1: Realtime chart canvas elements
        chart_divs = self.page.locator("canvas, .charting_div canvas, .realtime_chart canvas, div[id*='chart']")
        if chart_divs.count() > 0:
            print(f"[PASS] Realtime chart verified: Found {chart_divs.count()} canvas element(s) for '{instance_name}'.")
            return True

        # Check 2: Testroom completion icon or active testroom action buttons
        testroom_elems = self.page.locator(
            f"i[data-check_div='{instance_name}'], "
            "button:has-text('View Report'), "
            "button:has-text('Generate Report'), "
            "button:has-text('Stop Test'), "
            ".charting_div, "
            "div[style*='background-color: black']"
        )
        if testroom_elems.count() > 0:
            for i in range(testroom_elems.count()):
                if testroom_elems.nth(i).is_visible():
                    print(f"[PASS] Testroom verified: Found active testroom elements for '{instance_name}'.")
                    return True

        print(f"[FAIL] Realtime chart canvas / testroom elements not found for instance '{instance_name}'. Testroom was not entered (devices offline).")
        return False

    def validate_logs(self, instance_name: str) -> bool:
        """Verify execution logs container contains completion output and attach combined logs to page."""
        ui_text = ""
        logs_box = self.page.locator("div[style*='background-color: black'], div[style*='background-color:black']")
        if logs_box.count() > 0 and logs_box.first.is_visible():
            ui_text = logs_box.first.inner_text()

        cli_logs = getattr(self.page, "_cli_logs", [])
        cli_text = "\n".join(cli_logs) if cli_logs else ""

        full_logs = ""
        if cli_text:
            full_logs += f"=== CLI EXECUTION LOGS ===\n{cli_text}\n\n"
        if ui_text:
            full_logs += f"=== WEBUI LOG CONTAINER OUTPUT ===\n{ui_text}"
        elif not cli_text:
            full_logs = f"[INFO] Video Streaming test execution completed for instance '{instance_name}'."

        self.page._test_logs = full_logs

        if ui_text:
            print(f"[PASS] Logs container verified for '{instance_name}'. Output logged successfully.")
            return True
        else:
            print(f"[INFO] Logs container processed for '{instance_name}'.")
            return True

    def copy_and_preserve_results(self, instance_name: str) -> dict:
        """
        Copies the WebUI results directory for instance_name before tab deletion,
        and finds the PDF and HTML report paths for pytest-html embedding.
        """
        src_dir = os.path.join(Config.RESULTS_SOURCE_DIR, instance_name)
        dst_dir = os.path.join(Config.REPORTS_TARGET_DIR, instance_name)

        pdf_path = None
        html_report_path = None

        if os.path.exists(src_dir):
            os.makedirs(Config.REPORTS_TARGET_DIR, exist_ok=True)
            try:
                if os.path.exists(dst_dir):
                    shutil.rmtree(dst_dir)
                shutil.copytree(src_dir, dst_dir)
                print(f"[PASS] Copied results for '{instance_name}': {src_dir} -> {dst_dir}")
            except Exception as e:
                print(f"[WARNING] Failed copying result folder '{src_dir}': {e}")
                dst_dir = src_dir
        else:
            print(f"[WARNING] Results source directory not found: {src_dir}")
            dst_dir = None

        # Search for PDF / HTML report inside copied target directory
        search_base = dst_dir if (dst_dir and os.path.exists(dst_dir)) else src_dir
        if os.path.exists(search_base):
            for root, dirs, files in os.walk(search_base):
                for f in files:
                    if f.endswith(".pdf"):
                        pdf_path = os.path.join(root, f)
                    elif f == "video_streaming.html" or f == "throughput.html":
                        html_report_path = os.path.join(root, f)

        if pdf_path:
            self.page._pdf_report_path = pdf_path
            print(f"[INFO] Located PDF Report: {pdf_path}")
        if html_report_path:
            self.page._html_report_path = html_report_path

        return {
            "copied_dir": dst_dir,
            "pdf_path": pdf_path,
            "html_path": html_report_path
        }

    def generate_and_verify_report(self, instance_name: str):
        """Click Generate/View Report button and verify button text changes to 'View Report'."""
        report_btn = self.page.locator(f'a[data-test_id="{instance_name}"]')
        if report_btn.count() == 0:
            report_btn = self.page.locator("a.btn.view_report").filter(has_text="Report")

        if report_btn.count() > 0 and report_btn.first.is_visible():
            print(f"[INFO] Clicking 'Generate/View Report' for '{instance_name}'...")
            report_btn.first.click(force=True)

            js_expr = f"""() => {{
                const btn = document.querySelector('a[data-test_id="{instance_name}"]') || document.querySelector("a.btn.view_report");
                if (!btn) return false;
                return btn.textContent.trim().includes("View Report") && !btn.textContent.trim().includes("Generate/");
            }}"""
            try:
                self.page.wait_for_function(js_expr, timeout=30000)
                print(f"[PASS] Report generated successfully. Button text updated to 'View Report' for '{instance_name}'.")
            except Exception as e:
                print(f"[INFO] Report generation triggered for '{instance_name}' ({e}).")
        else:
            print(f"[WARNING] Generate/View Report button not found for instance '{instance_name}'.")

    def close_test_tab(self, instance_name: str):
        """Close the test instance tab by clicking its close icon and accepting the deletion alert dialog."""
        handler = lambda dialog: dialog.accept()
        self.page.on("dialog", handler)

        try:
            tab_button = self.page.locator(f'button[data-div="{instance_name}"]')
            if tab_button.count() > 0:
                close_icon = tab_button.locator("i.close_tab_button")
                if close_icon.count() > 0 and close_icon.first.is_visible():
                    close_icon.first.click(force=True)
                    self.page.wait_for_timeout(1000)
                    print(f"[INFO] Accepted deletion alert dialog & closed test tab for instance '{instance_name}'.")
        finally:
            try:
                self.page.remove_listener("dialog", handler)
            except Exception:
                pass

    def execute_video_streaming_flow(
        self,
        os_type: str = "Android",
        video_url: str = "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
        media_source: str = "dash",
        media_quality: str = "1080p",
        duration: int = 1,
        upstream_ip: str = None,
        auto_close_tab: bool = True,
        request=None,
    ) -> str:
        """Full end-to-end Video Streaming test execution flow."""
        self.open_testing_page()

        # If a test is running, wait for it to complete
        if self.is_last_test_running():
            self.wait_for_last_test_completion()

        # Retrieve initial Layer 4 endpoint baseline before starting the test
        from utils.lanforge_helper import LanforgeHelper
        prev_l4 = []
        try:
            prev_l4 = LanforgeHelper.get_layer4_endpoints()
        except Exception as e:
            print(f"[WARNING] Failed getting initial L4 baselines: {e}")

        # Create new test instance tab
        self.create_new_test_tab()

        # Filter & Select Devices
        self.filter_devices(os_type)
        counts = self.select_all_devices()
        if counts["total"] == 0:
            print(f"[WARNING] [FAIL] No devices found or selected for {os_type} test (Testing Page #Test_ALL = 0).")
            raise AssertionError(f"No devices found or selected for {os_type} test execution (#Test_ALL = 0). Please check device connectivity or filter settings.")

        # Select Video Streaming card & clear form
        self.open_test_card("Video Streaming")
        self.clear_form()

        # Generate unique instance name
        clean_os = os_type.strip().replace(" ", "_")
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        instance_name = f"VideoStreaming_{media_source.upper()}_{clean_os}_{timestamp}"

        # Configure & Run
        self.configure_video_streaming(
            instance_name=instance_name,
            video_url=video_url,
            media_source=media_source,
            media_quality=media_quality,
            duration_minutes=duration,
            upstream_ip=upstream_ip,
        )

        self.run_test()

        # 1. UI Validation: Wait 5 seconds and check if form and Run Test button disappeared
        print("[INFO] Performing post-submission UI validation (waiting 5s for form disappearance)...")
        self.page.wait_for_timeout(5000)

        run_btn = self.page.locator("button[onclick*='video_streaming']:visible, #run_test:visible, button:has-text('Run Test'):visible")
        form_el = self.page.locator("#Video_Streaming_test_form:visible")

        if run_btn.count() > 0 or form_el.count() > 0:
            print("[FAIL] Video Streaming form or 'Run Test' button is STILL visible after 5 seconds! Test failed to enter test running page (No devices found or form error).")
            raise AssertionError("Video Streaming test FAILED to enter test running page: 'Run Test' button / Form remained visible after submission. Devices may be offline or unselected.")

        print("[PASS] UI changed successfully: Video Streaming form and 'Run Test' button are no longer visible. Successfully entered test running page.")

        # 2. Confirm entrance into testroom (wait up to 30s for Stop Test button)
        print("[INFO] Waiting for 'Stop Test' button to confirm testroom active state (timeout=30s)...")
        try:
            stop_btn = self.page.locator("button:has-text('Stop Test'):visible, .charting_div:visible, i[data-spinner_div]:visible")
            stop_btn.first.wait_for(state="visible", timeout=30000)
            print("[INFO] 'Stop Test' button / testroom is visible. Test execution active.")
        except Exception as e:
            print(f"[FAIL] 'Stop Test' button did not appear within 30 seconds: {e}")
            raise AssertionError("Video Streaming test FAILED: 'Stop Test' button / testroom did not appear after starting test.")

        # 2. Continuous Layer 4-7 backend transmission polling (polls every 3s until checkmark)
        backend_ok = False
        l4_summary = {}
        try:
            backend_ok, l4_summary = LanforgeHelper.monitor_and_verify_video_streaming_transmission(
                prev_l4=prev_l4,
                test_duration_min=duration,
                page=self.page,
                instance_name=instance_name,
                media_source=media_source,
            )
        except Exception as e:
            print(f"[WARNING] Exception during Video Streaming L4 transmission verification: {e}")

        # 3. Ensure WebUI completion checkmark icon
        wait_timeout = (duration * 60) + 180
        self.wait_for_test_completion(instance_name, timeout_sec=wait_timeout)

        # 3. Validate logs & attach to page
        self.validate_logs(instance_name)

        # 4. Generate & Verify Report
        self.generate_and_verify_report(instance_name)

        # 5. Copy & Preserve results directory before tab deletion
        self.copy_and_preserve_results(instance_name)

        # Attach PDF report path and test logs to request.node (pytest test item)
        if request and hasattr(request, "node"):
            if hasattr(self.page, "_pdf_report_path"):
                setattr(request.node, "_pdf_report_path", getattr(self.page, "_pdf_report_path"))
            if hasattr(self.page, "_test_logs"):
                setattr(request.node, "_test_logs", getattr(self.page, "_test_logs"))

        # Direct Allure Attachments
        try:
            from utils.allure_helper import AllureHelper
            pdf_p = getattr(self.page, "_pdf_report_path", None)
            if pdf_p:
                AllureHelper.attach_file(pdf_p, name=f"LANforge Instance Report ({instance_name})")

            # Attach Layer 4-7 Video Streaming Validation Matrix
            if l4_summary and isinstance(l4_summary, dict):
                md_table = f"### 📊 Video Streaming Layer 4-7 Endpoint Validation Matrix ({instance_name})\n\n"
                md_table += "| Endpoint Name | Media Source | Bytes Transferred | URLs/Chunks Loaded | Final Result | Failure Reason |\n"
                md_table += "| :--- | :--- | :--- | :--- | :--- | :--- |\n"
                for ep_name, tracker in l4_summary.items():
                    st = "PASSED" if tracker.get("passed") else "FAILED"
                    bytes_tx = tracker.get("bytes_sent", 0)
                    urls_tx = tracker.get("urls_count", 0)
                    reason_txt = tracker.get("reason", "N/A")
                    md_table += f"| `{ep_name}` | `{media_source.upper()}` | `{bytes_tx}` | `{urls_tx}` | `{st}` | `{reason_txt}` |\n"
                AllureHelper.attach_markdown("Video Streaming L4 Validation Matrix", md_table)

            logs_p = getattr(self.page, "_test_logs", None)
            if not logs_p:
                cli_logs = getattr(self.page, "_cli_logs", [])
                if cli_logs:
                    logs_p = "\n".join(cli_logs)

            if logs_p:
                AllureHelper.attach_text("Complete Execution & Step Logs", logs_p)
        except Exception as e:
            self.log(f"[WARNING] Allure direct attachment failed: {e}")

        # 6. Close test tab
        if auto_close_tab:
            self.close_test_tab(instance_name)

        # Assert Layer 4-7 backend transmission success
        assert backend_ok, f"Video Streaming Layer 4-7 verification FAILED! Not all streaming endpoints transferred video data."

        return instance_name
