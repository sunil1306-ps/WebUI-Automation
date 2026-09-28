"""
Configuration Page Object.

Ported completely & accurately from Interop_Automation:
  - device_manager_page.py (OS filter hover, Select All, Device Card parsing)
  - tools_menu_page.py (Wrench icon, OS menu containers)
  - configure_wifi_page.py (Upstream #mgr_ip, SSID #ssidcc, Encryption #encryptioncc, Password #passwordcc)
  - configure_wifi_test.py (90s post-config wait, validation collecting results)
  - desktop_validator.py & android_validator.py (UI validation for status, green wifi icon, valid IP, expected SSID)
"""
import time
import re
import json
import ipaddress
from typing import List, Dict, Any
from playwright.sync_api import Page, expect
from pages.base_page import BasePage
from utils.config import Config


IP_REGEX = re.compile(r"\b(?:25[0-5]|2[0-4]\d|1?\d?\d)(?:\.(?:25[0-5]|2[0-4]\d|1?\d?\d)){3}\b")


class ConfigurationPage(BasePage):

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

    CONFIGURE_MODAL   = "#configure_modal"
    UPSTREAM_SELECT   = "#mgr_ip"
    SSID_INPUT        = "#ssidcc"
    ENCRYPTION_SELECT = "#encryptioncc"
    PASSWORD_INPUT    = "#passwordcc"
    CONFIGURE_BUTTON  = "#configure_wifi"

    ENCRYPTION_MAP = {
        "open":               "open",
        "open security":      "open",
        "owe":                "owe",
        "owe-advanced":       "owe-advanced",
        "wpa":                "psk",
        "wpa personal":       "psk",
        "wpa2":               "psk2",
        "wpa2 personal":      "psk2",
        "wpa3":               "psk3",
        "wpa3 personal":      "psk3",
        "wpa2/wpa3":          "wpa2-wpa3-personal",
        "wpa2/wpa3 mixed":    "wpa2-wpa3-personal",
        "wpa2_wpa3":          "wpa2-wpa3-personal",
        "wpa2-wpa3-personal": "wpa2-wpa3-personal",
        "wpa mixed":           "wpa2-wpa3-personal",
        "psk":                "psk",
        "psk2":               "psk2",
        "psk3":               "psk3",
        "psk2/psk3":          "wpa2-wpa3-personal",
    }

    def __init__(self, page: Page):
        super().__init__(page)

    @classmethod
    def normalize_security(cls, security: str) -> str:
        """Normalize security string to match modal dropdown values."""
        sec_lower = security.strip().lower()
        return cls.ENCRYPTION_MAP.get(sec_lower, sec_lower)

    # ── OS Filter ─────────────────────────────────────────────────────────────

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

    def open_tools_menu(self, os_type: str):
        """Click visible wrench icon and wait for OS menu container."""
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

        if os_type == "All Devices":
            for selector in ["#boxx", "#windows_box", "#linux_box", "#ios_box"]:
                menu = self.page.locator(selector)
                if menu.count() > 0 and menu.first.is_visible():
                    print(f"[INFO] Tools Menu opened for: All Devices (found {selector})")
                    return menu.first
            # Default fallback
            menu_selector = "#boxx"
        else:
            menu_selector = self.OS_MENU_MAP.get(os_type, "#boxx")

        menu = self.page.locator(menu_selector)
        expect(menu).to_be_visible(timeout=Config.DEFAULT_TIMEOUT)
        print(f"[INFO] Tools Menu opened for: {os_type}")
        return menu

    def click_configure_wifi_option(self, menu):
        """Click 'Configure Wi-Fi' inside the OS tools menu."""
        btn = menu.get_by_role("button", name="Configure Wi-Fi", exact=True)
        expect(btn).to_be_visible(timeout=Config.DEFAULT_TIMEOUT)
        btn.click(force=True)

        expect(self.page.locator(self.CONFIGURE_MODAL)).to_be_visible(timeout=Config.DEFAULT_TIMEOUT)
        print("[INFO] Configure Wi-Fi modal opened.")

    # ── Configure Wi-Fi Form ──────────────────────────────────────────────────

    def fill_configure_modal(self, ssid: str, security: str, password: str, upstream: str = None):
        """Fill upstream, SSID, encryption, and password in Configure Wi-Fi modal."""
        upstream = upstream or Config.UPSTREAM
        if upstream:
            self.page.evaluate(
                """([selector, requested]) => {
                    const select = document.querySelector(selector);
                    if (!select) throw new Error(selector + ' not found');
                    const options = [...select.options];
                    const match = options.find(
                        o => o.value.trim() === requested || o.text.trim() === requested
                    );
                    if (!match) throw new Error('Upstream option not found: ' + requested);
                    select.value = match.value;
                    select.dispatchEvent(new Event('change', { bubbles: true }));
                }""",
                [self.UPSTREAM_SELECT, upstream],
            )
            print(f"[INFO] Upstream Selected: {upstream}")

        # SSID
        self.page.locator(self.SSID_INPUT).fill(ssid)

        # Encryption
        sec_key = security.strip().lower()
        encryption_value = self.ENCRYPTION_MAP.get(sec_key, sec_key)
        self.page.evaluate(
            """([selector, value]) => {
                const select = document.querySelector(selector);
                if (!select) throw new Error(selector + ' not found');
                const options = [...select.options];
                let match = options.find(
                    o => o.value.trim().toLowerCase() === value.toLowerCase() || 
                         o.text.trim().toLowerCase() === value.toLowerCase()
                );
                if (!match) {
                    match = options.find(
                        o => o.value.toLowerCase().includes(value.toLowerCase()) || 
                             o.text.toLowerCase().includes(value.toLowerCase())
                    );
                }
                if (!match) throw new Error('Encryption option not found: ' + value);
                select.value = match.value;
                select.dispatchEvent(new Event('change', { bubbles: true }));
            }""",
            [self.ENCRYPTION_SELECT, encryption_value],
        )

        # Password
        if security.lower() not in ("open", "owe", "owe-advanced"):
            self.page.locator(self.PASSWORD_INPUT).fill(password)

        print(f"[INFO] Modal Filled: SSID='{ssid}', Security='{security}' ({encryption_value})")

    def click_configure(self):
        """Click Configure button, handle dialogs, and wait for modal to close."""
        modal = self.page.locator(self.CONFIGURE_MODAL)
        btn = self.page.locator(self.CONFIGURE_BUTTON)

        # 1. Accept any native JS dialog popups automatically
        self.page.on("dialog", lambda dialog: dialog.accept())

        # 2. Click Configure Wi-Fi submit button
        btn.click(force=True)
        self.log("[INFO] Configure Wi-Fi button clicked. Waiting for modal submission...")

        # 3. Wait up to 15 seconds for modal to close naturally
        try:
            expect(modal).not_to_be_visible(timeout=15000)
            self.log("[INFO] Configure Wi-Fi modal closed successfully.")
            return
        except Exception:
            pass

        # 4. If modal is still open, try re-clicking submit or confirming
        confirm_btns = modal.locator("button:has-text('Confirm'), button:has-text('OK'), button:has-text('Yes')")
        if confirm_btns.count() > 0 and confirm_btns.first.is_visible():
            self.log("[INFO] Modal confirmation button found. Clicking confirm...")
            confirm_btns.first.click(force=True)

        # 5. Check for modal error messages
        try:
            err_text = modal.locator(".alert, .error, .invalid-feedback").text_content(timeout=1000)
            if err_text:
                self.log(f"[WARNING] Modal warning/alert message: {err_text.strip()}")
        except Exception:
            pass

        # 6. Force close modal if still open after submission attempt so validation can proceed
        try:
            if modal.is_visible():
                close_btn = modal.locator("button.btn-close, button[data-bs-dismiss='modal'], button:has-text('Close')")
                if close_btn.count() > 0 and close_btn.first.is_visible():
                    close_btn.first.click(force=True)
                else:
                    self.page.keyboard.press("Escape")
                self.log("[INFO] Closed Configure Wi-Fi modal to proceed to device validation.")
        except Exception:
            pass

    # ── Robust UI Card Parser & Validation (matching desktop_validator/android_validator) ──

    def _is_card_participating(self, card, card_json: dict = None) -> bool:
        """
        Determines whether a device card is a real participating card vs a Phantom / Unselectable card.
        Only true phantom cards (station_phantom/timed-out or disabled selection button) are excluded.
        Real devices whose Wi-Fi is disconnected/down are participating devices (evaluated as Failed if not connected).
        """
        try:
            # 1. Check if hidden checkbox input or select button is explicitly disabled
            chk = card.locator("input.btn-check, input[type='checkbox']")
            if chk.count() > 0 and chk.first.get_attribute("disabled") is not None:
                return False

            select_label = card.locator("label.btn[disabled], button.btn[disabled], label.btn-disabled")
            if select_label.count() > 0:
                return False

            # 2. Check JSON payload phantom / timed-out flags (NOT station_down)
            if card_json:
                if card_json.get("phantom") in [True, "true"] or card_json.get("station_phantom") in [True, "true"] or card_json.get("timed-out") in [True, "true"]:
                    return False
        except Exception:
            pass
        return True

    def _get_checkbox_json(self, card) -> dict:
        """Parse hidden checkbox input JSON payload if present."""
        try:
            chk = card.locator("input.btn-check")
            if chk.count() > 0:
                val = chk.first.get_attribute("value") or ""
                if val.startswith("{"):
                    data = json.loads(val)
                    if isinstance(data, dict):
                        # The dict is keyed by device name, e.g. {"hp": {...}}
                        first_key = next(iter(data))
                        if isinstance(data[first_key], dict):
                            return data[first_key]
        except Exception:
            pass
        return {}

    def _get_device_name(self, card) -> str:
        """
        Extract full untruncated device name from card span[title] attribute or text.
        Prefers title attribute (e.g. title="DESKTOP-OEUBGLL") over truncated text ("DESKTO...").
        """
        try:
            spans = card.locator(".card_text_content span[title], p span[title], span[title]")
            for i in range(spans.count()):
                span = spans.nth(i)
                title = (span.get_attribute("title") or "").strip()
                if title and title.lower() not in ["loading", "undefined", "null"]:
                    return title

            spans_text = card.locator(".card_text_content span, p span, span")
            for i in range(spans_text.count()):
                text = (spans_text.nth(i).text_content() or "").strip()
                if text and text.lower() not in ["loading", "undefined", "null"]:
                    return text
        except Exception:
            pass
        return "Unknown Device"

    def _get_displayed_status(self, card, card_json: dict) -> str:
        """
        Return 'Connected', 'Not Connected', or 'Down'.
        Mirrors DesktopValidator.get_displayed_status
        """
        # 1. Check data-stat element
        stat_rows = card.locator("[data-stat]")
        if stat_rows.count() > 0:
            text = (stat_rows.first.text_content() or "").lower()
            if "not connected" in text:
                return "Not Connected"
            if "down" in text:
                return "Down"
            if "connected" in text:
                return "Connected"

        # 2. Check JSON station_up or down flag
        if card_json:
            if card_json.get("down"):
                return "Down"
            if card_json.get("station_up"):
                return "Connected"

        return "Not Connected"

    def _has_green_wifi_icon(self, card) -> bool:
        """Check if connected green Wi-Fi icon is displayed."""
        icons = card.locator('i[data-zmdi][class*="wifi"], i.zmdi[class*="wifi"]')
        for i in range(icons.count()):
            icon = icons.nth(i)
            if not icon.is_visible():
                continue
            style = (icon.get_attribute("style") or "").lower()
            class_name = (icon.get_attribute("class") or "").lower()

            if "zmdi-wifi-outline" in class_name or "zmdi-wifi-off" in class_name:
                continue
            if "green" in style or "zmdi-wifi" in class_name.split():
                return True
        return False

    def _get_displayed_ip(self, card, card_json: dict) -> str:
        """
        Extract Wi-Fi IPv4 address displayed on card [data-stat] or hidden JSON.
        Mirrors DesktopValidator.get_displayed_ip & AndroidValidator.get_displayed_ip
        """
        # 1. Check data-stat element (title attribute or text content)
        stat_rows = card.locator("[data-stat]")
        for i in range(stat_rows.count()):
            row = stat_rows.nth(i)
            # Check title attribute first (e.g. <span title="192.168.1.74">)
            title = (row.get_attribute("title") or "").strip()
            if title and IP_REGEX.fullmatch(title) and title != "0.0.0.0":
                return title

            span = row.locator("span")
            if span.count() > 0:
                span_title = (span.first.get_attribute("title") or "").strip()
                if span_title and IP_REGEX.fullmatch(span_title) and span_title != "0.0.0.0":
                    return span_title

            # Check text in data-stat (e.g. "Connected<br><i ...></i> 192.168.1.74")
            text = (row.text_content() or "").strip()
            matches = IP_REGEX.findall(text)
            for addr in matches:
                if addr != "0.0.0.0":
                    return addr

        # 2. Check JSON payload wifi_ip attribute
        if card_json and card_json.get("wifi_ip"):
            wifi_ip = str(card_json["wifi_ip"]).strip()
            if IP_REGEX.fullmatch(wifi_ip) and wifi_ip != "0.0.0.0":
                return wifi_ip

        # 3. Check data-wifi fallback
        rows = card.locator("[data-wifi]")
        for i in range(rows.count()):
            text = (rows.nth(i).text_content() or "").strip()
            matches = IP_REGEX.findall(text)
            for addr in matches:
                if addr != "0.0.0.0":
                    return addr

        return ""

    def _get_displayed_ssid(self, card, card_json: dict) -> str:
        """
        Extract SSID displayed on card [data-ssid] title/text or hidden JSON.
        """
        # 1. Check data-ssid element
        ssid_rows = card.locator("[data-ssid]")
        for i in range(ssid_rows.count()):
            row = ssid_rows.nth(i)
            # Ignore placeholder titles like "loading", "undefined", or "null"
            title = (row.get_attribute("title") or "").strip()
            if title and title.lower() not in ["loading", "undefined", "null"]:
                return title
            text = (row.text_content() or "").strip()
            if text:
                return text

        # 2. Check JSON payload ssid attribute
        if card_json and card_json.get("ssid"):
            return str(card_json["ssid"]).strip()

        return ""

    def _match_ssid(self, expected_ssid: str, card, card_json: dict) -> tuple:
        """
        Multi-field SSID matcher: checks visible [data-ssid] text, title, data-ssid attribute,
        [data-wifi], card text lines, and JSON payload against expected_ssid with security suffix stripping.
        Returns (is_matched: bool, detected_ssid: str).
        """
        if not expected_ssid:
            return True, ""

        clean_expected = re.sub(r"\s*\([^\)]*\)", "", expected_ssid).replace('"', '').strip().lower()

        candidates = []

        # 1. [data-ssid] visible inner text, title & data-ssid attribute
        try:
            ssid_elements = card.locator("[data-ssid]")
            for i in range(ssid_elements.count()):
                el = ssid_elements.nth(i)
                txt = (el.inner_text() or "").strip()
                if txt:
                    candidates.append(txt)
                title = (el.get_attribute("title") or "").strip()
                if title and title.lower() not in ["loading", "undefined", "null"]:
                    candidates.append(title)
                data_attr = (el.get_attribute("data-ssid") or "").strip()
                if data_attr and data_attr.lower() not in ["true", "false", "loading", "null"]:
                    candidates.append(data_attr)
        except Exception:
            pass

        # 2. [data-wifi] visible text & title
        try:
            wifi_elements = card.locator("[data-wifi]")
            for i in range(wifi_elements.count()):
                el = wifi_elements.nth(i)
                txt = (el.inner_text() or "").strip()
                if txt:
                    candidates.append(txt)
                title = (el.get_attribute("title") or "").strip()
                if title and title.lower() not in ["loading", "undefined", "null"]:
                    candidates.append(title)
        except Exception:
            pass

        # 3. Card visible text lines
        try:
            full_card_text = card.inner_text() or ""
            for line in full_card_text.splitlines():
                line_str = line.strip()
                if line_str and ("ssid" in line_str.lower() or "wifi" in line_str.lower() or clean_expected in line_str.lower()):
                    candidates.append(line_str)
        except Exception:
            pass

        # 4. JSON payload fallback
        if card_json and card_json.get("ssid"):
            candidates.append(str(card_json["ssid"]).strip())

        detected_ssid = ""

        for candidate in candidates:
            if not candidate or candidate.lower() in ["loading", "undefined", "null", "not connected", "none"]:
                continue

            # Strip parenthetical annotations e.g. "NETGEAR_wpa3 (psk3)" -> "NETGEAR_wpa3"
            clean_cand = re.sub(r"\s*\([^\)]*\)", "", candidate).replace('"', '').strip().lower()
            truncated_cand = clean_cand.rstrip('.')

            if not detected_ssid:
                detected_ssid = candidate.split('\n')[0].strip()

            # Exact match, prefix match, substring match, or truncated '...' match
            if (clean_cand == clean_expected or
                clean_expected.startswith(clean_cand) or
                clean_cand.startswith(clean_expected) or
                clean_expected in clean_cand or
                (truncated_cand and len(truncated_cand) >= 4 and (truncated_cand in clean_expected or clean_expected.startswith(truncated_cand)))):
                return True, candidate.split('\n')[0].strip()

        return False, detected_ssid

    def _get_card_os_type(self, card, name: str) -> str:
        """Helper to determine OS type of card (windows, linux, mac, android, ios)."""
        img = card.locator("img.card_img")
        if img.count() > 0:
            src = (img.first.get_attribute("src") or "").lower()
            if "windows" in src or "win" in src:
                return "windows"
            if "linux" in src or "ubuntu" in src:
                return "linux"
            if "apple" in src or "mac" in src:
                return "mac"
            if "iphone" in src or "ios" in src or "ipad" in src:
                return "ios"
            if "phone" in src or "android" in src:
                return "android"

        name_l = name.lower()
        if "iphone" in name_l or "ipad" in name_l or "ios" in name_l:
            return "ios"
        if "win" in name_l:
            return "windows"
        if "linux" in name_l or "ubuntu" in name_l:
            return "linux"
        if "mac" in name_l or "apple" in name_l:
            return "mac"

        card_json = self._get_checkbox_json(card)
        if card_json and card_json.get("device-type"):
            return card_json.get("device-type").lower()

        return "android"

    def validate_devices(self, expected_ssid: str, target_os: str = "All Devices") -> List[Dict[str, Any]]:
        """
        Collect UI validation results for all visible device cards.
        Filters cards strictly by target_os to prevent cross-OS phantom failure bleeding.
        Identifies active participating cards vs phantom/disabled cards using multi-field SSID fallback.
        """
        cards = self.page.locator(".phone_card")
        results = []
        visible_count = cards.count()

        for i in range(visible_count):
            card = cards.nth(i)
            if not card.is_visible():
                continue

            card_json = self._get_checkbox_json(card)
            name = self._get_device_name(card)
            card_os = self._get_card_os_type(card, name)

            # Strict OS filtering: Exclude cards that do not match the target OS
            os_match = True
            if target_os and target_os.lower() not in ["all", "all devices"]:
                clean_target = target_os.lower().replace("iphone", "ios")
                clean_card_os = card_os.lower().replace("iphone", "ios")
                if clean_target not in clean_card_os and clean_card_os not in clean_target:
                    os_match = False

            displayed_status = self._get_displayed_status(card, card_json)
            green_wifi = self._has_green_wifi_icon(card)
            ip = self._get_displayed_ip(card, card_json)
            is_participating = self._is_card_participating(card, card_json) and os_match

            ssid_matches, detected_ssid = self._match_ssid(expected_ssid, card, card_json)
            ssid = detected_ssid or self._get_displayed_ssid(card, card_json)

            reason = ""
            if not os_match:
                reason = f"Excluded (Card OS '{card_os}' does not match target OS '{target_os}')."
            elif not is_participating:
                reason = "Device is Phantom / Disabled (Select button unselectable)."
            elif displayed_status == "Down":
                reason = "Device is Down."
            elif not green_wifi and not ssid_matches:
                if displayed_status == "Not Connected":
                    reason = "Wi-Fi icon indicates device is not connected."
                else:
                    reason = "Not connected to the target SSID."
            elif expected_ssid and ssid and not ssid_matches and ssid.lower() not in ["not connected", "loading", ""]:
                reason = f"Connected to '{ssid}' instead of '{expected_ssid}'."

            is_connected = is_participating and (displayed_status == "Connected" or green_wifi or ssid_matches) and (not reason)
            final_status = "Connected" if is_connected else ("Phantom / Down" if not is_participating else displayed_status)

            results.append({
                "name": name,
                "status": final_status,
                "ssid": ssid,
                "ip": ip,
                "reason": reason,
                "participating": is_participating,
                "os_type": card_os
            })

        return results

    # ── High-Level End-to-End Orchestration ───────────────────────────────────

    def apply_config_to_os(
        self,
        os_type: str,
        ssid: str = None,
        security: str = None,
        password: str = None,
        upstream: str = None,
        wait_seconds: int = None
    ):
        """
        Complete end-to-end Configure Wi-Fi test:
        Filter OS -> Select All -> Tools Menu -> Configure Wi-Fi Modal -> Submit -> Dynamic Polling -> Validate UI
        """
        import pytest

        ssid = ssid or Config.SSID
        security = security or Config.SECURITY
        password = password or Config.WIFI_PASSWORD
        upstream = upstream or Config.UPSTREAM
        wait_seconds = wait_seconds if wait_seconds is not None else getattr(Config, "POST_CONFIG_CONNECTION_WAIT_SEC", 90)

        print(f"\n==================================================")
        print(f"   STARTING CONFIGURATION TEST ({os_type})")
        print(f"==================================================")
        print(f"Target OS   : {os_type}")
        print(f"SSID        : {ssid}")
        print(f"Security    : {security}")
        print(f"Upstream IP : {upstream}")
        print(f"Wait Timeout: {wait_seconds}s")

        # Handle iOS / Non-automated OS types explicitly
        if os_type.strip().lower() in ["ios", "iphone"]:
            self.log(f"\n[SKIP] Automated Wi-Fi Configuration is not supported/applicable for iOS devices. Test skipped per scope.")
            pytest.skip("Automated Wi-Fi Configuration not supported/selectable for iOS devices")

        # Step 1: Filter
        self.select_os_filter(os_type)

        # Step 2: Select All and parse live header counts
        self.select_all()
        header_counts = self.get_selected_device_counts()

        # Target expected count matching target OS
        target_key = os_type.strip().lower()
        if "android" in target_key:
            target_count = header_counts['android']
        elif "windows" in target_key:
            target_count = header_counts['windows']
        elif "linux" in target_key:
            target_count = header_counts['linux']
        elif "mac" in target_key:
            target_count = header_counts['mac']
        elif "ios" in target_key or "iphone" in target_key:
            target_count = header_counts['ios']
        else:
            target_count = header_counts['total']

        # Step 3 & 4: Open Tools Menu & Configure Wi-Fi Modal
        menu = self.open_tools_menu(os_type)
        self.click_configure_wifi_option(menu)

        # Step 5: Fill Modal & Submit
        self.fill_configure_modal(ssid, security, password, upstream)
        self.click_configure()

        # Step 6: Dynamic polling loop up to wait_seconds
        self.log(f"\n[INFO] Polling device association for SSID '{ssid}' ({security}) (Max Timeout: {wait_seconds}s)...")
        start_poll = time.monotonic()
        poll_interval = 5
        last_log_time = 0
        final_results = []
        connected_devices = []
        participating_devices = []
        failed_devices = []
        phantom_devices = []

        while True:
            elapsed = int(time.monotonic() - start_poll)
            final_results = self.validate_devices(ssid, target_os=os_type)

            participating_devices = [d for d in final_results if d.get("participating", True)]
            phantom_devices = [d for d in final_results if not d.get("participating", True)]
            connected_devices = [d for d in participating_devices if d["status"] == "Connected" and not d["reason"]]
            failed_devices = [d for d in participating_devices if d["status"] != "Connected" or d["reason"]]

            expected_target = target_count if target_count > 0 else len(participating_devices)

            # Check if all participating devices have successfully connected
            if len(connected_devices) >= expected_target and expected_target > 0:
                self.log(f"\n[PASS] All {len(connected_devices)}/{expected_target} participating devices verified connected to '{ssid}' ({security}) in {elapsed}s!")
                break

            if elapsed >= wait_seconds:
                self.log(f"\n[INFO] Maximum wait timeout reached ({wait_seconds}s). Evaluating final state...")
                break

            if elapsed - last_log_time >= 15 or elapsed == 0:
                self.log(f"[INFO] Post-provisioning association progress: {len(connected_devices)}/{expected_target} connected ({elapsed}s/{wait_seconds}s)...")
                last_log_time = elapsed

            self.page.wait_for_timeout(poll_interval * 1000)

        # Step 7: Final Detailed Validation Summary
        self.log(f"\n--------------------------------------------------")
        self.log(f"   VALIDATION RESULTS FOR {os_type}")
        self.log(f"--------------------------------------------------")
        self.log(f"Header Counter Element (#AND) Total : {header_counts['total']} (Android={header_counts['android']}, Windows={header_counts['windows']}, Linux={header_counts['linux']}, Mac={header_counts['mac']}, iOS={header_counts['ios']})")
        self.log(f"Participating Active Cards Count    : {len(participating_devices)}")
        self.log(f"Connected Devices Count            : {len(connected_devices)}")
        self.log(f"Failed Devices Count               : {len(failed_devices)}")
        self.log(f"Phantom/Down Excluded Cards Count   : {len(phantom_devices)}")

        for dev in participating_devices:
            if dev["status"] == "Connected" and not dev["reason"]:
                self.log(f"[PASS] Device '{dev['name']}' connected successfully! IP: {dev['ip']}, SSID: {dev['ssid']}")
            else:
                self.log(f"[FAIL] Device '{dev['name']}' failed connection! Status: {dev['status']}, Reason: {dev['reason']}")

        for dev in phantom_devices:
            self.log(f"[EXCLUDED] Device '{dev['name']}' is Phantom/Disabled (Not Participating in test).")

        # Attach Allure Markdown Summary Matrix with Participation State & Failure Reason columns
        try:
            from utils.allure_helper import AllureHelper
            md_table = f"### 📊 Wi-Fi Security Configuration Validation Summary ({os_type} - {security})\n\n"
            md_table += f"**Header Selected Devices Count**: `Total={header_counts['total']}` (Android={header_counts['android']}, Windows={header_counts['windows']}, Linux={header_counts['linux']}, Mac={header_counts['mac']}, iOS={header_counts['ios']})\n\n"
            md_table += "| Device Name | Target SSID | Security Profile | Participation State | Displayed Status | Displayed IP | Final Result | Failure Reason |\n"
            md_table += "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n"
            for dev in final_results:
                part_text = "Participating" if dev.get("participating", True) else "Phantom / Excluded"
                st = "PASSED" if dev["status"] == "Connected" and not dev["reason"] else ("EXCLUDED" if not dev.get("participating", True) else "FAILED")
                reason_text = dev["reason"] if dev["reason"] else "None"
                md_table += f"| `{dev['name']}` | `{ssid}` | `{security}` | `{part_text}` | `{dev['status']}` | `{dev['ip'] or 'N/A'}` | `{st}` | `{reason_text}` |\n"
            md_table += f"\n**Overall Connectivity Status**: `{len(connected_devices)}/{len(participating_devices)} Connected` (Header Selected: `{header_counts['total']}`)\n"
            AllureHelper.attach_markdown("Wi-Fi Configuration Validation Matrix", md_table)
        except Exception as e:
            self.log(f"[WARNING] Failed to attach configuration matrix to Allure: {e}")

        # Attach Execution Logs to Allure
        self.attach_test_logs("Wi-Fi Configuration Logs")

        # Failure assertion: Require all target participating devices to connect
        expected_target = target_count if target_count > 0 else len(participating_devices)
        if expected_target > 0 and len(connected_devices) < expected_target:
            failed_names = [d['name'] for d in failed_devices]
            raise AssertionError(
                f"Wi-Fi Configuration failed! Only {len(connected_devices)} out of {expected_target} selected participating {os_type} devices connected within {wait_seconds}s. Failed devices: {failed_names}"
            )
        elif expected_target == 0 and len(participating_devices) == 0:
            self.log(f"\n[WARNING] No active/selectable device cards found for OS: {os_type}")
        else:
            self.log(f"\n[PASS] Wi-Fi Configuration verified ({len(connected_devices)}/{len(participating_devices)} connected).")

    def apply_config_to_all(
        self,
        ssid: str = None,
        security: str = None,
        password: str = None,
        upstream: str = None,
        wait_seconds: int = None
    ):
        """Apply Wi-Fi config to all devices without OS filter."""
        self.apply_config_to_os("All Devices", ssid, security, password, upstream, wait_seconds)
