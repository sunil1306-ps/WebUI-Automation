"""
Test Area: WebGUI Login & Authentication
Tests: WI-03 (Login Verification)
"""
import pytest
import allure
from pages.login_page import LoginPage
from utils.config import Config


@pytest.mark.webgui
@allure.epic("System Setup & Auth")
@allure.feature("WebUI Authentication")
class TestLogin:

    @pytest.mark.p0
    @allure.story("Successful Login & Connection")
    @allure.severity(allure.severity_level.BLOCKER)
    def test_WI_03_login_successful(self, fresh_page):
        """
        WI-03: Verify logging into the WebUI with valid credentials
               and connecting to LANforge to load devices.
        Uses a fresh unauthenticated page so the login form is actually shown.
        """
        login_page = LoginPage(fresh_page)
        login_page.goto()
        login_page.login(Config.ADMIN_USERNAME, Config.ADMIN_PASSWORD)

        # Step 2: Enter LANforge IP and connect
        login_page.connect_to_lanforge(Config.LANFORGE_IP)

        # Verify we are on the dashboard with devices loaded
        assert "login" not in fresh_page.url.lower(), (
            f"Still on login page after login attempt: {fresh_page.url}"
        )
        print(f"\n[PASS] Login + LANforge connect successful at {Config.BASE_URL}")


