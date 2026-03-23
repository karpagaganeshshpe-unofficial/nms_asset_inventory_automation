"""
DashboardPage – the main NMS dashboard after login.
"""
import allure
from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class DashboardPage(BasePage):
    """Page object for the NMS dashboard."""

    # Locators
    DASHBOARD_HEADER = (By.CSS_SELECTOR, "h1.dashboard-title")
    USER_MENU = (By.ID, "user-menu")
    LOGOUT_LINK = (By.ID, "logout-link")
    NAV_INVENTORY = (By.CSS_SELECTOR, "a[href*='inventory']")
    NAV_ADD_DEVICE = (By.CSS_SELECTOR, "a[href*='add-device']")

    @allure.step("Wait for dashboard to load")
    def wait_until_loaded(self):
        self.wait_for_visible(self.DASHBOARD_HEADER)

    @allure.step("Navigate to device inventory")
    def go_to_inventory(self):
        self.click(self.NAV_INVENTORY)

    @allure.step("Navigate to Add New Device form")
    def go_to_add_device(self):
        self.click(self.NAV_ADD_DEVICE)

    @allure.step("Logout from NMS")
    def logout(self):
        self.click(self.USER_MENU)
        self.click(self.LOGOUT_LINK)
