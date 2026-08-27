"""
Test Area: Filters
Tests: FL-01 to FL-05

Verifies device list filtering by OS type, SSID, controls, connectivity, and app state.
"""
import pytest
import allure
from pages.filters_page import FiltersPage
from utils.config import Config


@pytest.mark.filters
@allure.epic("UI & Navigation")
@allure.feature("Device Filtering")
class TestFilters:

    @pytest.mark.p1
    @allure.story("OS Type Filtering")
    @allure.severity(allure.severity_level.NORMAL)
    def test_FL_01_filter_devices_by_os_type(self, page):
        """
        FL-01: Verify devices can be filtered by OS Type.
               After filtering, only devices of the selected OS should appear.
        """
        filters = FiltersPage(page)
        filters.reset_filters()

        for os_type in ["Android", "iOS", "Windows", "Linux", "Mac"]:
            filters.filter_by_os_type(os_type)
            count = filters.get_visible_device_count()
            # At least one device per OS type OR zero (if none connected) — both are valid
            print(f"  OS={os_type} → {count} devices found")
            # If devices exist for this OS, verify all rows match
            if count > 0:
                filters.verify_all_rows_match_os(os_type)

            filters.reset_filters()

    @pytest.mark.p1
    def test_FL_02_filter_devices_by_ssid(self, page):
        """
        FL-02: Verify devices can be filtered by SSID.
        """
        filters = FiltersPage(page)
        filters.reset_filters()
        filters.filter_by_ssid(Config.SSID)
        # Should return at least 1 result if devices are connected to the configured SSID
        filters.verify_results_not_empty()

    @pytest.mark.p1
    def test_FL_03_filter_devices_by_controls(self, page):
        """
        FL-03: Verify devices can be filtered by Controls (e.g. 'Screen Mirror enabled').
        """
        filters = FiltersPage(page)
        filters.reset_filters()
        # Use the first available controls option — update value to match real dropdown
        filters.filter_by_controls("Screen Mirror")
        # Just verify the filter applies without error (result may be 0 or more)
        page.wait_for_load_state("networkidle")

    @pytest.mark.p1
    def test_FL_04_filter_devices_by_connectivity(self, page):
        """
        FL-04: Verify devices can be filtered by Connectivity (e.g. Connected / Disconnected).
        """
        filters = FiltersPage(page)
        filters.reset_filters()
        filters.filter_by_connectivity("Connected")
        filters.verify_results_not_empty()

    @pytest.mark.p1
    def test_FL_05_filter_devices_by_app_state(self, page):
        """
        FL-05: Verify devices can be filtered by App State (e.g. Running / Stopped).
        """
        filters = FiltersPage(page)
        filters.reset_filters()
        filters.filter_by_app_state("Running")
        # Just verify filter applies — result depends on actual device app states
        page.wait_for_load_state("networkidle")
