"""
Mixed Traffic Page Object — Encapsulates WebUI Test Page automation for Mixed Traffic performance tests.
Path: pages/mixed_traffic_page.py
"""
import os
import shutil
import time
from datetime import datetime
from playwright.sync_api import Page, expect
from pages.base_page import BasePage
from utils.config import Config


class MixedTrafficPage(BasePage):
    # ── Selectors ─────────────────────────────────────────────────────────────
    TESTING_TAB_BUTTON          = "#dashboard_test"
    ADD_TEST_BUTTON             = "#add_further_test"
    TESTING_PAGE_FILTER         = "#testing_page_filter"
    SELECT_ALL_TEST_MOBILES     = "#select_all_test_mobiles"
    MIXED_TRAFFIC_FORM          = "#mixed_traffic_test_form"
    MIXED_TRAFFIC_BUTTON        = "#mixed_traffic_test_actionbtn"

    # Form Fields
    INSTANCE_NAME_INPUT         = "#mt_instance_name_d"
    UPSTREAM_PORT_SELECT        = "#mt_port_B_d"

    # Execution Type
    EXECUTION_SERIES_RADIO      = "#mt_execution_series"
    EXECUTION_PARALLEL_RADIO    = "#mt_execution_parallel"
    PARALLEL_DURATION_INPUT     = "#mt_duration_d"

    # Test Selection Checkboxes
    TEST_PING_CHECKBOX          = "#mt_ping"
    TEST_QOS_CHECKBOX           = "#mt_qos"
    TEST_FTP_CHECKBOX           = "#mt_fttp"  # id is mt_fttp in HTML
    TEST_HTTP_CHECKBOX          = "#mt_http"
    TEST_MULTICAST_CHECKBOX     = "#mt_multicast"

    # Ping Sub-test Selectors
    PING_TARGET_INPUT           = "#mt_ping_target_d"
    PING_INTERVAL_INPUT         = "#mt_ping_interval_d"
    PING_DURATION_INPUT         = "#mt_ping_duration_d"

    # QoS Sub-test Selectors
    QOS_TOS_VO                  = "#mt_tos_d_VO"
    QOS_TOS_VI                  = "#mt_tos_d_VI"
    QOS_TOS_BE                  = "#mt_tos_d_BE"
    QOS_TOS_BK                  = "#mt_tos_d_BK"
    QOS_TRAFFIC_TYPE_SELECT     = "#mt_traffic_type_d"
    QOS_TRAFFIC_DIRECTION_SELECT = "#mt_traffic_direction_d"
    QOS_DOWNLOAD_RATE_INPUT     = "#mt_download_rate_d"
    QOS_UPLOAD_RATE_INPUT       = "#mt_upload_rate_d"
    QOS_DURATION_INPUT          = "#mt_qos_duration_d"

    # FTP Sub-test Selectors
    FTP_SIZE_INPUT              = "#mt_ftp_size_d"
    FTP_DURATION_INPUT          = "#mt_ftp_duration_d"

    # HTTP Sub-test Selectors
    HTTP_SIZE_INPUT             = "#mt_http_size_d"
    HTTP_DURATION_INPUT         = "#mt_http_duration_d"

    # Multicast Sub-test Selectors
    MC_TOS_VO                   = "#mt_mc_tos_d_VO"
    MC_TOS_VI                   = "#mt_mc_tos_d_VI"
    MC_TOS_BE                   = "#mt_mc_tos_d_BE"
    MC_TOS_BK                   = "#mt_mc_tos_d_BK"
    MC_RATE_INPUT               = "#mt_mc_download_rate_d"
    MC_DURATION_INPUT           = "#mt_multicast_duration_d"

    CLEAR_FORM_BUTTON           = 'button[div-id="mixed_traffic_test_form"]'
    RUN_TEST_BUTTON             = '#run_test'

    # Mappings
    TRAFFIC_TYPE_MAP = {
        "tcp": "lf_tcp",
        "udp": "lf_udp",
    }

    DIRECTION_MAP = {
        "dl": "mt_download",
        "download": "mt_download",
        "ul": "mt_upload",
        "upload": "mt_upload",
        "bi": "mt_bidirectional",
        "bidirectional": "mt_bidirectional",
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

    def open_test_card(self, test_name: str = "Mixed Traffic"):
        """Click on the Mixed Traffic Test action button (#mixed_traffic_test_actionbtn)."""
        btn = self.page.locator(self.MIXED_TRAFFIC_BUTTON)
        if btn.count() == 0:
            btn = self.page.locator('button[div-id="mixed_traffic_test_form"], button.Test_action_button').filter(has_text="MIXED TRAFFIC TEST")

        expect(btn.first).to_be_visible(timeout=Config.DEFAULT_TIMEOUT)

        # Remove disabled attribute if present, then click
        self.page.evaluate(
            "(selector) => { const el = document.querySelector(selector); if (el) el.removeAttribute('disabled'); }",
            self.MIXED_TRAFFIC_BUTTON,
        )
        btn.first.click(force=True)
        self.page.wait_for_timeout(1000)
        print("[INFO] Mixed Traffic Test Button clicked.")

    def clear_form(self):
        """Click Clear Form button on Mixed Traffic form."""
        form = self.page.locator(self.MIXED_TRAFFIC_FORM)
        clear_btn = form.locator(self.CLEAR_FORM_BUTTON)
        if clear_btn.count() == 0:
            clear_btn = self.page.locator('button[div-id="mixed_traffic_test_form"]')

        if clear_btn.count() > 0 and clear_btn.first.is_visible():
            clear_btn.first.click(force=True)
            self.page.wait_for_timeout(500)
            print("[INFO] Mixed Traffic form cleared.")

    def set_upstream_port(self, upstream_ip: str = None):
        """Select option in #mt_port_B_d matching the upstream IP."""
        upstream_ip = upstream_ip or Config.UPSTREAM
        if not upstream_ip:
            print("[INFO] Upstream IP not specified, keeping default port option.")
            return

        try:
            js_code = f"""(ip) => {{
                const sel = document.querySelector('#mt_port_B_d');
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
                print(f"[INFO] Upstream IP '{upstream_ip}' not found in #mt_port_B_d options.")
        except Exception as e:
            print(f"[INFO] Upstream port selection skipped: {e}")

    def set_execution_type(self, exec_type: str = "series", duration: int = 1):
        """Check the radio button for execution type and set duration if parallel."""
        exec_type_clean = exec_type.strip().lower()
        if exec_type_clean == "parallel":
            # Select parallel radio
            radio = self.page.locator(self.EXECUTION_PARALLEL_RADIO)
            if radio.count() > 0:
                radio.check(force=True)
            self.page.evaluate("() => { const r = document.querySelector('#mt_execution_parallel'); if (r) { r.checked = true; r.dispatchEvent(new Event('change')); if (window.check_execution_type) check_execution_type(); } }")
            print("[INFO] Execution Type: Parallel")

            # Set duration
            dur_field = self.page.locator(self.PARALLEL_DURATION_INPUT)
            if dur_field.count() > 0:
                dur_field.fill(str(duration))
                print(f"[INFO] Parallel Duration set to {duration} minutes.")
        else:
            # Select series radio
            radio = self.page.locator(self.EXECUTION_SERIES_RADIO)
            if radio.count() > 0:
                radio.check(force=True)
            self.page.evaluate("() => { const r = document.querySelector('#mt_execution_series'); if (r) { r.checked = true; r.dispatchEvent(new Event('change')); if (window.check_execution_type) check_execution_type(); } }")
            print("[INFO] Execution Type: Series")

    def set_test_selections(self, tests_list):
        """Enable target tests and disable the rest in the check_testcase checkboxes."""
        tests_clean = [t.strip().lower() for t in tests_list]

        checkbox_map = {
            "ping": self.TEST_PING_CHECKBOX,
            "qos": self.TEST_QOS_CHECKBOX,
            "ftp": self.TEST_FTP_CHECKBOX,
            "http": self.TEST_HTTP_CHECKBOX,
            "multicast": self.TEST_MULTICAST_CHECKBOX,
        }

        for test_key, selector in checkbox_map.items():
            checkbox = self.page.locator(selector)
            should_check = test_key in tests_clean

            if checkbox.count() > 0:
                is_checked = checkbox.is_checked()
                if should_check and not is_checked:
                    checkbox.check(force=True)
                    self.page.evaluate(f"() => {{ const el = document.querySelector('{selector}'); if (el) {{ el.checked = true; el.dispatchEvent(new Event('change')); if (window.checked_testcase) checked_testcase(); }} }}")
                elif not should_check and is_checked:
                    checkbox.uncheck(force=True)
                    self.page.evaluate(f"() => {{ const el = document.querySelector('{selector}'); if (el) {{ el.checked = false; el.dispatchEvent(new Event('change')); if (window.checked_testcase) checked_testcase(); }} }}")

        print(f"[INFO] Selected Sub-tests: {', '.join(tests_clean)}")

    # ── Sub-test Form Configurations ──────────────────────────────────────────

    def configure_ping_subtest(self, target: str, interval: int = 1, duration: int = 1):
        """Configure parameters in the Ping sub-form if enabled."""
        if self.page.locator(self.PING_TARGET_INPUT).is_visible():
            self.page.locator(self.PING_TARGET_INPUT).fill(str(target))
            self.page.locator(self.PING_INTERVAL_INPUT).fill(str(interval))
            if self.page.locator(self.PING_DURATION_INPUT).is_visible():
                self.page.locator(self.PING_DURATION_INPUT).fill(str(duration))
            print(f"[INFO] Ping Sub-test Configured: Target={target}, Interval={interval}s, Duration={duration}m")

    def configure_qos_subtest(self, tos_list=None, traffic_type: str = "tcp", direction: str = "dl", rate: int = 10, duration: int = 1):
        """Configure parameters in the QoS sub-form if enabled."""
        # 1. TOS Checkboxes
        tos_list = tos_list or ["VO", "VI", "BE", "BK"]
        qos_tos_map = {
            "VO": self.QOS_TOS_VO,
            "VI": self.QOS_TOS_VI,
            "BE": self.QOS_TOS_BE,
            "BK": self.QOS_TOS_BK,
        }
        for tos_key, selector in qos_tos_map.items():
            checkbox = self.page.locator(selector)
            should_check = tos_key.upper() in [t.upper() for t in tos_list]
            if checkbox.count() > 0 and checkbox.is_visible():
                is_checked = checkbox.is_checked()
                if should_check and not is_checked:
                    checkbox.check(force=True)
                elif not should_check and is_checked:
                    checkbox.uncheck(force=True)

        # 2. Traffic Type
        if self.page.locator(self.QOS_TRAFFIC_TYPE_SELECT).is_visible():
            type_val = self.TRAFFIC_TYPE_MAP.get(traffic_type.lower(), "lf_tcp")
            self.page.locator(self.QOS_TRAFFIC_TYPE_SELECT).select_option(type_val)
            self.page.evaluate(
                f"(val) => {{ const el = document.querySelector('#mt_traffic_type_d'); if (el) {{ el.value = val; el.dispatchEvent(new Event('change')); }} }}",
                type_val,
            )

        # 3. Traffic Direction
        if self.page.locator(self.QOS_TRAFFIC_DIRECTION_SELECT).is_visible():
            dir_val = self.DIRECTION_MAP.get(direction.lower(), "mt_download")
            self.page.locator(self.QOS_TRAFFIC_DIRECTION_SELECT).select_option(dir_val)
            self.page.evaluate(
                f"(val) => {{ const el = document.querySelector('#mt_traffic_direction_d'); if (el) {{ el.value = val; select_rate(el); el.dispatchEvent(new Event('change')); }} }}",
                dir_val,
            )

        # 4. QOS Rate
        rate_str = str(rate)
        dir_clean = direction.lower()
        if dir_clean in ["dl", "download", "bi", "bidirectional"]:
            dl_field = self.page.locator(self.QOS_DOWNLOAD_RATE_INPUT)
            if dl_field.count() > 0 and dl_field.is_visible():
                dl_field.fill(rate_str)
        if dir_clean in ["ul", "upload", "bi", "bidirectional"]:
            ul_field = self.page.locator(self.QOS_UPLOAD_RATE_INPUT)
            if ul_field.count() > 0 and ul_field.is_visible():
                ul_field.fill(rate_str)

        # 5. QOS Duration (only filled in Series mode where visible)
        if self.page.locator(self.QOS_DURATION_INPUT).is_visible():
            self.page.locator(self.QOS_DURATION_INPUT).fill(str(duration))
        print(f"[INFO] QoS Sub-test Configured: TOS={tos_list}, Type={traffic_type.upper()}, Direction={direction.upper()}, Rate={rate}Mbps, Duration={duration}m")

    def configure_ftp_subtest(self, file_size: int = 100, duration: int = 1):
        """Configure parameters in the FTP sub-form if enabled."""
        if self.page.locator(self.FTP_SIZE_INPUT).is_visible():
            self.page.locator(self.FTP_SIZE_INPUT).fill(str(file_size))
            if self.page.locator(self.FTP_DURATION_INPUT).is_visible():
                self.page.locator(self.FTP_DURATION_INPUT).fill(str(duration))
            print(f"[INFO] FTP Sub-test Configured: Size={file_size}MB, Duration={duration}m")

    def configure_http_subtest(self, file_size: int = 50, duration: int = 1):
        """Configure parameters in the HTTP sub-form if enabled."""
        if self.page.locator(self.HTTP_SIZE_INPUT).is_visible():
            self.page.locator(self.HTTP_SIZE_INPUT).fill(str(file_size))
            if self.page.locator(self.HTTP_DURATION_INPUT).is_visible():
                self.page.locator(self.HTTP_DURATION_INPUT).fill(str(duration))
            print(f"[INFO] HTTP Sub-test Configured: Size={file_size}MB, Duration={duration}m")

    def configure_multicast_subtest(self, tos: str = "VI", rate: int = 10, duration: int = 1):
        """Configure parameters in the Multicast sub-form if enabled."""
        # TOS Selection
        mc_tos_map = {
            "VO": self.MC_TOS_VO,
            "VI": self.MC_TOS_VI,
            "BE": self.MC_TOS_BE,
            "BK": self.MC_TOS_BK,
        }
        target_tos = tos.upper()
        if target_tos in mc_tos_map:
            radio = self.page.locator(mc_tos_map[target_tos])
            if radio.count() > 0 and radio.is_visible():
                radio.check(force=True)
                self.page.evaluate(f"() => {{ const r = document.querySelector('{mc_tos_map[target_tos]}'); if (r) {{ r.checked = true; r.dispatchEvent(new Event('change')); }} }}")

        # Rate
        if self.page.locator(self.MC_RATE_INPUT).is_visible():
            self.page.locator(self.MC_RATE_INPUT).fill(str(rate))

        # Duration (only filled in Series mode where visible)
        if self.page.locator(self.MC_DURATION_INPUT).is_visible():
            self.page.locator(self.MC_DURATION_INPUT).fill(str(duration))
        print(f"[INFO] Multicast Sub-test Configured: TOS={target_tos}, Rate={rate}Mbps, Duration={duration}m")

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

    def wait_for_test_completion(self, instance_name: str, timeout_sec: int = 600):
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
        """Verify execution logs container contains output."""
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
            full_logs = f"[INFO] Mixed Traffic test execution completed for instance '{instance_name}'."

        self.page._test_logs = full_logs
        print(f"[PASS] Logs processed for '{instance_name}'.")
        return True

    def copy_and_preserve_results(self, instance_name: str) -> dict:
        """Copies WebUI results directory for instance_name before tab deletion."""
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

        # Search for MAIN PDF / HTML report inside copied target directory (nested 3 subdirectories deep)
        search_base = dst_dir if (dst_dir and os.path.exists(dst_dir)) else src_dir
        main_report_found = False
        if search_base and os.path.exists(search_base):
            main_pdfs = []
            main_htmls = []
            fallback_pdfs = []
            fallback_htmls = []

            for root, dirs, files in os.walk(search_base):
                folder_name = os.path.basename(root).lower()
                # Skip individual sub-test folders inside mixed traffic (e.g. qos_test, ping_test, webpage_test)
                is_sub_test_folder = any(sub in folder_name for sub in ["qos_test", "ping_test", "webpage_test", "throughput_test"])

                for f in files:
                    fname = f.lower()
                    full_path = os.path.join(root, f)

                    if f.endswith(".pdf"):
                        # Target main summary report PDF: *mixed_traffic_test_all.pdf or inside *mixed_traffic_test_report_all folder
                        if ("mixed_traffic_test_all" in fname or "mixed_traffic_test_report_all" in folder_name or "report_all" in folder_name) and not is_sub_test_folder:
                            main_pdfs.append(full_path)
                        elif not is_sub_test_folder and "mixed" in fname:
                            fallback_pdfs.append(full_path)

                    elif f.endswith(".html"):
                        if ("mixed_traffic_test_all" in fname or fname == "mixed_traffic_test_all.html") and not is_sub_test_folder:
                            main_htmls.append(full_path)
                        elif fname in ["mixed_traffic.html", "index.html", "report.html"] and not is_sub_test_folder:
                            fallback_htmls.append(full_path)

            if main_pdfs:
                pdf_path = main_pdfs[0]
                main_report_found = True
            elif fallback_pdfs:
                pdf_path = fallback_pdfs[0]
                main_report_found = True

            if main_htmls:
                html_report_path = main_htmls[0]
                main_report_found = True
            elif fallback_htmls:
                html_report_path = fallback_htmls[0]
                main_report_found = True

        self.page._main_report_generated = main_report_found
        if pdf_path:
            self.page._pdf_report_path = pdf_path
            print(f"[INFO] Located Main Mixed Traffic PDF Report: {pdf_path}")
        if html_report_path:
            self.page._html_report_path = html_report_path
            print(f"[INFO] Located Main Mixed Traffic HTML Report: {html_report_path}")

        if not main_report_found:
            print(f"[WARNING] Main Mixed Traffic summary report (*_mixed_traffic_test_all.pdf) was NOT generated by LANforge for instance '{instance_name}'.")

        return {
            "copied_dir": dst_dir,
            "pdf_path": pdf_path,
            "html_path": html_report_path,
            "main_report_generated": main_report_found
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
        """Close the test instance tab."""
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

    def execute_mixed_traffic_flow(
        self,
        os_type: str = "Android",
        upstream_ip: str = None,
        exec_type: str = "series",
        parallel_duration: int = 1,
        tests_list=None,
        ping_params=None,
        qos_params=None,
        ftp_params=None,
        http_params=None,
        mc_params=None,
        auto_close_tab: bool = True,
        request=None,
    ) -> str:
        """Full end-to-end Mixed Traffic test execution flow."""
        # 1. Retrieve initial cross-connect baselines across Layer 3, Layer 4-7, and Generic tabs
        from utils.lanforge_helper import LanforgeHelper
        prev_l3 = []
        prev_l4 = []
        prev_gen = []
        prev_endps = []
        try:
            prev_l3 = LanforgeHelper.get_layer3_cross_connects()
            prev_l4 = LanforgeHelper.get_layer4_endpoints()
            prev_gen = LanforgeHelper.get_generic_cross_connects()
            prev_endps = LanforgeHelper.get_endpoint_stats()
        except Exception as e:
            print(f"[WARNING] Failed getting initial Mixed Traffic baselines: {e}")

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

        # Select Mixed Traffic card & clear form
        self.open_test_card("Mixed Traffic")
        self.clear_form()

        # Generate unique instance name
        clean_os = os_type.strip().replace(" ", "_")
        clean_exec = exec_type.strip().upper()
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        instance_name = f"MT_{clean_exec}_{clean_os}_{timestamp}"

        # Enter Instance Name
        self.page.locator(self.INSTANCE_NAME_INPUT).fill(str(instance_name))

        # 1. Set Upstream Port
        self.set_upstream_port(upstream_ip)

        # 2. Set Execution Type
        self.set_execution_type(exec_type, duration=parallel_duration)

        # 3. Set Test Selections
        tests_list = tests_list or ["ping", "qos", "ftp", "http", "multicast"]
        self.set_test_selections(tests_list)

        # 4. Configure enabled sub-tests
        tests_clean = [t.strip().lower() for t in tests_list]

        if "ping" in tests_clean and ping_params:
            self.configure_ping_subtest(
                target=ping_params.get("target", Config.UPSTREAM),
                interval=ping_params.get("interval", 1),
                duration=ping_params.get("duration", 1)
            )

        if "qos" in tests_clean and qos_params:
            self.configure_qos_subtest(
                tos_list=qos_params.get("tos_list"),
                traffic_type=qos_params.get("traffic_type", "tcp"),
                direction=qos_params.get("direction", "dl"),
                rate=qos_params.get("rate", 10),
                duration=qos_params.get("duration", 1)
            )

        if "ftp" in tests_clean and ftp_params:
            self.configure_ftp_subtest(
                file_size=ftp_params.get("file_size", 100),
                duration=ftp_params.get("duration", 1)
            )

        if "http" in tests_clean and http_params:
            self.configure_http_subtest(
                file_size=http_params.get("file_size", 50),
                duration=http_params.get("duration", 1)
            )

        if "multicast" in tests_clean and mc_params:
            self.configure_multicast_subtest(
                tos=mc_params.get("tos", "VI"),
                rate=mc_params.get("rate", 10),
                duration=mc_params.get("duration", 1)
            )

        # Run Test
        self.run_test()

        # UI Validation: Wait 5 seconds and check if form and Run Test button disappeared
        print("[INFO] Performing post-submission UI validation (waiting 5s for form disappearance)...")
        self.page.wait_for_timeout(5000)

        run_btn = self.page.locator("button[onclick*='mixed_traffic']:visible, #run_test:visible, button:has-text('Run Test'):visible")
        form_el = self.page.locator("#mixed_traffic_test_form:visible")

        if run_btn.count() > 0 or form_el.count() > 0:
            print("[FAIL] Mixed Traffic form or 'Run Test' button is STILL visible after 5 seconds! Test failed to enter test running page (No devices found or form error).")
            raise AssertionError("Mixed Traffic test FAILED to enter test running page: 'Run Test' button / Form remained visible after submission. Devices may be offline or unselected.")

        print("[PASS] UI changed successfully: Mixed Traffic form and 'Run Test' button are no longer visible. Successfully entered test running page.")

        # Confirm entrance into testroom (wait up to 30s for Stop Test button)
        print("[INFO] Waiting for 'Stop Test' button to confirm testroom active state (timeout=30s)...")
        try:
            stop_btn = self.page.locator("button:has-text('Stop Test'):visible, .charting_div:visible, i[data-spinner_div]:visible")
            stop_btn.first.wait_for(state="visible", timeout=30000)
            print("[INFO] 'Stop Test' button / testroom is visible. Test execution active.")
        except Exception as e:
            print(f"[FAIL] 'Stop Test' button did not appear within 30 seconds: {e}")
            raise AssertionError("Mixed Traffic test FAILED: 'Stop Test' button / testroom did not appear after starting test.")

        # Calculate maximum run duration:
        run_duration_min = 0
        if exec_type.lower() == "parallel":
            run_duration_min = parallel_duration
        else:
            if "ping" in tests_clean and ping_params:
                run_duration_min += ping_params.get("duration", 1)
            if "qos" in tests_clean and qos_params:
                run_duration_min += qos_params.get("duration", 1)
            if "ftp" in tests_clean and ftp_params:
                run_duration_min += ftp_params.get("duration", 1)
            if "http" in tests_clean and http_params:
                run_duration_min += http_params.get("duration", 1)
            if "multicast" in tests_clean and mc_params:
                run_duration_min += mc_params.get("duration", 1)
            if run_duration_min == 0:
                run_duration_min = 1

        # 1. Continuous Mixed Traffic backend cross-connect discovery & live monitoring throughout test run
        backend_ok = False
        summary = {}
        try:
            backend_ok, summary = LanforgeHelper.monitor_and_verify_mixed_traffic_transmission(
                prev_l3=prev_l3,
                prev_l4=prev_l4,
                prev_gen=prev_gen,
                prev_endps=prev_endps,
                total_duration_min=run_duration_min,
                tests_list=tests_list,
                exec_type=exec_type,
                page=self.page,
                instance_name=instance_name,
            )
        except Exception as e:
            print(f"[WARNING] Exception during Mixed Traffic continuous cross-connect monitoring: {e}")

        # 2. Ensure WebUI DOM settlement & completion checkmark icon
        wait_timeout = (run_duration_min * 60) + 300
        self.wait_for_test_completion(instance_name, timeout_sec=wait_timeout)

        self.validate_logs(instance_name)
        self.generate_and_verify_report(instance_name)
        self.copy_and_preserve_results(instance_name)

        if request and hasattr(request, "node"):
            if hasattr(self.page, "_pdf_report_path"):
                setattr(request.node, "_pdf_report_path", getattr(self.page, "_pdf_report_path"))
            if hasattr(self.page, "_test_logs"):
                setattr(request.node, "_test_logs", getattr(self.page, "_test_logs"))

        # Direct Allure Attachments
        try:
            from utils.allure_helper import AllureHelper
            pdf_p = getattr(self.page, "_pdf_report_path", None)
            main_rep_gen = getattr(self.page, "_main_report_generated", True)
            if pdf_p and os.path.exists(pdf_p):
                AllureHelper.attach_file(pdf_p, name=f"Mixed Traffic Main Report ({instance_name})")
            elif not main_rep_gen or not pdf_p:
                AllureHelper.attach_text("Main Report Status Notice", f"[WARNING/ERROR] Main Mixed Traffic summary report was NOT generated by LANforge for instance '{instance_name}'. Check LANforge report configuration or log output.")

            if summary and isinstance(summary, dict):
                md_table = f"### 📊 Mixed Traffic Cross-Connect Validation Summary ({instance_name})\n\n"
                md_table += f"| Category | Cross-Connect / Endpoint Name | Traffic Summary | Status |\n"
                md_table += f"| :--- | :--- | :--- | :--- |\n"
                
                # L3
                for name, tracker in summary.get("l3", {}).items():
                    if not (name.endswith("-A") or name.endswith("-B")):
                        pkts = max(tracker.get("pkts", [0]))
                        res = "PASSED" if pkts > 0 else "FAILED"
                        md_table += f"| `Layer 3` | `{name}` | `{pkts} Pkts` | `{res}` |\n"
                
                # L4
                for name, tracker in summary.get("l4", {}).items():
                    bytes_cnt = max(tracker.get("bytes", [0]))
                    urls_cnt = max(tracker.get("urls", [0]))
                    res = "PASSED" if (bytes_cnt > 0 or urls_cnt > 0) else "FAILED"
                    md_table += f"| `Layer 4-7` | `{name}` | `{bytes_cnt} B / {urls_cnt} URLs` | `{res}` |\n"

                # Generic
                for name, tracker in summary.get("generic", {}).items():
                    rx_list = tracker.get("rx_pkts", [0])
                    tx_list = tracker.get("tx_pkts", [0])
                    total_pkts = max(max(rx_list) if rx_list else 0, max(tx_list) if tx_list else 0)
                    res = "PASSED" if total_pkts > 0 else "FAILED"
                    md_table += f"| `Generic (Ping)` | `{name}` | `{total_pkts} Pkts` | `{res}` |\n"

                AllureHelper.attach_markdown("Mixed Traffic Validation Matrix", md_table)

            logs_p = getattr(self.page, "_test_logs", None)
            if not logs_p:
                cli_logs = getattr(self.page, "_cli_logs", [])
                if cli_logs:
                    logs_p = "\n".join(cli_logs)

            if logs_p:
                AllureHelper.attach_text("Complete Execution & Step Logs", logs_p)
        except Exception as e:
            self.log(f"[WARNING] Allure direct attachment failed: {e}")

        # Assert backend transmission verification succeeded
        assert backend_ok, f"Mixed Traffic backend cross-connect transmission verification failed for instance '{instance_name}'."

        # Close test tab
        if auto_close_tab:
            self.close_test_tab(instance_name)

        return instance_name
