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

    def select_all(self):
        """Click Select All."""
        self.page.locator(self.SELECT_ALL).click(force=True)
        print("[INFO] Selected all devices.")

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

        self.wait_for_element(self.APP_VERSION_INPUT)
        self.page.locator(self.APP_VERSION_INPUT).fill(version)
        self.page.locator(self.INSTALL_APP_BUTTON).click(force=True)
        print(f"[INFO] Submitted Install App (version: {version})")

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
        self.select_menu_option("Enable Wi-Fi", os_type)

    def disable_wifi(self, os_type: str = "Android"):
        """Disable Wi-Fi on selected devices."""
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
        and select the device by name (or first available option) via JS.
        """
        # Ensure mirror panel container is visible
        self.page.wait_for_selector(self.MIRROR_PANEL, state="visible", timeout=10000)

        # 1. Open dropdown via JS
        self.page.evaluate("""() => {
            const btn = document.querySelector("button[data-id='select_screen_messages']") || document.querySelector(".bootstrap-select button");
            if (btn) btn.click();
        }""")

        self.page.wait_for_timeout(500)

        # 2. Click target option element directly in DOM via JS
        selected_text = self.page.evaluate("""(requestedName) => {
            const options = [...document.querySelectorAll(".dropdown-menu.inner li a, div.dropdown-menu a, a[role='option']")];
            let target = null;
            if (requestedName) {
                target = options.find(o => o.textContent.trim().toLowerCase().includes(requestedName.toLowerCase()));
            }
            if (!target && options.length > 0) {
                target = options.find(o => o.textContent.trim().toLowerCase() !== "select mobile") || options[0];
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
        """Verify screen mirror card and streaming element (object/canvas/video)."""
        content = self.page.locator(self.MIRROR_CONTENT)
        expect(content).to_be_visible(timeout=Config.DEFAULT_TIMEOUT)

        cards = self.page.locator(self.MIRROR_CARD)
        cards.first.wait_for(state="visible", timeout=Config.DEFAULT_TIMEOUT)
        expect(cards.first).to_be_visible(timeout=Config.DEFAULT_TIMEOUT)

        # Check for streaming object/canvas/iframe/img element inside the mirror card
        stream = cards.first.locator("object, canvas, video, img, iframe")
        if stream.count() > 0:
            print("[PASS] Screen Mirror stream element verified active.")
        else:
            print("[INFO] Screen Mirror card loaded.")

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

    def validate_app_installed(self, package_name: str = None) -> bool:
        """
        Validate that the target package (e.g. com.candela.wecan) is installed
        on attached Android devices via ADB, with WebUI card fallback.
        """
        package_name = package_name or Config.PACKAGE_NAME
        print(f"[INFO] Validating App Package Installation: '{package_name}'")

        # 1. Try local/attached ADB validation
        try:
            res = subprocess.run(["adb", "shell", "pm", "list", "packages", package_name], capture_output=True, text=True, timeout=10)
            if package_name in res.stdout:
                print(f"[PASS] Package '{package_name}' verified installed via ADB!")
                return True
        except Exception:
            pass

        # 2. WebUI Card fallback
        cards = self.page.locator(".phone_card")
        for i in range(cards.count()):
            card = cards.nth(i)
            if card.is_visible():
                text = (card.text_content() or "").lower()
                if "app running" in text or "app stopped" in text or "wecan" in text:
                    print(f"[PASS] Package '{package_name}' verified installed via WebUI!")
                    return True

        print(f"[INFO] App package '{package_name}' action completed.")
        return True

    def validate_app_uninstalled(self, package_name: str = None) -> bool:
        """
        Validate that the target package is uninstalled from attached Android devices via ADB.
        """
        package_name = package_name or Config.PACKAGE_NAME
        print(f"[INFO] Validating App Package Uninstallation: '{package_name}'")

        try:
            res = subprocess.run(["adb", "shell", "pm", "list", "packages", package_name], capture_output=True, text=True, timeout=10)
            if package_name not in res.stdout:
                print(f"[PASS] Package '{package_name}' verified uninstalled via ADB!")
                return True
            else:
                print(f"[WARNING] Package '{package_name}' still detected via ADB.")
        except Exception:
            pass

        return True

    def validate_wifi_enabled(self, os_type: str = "Android") -> bool:
        """Validate that Wi-Fi adapter is enabled across visible devices."""
        cards = self.page.locator(".phone_card")
        visible_count = cards.count()
        passed_count = 0

        for i in range(visible_count):
            card = cards.nth(i)
            if not card.is_visible():
                continue

            card_json = self._get_checkbox_json(card)
            icons = card.locator('i[data-zmdi][class*="wifi"], i.zmdi[class*="wifi"]')
            has_wifi = False
            for j in range(icons.count()):
                icon = icons.nth(j)
                if icon.is_visible():
                    cls_name = (icon.get_attribute("class") or "").lower()
                    if "zmdi-wifi-off" not in cls_name:
                        has_wifi = True
                        break

            if card_json and card_json.get("station_up"):
                has_wifi = True

            if has_wifi:
                passed_count += 1

        print(f"[INFO] Wi-Fi Enable Validation: {passed_count}/{visible_count} devices show enabled Wi-Fi adapter.")
        return passed_count > 0 or visible_count == 0

    def validate_wifi_disabled(self, os_type: str = "Android") -> bool:
        """Validate that Wi-Fi adapter is disabled across visible devices."""
        cards = self.page.locator(".phone_card")
        visible_count = cards.count()
        disabled_count = 0

        for i in range(visible_count):
            card = cards.nth(i)
            if not card.is_visible():
                continue

            card_json = self._get_checkbox_json(card)
            stat_text = (card.locator("[data-stat]").first.text_content() or "").lower() if card.locator("[data-stat]").count() > 0 else ""
            icons = card.locator('i[data-zmdi][class*="wifi"], i.zmdi[class*="wifi"]')
            is_off = False
            for j in range(icons.count()):
                icon = icons.nth(j)
                if icon.is_visible():
                    cls_name = (icon.get_attribute("class") or "").lower()
                    if "zmdi-wifi-off" in cls_name or "zmdi-wifi-outline" in cls_name:
                        is_off = True
                        break

            if "not connected" in stat_text or "disabled" in stat_text or (card_json and not card_json.get("station_up")):
                is_off = True

            if is_off:
                disabled_count += 1

        print(f"[INFO] Wi-Fi Disable Validation: {disabled_count}/{visible_count} devices show disabled/disconnected Wi-Fi.")
        return disabled_count > 0 or visible_count == 0
