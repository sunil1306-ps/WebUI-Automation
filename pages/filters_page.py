"""
Filters Page Object.
Handles: filtering devices by OS type, SSID, controls, connectivity, app state.
"""
from playwright.sync_api import Page, expect
from pages.base_page import BasePage


class FiltersPage(BasePage):
    # --- Filter controls ---
    OS_TYPE_FILTER = "select#filter-os, [data-filter='os-type'], select[name='os-type']"
    SSID_FILTER = "input#filter-ssid, [data-filter='ssid'], input[placeholder*='SSID']"
    CONTROLS_FILTER = "select#filter-controls, [data-filter='controls']"
    CONNECTIVITY_FILTER = "select#filter-connectivity, [data-filter='connectivity']"
    APP_STATE_FILTER = "select#filter-app-state, [data-filter='app-state']"
    APPLY_FILTER_BUTTON = "button:has-text('Apply Filter'), button:has-text('Filter'), #btn-filter"
    RESET_FILTER_BUTTON = "button:has-text('Reset'), button:has-text('Clear Filter'), #btn-reset-filter"

    # --- Device Table ---
    DEVICE_TABLE = "table.device-table, #device-list"
    DEVICE_ROWS = "tbody tr, tr[data-device]"
    EMPTY_STATE = ".no-devices, .empty-state, [class*='no-results']"

    def __init__(self, page: Page):
        super().__init__(page)

    def reset_filters(self):
        """Clear all active filters."""
        reset_btn = self.page.locator(self.RESET_FILTER_BUTTON)
        if reset_btn.is_visible():
            reset_btn.click()
            self.wait_for_spinner_to_disappear()

    def filter_by_os_type(self, os_type: str):
        """Apply OS type filter and return."""
        self.select_dropdown(self.OS_TYPE_FILTER, os_type)
        self._apply()

    def filter_by_ssid(self, ssid: str):
        """Type in SSID filter and apply."""
        self.fill(self.SSID_FILTER, ssid)
        self._apply()

    def filter_by_controls(self, control_value: str):
        """Select controls filter option and apply."""
        self.select_dropdown(self.CONTROLS_FILTER, control_value)
        self._apply()

    def filter_by_connectivity(self, connectivity_state: str):
        """Select connectivity filter and apply."""
        self.select_dropdown(self.CONNECTIVITY_FILTER, connectivity_state)
        self._apply()

    def filter_by_app_state(self, app_state: str):
        """Select app state filter and apply."""
        self.select_dropdown(self.APP_STATE_FILTER, app_state)
        self._apply()

    def _apply(self):
        """Click Apply Filter if the button exists (some UIs auto-filter)."""
        apply_btn = self.page.locator(self.APPLY_FILTER_BUTTON)
        if apply_btn.is_visible():
            apply_btn.click()
        self.wait_for_spinner_to_disappear()

    def get_visible_device_count(self) -> int:
        """Return number of device rows currently displayed."""
        return self.page.locator(self.DEVICE_ROWS).count()

    def verify_results_not_empty(self):
        """Assert at least one device row is visible after filtering."""
        expect(self.page.locator(self.DEVICE_ROWS).first).to_be_visible(timeout=10000)

    def verify_all_rows_match_os(self, os_type: str):
        """Verify every visible row contains the expected OS type label."""
        rows = self.page.locator(self.DEVICE_ROWS).all()
        for row in rows:
            expect(row.locator(f"[data-os-type='{os_type}'], [class*='{os_type.lower()}']")).to_be_visible()
