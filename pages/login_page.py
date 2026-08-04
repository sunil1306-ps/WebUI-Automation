"""
Login Page Object — handles authentication to the WebUI.
"""
from playwright.sync_api import Page, expect
from pages.base_page import BasePage
from utils.config import Config


class LoginPage(BasePage):
    # Selectors — matching exact Candela Interop WebUI login form DOM
    APP_SELECTION_INTEROP = "#interop_label_div"
    USERNAME_INPUT = "input[name='email'], input[name='username'], input[type='email']"
    PASSWORD_INPUT = "input[name='password'], input[type='password']"
    LOGIN_BUTTON = "input[type='submit'], button[type='submit']"
    ERROR_MESSAGE = "#application_error, #wrong_uid, .error, .alert-danger"

    # Post-login dashboard selectors
    LANFORGE_IP_INPUT = "#search_ip"
    CONNECT_BUTTON = "#connect"
    DEVICE_CARD = ".phone_card"

    def __init__(self, page: Page):
        super().__init__(page)

    def goto(self):
        """Navigate to the login page."""
        self.navigate()

    def login(self, username: str = None, password: str = None):
        """Perform login with given credentials."""
        username = username or Config.ADMIN_USERNAME
        password = password or Config.ADMIN_PASSWORD

        # Select Interop application button if visible
        if self.is_visible(self.APP_SELECTION_INTEROP):
            self.click(self.APP_SELECTION_INTEROP)

        self.fill(self.USERNAME_INPUT, username)
        self.fill(self.PASSWORD_INPUT, password)
        self.click(self.LOGIN_BUTTON)
        self.page.wait_for_load_state("networkidle")

    def connect_to_lanforge(self, lanforge_ip: str = None, max_retries: int = 3):
        """
        After login, enter LANforge IP and click Connect to load devices.
        Retries up to max_retries times with page reload between attempts.
        This handles cases where a previous long-running test left the WebUI
        connection stale (e.g., after 4 × 90s configure tests).
        """
        ip = lanforge_ip or Config.LANFORGE_IP

        for attempt in range(1, max_retries + 1):
            try:
                # Reload page to ensure fresh UI state on retries
                if attempt > 1:
                    print(f"[INFO] Retrying LANforge connection (attempt {attempt}/{max_retries})...")
                    self.page.reload(wait_until="networkidle")

                # Wait for the LANforge IP input to appear on dashboard
                self.wait_for_element(self.LANFORGE_IP_INPUT, timeout=15000)
                self.fill(self.LANFORGE_IP_INPUT, ip)

                # The Connect button has pointer-events:none — use JS click to bypass
                self.page.evaluate("document.getElementById('connect').click()")

                # Wait for device cards to load
                self.wait_for_element(self.DEVICE_CARD, timeout=60000)
                print(f"\n[PASS] Connected to LANforge {ip} - devices loaded.")
                return  # Success

            except Exception as e:
                print(f"\n[WARNING] LANforge connection attempt {attempt} failed: {e}")
                if attempt == max_retries:
                    raise RuntimeError(
                        f"Failed to connect to LANforge {ip} after {max_retries} attempts. "
                        f"Check that the WebUI is reachable and LANforge is online."
                    ) from e
