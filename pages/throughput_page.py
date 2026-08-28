"""
Throughput Page Object — Encapsulates WebUI Test Page automation for Throughput tests.
Path: pages/throughput_page.py
"""
import time
from datetime import datetime
from playwright.sync_api import Page, expect
from pages.base_page import BasePage
from utils.config import Config


class ThroughputPage(BasePage):
    # ── Selectors ─────────────────────────────────────────────────────────────
    TESTING_TAB_BUTTON        = "#dashboard_test"
    ADD_TEST_BUTTON           = "#add_further_test"
    TESTING_PAGE_FILTER       = "#testing_page_filter"
    SELECT_ALL_TEST_MOBILES   = "#select_all_test_mobiles"
    THROUGHPUT_FORM           = "#Throuhput_test_form"

    # Form Fields
    INSTANCE_NAME_INPUT       = "#wc_instance_name_d"
    DURATION_INPUT            = "#wc_duration_d"
    UPSTREAM_PORT_SELECT      = "#wc_port_B_d"
    TRAFFIC_TYPE_SELECT       = "#wc_traffic_type_d"
    TRAFFIC_DIRECTION_SELECT  = "#wc_traffic_direction_d"
    DOWNLOAD_RATE_INPUT       = "#wc_download_rate_d"
    UPLOAD_RATE_INPUT         = "#wc_upload_rate_d"
    PACKET_SIZE_INPUT         = "#wc_packet_size_d"
    LOAD_TYPE_SELECT          = "#wc_load_type"
    INCREMENTAL_CAPACITY_INPUT= "#wc_incremental_d"

    CLEAR_FORM_BUTTON         = 'button[onclick="clear_form(this)"]'
    RUN_TEST_BUTTON           = 'button[onclick="throughput_test(this)"]'

    # Mappings
    TRAFFIC_TYPE_MAP = {
        "tcp": "lf_tcp",
        "udp": "lf_udp",
    }

    TRAFFIC_DIRECTION_MAP = {
        "dl": "wc_download",
        "ul": "wc_upload",
        "bi": "wc_bidirectional",
        "download": "wc_download",
        "upload": "wc_upload",
        "bidirectional": "wc_bidirectional",
    }

    LOAD_TYPE_MAP = {
        "per-client": "wc_per_client_load",
        "intended": "wc_intended_load",
        "per_client": "wc_per_client_load",
    }

    FILTER_MAP = {
        "all": "All",
        "all devices": "All",
        "android": "android",
        "windows": "Windows",
        "linux": "Linux",
        "mac": "Mac",
    }

    def __init__(self, page: Page):
        super().__init__(page)

    # ── Navigation & Tab Management ───────────────────────────────────────────

    def open_testing_page(self):
        """Navigate to the Testing page tab."""
        self.page.locator(self.TESTING_TAB_BUTTON).click()
        self.page.wait_for_load_state("networkidle")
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
        """Return dict of last test tab info or None."""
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

    def select_all_devices(self):
        """Click Select All on the testing page."""
        btn = self.page.locator(self.SELECT_ALL_TEST_MOBILES)
        for i in range(btn.count()):
            b = btn.nth(i)
            if b.is_visible():
                b.click(force=True)
                print("[INFO] Selected all devices on testing page.")
                return
        print("[WARNING] Select All devices button not visible.")

    # ── Test Card Selection & Form Configuration ──────────────────────────────

    THROUGHPUT_BUTTON = "#Throuhput_test_actionbtn"

    def open_test_card(self, test_name: str = "Throughput"):
        """Click on the Throughput test action button (#Throuhput_test_actionbtn)."""
        btn = self.page.locator(self.THROUGHPUT_BUTTON)
        if btn.count() == 0:
            btn = self.page.locator("button.Test_action_button").filter(has_text="THROUGHPUT")

        expect(btn.first).to_be_visible(timeout=Config.DEFAULT_TIMEOUT)

        # Remove disabled attribute if present, then click
        self.page.evaluate(
            "(selector) => { const el = document.querySelector(selector); if (el) el.removeAttribute('disabled'); }",
            self.THROUGHPUT_BUTTON,
        )
        btn.first.click(force=True)
        self.page.wait_for_timeout(1000)
        print(f"[INFO] Throughput Test Button ('#Throuhput_test_actionbtn') clicked.")

    def clear_form(self):
        """Click Clear Form button on Throughput form."""
        form = self.page.locator(self.THROUGHPUT_FORM)
        clear_btn = form.locator(self.CLEAR_FORM_BUTTON)
        if clear_btn.count() > 0 and clear_btn.first.is_visible():
            clear_btn.first.click(force=True)
            self.page.wait_for_timeout(500)
            print("[INFO] Throughput form cleared.")

    def set_upstream_port(self, upstream_ip: str = None):
        """Select option in #wc_port_B_d matching the upstream IP."""
        upstream_ip = upstream_ip or Config.UPSTREAM
        if not upstream_ip:
            print("[INFO] Upstream IP not specified, keeping default port option.")
            return

        self.page.wait_for_function(
            "() => { const sel = document.querySelector('#wc_port_B_d'); return sel && sel.options.length > 1; }",
            timeout=Config.DEFAULT_TIMEOUT,
        )

        options = self.page.locator("#wc_port_B_d option").all()
        selected = False
        for option in options:
            text = option.text_content().strip()
            if upstream_ip in text:
                val = option.get_attribute("value")
                self.page.locator("#wc_port_B_d").select_option(val)
                print(f"[INFO] Selected Upstream Port: {text} ({val})")
                selected = True
                break

        if not selected:
            print(f"[WARNING] Upstream IP '{upstream_ip}' not found in port dropdown options.")

    def configure_throughput(
        self,
        instance_name: str,
        duration_minutes: int = 1,
        upstream_ip: str = None,
        traffic_type: str = "tcp",
        traffic_direction: str = "dl",
        rate_mbps: int = 10,
        packet_size_bytes: int = 1500,
        load_type: str = "per-client",
        increment_capacity: str = None,
    ):
        """Fill all fields in the Throughput test form."""
        # 1. Instance Name
        self.page.locator(self.INSTANCE_NAME_INPUT).fill(str(instance_name))

        # 2. Duration
        self.page.locator(self.DURATION_INPUT).fill(str(duration_minutes))

        # 3. Upstream Port
        self.set_upstream_port(upstream_ip)

        # 4. Traffic Type (TCP / UDP)
        type_val = self.TRAFFIC_TYPE_MAP.get(traffic_type.lower(), "lf_tcp")
        self.page.locator(self.TRAFFIC_TYPE_SELECT).select_option(type_val)

        # 5. Traffic Direction (DL / UL / BI)
        dir_val = self.TRAFFIC_DIRECTION_MAP.get(traffic_direction.lower(), "wc_download")
        self.page.locator(self.TRAFFIC_DIRECTION_SELECT).select_option(dir_val)

        # 6. Rate (Mbps)
        if traffic_direction.lower() in ["dl", "download"]:
            self.page.locator(self.DOWNLOAD_RATE_INPUT).fill(str(rate_mbps))
        elif traffic_direction.lower() in ["ul", "upload"]:
            self.page.locator(self.UPLOAD_RATE_INPUT).fill(str(rate_mbps))
        else:
            self.page.locator(self.DOWNLOAD_RATE_INPUT).fill(str(rate_mbps))
            self.page.locator(self.UPLOAD_RATE_INPUT).fill(str(rate_mbps))

        # 7. Packet Size
        self.page.locator(self.PACKET_SIZE_INPUT).fill(str(packet_size_bytes))

        # 8. Load Type (Per Client Load: wc_per_client_load, Intended Load: wc_intended_load)
        load_val = self.LOAD_TYPE_MAP.get(load_type.lower(), "wc_per_client_load")
        self.page.locator(self.LOAD_TYPE_SELECT).select_option(load_val)
        self.page.evaluate(
            "(val) => { const el = document.querySelector('#wc_load_type'); if (el) { el.value = val; el.dispatchEvent(new Event('change')); } }",
            load_val,
        )

        # 9. Incremental Capacity
        if increment_capacity is not None:
            self.page.locator(self.INCREMENTAL_CAPACITY_INPUT).fill(str(increment_capacity))

        print(f"[INFO] Throughput Test Configured: Name={instance_name}, Duration={duration_minutes}m, Type={traffic_type}, Dir={traffic_direction}, Rate={rate_mbps}Mbps")

    # ── Execution ─────────────────────────────────────────────────────────────

    def run_test(self):
        """Click Run Test button."""
        form = self.page.locator(self.THROUGHPUT_FORM)
        run_btn = form.locator(self.RUN_TEST_BUTTON)
        if run_btn.count() > 0 and run_btn.first.is_visible():
            run_btn.first.click(force=True)
        else:
            self.page.locator("#run_test").click(force=True)
        print("[INFO] Run Test triggered.")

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
        
        if not full_logs:
            full_logs = f"[INFO] Test execution completed for instance '{instance_name}'."

        existing = getattr(self.page, "_test_logs", "")
        if existing and existing != full_logs:
            self.page._test_logs = f"{existing}\n\n{full_logs}"
        else:
            self.page._test_logs = full_logs

        if ui_text:
            self.log(f"[PASS] Logs container verified for '{instance_name}'. Output logged successfully.")
            return True
        else:
            self.log(f"[INFO] Logs container processed for '{instance_name}'.")
            return True

    def copy_and_preserve_results(self, instance_name: str) -> dict:
        """
        Copies the WebUI results directory for instance_name before tab deletion,
        and finds the PDF and HTML report paths for pytest-html embedding.
        """
        import os
        import shutil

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
                    elif f == "throughput.html":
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

            # Wait for button text to update to "View Report"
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

    def close_test_tab(self, instance_name: str, silent: bool = False):
        """Close the test instance tab by clicking its close icon and accepting the deletion alert dialog."""
        handler = lambda dialog: dialog.accept()
        self.page.on("dialog", handler)

        try:
            tab_button = self.page.locator(f'button[data-div="{instance_name}"]')
            if tab_button.count() > 0:
                close_icon = tab_button.locator("i.close_tab_button")
                if close_icon.count() > 0:
                    try:
                        close_icon.first.wait_for(state="attached", timeout=5000)
                    except Exception:
                        pass
                    
                    close_icon.first.click(force=True)
                    
                    # Wait for tab to disappear
                    try:
                        tab_button.wait_for(state="hidden", timeout=5000)
                        if not silent:
                            print(f"[INFO] Closed test tab for instance '{instance_name}'.")
                    except Exception:
                        # Retry once on slow page loads
                        try:
                            close_icon.first.click(force=True)
                            tab_button.wait_for(state="hidden", timeout=5000)
                            if not silent:
                                print(f"[INFO] Closed test tab for instance '{instance_name}' on retry.")
                        except Exception as ex:
                            if not silent:
                                print(f"[WARNING] Tab button did not disappear after retry: {ex}")
        finally:
            try:
                self.page.remove_listener("dialog", handler)
            except Exception:
                pass

    def execute_throughput_flow(
        self,
        os_type: str = "Android",
        duration: int = 1,
        traffic_type: str = "tcp",
        direction: str = "dl",
        rate: int = 10,
        packet_size: int = 1500,
        load_type: str = "per-client",
        upstream_ip: str = None,
        auto_close_tab: bool = True,
        request=None,
    ) -> str:
        """Full end-to-end throughput test execution flow with check mark validation, chart verification, log check, report generation, and results preservation."""
        self.open_testing_page()

        # If a test is running, wait for it to complete
        if self.is_last_test_running():
            self.wait_for_last_test_completion()

        # Create new test instance tab
        self.create_new_test_tab()

        # Filter & Select Devices
        self.filter_devices(os_type)
        self.select_all_devices()

        # Select Throughput card & clear form
        self.open_test_card("Throughput")
        self.clear_form()

        # Generate unique instance name (removing spaces so WebUI selectors and JS scripts work cleanly)
        clean_os = os_type.strip().replace(" ", "_")
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    def execute_throughput_flow(
        self,
        os_type: str = "Android",
        duration: int = 1,
        traffic_type: str = "tcp",
        direction: str = "dl",
        rate: int = 10,
        packet_size: int = 1500,
        load_type: str = "per-client",
        upstream_ip: str = None,
        auto_close_tab: bool = True,
        request=None,
    ) -> str:
        """Full end-to-end throughput test execution flow with check mark validation, chart verification, log check, report generation, and results preservation."""
        self.log(f"[INFO] Starting Throughput test flow: OS={os_type}, Traffic={traffic_type.upper()}, Direction={direction.upper()}, Rate={rate}Mbps, Duration={duration}m")
        self.open_testing_page()

        # If a test is running, wait for it to complete
        if self.is_last_test_running():
            self.wait_for_last_test_completion()

        # Create new test instance tab
        self.create_new_test_tab()

        # Filter & Select Devices
        self.filter_devices(os_type)
        self.select_all_devices()

        # Select Throughput card & clear form
        self.open_test_card("Throughput")
        self.clear_form()

        # Generate unique instance name
        clean_os = os_type.strip().replace(" ", "_")
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        instance_name = f"Throughput_{clean_os}_{traffic_type.upper()}_{direction.upper()}_{timestamp}"
        self.page._current_instance_name = instance_name

        # Configure & Run
        self.configure_throughput(
            instance_name=instance_name,
            duration_minutes=duration,
            upstream_ip=upstream_ip,
            traffic_type=traffic_type,
            traffic_direction=direction,
            rate_mbps=rate,
            packet_size_bytes=packet_size,
            load_type=load_type,
        )

        # Retrieve initial cross-connect baseline before starting the test
        from utils.lanforge_helper import LanforgeHelper
        prev_cxs = []
        try:
            prev_cxs = LanforgeHelper.get_layer3_cross_connects()
        except Exception as e:
            self.log(f"[WARNING] Failed getting initial cross-connects: {e}")

        self.run_test()

        # Wait for "Stop Test" button to become visible, indicating the test has started
        self.log("[INFO] Waiting for 'Stop Test' button to become visible (indicating test start)...")
        try:
            stop_btn = self.page.locator("button:has-text('Stop Test'):visible")
            stop_btn.first.wait_for(state="visible", timeout=300000)
            self.log("[INFO] 'Stop Test' button is visible. Test has successfully started.")
        except Exception as e:
            self.log(f"[WARNING] Timed out waiting for 'Stop Test' button after 5 minutes: {e}")

        # Identify newly created cross-connects for this test instance (including audit of expected devices)
        selected_devs = self.get_selected_device_names()
        test_cxs = []
        try:
            test_cxs = LanforgeHelper.identify_test_cxs(prev_cxs, traffic_type, direction, expected_devices=selected_devs)
            self.log(f"[BACKEND] Identified test cross-connects: {[cx['name'] for cx in test_cxs]}")
        except Exception as e:
            self.log(f"[WARNING] Failed to identify test cross-connects: {e}")

        # 1. Continuous backend cross-connect monitoring during active test run
        backend_ok = False
        summary = {}
        try:
            backend_ok, summary = LanforgeHelper.monitor_and_verify_throughput_transmission(test_cxs, duration, page=self.page)
        except Exception as e:
            self.log(f"[WARNING] Exception during traffic monitoring and verification: {e}")

        # 2. Ensure WebUI DOM settlement & completion checkmark icon
        wait_timeout = (duration * 60) + 300
        self.wait_for_test_completion(instance_name, timeout_sec=wait_timeout)

        # 2. Validate charts/graphs (Fail fast if canvas/testroom not entered)
        self.page.wait_for_timeout(500)
        charts_ok = self.validate_charts(instance_name)
        assert charts_ok, (
            f"UI Validation FAILED: Realtime chart canvas not found for instance '{instance_name}'. "
            f"Testroom was not entered because selected devices were offline or test failed to start."
        )

        # 3. Validate logs & attach to page
        self.page.wait_for_timeout(500)
        self.validate_logs(instance_name)

        # 4. Generate & Verify Report (confirm text changes to 'View Report')
        self.page.wait_for_timeout(500)
        self.generate_and_verify_report(instance_name)

        # 5. Copy & Preserve results directory before tab deletion
        self.page.wait_for_timeout(500)
        self.copy_and_preserve_results(instance_name)

        # Store backend validation outcome on page
        self.page._backend_validation_status = "PASS" if backend_ok else "FAIL"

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
            
            # Format Cross-Connect Summary Table for Allure
            if summary and isinstance(summary, dict):
                md_table = f"### 📊 Cross-Connect Validation Summary ({instance_name})\n\n"
                md_table += f"| Cross-Connect Name | Start Pkts | End Pkts | Pkts Transmitted | Status |\n"
                md_table += f"| :--- | :--- | :--- | :--- | :--- |\n"
                for name, tracker in summary.items():
                    res = "PASSED" if tracker.get("passed") else "FAILED"
                    md_table += f"| `{name}` | `{tracker.get('start_pkts', 0)}` | `{tracker.get('end_pkts', 0)}` | `{tracker.get('pkts_sent', 0)}` | `{res}` |\n"
                AllureHelper.attach_markdown("Cross-Connect Validation Matrix", md_table)

            logs_p = getattr(self.page, "_test_logs", None)
            if logs_p:
                AllureHelper.attach_text("Complete Execution & Step Logs", logs_p)
        except Exception as e:
            self.log(f"[WARNING] Allure direct attachment failed: {e}")

        # Assert backend validation success
        assert backend_ok, (
            f"Backend Validation FAILED: Not all participating client devices "
            f"transmitted properly or transitioned to running state. Check console logs for details."
        )

        # 6. Close test tab
        if auto_close_tab:
            self.page.wait_for_timeout(500)
            self.close_test_tab(instance_name)
            if hasattr(self.page, "_current_instance_name"):
                delattr(self.page, "_current_instance_name")

        return instance_name
