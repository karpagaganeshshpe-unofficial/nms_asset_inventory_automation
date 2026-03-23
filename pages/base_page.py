"""
BasePage – common helpers shared by every page object.
"""
import os
import allure
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from config.config import Config


class BasePage:
    """Thin wrapper around Selenium providing wait helpers and screenshots."""

    def __init__(self, driver: WebDriver):
        self.driver = driver
        self.wait = WebDriverWait(driver, Config.EXPLICIT_WAIT)

    # -- Navigation ----------------------------------------------------------

    def open(self, path: str = ""):
        url = f"{Config.BASE_URL}/{path.lstrip('/')}"
        self.driver.get(url)

    # -- Wait helpers --------------------------------------------------------

    def wait_for_visible(self, locator: tuple) -> WebElement:
        return self.wait.until(EC.visibility_of_element_located(locator))

    def wait_for_clickable(self, locator: tuple) -> WebElement:
        return self.wait.until(EC.element_to_be_clickable(locator))

    def wait_for_text_in_element(self, locator: tuple, text: str) -> bool:
        return self.wait.until(EC.text_to_be_present_in_element(locator, text))

    def is_element_visible(self, locator: tuple, timeout: int = 3) -> bool:
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.visibility_of_element_located(locator)
            )
            return True
        except Exception:
            return False

    # -- Actions -------------------------------------------------------------

    def click(self, locator: tuple):
        self.wait_for_clickable(locator).click()

    def type_text(self, locator: tuple, text: str):
        element = self.wait_for_visible(locator)
        element.clear()
        element.send_keys(text)

    def get_text(self, locator: tuple) -> str:
        return self.wait_for_visible(locator).text

    def get_element_attribute(self, locator: tuple, attribute: str) -> str:
        return self.wait_for_visible(locator).get_attribute(attribute)

    # -- Screenshots ---------------------------------------------------------

    def take_screenshot(self, name: str) -> str:
        os.makedirs(Config.SCREENSHOTS_DIR, exist_ok=True)
        path = os.path.join(Config.SCREENSHOTS_DIR, f"{name}.png")
        self.driver.save_screenshot(path)
        allure.attach.file(
            path, name=name, attachment_type=allure.attachment_type.PNG
        )
        return path

    # -- Toast / Notification helpers ----------------------------------------

    def get_toast_message(self, locator: tuple) -> str:
        """Wait for a toast notification and return its text."""
        toast = self.wait_for_visible(locator)
        return toast.text
