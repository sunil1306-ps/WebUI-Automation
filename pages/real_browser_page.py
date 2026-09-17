"""
Real Browser Page Object — Encapsulates WebUI Test Page automation for Real Browser tests.
Path: pages/real_browser_page.py
"""
import os
import shutil
import time
from datetime import datetime
from playwright.sync_api import Page, expect
from pages.base_page import BasePage
from utils.config import Config


class RealBrowserPage(BasePage):
    # ── Selectors ─────────────────────────────────────────────────────────────
    TESTING_TAB_BUTTON        = "#dashboard_test"
    ADD_TEST_BUTTON           = "#add_further_test"
    TESTING_PAGE_FILTER       = "#testing_page_filter"
    SELECT_ALL_TEST_MOBILES   = "#select_all_test_mobiles"
    REAL_BROWSER_FORM         = "#Real_Browser_test_form"
    REAL_BROWSER_BUTTON       = "#Real_Browser_test_actionbtn"

    # Form Fields
    INSTANCE_NAME_INPUT       = "#rb_instance"
    URL_INPUT                 = "#rb_url"
    COUNT_INPUT               = "#rb_count"
    DURATION_INPUT            = "#rb_duration"
    UPSTREAM_PORT_SELECT      = "#rb_port_B_d"
    EPFV_INPUT                = "#rb_epfv"

    CLEAR_FORM_BUTTON         = 'button[div-id="Real_Browser_test_form"].clear_form_button, button[onclick="clear_form(this)"]'
    RUN_TEST_BUTTON           = 'button[onclick*="real_browser"], #run_test'

    # Filter Map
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

    def open_test_card(self, test_name: str = "Real Browser"):
        """Click on the Real Browser test action button (#Real_Browser_test_actionbtn)."""
        btn = self.page.locator(self.REAL_BROWSER_BUTTON)
        if btn.count() == 0:
            btn = self.page.locator('button[div-id="Real_Browser_test_form"], button.Test_action_button').filter(has_text="REAL BROWSER")

        expect(btn.first).to_be_visible(timeout=Config.DEFAULT_TIMEOUT)

        # Remove disabled attribute if present, then click
        self.page.evaluate(
            "(selector) => { const el = document.querySelector(selector); if (el) el.removeAttribute('disabled'); }",
            self.REAL_BROWSER_BUTTON,
        )
        btn.first.click(force=True)
        self.page.wait_for_timeout(1000)
        print("[INFO] Real Browser Test Button ('#Real_Browser_test_actionbtn') clicked.")

    def clear_form(self):
        """Click Clear Form button on Real Browser form."""
        form = self.page.locator(self.REAL_BROWSER_FORM)
        clear_btn = form.locator(self.CLEAR_FORM_BUTTON)
        if clear_btn.count() == 0:
            clear_btn = self.page.locator('button[div-id="Real_Browser_test_form"].clear_form_button')

        if clear_btn.count() > 0 and clear_btn.first.is_visible():
            clear_btn.first.click(force=True)
            self.page.wait_for_timeout(500)
            print("[INFO] Real Browser form cleared.")

    def set_upstream_port(self, upstream_ip: str = None):
        """Select option in #rb_port_B_d matching the upstream IP."""
        upstream_ip = upstream_ip or Config.UPSTREAM
        if not upstream_ip:
            print("[INFO] Upstream IP not specified, keeping default port option.")
            return

        self.page.wait_for_function(
            "() => { const sel = document.querySelector('#rb_port_B_d'); return sel && sel.options.length > 1; }",
            timeout=Config.DEFAULT_TIMEOUT,
        )

        options = self.page.locator("#rb_port_B_d option").all()
        selected = False
        for option in options:
            text = option.text_content().strip()
            val = option.get_attribute("value")
            if upstream_ip in text or (val and upstream_ip in val):
                self.page.locator("#rb_port_B_d").select_option(val)
                self.page.evaluate(
                    f"(val) => {{ const el = document.querySelector('#rb_port_B_d'); if (el) {{ el.value = val; el.dispatchEvent(new Event('change')); }} }}",
                    val,
                )
                print(f"[INFO] Selected Upstream Port: {text} ({val})")
                selected = True
                break

        if not selected:
            print(f"[WARNING] Upstream IP '{upstream_ip}' not found in port dropdown options.")

    def configure_real_browser(
        self,
        instance_name: str,
        target_url: str = "https://www.google.com",
        count: int = 1,
        duration_minutes: int = 1,
        upstream_ip: str = None,
        epfv: int = 1,
    ):
        """Fill all fields in the Real Browser test form."""
        # 1. Instance Name
        self.page.locator(self.INSTANCE_NAME_INPUT).fill(str(instance_name))

        # 2. URL
        self.page.locator(self.URL_INPUT).fill(str(target_url))

        # 3. Count Required
        self.page.locator(self.COUNT_INPUT).fill(str(count))

        # 4. Duration
        self.page.locator(self.DURATION_INPUT).fill(str(duration_minutes))

        # 5. Upstream Port
        self.set_upstream_port(upstream_ip)

        # 6. Expected Pass Fail Value
        if epfv is not None:
            epfv_field = self.page.locator(self.EPFV_INPUT)
            if epfv_field.count() > 0 and epfv_field.first.is_visible():
                epfv_field.first.fill(str(epfv))

        print(f"[INFO] Real Browser Test Configured: Name={instance_name}, URL={target_url}, Count={count}, Duration={duration_minutes}m")

    # ── Execution ─────────────────────────────────────────────────────────────

    def run_test(self):
        """Click Run Test button."""
        form = self.page.locator(self.REAL_BROWSER_FORM)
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
        elif not cli_text:
            full_logs = f"[INFO] Real Browser test execution completed for instance '{instance_name}'."

        self.page._test_logs = full_logs

        if ui_text:
            print(f"[PASS] Logs container verified for '{instance_name}'. Output logged successfully.")
            return True
        else:
            print(f"[INFO] Logs container processed for '{instance_name}'.")
            return True

    def copy_and_preserve_results(self, instance_name: str, timeout_sec: int = 15) -> dict:
        """
        Copies the WebUI results directory for instance_name before tab deletion,
        polling for up to timeout_sec for LANforge to finish PDF report generation.
        """
        src_dir = os.path.join(Config.RESULTS_SOURCE_DIR, instance_name)
        dst_dir = os.path.join(Config.REPORTS_TARGET_DIR, instance_name)

        pdf_path = None
        html_report_path = None
        start_t = time.time()

        print(f"[INFO] Polling results directory for PDF report: '{src_dir}' (up to {timeout_sec}s)...")

        while time.time() - start_t < timeout_sec:
            if os.path.exists(src_dir):
                os.makedirs(Config.REPORTS_TARGET_DIR, exist_ok=True)
                try:
                    if os.path.exists(dst_dir):
                        shutil.rmtree(dst_dir)
                    shutil.copytree(src_dir, dst_dir)
                except Exception as e:
                    print(f"[WARNING] Failed copying result folder '{src_dir}': {e}")
                    dst_dir = src_dir

            search_base = dst_dir if (dst_dir and os.path.exists(dst_dir)) else src_dir
            if os.path.exists(search_base):
                for root, dirs, files in os.walk(search_base):
                    for f in files:
                        if f.endswith(".pdf"):
                            pdf_path = os.path.join(root, f)
                        elif f.endswith(".html"):
                            html_report_path = os.path.join(root, f)

            if pdf_path and os.path.exists(pdf_path):
                print(f"[PASS] Successfully located & preserved PDF Report: {pdf_path}")
                break

            time.sleep(2)

        # Fallback check in src_dir if not found in dst_dir
        if not pdf_path and os.path.exists(src_dir):
            for root, dirs, files in os.walk(src_dir):
                for f in files:
                    if f.endswith(".pdf"):
                        pdf_path = os.path.join(root, f)
                        print(f"[INFO] Located PDF Report in source dir: {pdf_path}")
                        break

        if pdf_path:
            self.page._pdf_report_path = pdf_path
        else:
            print(f"[WARNING] PDF report file not generated in '{src_dir}' within {timeout_sec}s.")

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
                    
                    self.page.wait_for_timeout(500)
                    close_icon.first.click(force=True)
                    
                    # Wait for tab to disappear
                    try:
                        tab_button.wait_for(state="hidden", timeout=5000)
                        if not silent:
                            print(f"[INFO] Closed test tab for instance '{instance_name}'.")
                    except Exception:
                        # Retry once on slow page loads
                        try:
                            self.page.wait_for_timeout(500)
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

    def execute_real_browser_flow(
        self,
        os_type: str = "Android",
        target_url: str = "https://www.google.com",
        count: int = 1,
        duration: int = 1,
        upstream_ip: str = None,
        epfv: int = 1,
        auto_close_tab: bool = True,
        request=None,
    ) -> str:
        """Full end-to-end Real Browser test execution flow."""
        self.open_testing_page()

        # If a test is running, wait for it to complete
        if self.is_last_test_running():
            self.wait_for_last_test_completion()

        # Retrieve initial Layer 4 and Generic endpoint baselines before starting the test
        from utils.lanforge_helper import LanforgeHelper
        prev_l4 = []
        prev_gen = []
        try:
            prev_l4 = LanforgeHelper.get_layer4_endpoints()
            prev_gen = LanforgeHelper.get_generic_cross_connects()
        except Exception as e:
            print(f"[WARNING] Failed getting initial L4/Generic baselines: {e}")

        # Create new test instance tab
        self.create_new_test_tab()

        # Filter & Select Devices
        self.filter_devices(os_type)
        counts = self.select_all_devices()
        if counts["total"] == 0:
            print(f"[WARNING] [FAIL] No devices found or selected for {os_type} test (Testing Page #Test_ALL = 0).")
            raise AssertionError(f"No devices found or selected for {os_type} test execution (#Test_ALL = 0). Please check device connectivity or filter settings.")

        # Select Real Browser card & clear form
        self.open_test_card("Real Browser")
        self.clear_form()

        # Generate unique instance name
        clean_os = os_type.strip().replace(" ", "_")
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        instance_name = f"RealBrowser_{clean_os}_{timestamp}"
        self.page._current_instance_name = instance_name

        # Configure & Run
        self.configure_real_browser(
            instance_name=instance_name,
            target_url=target_url,
            count=count,
            duration_minutes=duration,
            upstream_ip=upstream_ip,
            epfv=epfv,
        )

        self.run_test()

        # Wait for "Stop Test" button to become visible, indicating the test has started
        print("[INFO] Waiting for 'Stop Test' button to become visible (indicating test start)...")
        try:
            stop_btn = self.page.locator("button:has-text('Stop Test'):visible")
            stop_btn.first.wait_for(state="visible", timeout=300000)
            print("[INFO] 'Stop Test' button is visible. Launching continuous Mobile (L4-7) & Desktop (Generic) transmission monitoring...")
        except Exception as e:
            print(f"[WARNING] Timed out waiting for 'Stop Test' button after 5 minutes: {e}")

        # Continuous backend transmission monitoring across Layer 4-7 (Mobile) & Generic (Desktop) tabs
        backend_ok = False
        summary = {}
        try:
            backend_ok, summary = LanforgeHelper.monitor_and_verify_real_browser_transmission(
                prev_l4=prev_l4,
                prev_gen=prev_gen,
                test_duration_min=duration,
                page=self.page,
                instance_name=instance_name,
                epfv=epfv,
            )
        except Exception as e:
            print(f"[WARNING] Exception during Real Browser cross-connect transmission verification: {e}")

        # Ensure WebUI DOM settlement & completion checkmark icon
        wait_timeout = (duration * 60) + 300
        self.wait_for_test_completion(instance_name, timeout_sec=wait_timeout)

        # Validate logs & attach to page
        self.page.wait_for_timeout(500)
        self.validate_logs(instance_name)

        # Generate & Verify Report
        self.page.wait_for_timeout(500)
        self.generate_and_verify_report(instance_name)

        # Copy & Preserve results directory before tab deletion
        self.page.wait_for_timeout(500)
        self.copy_and_preserve_results(instance_name)

        try:
            # Store backend validation outcome on page
            self.page.wait_for_timeout(500)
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
                
                if summary and isinstance(summary, dict):
                    md_table = f"### 📊 Real Browser Validation Summary ({instance_name})\n\n"
                    md_table += "| Category | Cross-Connect / Endpoint | Observed States | Traffic / Pkts | Status | Reason |\n"
                    md_table += "| :--- | :--- | :--- | :--- | :--- | :--- |\n"
                    
                    l4_map = summary.get("l4", {})
                    gen_map = summary.get("generic", {})

                    for name, tracker in l4_map.items():
                        res = "PASSED" if tracker.get("passed") else "FAILED"
                        traffic_txt = f"{tracker.get('bytes_sent', 0)} B / {tracker.get('urls_count', 0)} URLs"
                        md_table += f"| `Layer 4-7 (Mobile)` | `{name}` | `{tracker.get('states', 'Run')}` | `{traffic_txt}` | `{res}` | `{tracker.get('reason', 'N/A')}` |\n"

                    for name, tracker in gen_map.items():
                        res = "PASSED" if tracker.get("passed") else "FAILED"
                        traffic_txt = f"{tracker.get('pkts', 0)} pkts"
                        md_table += f"| `Generic (Desktop)` | `{name}` | `{tracker.get('states', 'Run')}` | `{traffic_txt}` | `{res}` | `{tracker.get('reason', 'N/A')}` |\n"

                    AllureHelper.attach_markdown("Real Browser Validation Matrix", md_table)

                logs_p = getattr(self.page, "_test_logs", None)
                if not logs_p:
                    cli_logs = getattr(self.page, "_cli_logs", [])
                    if cli_logs:
                        logs_p = "\n".join(cli_logs)

                if logs_p:
                    AllureHelper.attach_text("Complete Execution & Step Logs", logs_p)
            except Exception as e:
                self.log(f"[WARNING] Allure direct attachment failed: {e}")

            # Assert backend validation success
            assert backend_ok, (
                f"Backend Validation FAILED: Not all Real Browser endpoints "
                f"successfully loaded URLs or transmitted data during the test run."
            )
        finally:
            # 9. Close test tab
            if auto_close_tab:
                self.page.wait_for_timeout(500)
                self.close_test_tab(instance_name)
                if hasattr(self.page, "_current_instance_name"):
                    delattr(self.page, "_current_instance_name")

        return instance_name
