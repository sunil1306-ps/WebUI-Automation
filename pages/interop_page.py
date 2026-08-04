"""
Interop / Device Manager Page Object.
Handles: device listing, clustering verification, resource manager, port manager.
"""
from playwright.sync_api import Page, expect
from pages.base_page import BasePage


class InteropPage(BasePage):
    # --- Navigation ---
    INTEROP_TAB = "a:has-text('Interop'), [href*='interop'], #interop-tab"
    RESOURCE_MANAGER_TAB = "a:has-text('Resource Manager'), [href*='resource']"
    PORT_MANAGER_TAB = "a:has-text('Port Manager'), [href*='port']"

    # --- Device Table ---
    DEVICE_TABLE = "table.device-table, #device-list, [class*='device-table']"
    DEVICE_ROW = "tr[data-device], tbody tr"
    OS_TYPE_BADGE = "[class*='os-badge'], [data-os-type]"

    # --- Status indicators ---
    CLUSTERED_STATUS = "[class*='clustered'], [data-status='clustered'], .status-connected"
    DEVICE_COUNT_LABEL = "[class*='device-count'], .total-devices"

    def __init__(self, page: Page):
        super().__init__(page)

    def goto_interop(self):
        """Navigate to the Interop tab."""
        self.click(self.INTEROP_TAB)
        self.page.wait_for_load_state("networkidle")
        self.wait_for_spinner_to_disappear()

    def goto_resource_manager(self):
        """Navigate to Resource Manager."""
        self.click(self.RESOURCE_MANAGER_TAB)
        self.page.wait_for_load_state("networkidle")
        self.wait_for_spinner_to_disappear()

    def goto_port_manager(self):
        """Navigate to Port Manager."""
        self.click(self.PORT_MANAGER_TAB)
        self.page.wait_for_load_state("networkidle")
        self.wait_for_spinner_to_disappear()

    def get_all_devices(self) -> list:
        """Return list of all device rows visible in the table."""
        self.wait_for_element(self.DEVICE_TABLE)
        return self.page.locator(self.DEVICE_ROW).all()

    def find_device_by_resource(self, resource_id: str):
        """Find a device row by its resource ID (e.g. '1.10')."""
        return self.page.locator(f"tr:has-text('{resource_id}'), [data-resource='{resource_id}']")

    def is_device_clustered(self, resource_id: str) -> bool:
        """Check if a specific device shows a 'clustered' or 'connected' status."""
        device_row = self.find_device_by_resource(resource_id)
        status = device_row.locator(self.CLUSTERED_STATUS)
        return status.is_visible()

    def verify_device_in_interop_tab(self, resource_id: str):
        """Assert a device is visible in the Interop tab."""
        self.goto_interop()
        device = self.find_device_by_resource(resource_id)
        expect(device).to_be_visible(timeout=15000)

    def verify_device_in_resource_manager(self, resource_id: str):
        """Assert a device is visible in the Resource Manager."""
        self.goto_resource_manager()
        device = self.find_device_by_resource(resource_id)
        expect(device).to_be_visible(timeout=15000)

    def verify_device_in_port_manager(self, resource_id: str):
        """Assert a device is visible in the Port Manager."""
        self.goto_port_manager()
        device = self.find_device_by_resource(resource_id)
        expect(device).to_be_visible(timeout=15000)

    def get_devices_by_os(self, os_type: str) -> list:
        """Filter and return devices matching the given OS type label."""
        # os_type examples: 'Android', 'iOS', 'Windows', 'Linux', 'Mac'
        return self.page.locator(
            f"{self.DEVICE_ROW}:has([data-os-type='{os_type}'], [class*='{os_type.lower()}'])"
        ).all()
