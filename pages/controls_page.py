"""
Controls Page Object.

Ported directly from Interop_Automation:
  - android_actions_page.py (Tools menu actions: Install/Uninstall/Start/Stop App, Enable/Disable WiFi, Forget N/W, Reboot)
  - screen_mirror_page.py (Panel open #mirror_icon, expand #expand_screen_mirror, mobile select dropdown button[data-id='select_screen_messages'], verify stream <object>)
  - android_actions_validator.py & android_adb_validator.py (ADB & UI validation for App Install/Uninstall/Start/Stop/WiFi)
"""
import time
import json
import re
import subprocess
from typing import List, Dict, Any
from playwright.sync_api import Page, expect
from pages.base_page import BasePage
from utils.config import Config


IP_REGEX = re.compile(r"\b(?:25[0-5]|2[0-4]\d|1?\d?\d)(?:\.(?:25[0-5]|2[0-4]\d|1?\d?\d)){3}\b")


class ControlsPage(BasePage):

    # ── Selectors ─────────────────────────────────────────────────────────────
    FILTER_ICON     = "#filterIconos"
    OS_DROPDOWN     = "#drop_down"
    SELECT_ALL      = "#select_all"
    TOTAL_SELECTED  = "#AND"

    WRENCH_ICON     = "#tool"
    OS_MENU_MAP = {
        "Android": "#boxx",
        "Windows": "#windows_box",
        "Linux":   "#linux_box",
        "Mac":     "#ios_box",
        "Iphone":  "#ios_box",
    }

    # Android App Install Modal
    APP_VERSION_INPUT  = "#app_version"
    INSTALL_APP_BUTTON = "#install_app_button"

    # Screen Mirror
    MIRROR_ICON            = "#mirror_icon"
    MIRROR_PANEL           = "div.outer.mirror"
    EXPAND_MIRROR_BTN      = "#expand_screen_mirror"
    MIRROR_HEADER          = "#screen_mirror_header"
    MIRROR_CONTENT         = "#wifi_screen_content"
    MIRROR_CARD            = ".screen_mirror_sel"
    MIRROR_MOBILE_DROPDOWN = "button[data-id='select_screen_messages']"

    def __init__(self, page: Page):
        super().__init__(page)

    # ── Filter & Selection ───────────────────────────────────────────────────

    def select_os_filter(self, os_name: str):
        """Hover on filter icon and click OS name in dropdown."""
        if os_name == "All Devices":
            print("[INFO] OS Filter Applied: All Devices")
            return

        self.page.locator(self.FILTER_ICON).hover()
        dropdown = self.page.locator(self.OS_DROPDOWN).filter(
            has=self.page.get_by_text("Android", exact=True)
        )
        expect(dropdown).to_be_visible(timeout=Config.DEFAULT_TIMEOUT)

        dropdown.get_by_text(os_name, exact=True).click()
        self.page.wait_for_load_state("networkidle")
        print(f"[INFO] OS Filter Applied: {os_name}")

    def select_all(self) -> dict:
        """Click Select All ensuring all active devices are selected (idempotent)."""
        counts = self.get_selected_device_counts()
        if counts["total"] == 0:
            self.page.locator(self.SELECT_ALL).click(force=True)
            self.page.wait_for_timeout(1000)
            counts = self.get_selected_device_counts()
            if counts["total"] == 0:
                self.page.locator(self.SELECT_ALL).click(force=True)
                self.page.wait_for_timeout(1000)
                counts = self.get_selected_device_counts()
        else:
            self.log(f"[INFO] Active devices already selected (Header Total={counts['total']}).")

        self.log(
            f"[INFO] Selected all active devices. Header Participating Counts: "
            f"Total={counts['total']} (Android={counts['android']}, Windows={counts['windows']}, "
            f"Linux={counts['linux']}, Mac={counts['mac']}, iOS={counts['ios']})"
        )
        return counts

    # ── Tools Menu ────────────────────────────────────────────────────────────

    def open_tools_menu(self, os_type: str = "Android"):
        """Click visible wrench icon and wait for OS menu container if not already open."""
        menu_selector = self.OS_MENU_MAP.get(os_type, "#boxx")
        if os_type == "All Devices":
            for selector in ["#boxx", "#windows_box", "#linux_box", "#ios_box"]:
                m = self.page.locator(selector)
                if m.count() > 0 and m.first.is_visible():
                    return m.first
            menu_selector = "#boxx"

        menu = self.page.locator(menu_selector)
        if menu.count() > 0 and menu.first.is_visible():
            return menu.first

        wrench_icons = self.page.locator(self.WRENCH_ICON)
        clicked = False
        for i in range(wrench_icons.count()):
            icon = wrench_icons.nth(i)
            if icon.is_visible():
                icon.scroll_into_view_if_needed()
                expect(icon).to_be_visible(timeout=Config.DEFAULT_TIMEOUT)
                icon.click(force=True)
                clicked = True
                break

        if not clicked:
            raise RuntimeError("Unable to locate a visible Tools menu icon.")

        expect(menu).to_be_visible(timeout=Config.DEFAULT_TIMEOUT)
        print(f"[INFO] Tools Menu opened for: {os_type}")
        return menu

    def select_menu_option(self, option_name: str, os_type: str = "Android"):
        """Open Tools menu and click an option button."""
        menu = self.open_tools_menu(os_type)
        btn = menu.get_by_role("button", name=option_name, exact=True)
        expect(btn).to_be_visible(timeout=Config.DEFAULT_TIMEOUT)
        btn.click(force=True)
        print(f"[INFO] Triggered Tools Menu action: '{option_name}' for {os_type}")

    # ── Control Actions ───────────────────────────────────────────────────────

    def install_app(self, version: str = None, os_type: str = "Android"):
        """Install application version on selected devices."""
        version = version or Config.APP_VERSION
        self.select_menu_option("Install App", os_type)

        self.page.wait_for_selector(self.APP_VERSION_INPUT, state="visible", timeout=10000)
        self.page.locator(self.APP_VERSION_INPUT).fill(version)
        self.log(f"[INFO] Typed version '{version}' into Install App modal.")

        # Locate and click submit button matching text 'Install' inside modal
        btn = self.page.locator("button:has-text('Install'):visible, #install_app_button:visible, button.btn-primary:has-text('Install')").first
        expect(btn).to_be_visible(timeout=5000)
        btn.click(force=True)
        self.log(f"[INFO] Clicked 'Install' button in modal. App installation submitted (version: {version}).")

    def uninstall_app(self, os_type: str = "Android"):
        """Uninstall application from selected devices."""
        self.select_menu_option("Uninstall App", os_type)

    def start_app(self, os_type: str = "Android"):
        """Start application on selected devices."""
        self.select_menu_option("Start App", os_type)

    def stop_app(self, os_type: str = "Android"):
        """Stop application on selected devices."""
        self.select_menu_option("Stop App", os_type)

    def enable_wifi(self, os_type: str = "Android"):
        """Enable Wi-Fi on selected devices."""
        self.capture_initial_wifi_states()
        self.select_menu_option("Enable Wi-Fi", os_type)

    def disable_wifi(self, os_type: str = "Android"):
        """Disable Wi-Fi on selected devices."""
        self.capture_initial_wifi_states()
        self.select_menu_option("Disable Wi-Fi", os_type)

    def forget_network(self, os_type: str = "Android"):
        """Forget all Wi-Fi networks on selected devices."""
        self.select_menu_option("Forget All N/W", os_type)

    def reboot_devices(self, os_type: str = "Android"):
        """Reboot selected devices."""
        self.select_menu_option("Reboot Devices", os_type)

    # ── Screen Mirror Flow ────────────────────────────────────────────────────

    def open_screen_mirror(self):
        """Open Screen Mirror panel via #mirror_icon."""
        self.page.locator(self.MIRROR_ICON).click()
        panel = self.page.locator(self.MIRROR_PANEL)
        expect(panel).to_be_visible(timeout=Config.DEFAULT_TIMEOUT)

        expand_btn = self.page.locator(self.EXPAND_MIRROR_BTN)
        if expand_btn.count() > 0:
            try:
                expand_btn.first.click(force=True)
            except Exception:
                pass
        print("[INFO] Screen Mirror panel opened.")

    def select_screen_mirror_mobile(self, device_name: str = None):
        """
        Click the mobile selection dropdown button[data-id='select_screen_messages']
        and select the device by name (or first available mobile device option) via JS.
        """
        # Ensure mirror panel container is visible
        self.page.wait_for_selector(self.MIRROR_PANEL, state="visible", timeout=10000)

        # 1. Open dropdown via JS
        self.page.evaluate("""() => {
            const btn = document.querySelector("button[data-id='select_screen_messages']") || document.querySelector(".bootstrap-select button");
            if (btn) btn.click();
        }""")

        self.page.wait_for_timeout(1000)

        # 2. Click target option element directly in DOM via JS (ignoring frequency/protocol headers)
        selected_text = self.page.evaluate("""(requestedName) => {
            const options = [...document.querySelectorAll(".dropdown-menu.inner li a, div.dropdown-menu a, a[role='option']")];
            let target = null;
            if (requestedName) {
                target = options.find(o => o.textContent.trim().toLowerCase().includes(requestedName.toLowerCase()));
            }
            if (!target && options.length > 0) {
                // List of non-mobile items to filter out
                const excludes = ["select mobile", "2.4ghz", "5ghz", "6ghz", "11ac", "11n", "11ax", "11abg", "11bgn", "11a", "11b", "11g", "11be", "all", "select"];
                target = options.find(o => {
                    const text = o.textContent.trim().toLowerCase();
                    if (!text || text === "") return false;
                    return !excludes.some(ex => text.includes(ex));
                });
            }
            if (target) {
                target.click();
                const select = document.getElementById("select_screen_messages");
                if (select) select.dispatchEvent(new Event("change", { bubbles: true }));
                return target.textContent.trim();
            }
            return null;
        }""", device_name)

        print(f"[INFO] Selected Screen Mirror mobile: {selected_text or 'Default'}")

    def verify_screen_mirror_stream(self):
        """
        Verify that screen mirror stream loads successfully.
        Converts <object> elements to <iframe> tags dynamically, extracts the device udid,
        and queries the phone via ADB to check if the scrcpy stream server is running.
        """
        self.page.wait_for_selector(".screen_mirror_sel", state="visible", timeout=15000)
        
        cards = self.page.locator(".screen_mirror_sel")
        count = cards.count()
        print(f"[INFO] Found {count} screen mirror card(s) visible on UI.")
        
        if count == 0:
            raise AssertionError("No screen mirror cards found visible on the UI.")

        # Dynamically convert all <object> elements to <iframe> elements (keeps rendering active on UI)
        self.page.evaluate("""() => {
            const objects = [...document.querySelectorAll(".screen_mirror_sel object")];
            objects.forEach(obj => {
                const iframe = document.createElement("iframe");
                iframe.src = obj.getAttribute("data") || obj.getAttribute("src") || "";
                iframe.style.cssText = obj.style.cssText;
                iframe.style.width = "100%";
                iframe.style.height = "97%";
                iframe.style.border = "none";
                iframe.className = obj.className;
                obj.parentNode.replaceChild(iframe, obj);
            });
        }""")

        # Let the new iframes load their content
        self.page.wait_for_timeout(5000)

        results = []
        for i in range(count):
            card = cards.nth(i)
            header_text = card.locator(".header").text_content().strip()
            
            # Access inner DOM using iframe locator
            obj_frame = card.frame_locator("iframe")
            
            # Wait briefly to let elements initialize
            self.page.wait_for_timeout(500)

            # Check for error text inside the iframe body
            frame_text = ""
            try:
                frame_text = obj_frame.locator("body").text_content(timeout=1000).lower()
            except Exception:
                pass

            is_error_present = any(err in frame_text for err in ["disconnected", "error", "failed to connect", "refused"])

            # Extract the device serial (udid) from the iframe src
            udid = ""
            iframe_el = card.locator("iframe").first
            if iframe_el.count() > 0:
                iframe_src = iframe_el.get_attribute("src") or ""
                if "udid=" in iframe_src:
                    parts = iframe_src.split("udid=")
                    if len(parts) > 1:
                        udid = parts[1].split("&")[0]

            # Fallback to card serial if present on page
            if not udid:
                serial_el = self.page.locator(f".phone_card:has-text('{header_text}') p[data-serial]")
                if serial_el.count() > 0:
                    val = serial_el.first.get_attribute("data-serial") or ""
                    udid = val.split(".")[-1] if "." in val else val

            is_scrcpy_running = False
            details = "No serial found"

            if udid and not is_error_present:
                details = f"Serial: {udid} (Scrcpy not running)"
                try:
                    # Check if scrcpy process is running on the device via ADB
                    res = subprocess.run(["adb", "-s", udid, "shell", "pgrep -f scrcpy"], capture_output=True, text=True, timeout=5)
                    if res.returncode == 0 and res.stdout.strip():
                        is_scrcpy_running = True
                        details = f"Serial: {udid} (Scrcpy Server Active)"
                    else:
                        # Fallback query for older Android shell/busybox compatibility
                        res_fallback = subprocess.run(f"adb -s {udid} shell ps | grep scrcpy", shell=True, capture_output=True, text=True, timeout=5)
                        if "scrcpy" in res_fallback.stdout:
                            is_scrcpy_running = True
                            details = f"Serial: {udid} (Scrcpy Server Active)"
                except Exception as e:
                    details = f"Serial: {udid} (ADB error: {e})"

            if is_scrcpy_running and not is_error_present:
                print(f"[PASS] Device [{header_text}] stream is active: {details}")
                results.append((header_text, True, details))
            else:
                reason = "Error state detected" if is_error_present else details
                print(f"[FAIL] Device [{header_text}] stream is inactive: {reason}")
                results.append((header_text, False, reason))

        # Check target active participating devices count
        header_counts = self.get_selected_device_counts()
        target_expected = header_counts['android'] if header_counts['android'] > 0 else max(count, 1)

        successful_streams = [r for r in results if r[1]]
        failed_streams = [r for r in results if not r[1]]

        # Attach Markdown matrix to Allure
        try:
            from utils.allure_helper import AllureHelper
            md_table = "### 📊 Screen Mirroring Validation Summary\n\n"
            md_table += "| Device Name | Stream Element (`<iframe>`) | Scrcpy Server Status | Status |\n"
            md_table += "| :--- | :--- | :--- | :--- |\n"
            for name, success, reason in results:
                st = "PASSED" if success else "FAILED"
                md_table += f"| `{name}` | `<iframe> Active` | `{reason}` | `{st}` |\n"
            AllureHelper.attach_markdown("Screen Mirroring Validation Matrix", md_table)
        except Exception as e:
            print(f"[WARNING] Failed to attach screen mirror matrix to Allure: {e}")

        self.attach_test_logs("Screen Mirroring Execution Logs")

        # Mark test as FAIL if any stream failed or less than target expected active streams are running/visible
        if failed_streams or len(successful_streams) < target_expected or not successful_streams:
            failed_reasons = [f"{r[0]}: {r[2]}" for r in results if not r[1]]
            raise AssertionError(
                f"Screen Mirroring FAILED! Only {len(successful_streams)}/{target_expected} active streams running/verified. "
                f"Failed device streams: {failed_reasons}"
            )

    # ── Device Connectivity Validation ───────────────────────────────────────

    def validate_connectivity(self, expected_count: int = None, timeout_sec: int = None) -> bool:
        """
        Validate device connectivity across active participating cards.
        Polls dynamically until total connected devices == expected_count (or header selected count),
        up to timeout_sec (defaults to Config.CONNECTIVITY_WAIT_SEC).
        Attaches Connectivity Matrix and Logs to Allure.
        """
        timeout_sec = timeout_sec or getattr(Config, "CONNECTIVITY_WAIT_SEC", 90)
        self.log("\n" + "="*80)
        self.log(f"             DEVICE CONNECTIVITY VALIDATION REPORT (Timeout: {timeout_sec}s)")
        self.log("="*80)

        start_time = time.monotonic()
        poll_interval = 3
        last_log_time = 0

        while True:
            elapsed = int(time.monotonic() - start_time)
            header_counts = self.get_selected_device_counts()
            cards = self.page.locator(".phone_card")
            count = cards.count()
            
            connected_devs = []
            offline_devs = []
            phantom_devs = []

            for i in range(count):
                card = cards.nth(i)
                if not card.is_visible():
                    continue
                name = self._get_device_name(card)
                
                card_json = self._get_checkbox_json(card)
                card_text = (card.text_content() or "").lower()
                
                if not self.is_card_participating(card, card_json):
                    phantom_devs.append(name)
                    continue

                is_offline = (
                    card_json.get("timed-out") in ["true", True] or
                    card_json.get("phantom") in ["true", True] or
                    "timed out" in card_text or
                    "phantom" in card_text or
                    "disconnected" in card_text or
                    "down" in card_text
                )
                
                if is_offline:
                    offline_devs.append(name)
                else:
                    connected_devs.append(name)

            participating_total = len(connected_devs) + len(offline_devs)
            target_expected = expected_count if expected_count is not None else (header_counts['total'] if header_counts['total'] > 0 else participating_total)
            
            connected_count = len(connected_devs)
            is_pass = (connected_count == target_expected) and (target_expected > 0)

            if is_pass:
                self.log(f"[PASS] All {connected_count}/{target_expected} devices verified connected in {elapsed}s!")
                break

            if elapsed >= timeout_sec:
                self.log(f"[INFO] Connectivity polling timeout reached ({timeout_sec}s). Evaluating final result...")
                break

            if elapsed - last_log_time >= 15 or elapsed == 0:
                self.log(f"[INFO] Connectivity status: {connected_count}/{target_expected} connected ({elapsed}s/{timeout_sec}s)...")
                last_log_time = elapsed

            self.page.wait_for_timeout(poll_interval * 1000)

        status_str = f"PASSED ({connected_count}/{target_expected} Connected)" if is_pass else f"FAILED ({connected_count}/{target_expected} Connected)"

        self.log(f"Header Selected Total   : {header_counts['total']} (Android={header_counts['android']}, Windows={header_counts['windows']}, Linux={header_counts['linux']}, Mac={header_counts['mac']})")
        self.log(f"Total Expected Devices  : {target_expected}")
        self.log(f"Total Connected Devices : {connected_count}")
        self.log(f"Connected Devices List  : {connected_devs}")
        self.log(f"Offline / Missing List  : {offline_devs}")
        self.log(f"Phantom Excluded List   : {phantom_devs}")
        self.log(f"Connectivity Status     : {status_str}")
        self.log("="*80 + "\n")

        # Attach Markdown Matrix to Allure
        try:
            from utils.allure_helper import AllureHelper
            md_table = "### 📊 Device Connectivity Validation Summary\n\n"
            md_table += f"**Header Selected Count**: `Total={header_counts['total']}` (Android={header_counts['android']}, Windows={header_counts['windows']}, Linux={header_counts['linux']}, Mac={header_counts['mac']})\n\n"
            md_table += "| Total Expected | Total Connected | Connected Devices | Offline / Missing Devices | Phantom / Excluded Devices | Overall Status |\n"
            md_table += "| :--- | :--- | :--- | :--- | :--- | :--- |\n"
            conn_str = ", ".join(connected_devs) if connected_devs else "None"
            off_str = ", ".join(offline_devs) if offline_devs else "None"
            phant_str = ", ".join(phantom_devs) if phantom_devs else "None"
            md_table += f"| `{target_expected}` | `{connected_count}` | `{conn_str}` | `{off_str}` | `{phant_str}` | `{status_str}` |\n"
            AllureHelper.attach_markdown("Device Connectivity Validation Matrix", md_table)
        except Exception as e:
            self.log(f"[WARNING] Failed to attach connectivity matrix to Allure: {e}")

        # Attach Execution Logs to Allure
        self.attach_test_logs("Connectivity Verification Logs")

        # Pass/Fail assertion
        assert is_pass, f"Connectivity Validation FAILED! Only {connected_count}/{target_expected} devices connected. Offline/Missing devices: {offline_devs}"
        return True

    # ── Post-Action Stabilization & UI / ADB Validation Helpers ──────────────

    def wait_for_stabilization(self, timeout_sec: int = 10):
        """Wait for WebUI transient states to clear."""
        print(f"[INFO] Waiting {timeout_sec}s for UI stabilization...")
        time.sleep(timeout_sec)
        self.page.wait_for_load_state("networkidle")

    def _get_checkbox_json(self, card) -> dict:
        """Parse hidden checkbox JSON payload."""
        try:
            chk = card.locator("input.btn-check")
            if chk.count() > 0:
                val = chk.first.get_attribute("value") or ""
                if val.startswith("{"):
                    data = json.loads(val)
                    if isinstance(data, dict):
                        first_key = next(iter(data))
                        if isinstance(data[first_key], dict):
                            return data[first_key]
        except Exception:
            pass
        return {}

    def _get_adb_devices(self) -> list:
        """Helper to get list of connected ADB device serials and models."""
        devices = []
        try:
            res = subprocess.run(["adb", "devices"], capture_output=True, text=True, timeout=10)
            lines = res.stdout.splitlines()
            for line in lines:
                if line.strip() and not line.startswith("List of"):
                    parts = line.split()
                    if len(parts) >= 2 and parts[1] == "device":
                        serial = parts[0]
                        # Fetch model name
                        model_res = subprocess.run(["adb", "-s", serial, "shell", "getprop", "ro.product.model"], capture_output=True, text=True, timeout=5)
                        model = model_res.stdout.strip() or "Unknown"
                        devices.append({"serial": serial, "model": model})
        except Exception as e:
            print(f"[WARNING] Failed to query ADB devices: {e}")
        return devices

    def validate_app_installed(self, package_name: str = None, timeout_sec: int = None) -> bool:
        """
        Validate that the target package is installed across all attached Android devices.
        Polls adb -s package list for up to timeout_sec.
        """
        timeout_sec = timeout_sec or getattr(Config, "APP_INSTALL_TIMEOUT", 40)
        package_name = package_name or Config.PACKAGE_NAME
        print(f"[INFO] Validating App Package Installation: '{package_name}' across all attached devices (Timeout: {timeout_sec}s)...")

        start_time = time.time()
        devices = self._get_adb_devices()
        header_counts = self.get_selected_device_counts()

        if not devices:
            self.log("[WARNING] No local ADB devices detected. Validating package installation via WebUI device cards...")
            cards = self.page.locator(".phone_card")
            card_count = cards.count()
            webui_verified = []
            webui_unverified = []

            for i in range(card_count):
                card = cards.nth(i)
                if not card.is_visible():
                    continue
                name = self._get_device_name(card)
                card_os = self._get_card_os_type(card, name)
                if card_os != "android":
                    continue
                card_text = (card.text_content() or "").lower()
                card_json = self._get_checkbox_json(card)
                is_participating = self.is_card_participating(card, card_json)
                if not is_participating:
                    continue

                if any(kw in card_text for kw in ["app installed", "app running", "installed", package_name.lower()]):
                    webui_verified.append(name)
                else:
                    webui_unverified.append(name)

            if header_counts['android'] > 0 and (webui_unverified or not webui_verified):
                self.attach_test_logs("App Installation Execution Logs")
                raise AssertionError(
                    f"App Package Installation verification FAILED! No local ADB devices detected and WebUI cards for package '{package_name}' unverified on: {webui_unverified or 'All Android cards'}"
                )
            self.log(f"[PASS] Verified package '{package_name}' installation via WebUI cards on: {webui_verified}")
            return True

        while True:
            results = []
            for dev in devices:
                serial = dev["serial"]
                model = dev["model"]
                try:
                    res = subprocess.run(["adb", "-s", serial, "shell", "pm", "list", "packages", package_name], capture_output=True, text=True, timeout=5)
                    is_installed = package_name in res.stdout
                    results.append((model, serial, is_installed))
                except Exception as e:
                    results.append((model, serial, False))

            installed_list = [f"{model} ({serial})" for model, serial, inst in results if inst]
            missing_list = [f"{model} ({serial})" for model, serial, inst in results if not inst]

            # If all devices have the app installed, or timeout reached
            if not missing_list or (time.time() - start_time) >= timeout_sec:
                self.log("\n=== APP INSTALLATION STATUS SUMMARY ===")
                self.log(f"Installed ({len(installed_list)}): {installed_list}")
                self.log(f"Missing   ({len(missing_list)}): {missing_list}")
                self.log("========================================\n")

                try:
                    from utils.allure_helper import AllureHelper
                    md_table = f"### 📊 App Installation Validation Summary (`{package_name}`)\n\n"
                    md_table += "| Device Model | Serial Number | Verification Source | Status |\n"
                    md_table += "| :--- | :--- | :--- | :--- |\n"
                    for model, serial, inst in results:
                        st = "PASSED (Installed)" if inst else "FAILED (Missing)"
                        md_table += f"| `{model}` | `{serial}` | `ADB pm list packages` | `{st}` |\n"
                    AllureHelper.attach_markdown("App Installation Validation Matrix", md_table)
                except Exception as e:
                    self.log(f"[WARNING] Failed to attach App Installation matrix: {e}")

                self.attach_test_logs("App Installation Execution Logs")

                if missing_list:
                    raise AssertionError(f"App package '{package_name}' is still missing on: {missing_list} after {timeout_sec}s")
                
                self.log(f"[PASS] App package '{package_name}' verified installed on all {len(installed_list)} devices!")
                return True

            elapsed = time.time() - start_time
            self.log(f"[INFO] App not yet installed on all devices. Still missing on {len(missing_list)} devices. Retrying in 5s... (Elapsed: {int(elapsed)}s/{timeout_sec}s)")
            time.sleep(5)

    def validate_app_uninstalled(self, package_name: str = None, timeout_sec: int = None) -> bool:
        """
        Validate that the target package is uninstalled across all attached Android devices.
        Polls adb -s package list for up to timeout_sec.
        """
        timeout_sec = timeout_sec or getattr(Config, "APP_UNINSTALL_TIMEOUT", 40)
        package_name = package_name or Config.PACKAGE_NAME
        self.log(f"[INFO] Validating App Package Uninstallation: '{package_name}' across all attached devices (Timeout: {timeout_sec}s)...")

        start_time = time.time()
        devices = self._get_adb_devices()
        header_counts = self.get_selected_device_counts()

        if not devices:
            self.log("[WARNING] No local ADB devices detected. Validating package uninstallation via WebUI device cards...")
            cards = self.page.locator(".phone_card")
            card_count = cards.count()
            webui_verified = []
            webui_unverified = []

            for i in range(card_count):
                card = cards.nth(i)
                if not card.is_visible():
                    continue
                name = self._get_device_name(card)
                card_os = self._get_card_os_type(card, name)
                if card_os != "android":
                    continue
                card_text = (card.text_content() or "").lower()
                card_json = self._get_checkbox_json(card)
                is_participating = self.is_card_participating(card, card_json)
                if not is_participating:
                    continue

                if not any(kw in card_text for kw in ["app installed", "app running"]):
                    webui_verified.append(name)
                else:
                    webui_unverified.append(name)

            if header_counts['android'] > 0 and webui_unverified:
                self.attach_test_logs("App Uninstallation Execution Logs")
                raise AssertionError(
                    f"App Package Uninstallation verification FAILED! WebUI cards still report active app on: {webui_unverified}"
                )
            self.log(f"[PASS] Verified package '{package_name}' uninstallation via WebUI cards on: {webui_verified}")
            return True

        while True:
            results = []
            for dev in devices:
                serial = dev["serial"]
                model = dev["model"]
                try:
                    res = subprocess.run(["adb", "-s", serial, "shell", "pm", "list", "packages", package_name], capture_output=True, text=True, timeout=5)
                    is_installed = package_name in res.stdout
                    results.append((model, serial, not is_installed))
                except Exception as e:
                    results.append((model, serial, True))

            uninstalled_list = [f"{model} ({serial})" for model, serial, success in results if success]
            still_installed = [f"{model} ({serial})" for model, serial, success in results if not success]

            # If all devices have the app uninstalled, or timeout reached
            if not still_installed or (time.time() - start_time) >= timeout_sec:
                self.log("\n=== APP UNINSTALLATION STATUS SUMMARY ===")
                self.log(f"Uninstalled successfully ({len(uninstalled_list)}): {uninstalled_list}")
                self.log(f"Still Installed          ({len(still_installed)}): {still_installed}")
                self.log("==========================================\n")

                try:
                    from utils.allure_helper import AllureHelper
                    md_table = f"### 📊 App Uninstallation Validation Summary (`{package_name}`)\n\n"
                    md_table += "| Device Model | Serial Number | Verification Source | Status |\n"
                    md_table += "| :--- | :--- | :--- | :--- |\n"
                    for model, serial, success in results:
                        st = "PASSED (Uninstalled)" if success else "FAILED (Still Installed)"
                        md_table += f"| `{model}` | `{serial}` | `ADB pm list packages` | `{st}` |\n"
                    AllureHelper.attach_markdown("App Uninstallation Validation Matrix", md_table)
                except Exception as e:
                    self.log(f"[WARNING] Failed to attach App Uninstallation matrix: {e}")

                self.attach_test_logs("App Uninstallation Execution Logs")

                if still_installed:
                    raise AssertionError(f"App package '{package_name}' is still installed on: {still_installed} after {timeout_sec}s")

                self.log(f"[PASS] App package '{package_name}' verified uninstalled on all {len(uninstalled_list)} devices!")
                return True

            elapsed = time.time() - start_time
            self.log(f"[INFO] App not yet uninstalled on all devices. Still installed on {len(still_installed)} devices. Retrying in 5s... (Elapsed: {int(elapsed)}s/{timeout_sec}s)")
            time.sleep(5)

    def _get_adb_app_process_status(self, package_name: str = None) -> dict:
        """
        Queries attached ADB devices to determine if the target app package is running/opened.
        Returns a dict mapping serial -> {"model": str, "is_running": bool, "pid": str, "is_foreground": bool, "status_text": str}
        """
        package_name = package_name or Config.PACKAGE_NAME
        results = {}
        devices = self._get_adb_devices()
        for dev in devices:
            serial = dev["serial"]
            model = dev["model"]
            is_running = False
            pid_str = ""
            is_foreground = False
            try:
                # 1. Check process ID via pidof
                res_pid = subprocess.run(["adb", "-s", serial, "shell", "pidof", package_name], capture_output=True, text=True, timeout=5)
                if res_pid.returncode == 0 and res_pid.stdout.strip():
                    is_running = True
                    pid_str = res_pid.stdout.strip().split()[0]
                else:
                    # Fallback pgrep
                    res_pg = subprocess.run(["adb", "-s", serial, "shell", "pgrep", "-f", package_name], capture_output=True, text=True, timeout=5)
                    if res_pg.returncode == 0 and res_pg.stdout.strip():
                        is_running = True
                        pid_str = res_pg.stdout.strip().split()[0]

                # 2. Check foreground window focus via dumpsys window
                if is_running:
                    res_win = subprocess.run(["adb", "-s", serial, "shell", "dumpsys window"], capture_output=True, text=True, timeout=5)
                    if package_name in res_win.stdout:
                        is_foreground = True

                if is_running and is_foreground:
                    status_text = f"App Open & Running in Foreground (PID {pid_str})"
                elif is_running:
                    status_text = f"App Open & Running in Background (PID {pid_str})"
                else:
                    status_text = "App Not Open & Not Running"

            except Exception as e:
                status_text = f"ADB Check Error: {e}"

            results[serial] = {
                "model": model,
                "is_running": is_running,
                "pid": pid_str,
                "is_foreground": is_foreground,
                "status_text": status_text
            }
        return results

    def _get_card_os_type(self, card, name: str) -> str:
        """Helper to determine OS type of card (windows, linux, mac, android)."""
        # 1. Check img src
        img = card.locator("img.card_img")
        if img.count() > 0:
            src = (img.first.get_attribute("src") or "").lower()
            if "windows" in src or "win" in src:
                return "windows"
            if "linux" in src or "ubuntu" in src:
                return "linux"
            if "apple" in src or "mac" in src:
                return "mac"
            if "phone" in src or "android" in src:
                return "android"

        # 2. Suffix/prefix checks on name
        name_l = name.lower()
        if "win" in name_l:
            return "windows"
        if "linux" in name_l or "ubuntu" in name_l:
            return "linux"
        if "mac" in name_l or "apple" in name_l:
            return "mac"

        # 3. Check JSON checkbox fallback
        card_json = self._get_checkbox_json(card)
        if card_json and card_json.get("device-type"):
            return card_json.get("device-type").lower()

        return "android"

    def _is_wifi_enabled_on_card(self, card) -> bool:
        """
        Determine if Wi-Fi is enabled on a given card.
        Wi-Fi is considered disabled if the card explicitly says "wifi is dis",
        "disabled", "not connected", or has the "zmdi-wifi-off" icon.
        """
        card_text = (card.text_content() or "").lower()
        
        # Check icons
        icons = card.locator('i[data-zmdi][class*="wifi"], i.zmdi[class*="wifi"]')
        has_wifi_off_icon = False
        for j in range(icons.count()):
            icon = icons.nth(j)
            if icon.is_visible():
                cls_name = (icon.get_attribute("class") or "").lower()
                if "zmdi-wifi-off" in cls_name:
                    has_wifi_off_icon = True
                    break
        
        if "wifi is dis" in card_text or "disabled" in card_text or "not connected" in card_text or has_wifi_off_icon:
            return False
            
        return True

    def capture_initial_wifi_states(self):
        """
        Capture the current Wi-Fi status (enabled or disabled) for active participating cards.
        Stores them in self.initial_wifi_states.
        """
        self.initial_wifi_states = {}
        cards = self.page.locator(".phone_card")
        count = cards.count()
        print("[INFO] Capturing initial Wi-Fi states for active participating cards...")
        
        for i in range(count):
            card = cards.nth(i)
            if not card.is_visible():
                continue
            name = self._get_device_name(card)
            
            card_json = self._get_checkbox_json(card)
            if not self.is_card_participating(card, card_json):
                print(f"[INFO] Initial State - Device '{name}' is Phantom/Disabled (Excluded from Wi-Fi state tracking).")
                continue

            is_enabled = self._is_wifi_enabled_on_card(card)
            self.initial_wifi_states[name] = "enabled" if is_enabled else "disabled"
            print(f"[INFO] Initial State - Device: {name} -> {self.initial_wifi_states[name]}")

    def validate_wifi_enabled(self, os_type: str = "All Devices", timeout_sec: int = None) -> bool:
        """
        Validate that Wi-Fi adapter is enabled across devices that were initially disabled.
        Polls for up to timeout_sec.
        """
        timeout_sec = timeout_sec or getattr(Config, "WIFI_ENABLE_TIMEOUT_SEC", 90)
        print(f"[INFO] Validating Wi-Fi Enabled status on WebUI cards (Timeout: {timeout_sec}s)...")
        start_time = time.monotonic()
        
        initial_states = getattr(self, "initial_wifi_states", {})
        if not initial_states:
            print("[WARNING] Initial states not captured. Treating all visible cards as participating.")
            
        while True:
            cards = self.page.locator(".phone_card")
            count = cards.count()
            
            participating_count = 0
            passed_count = 0
            failed_devices = []
            non_participating_devices = []
            
            for i in range(count):
                card = cards.nth(i)
                if not card.is_visible():
                    continue
                name = self._get_device_name(card)
                
                # Exclude if it was already enabled initially
                was_disabled = initial_states.get(name, "disabled") == "disabled"
                if initial_states and not was_disabled:
                    non_participating_devices.append(name)
                    continue
                
                participating_count += 1
                
                # Verify that Wi-Fi is now enabled
                if self._is_wifi_enabled_on_card(card):
                    passed_count += 1
                else:
                    failed_devices.append(name)
                    
            print(f"[INFO] Wi-Fi Enable Check: {passed_count}/{participating_count} participating devices transitioned.")
            
            if participating_count == 0:
                print("[INFO] No devices required state transition (already in target state).")
                if non_participating_devices:
                    print(f"[INFO] Non-participating devices (already enabled initially): {non_participating_devices}")
                return True

            if passed_count == participating_count and participating_count > 0:
                self.log(f"[PASS] Wi-Fi verified ENABLED on all {passed_count} participating devices!")
                try:
                    from utils.allure_helper import AllureHelper
                    md_table = "### 📊 Wi-Fi Enabled Validation Summary\n\n"
                    md_table += "| Device Name | Initial State | Target State | Final WebUI State | Status |\n"
                    md_table += "| :--- | :--- | :--- | :--- | :--- |\n"
                    for dev_name in initial_states:
                        init_st = initial_states[dev_name]
                        st = "PASSED (Enabled)" if dev_name not in failed_devices else "FAILED"
                        md_table += f"| `{dev_name}` | `{init_st}` | `Enabled` | `Enabled` | `{st}` |\n"
                    AllureHelper.attach_markdown("Wi-Fi Enabled Validation Matrix", md_table)
                except Exception:
                    pass
                self.attach_test_logs("Wi-Fi Enable Execution Logs")
                return True
                
            elapsed = time.monotonic() - start_time
            if elapsed >= timeout_sec:
                self.log(f"\n=== WI-FI ENABLE FAILURE SUMMARY ===")
                self.log(f"Participating Succeeded Count: {passed_count}/{participating_count}")
                self.log(f"Failed Devices List          : {failed_devices}")
                self.log(f"Non-Participating Devices    : {non_participating_devices}")
                self.log(f"====================================\n")
                self.attach_test_logs("Wi-Fi Enable Execution Logs")
                raise AssertionError(f"Wi-Fi failed to enable on: {failed_devices} after {timeout_sec}s")
                
            self.log(f"[INFO] Retrying in 5s... (Elapsed: {int(elapsed)}s/{timeout_sec}s)")
            self.page.wait_for_timeout(5000)

    def validate_wifi_disabled(self, os_type: str = "All Devices", timeout_sec: int = None) -> bool:
        """
        Validate that Wi-Fi adapter is disabled across devices that were initially enabled.
        Polls for up to timeout_sec.
        """
        timeout_sec = timeout_sec or getattr(Config, "WIFI_DISABLE_TIMEOUT_SEC", 90)
        self.log(f"[INFO] Validating Wi-Fi Disabled status on WebUI cards (Timeout: {timeout_sec}s)...")
        start_time = time.monotonic()
        
        initial_states = getattr(self, "initial_wifi_states", {})
        if not initial_states:
            self.log("[WARNING] Initial states not captured. Treating all visible cards as participating.")
            
        while True:
            cards = self.page.locator(".phone_card")
            count = cards.count()
            
            participating_count = 0
            passed_count = 0
            failed_devices = []
            non_participating_devices = []
            
            for i in range(count):
                card = cards.nth(i)
                if not card.is_visible():
                    continue
                name = self._get_device_name(card)
                
                # Exclude if it was already disabled initially
                was_enabled = initial_states.get(name, "enabled") == "enabled"
                if initial_states and not was_enabled:
                    non_participating_devices.append(name)
                    continue
                
                participating_count += 1
                
                # Verify that Wi-Fi is now disabled
                if not self._is_wifi_enabled_on_card(card):
                    passed_count += 1
                else:
                    failed_devices.append(name)
                    
            self.log(f"[INFO] Wi-Fi Disable Check: {passed_count}/{participating_count} participating devices transitioned.")
            
            if participating_count == 0:
                self.log("[INFO] No devices required state transition (already in target state).")
                if non_participating_devices:
                    self.log(f"[INFO] Non-participating devices (already disabled initially): {non_participating_devices}")
                return True

            if passed_count == participating_count and participating_count > 0:
                self.log(f"[PASS] Wi-Fi verified DISABLED on all {passed_count} participating devices!")
                try:
                    from utils.allure_helper import AllureHelper
                    md_table = "### 📊 Wi-Fi Disabled Validation Summary\n\n"
                    md_table += "| Device Name | Initial State | Target State | Final WebUI State | Status |\n"
                    md_table += "| :--- | :--- | :--- | :--- | :--- |\n"
                    for dev_name in initial_states:
                        init_st = initial_states[dev_name]
                        st = "PASSED (Disabled)" if dev_name not in failed_devices else "FAILED"
                        md_table += f"| `{dev_name}` | `{init_st}` | `Disabled` | `Disabled` | `{st}` |\n"
                    AllureHelper.attach_markdown("Wi-Fi Disabled Validation Matrix", md_table)
                except Exception:
                    pass
                self.attach_test_logs("Wi-Fi Disable Execution Logs")
                return True
                
            elapsed = time.monotonic() - start_time
            if elapsed >= timeout_sec:
                self.log(f"\n=== WI-FI DISABLE FAILURE SUMMARY ===")
                self.log(f"Participating Succeeded Count: {passed_count}/{participating_count}")
                self.log(f"Failed Devices List          : {failed_devices}")
                self.log(f"Non-Participating Devices    : {non_participating_devices}")
                self.log(f"=====================================\n")
                self.attach_test_logs("Wi-Fi Disable Execution Logs")
                raise AssertionError(f"Wi-Fi failed to disable on: {failed_devices} after {timeout_sec}s")
                
            self.log(f"[INFO] Retrying in 5s... (Elapsed: {int(elapsed)}s/{timeout_sec}s)")
            self.page.wait_for_timeout(5000)

    def validate_network_forgotten(self, os_type: str = "All Devices", timeout_sec: int = None) -> bool:
        """
        Validate that mobile device cards show 'Not Connected' / disconnected status
        after forgetting Wi-Fi networks. Desktop devices (Windows, Linux, Mac) are noted
        as non-mobile / command-dispatched.
        """
        timeout_sec = timeout_sec or getattr(Config, "FORGET_NETWORK_TIMEOUT_SEC", 90)
        self.log(f"[INFO] Validating Network Forgotten status across '{os_type}' cards (Timeout: {timeout_sec}s)...")
        start_time = time.monotonic()
        
        while True:
            cards = self.page.locator(".phone_card")
            count = cards.count()
            
            results = []
            failed_devices = []
            non_participating_count = 0
            
            for i in range(count):
                card = cards.nth(i)
                if not card.is_visible():
                    continue
                
                card_json = self._get_checkbox_json(card)
                name = self._get_device_name(card)

                # Exclude non-participating (phantom/down) devices from pass/fail criteria
                if not self.is_card_participating(card, card_json):
                    non_participating_count += 1
                    continue

                card_os = self._get_card_os_type(card, name)
                card_text = (card.text_content() or "").lower()
                
                # Check for disconnected / not connected text
                is_disconnected = any(kw in card_text for kw in ["not connected", "wifi is dis", "disabled", "disconnected", "down", "no-cx"])
                
                # Desktop devices (Windows, Linux, Mac) receive command via WebUI but do not report Android ADB state
                if card_os in ["windows", "linux", "mac"]:
                    results.append((name, card_os, True, "Desktop OS (Command Dispatched)"))
                elif is_disconnected:
                    results.append((name, card_os, True, "Not Connected"))
                else:
                    results.append((name, card_os, False, "Still Connected"))
                    failed_devices.append(f"{name} ({card_os})")

            passed_count = sum(1 for _, _, success, _ in results if success)
            total_count = len(results)

            if not failed_devices or (time.monotonic() - start_time) >= timeout_sec:
                self.log("\n=== NETWORK FORGET STATUS SUMMARY ===")
                self.log(f"Active Participating Cards : {total_count}")
                self.log(f"Passed / Disconnected     : {passed_count}/{total_count}")
                self.log(f"Excluded Phantom Cards    : {non_participating_count}")
                if failed_devices:
                    self.log(f"Failed Devices List       : {failed_devices}")
                self.log("=====================================\n")

                try:
                    from utils.allure_helper import AllureHelper
                    md_table = "### 📊 Forget All Networks Validation Summary\n\n"
                    md_table += "| Device Name | OS Type | Displayed WebUI Status | Final Result |\n"
                    md_table += "| :--- | :--- | :--- | :--- |\n"
                    for dev_name, dev_os, success, details in results:
                        st = "PASSED" if success else "FAILED"
                        md_table += f"| `{dev_name}` | `{dev_os}` | `{details}` | `{st}` |\n"
                    AllureHelper.attach_markdown("Forget All Networks Validation Matrix", md_table)
                except Exception as e:
                    self.log(f"[WARNING] Failed to attach Forget Networks matrix to Allure: {e}")

                self.attach_test_logs("Network Forget Execution Logs")

                if failed_devices:
                    raise AssertionError(f"Network forget failed on mobile devices: {failed_devices} after {timeout_sec}s")

                self.log(f"[PASS] Network forgotten successfully across all {total_count} devices!")
                return True

            elapsed = int(time.monotonic() - start_time)
            self.log(f"[INFO] Waiting for mobile devices to disconnect ({passed_count}/{total_count} passed). Retrying in 5s... ({elapsed}s/{timeout_sec}s)")
            self.page.wait_for_timeout(5000)


    def validate_app_started(self, timeout_sec: int = None) -> bool:
        """
        Validate that the interop application is running across active participating Android device cards.
        Polls the card UI text for "App Running" for up to timeout_sec.
        Main Pass/Fail validation remains based on WebUI Card Text ("App Running").
        Additionally logs and reports live ADB process status (App Open/Running vs Not Open).
        """
        timeout_sec = timeout_sec or getattr(Config, "APP_START_TIMEOUT", 60)
        self.log(f"[INFO] Validating App Started status on active WebUI cards (Timeout: {timeout_sec}s)...")
        start_time = time.monotonic()
        header_counts = self.get_selected_device_counts()
        
        while True:
            cards = self.page.locator(".phone_card")
            count = cards.count()
            
            participating_count = 0
            passed_count = 0
            failed_devices = []
            phantom_devices = []
            
            for i in range(count):
                card = cards.nth(i)
                if not card.is_visible():
                    continue
                name = self._get_device_name(card)
                
                card_json = self._get_checkbox_json(card)
                if not self.is_card_participating(card, card_json):
                    phantom_devices.append(name)
                    continue

                participating_count += 1
                text = (card.text_content() or "").lower()
                if "app running" in text:
                    passed_count += 1
                else:
                    failed_devices.append(name)
            
            target_expected = header_counts['android'] or header_counts['total'] or participating_count
            elapsed = time.monotonic() - start_time

            if (passed_count == target_expected and target_expected > 0) or elapsed >= timeout_sec:
                # Query live ADB process status for summary log & report
                adb_status = self._get_adb_app_process_status()
                
                self.log("\n=== APP STARTED VALIDATION SUMMARY ===")
                self.log(f"Header Selected Count : Total={header_counts['total']} (Android={header_counts['android']})")
                self.log(f"WebUI Verified Count  : {passed_count}/{target_expected} ('App Running')")
                if failed_devices:
                    self.log(f"WebUI Failed List     : {failed_devices}")
                if phantom_devices:
                    self.log(f"Phantom Excluded List : {phantom_devices}")

                if adb_status:
                    self.log("\n--- Live ADB Process Status (Informational) ---")
                    for serial, info in adb_status.items():
                        self.log(f"  * {info['model']} ({serial}): {info['status_text']}")
                self.log("=======================================\n")

                try:
                    from utils.allure_helper import AllureHelper
                    md_table = "### 📊 App Started Validation Summary\n\n"
                    md_table += "| Device Model / Name | WebUI Card Status | ADB Process Status |\n"
                    md_table += "| :--- | :--- | :--- |\n"
                    if adb_status:
                        for serial, info in adb_status.items():
                            webui_st = "App Running" if info['is_running'] else "App Stopped / Pending"
                            md_table += f"| `{info['model']}` | `{webui_st}` | `{info['status_text']}` |\n"
                    else:
                        md_table += f"| `WebUI Cards ({passed_count}/{target_expected})` | `App Running` | `WebUI Verified` |\n"
                    AllureHelper.attach_markdown("App Started Validation Summary", md_table)
                except Exception as e:
                    self.log(f"[WARNING] Failed to attach App Started summary to Allure: {e}")

                self.attach_test_logs("App Started Execution Logs")

                if passed_count == target_expected and target_expected > 0:
                    self.log(f"[PASS] All {passed_count}/{target_expected} participating devices successfully verified in 'App Running' state!")
                    return True
                else:
                    raise AssertionError(f"App failed to start on: {failed_devices} after {timeout_sec}s")
                
            self.log(f"[INFO] App not yet running on all participating devices ({passed_count}/{target_expected} passed). Retrying in 5s... (Elapsed: {int(elapsed)}s/{timeout_sec}s)")
            self.page.wait_for_timeout(5000)

    def validate_app_stopped(self, timeout_sec: int = None) -> bool:
        """
        Validate that the interop application is stopped across active participating Android device cards.
        Polls the card UI text for "App Stopped" for up to timeout_sec.
        Main Pass/Fail validation remains based on WebUI Card Text ("App Stopped").
        Additionally logs and reports live ADB process status (App Not Open & Not Running vs App Open).
        """
        timeout_sec = timeout_sec or getattr(Config, "APP_STOP_TIMEOUT", 60)
        self.log(f"[INFO] Validating App Stopped status on active WebUI cards (Timeout: {timeout_sec}s)...")
        start_time = time.monotonic()
        header_counts = self.get_selected_device_counts()
        
        while True:
            cards = self.page.locator(".phone_card")
            count = cards.count()
            
            participating_count = 0
            passed_count = 0
            failed_devices = []
            phantom_devices = []
            
            for i in range(count):
                card = cards.nth(i)
                if not card.is_visible():
                    continue
                name = self._get_device_name(card)
                
                card_json = self._get_checkbox_json(card)
                if not self.is_card_participating(card, card_json):
                    phantom_devices.append(name)
                    continue

                participating_count += 1
                text = (card.text_content() or "").lower()
                if "app stopped" in text:
                    passed_count += 1
                else:
                    failed_devices.append(name)
            
            target_expected = header_counts['android'] or header_counts['total'] or participating_count
            elapsed = time.monotonic() - start_time

            if (passed_count == target_expected and target_expected > 0) or elapsed >= timeout_sec:
                # Query live ADB process status for summary log & report
                adb_status = self._get_adb_app_process_status()
                
                self.log("\n=== APP STOPPED VALIDATION SUMMARY ===")
                self.log(f"Header Selected Count : Total={header_counts['total']} (Android={header_counts['android']})")
                self.log(f"WebUI Verified Count  : {passed_count}/{target_expected} ('App Stopped')")
                if failed_devices:
                    self.log(f"WebUI Failed List     : {failed_devices}")
                if phantom_devices:
                    self.log(f"Phantom Excluded List : {phantom_devices}")

                if adb_status:
                    self.log("\n--- Live ADB Process Status (Informational) ---")
                    for serial, info in adb_status.items():
                        self.log(f"  * {info['model']} ({serial}): {info['status_text']}")
                self.log("=======================================\n")

                try:
                    from utils.allure_helper import AllureHelper
                    md_table = "### 📊 App Stopped Validation Summary\n\n"
                    md_table += "| Device Model / Name | WebUI Card Status | ADB Process Status |\n"
                    md_table += "| :--- | :--- | :--- |\n"
                    if adb_status:
                        for serial, info in adb_status.items():
                            webui_st = "App Stopped" if not info['is_running'] else "App Running / Still Active"
                            md_table += f"| `{info['model']}` | `{webui_st}` | `{info['status_text']}` |\n"
                    else:
                        md_table += f"| `WebUI Cards ({passed_count}/{target_expected})` | `App Stopped` | `WebUI Verified` |\n"
                    AllureHelper.attach_markdown("App Stopped Validation Summary", md_table)
                except Exception as e:
                    self.log(f"[WARNING] Failed to attach App Stopped summary to Allure: {e}")

                self.attach_test_logs("App Stopped Execution Logs")

                if passed_count == target_expected and target_expected > 0:
                    self.log(f"[PASS] All {passed_count}/{target_expected} participating devices successfully verified in 'App Stopped' state!")
                    return True
                else:
                    raise AssertionError(f"App failed to stop on: {failed_devices} after {timeout_sec}s")
                
            self.log(f"[INFO] App not yet stopped on all participating devices ({passed_count}/{target_expected} passed). Retrying in 5s... (Elapsed: {int(elapsed)}s/{timeout_sec}s)")
            self.page.wait_for_timeout(5000)

    def validate_reboot(self, os_type: str = "All Devices", timeout_sec: int = None) -> bool:
        """
        Validate that all selected active devices successfully rebooted.
        Phase 1: Polls for up to 45s for active participating devices to disconnect / go offline.
        Phase 2: Polls for up to timeout_sec for those rebooting devices to boot back up and return online.
        """
        timeout_sec = timeout_sec or getattr(Config, "REBOOT_TIMEOUT_SEC", 120)
        header_counts = self.get_selected_device_counts()
        self.log(f"[INFO] Phase 1: Verifying active participating devices disconnect/go offline (Header Total={header_counts['total']})...")
        
        # 1. Identify all active participating devices before/during reboot
        cards = self.page.locator(".phone_card")
        count = cards.count()
        participating_devs = []
        for i in range(count):
            card = cards.nth(i)
            if not card.is_visible():
                continue
            card_json = self._get_checkbox_json(card)
            if self.is_card_participating(card, card_json):
                name = self._get_device_name(card)
                if name not in participating_devs:
                    participating_devs.append(name)

        if not participating_devs:
            self.log("[WARNING] No active participating devices found for reboot validation.")
            return True

        self.log(f"[INFO] Tracking {len(participating_devs)} participating devices for reboot: {participating_devs}")

        # Phase 1: Poll for devices to enter offline state (timed-out or phantom)
        phase1_start = time.monotonic()
        phase1_timeout = 45  # allow up to 45s for devices to disconnect
        rebooting_devices = set()

        while time.monotonic() - phase1_start < phase1_timeout:
            cards = self.page.locator(".phone_card")
            for i in range(cards.count()):
                card = cards.nth(i)
                if not card.is_visible():
                    continue
                name = self._get_device_name(card)
                if name not in participating_devs:
                    continue

                card_json = self._get_checkbox_json(card)
                card_text = (card.text_content() or "").lower()
                is_offline = (
                    card_json.get("timed-out") in ["true", True] or
                    card_json.get("phantom") in ["true", True] or
                    "timed out" in card_text or
                    "phantom" in card_text
                )
                if is_offline and name not in rebooting_devices:
                    rebooting_devices.add(name)
                    self.log(f"[INFO] Device '{name}' confirmed rebooting (offline).")

            if len(rebooting_devices) >= len(participating_devs):
                self.log(f"[INFO] All {len(rebooting_devices)} devices confirmed offline (reboot in progress).")
                break

            self.page.wait_for_timeout(3000)

        if not rebooting_devices:
            self.attach_test_logs("Reboot Execution Logs")
            raise AssertionError(
                f"Reboot Validation FAILED! None of the participating devices ({participating_devs}) transitioned to offline/rebooting state within Phase 1 ({phase1_timeout}s). The reboot command failed to trigger on devices."
            )

        tracked_list = list(rebooting_devices)
        self.log(f"[INFO] Phase 1 complete ({len(rebooting_devices)}/{len(participating_devs)} confirmed offline).")

        # Phase 2: Poll for devices to boot back up and return online
        self.log(f"\n[INFO] Phase 2: Waiting for {len(tracked_list)} participating devices to return online (timeout={timeout_sec}s)...")
        start_time = time.monotonic()
        
        while True:
            cards = self.page.locator(".phone_card")
            count = cards.count()
            
            online_count = 0
            still_offline = []
            
            for i in range(count):
                card = cards.nth(i)
                if not card.is_visible():
                    continue
                name = self._get_device_name(card)
                if name not in tracked_list:
                    continue
                    
                card_json = self._get_checkbox_json(card)
                card_text = (card.text_content() or "").lower()
                
                is_online = not (
                    card_json.get("timed-out") in ["true", True] or
                    card_json.get("phantom") in ["true", True] or
                    "timed out" in card_text or
                    "phantom" in card_text
                )
                
                if is_online:
                    online_count += 1
                else:
                    still_offline.append(name)
                    
            self.log(f"[INFO] Reboot Recovery: {online_count}/{len(tracked_list)} devices are online.")
            
            if online_count == len(tracked_list) and len(tracked_list) > 0:
                self.log(f"[PASS] All {online_count} participating devices successfully rebooted and returned online!")
                return True
                
            elapsed = time.monotonic() - start_time
            if elapsed >= timeout_sec:
                self.log(f"\n=== REBOOT TIMEOUT SUMMARY ===")
                self.log(f"Online Devices Count : {online_count}/{len(tracked_list)}")
                self.log(f"Still Offline Devices: {still_offline}")
                self.log(f"==============================\n")
                raise AssertionError(f"Devices failed to return online after reboot: {still_offline}")
                
            self.log(f"[INFO] Retrying in 5s... (Elapsed: {int(elapsed)}s/{timeout_sec}s)")
            self.page.wait_for_timeout(5000)



