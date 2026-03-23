"""
InventoryPage – the global device inventory list in the NMS.
"""
import allure
from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class InventoryPage(BasePage):
    """Page object for the global device inventory grid / table."""

    # Locators
    INVENTORY_TABLE = (By.ID, "inventory-table")
    SEARCH_INPUT = (By.ID, "inventory-search")
    SEARCH_BUTTON = (By.ID, "inventory-search-btn")
    TABLE_ROWS = (By.CSS_SELECTOR, "#inventory-table tbody tr")
    NO_RESULTS_MSG = (By.CSS_SELECTOR, ".no-results-message")
    DEVICE_HOSTNAME_CELLS = (By.CSS_SELECTOR, "#inventory-table tbody tr td.hostname")
    DEVICE_IP_CELLS = (By.CSS_SELECTOR, "#inventory-table tbody tr td.ip-address")
    REFRESH_BUTTON = (By.ID, "refresh-inventory")

    def open(self):
        super().open("/devices/inventory")

    @allure.step("Wait for inventory table to load")
    def wait_until_loaded(self):
        self.wait_for_visible(self.INVENTORY_TABLE)

    @allure.step("Search inventory for: {query}")
    def search_device(self, query: str):
        self.type_text(self.SEARCH_INPUT, query)
        self.click(self.SEARCH_BUTTON)

    @allure.step("Refresh inventory list")
    def refresh(self):
        self.click(self.REFRESH_BUTTON)
        self.wait_until_loaded()

    def get_all_hostnames(self) -> list[str]:
        elements = self.driver.find_elements(*self.DEVICE_HOSTNAME_CELLS)
        return [el.text for el in elements]

    def get_all_ip_addresses(self) -> list[str]:
        elements = self.driver.find_elements(*self.DEVICE_IP_CELLS)
        return [el.text for el in elements]

    def get_row_count(self) -> int:
        return len(self.driver.find_elements(*self.TABLE_ROWS))

    @allure.step("Check if device '{hostname}' exists in inventory")
    def is_device_present(self, hostname: str) -> bool:
        self.search_device(hostname)
        return hostname in self.get_all_hostnames()

    def is_no_results_shown(self) -> bool:
        return self.is_element_visible(self.NO_RESULTS_MSG)
