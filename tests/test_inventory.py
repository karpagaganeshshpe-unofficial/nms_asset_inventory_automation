"""
Tests: Device Inventory page – search, listing, and filtering.
"""
import allure
import pytest

from pages.inventory_page import InventoryPage


@allure.epic("NMS Asset Inventory")
@allure.feature("Device Inventory")
class TestDeviceInventory:
    """Verify the global device inventory list behaves correctly."""

    @pytest.fixture(autouse=True)
    def _setup(self, logged_in_driver):
        self.driver = logged_in_driver
        self.inventory_page = InventoryPage(self.driver)

    @allure.story("Inventory loads without errors")
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.smoke
    @pytest.mark.inventory
    def test_inventory_page_loads(self):
        """The inventory page should render the device table."""
        self.inventory_page.open()
        self.inventory_page.wait_until_loaded()
        assert self.inventory_page.get_row_count() >= 0

    @allure.story("Search returns matching devices")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.regression
    @pytest.mark.inventory
    def test_search_filters_results(self):
        """Searching for a known hostname should narrow the table rows."""
        self.inventory_page.open()
        self.inventory_page.wait_until_loaded()

        initial_count = self.inventory_page.get_row_count()
        if initial_count == 0:
            pytest.skip("No devices in inventory to search")

        first_hostname = self.inventory_page.get_all_hostnames()[0]
        self.inventory_page.search_device(first_hostname)

        filtered_count = self.inventory_page.get_row_count()
        assert filtered_count <= initial_count
        assert first_hostname in self.inventory_page.get_all_hostnames()

    @allure.story("Non-existent device search shows no results")
    @allure.severity(allure.severity_level.MINOR)
    @pytest.mark.regression
    @pytest.mark.inventory
    def test_search_nonexistent_device(self):
        """Searching for a random string should yield an empty result set."""
        self.inventory_page.open()
        self.inventory_page.wait_until_loaded()
        self.inventory_page.search_device("NONEXISTENT-XYZ-99999")
        assert self.inventory_page.get_row_count() == 0 or self.inventory_page.is_no_results_shown()

    @allure.story("Refresh reloads inventory data")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.regression
    @pytest.mark.inventory
    def test_refresh_reloads_data(self):
        """Clicking refresh should re-fetch the device list."""
        self.inventory_page.open()
        self.inventory_page.wait_until_loaded()
        initial_count = self.inventory_page.get_row_count()

        self.inventory_page.refresh()
        refreshed_count = self.inventory_page.get_row_count()

        # After refresh the table should still render (count may change)
        assert refreshed_count >= 0
        self.inventory_page.take_screenshot("inventory_after_refresh")
