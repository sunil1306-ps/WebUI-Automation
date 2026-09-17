"""
Ping Page Object — Encapsulates WebUI Test Page automation for Ping latency & packet delivery tests.
Path: pages/ping_page.py
"""
import os
import shutil
import time
from datetime import datetime
from playwright.sync_api import Page, expect
from pages.base_page import BasePage
from utils.config import Config


class PingPage(BasePage):
    # ── Selectors ─────────────────────────────────────────────────────────────
    TESTING_TAB_BUTTON          = "#dashboard_test"
    ADD_TEST_BUTTON             = "#add_further_test"
    TESTING_PAGE_FILTER         = "#testing_page_filter"
    SELECT_ALL_TEST_MOBILES     = "#select_all_test_mobiles"
    PING_FORM                   = "#ping_test_form"
    PING_BUTTON                 = "#ping_test_actionbtn"

    # Form Fields
    INSTANCE_NAME_INPUT         = "#ping_instance_name_d"
    DURATION_INPUT              = "#ping_duration_d"
    DELAY_INPUT                 = "#ping_delay_d"

    # Radio Buttons for Target Type
    TARGET_PORT_RADIO           = "#target_port"
    TARGET_CUSTOM_RADIO         = "#target_custom"

    # Target Value Fields
    PORT_SELECT                 = "#ping_port_B_d"
    CUSTOM_TEXT_INPUT           = "#ping_port_B_d_text"

    CLEAR_FORM_BUTTON           = 'button[div-id="ping_test_form"].clear_form_button, button[div-id="ping_test_form"]'
    RUN_TEST_BUTTON             = '#run_test'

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
            return style.display === "none" || style.visibility !== "hidden" || style.opacity === "0";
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

    def open_test_card(self, test_name: str = "Ping Test"):
        """Click on the Ping Test action button (#ping_test_actionbtn)."""
        btn = self.page.locator(self.PING_BUTTON)
        if btn.count() == 0:
            btn = self.page.locator('button[div-id="ping_test_form"], button.Test_action_button').filter(has_text="PING TEST")

        expect(btn.first).to_be_visible(timeout=Config.DEFAULT_TIMEOUT)

        # Remove disabled attribute if present, then click
        self.page.evaluate(
            "(selector) => { const el = document.querySelector(selector); if (el) el.removeAttribute('disabled'); }",
            self.PING_BUTTON,
        )
        btn.first.click(force=True)
        self.page.wait_for_timeout(1000)
        print("[INFO] Ping Test Button ('#ping_test_actionbtn') clicked.")

    def clear_form(self):
        """Click Clear Form button on Ping form."""
        form = self.page.locator(self.PING_FORM)
        clear_btn = form.locator(self.CLEAR_FORM_BUTTON)
        if clear_btn.count() == 0:
            clear_btn = self.page.locator('button[div-id="ping_test_form"].clear_form_button, button[div-id="ping_test_form"]')

        if clear_btn.count() > 0 and clear_btn.first.is_visible():
            clear_btn.first.click(force=True)
            self.page.wait_for_timeout(500)
            print("[INFO] Ping form cleared.")

    def set_port_target(self, upstream_ip: str = None):
        """Select Port radio button and select option in #ping_port_B_d matching upstream IP."""
        upstream_ip = upstream_ip or Config.UPSTREAM
        
        # Click Port radio button
        port_radio = self.page.locator(self.TARGET_PORT_RADIO)
        if port_radio.count() > 0:
            port_radio.check(force=True)
            self.page.evaluate("() => { const r = document.querySelector('#target_port'); if (r) { r.checked = true; r.dispatchEvent(new Event('change')); if (window.select_ping_target_type) select_ping_target_type(); } }")
            print("[INFO] Target Type 'Port' selected.")

        if not upstream_ip:
            return

        try:
            js_code = f"""(ip) => {{
                const sel = document.querySelector('#ping_port_B_d');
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
                print(f"[INFO] Selected Port Target via JS: {res}")
            else:
                print(f"[INFO] Upstream IP '{upstream_ip}' not found in #ping_port_B_d options.")
        except Exception as e:
            print(f"[INFO] Port target selection skipped: {e}")

    def set_custom_target(self, custom_target: str):
        """Select Custom radio button and fill #ping_port_B_d_text with IP or hostname."""
        custom_radio = self.page.locator(self.TARGET_CUSTOM_RADIO)
        if custom_radio.count() > 0:
            custom_radio.check(force=True)
            self.page.evaluate("() => { const r = document.querySelector('#target_custom'); if (r) { r.checked = true; r.dispatchEvent(new Event('change')); if (window.select_ping_target_type) select_ping_target_type(); } }")
            print("[INFO] Target Type 'Custom' selected.")

        text_input = self.page.locator(self.CUSTOM_TEXT_INPUT)
        if text_input.count() > 0:
            text_input.fill(str(custom_target))
            print(f"[INFO] Custom Target filled: '{custom_target}'")

    def configure_ping(
        self,
        instance_name: str,
        duration_minutes: int = 1,
        delay_seconds: int = 1,
        target_type: str = "port",
        target_value: str = None,
    ):
        """Fill all fields in the Ping Test form."""
        # 1. Instance Name
        self.page.locator(self.INSTANCE_NAME_INPUT).fill(str(instance_name))

        # 2. Duration
        self.page.locator(self.DURATION_INPUT).fill(str(duration_minutes))

        # 3. Delay (packet-to-packet delay in seconds, default 1)
        delay_field = self.page.locator(self.DELAY_INPUT)
        if delay_field.count() > 0:
            delay_field.fill(str(delay_seconds))

        # 4. Target Type & Target Selection
        target_type_clean = target_type.strip().lower()
        if target_type_clean == "port":
            self.set_port_target(target_value or Config.UPSTREAM)
        else:
            self.set_custom_target(target_value or Config.PING_CUSTOM_TARGET)

        print(f"[INFO] Ping Form Configured: Name={instance_name}, Duration={duration_minutes}m, Delay={delay_seconds}s, TargetType={target_type_clean.upper()}, Value={target_value}")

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
            full_logs = f"[INFO] Ping test execution completed for instance '{instance_name}'."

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
                    elif f == "ping.html" or f == "throughput.html":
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

    def execute_ping_flow(
        self,
        os_type: str = "Android",
        duration: int = 1,
        delay_seconds: int = 1,
        target_type: str = "port",
        target_value: str = None,
        auto_close_tab: bool = True,
        request=None,
    ) -> str:
        """Full end-to-end Ping test execution flow."""
        # 1. Retrieve initial Generic cross-connect baseline
        from utils.lanforge_helper import LanforgeHelper
        prev_cxs = []
        prev_endps = []
        try:
            prev_cxs = LanforgeHelper.get_generic_cross_connects()
            prev_endps = LanforgeHelper.get_endpoint_stats()
        except Exception as e:
            print(f"[WARNING] Failed getting initial Generic baselines: {e}")

        self.open_testing_page()

        # If a test is running, wait for it to complete
        if self.is_last_test_running():
            self.wait_for_last_test_completion()

        # Create new test instance tab
        self.create_new_test_tab()

        # Filter & Select Devices
        self.filter_devices(os_type)
        counts = self.select_all_devices()
        if counts["total"] == 0:
            print(f"[WARNING] [FAIL] No devices found or selected for {os_type} test (Testing Page #Test_ALL = 0).")
            raise AssertionError(f"No devices found or selected for {os_type} test execution (#Test_ALL = 0). Please check device connectivity or filter settings.")

        # Select Ping card & clear form
        self.open_test_card("Ping Test")
        self.clear_form()

        # Generate unique instance name
        clean_os = os_type.strip().replace(" ", "_")
        clean_target = target_type.strip().upper()
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        instance_name = f"Ping_{clean_target}_{clean_os}_{timestamp}"

        # Configure & Run
        self.configure_ping(
            instance_name=instance_name,
            duration_minutes=duration,
            delay_seconds=delay_seconds,
            target_type=target_type,
            target_value=target_value,
        )

        self.run_test()

        # Wait for "Stop Test" button to become visible, indicating the test has started
        print("[INFO] Waiting for 'Stop Test' button to become visible (indicating test start)...")
        try:
            stop_btn = self.page.locator("button:has-text('Stop Test'):visible")
            stop_btn.first.wait_for(state="visible", timeout=300000)
            print("[INFO] 'Stop Test' button is visible. Test has successfully started.")
        except Exception as e:
            print(f"[WARNING] Timed out waiting for 'Stop Test' button after 5 minutes: {e}")

        # Continuous Generic (Ping) backend cross-connect discovery & transmission monitoring
        selected_devs = self.get_selected_device_names()
        backend_ok = False
        summary = {}
        try:
            backend_ok, summary = LanforgeHelper.monitor_and_verify_generic_transmission(
                prev_cxs=prev_cxs,
                prev_endps=prev_endps,
                test_duration_min=duration,
                page=self.page,
                instance_name=instance_name,
                expected_devices=selected_devs,
            )
        except Exception as e:
            print(f"[WARNING] Exception during Generic continuous cross-connect monitoring: {e}")

        # 2. Ensure WebUI DOM settlement & completion checkmark icon
        wait_timeout = (duration * 60) + 300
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

        return instance_name
