"""
AddDevicePage – the "Add New Device" form in the NMS.
"""
import allure
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select

from pages.base_page import BasePage


class AddDevicePage(BasePage):
    """Page object for the Add New Device workflow."""

    # Locators – form fields
    HOSTNAME_INPUT = (By.ID, "device-hostname")
    IP_ADDRESS_INPUT = (By.ID, "device-ip")
    DEVICE_TYPE_SELECT = (By.ID, "device-type")
    SNMP_VERSION_SELECT = (By.ID, "snmp-version")
    SNMP_COMMUNITY_INPUT = (By.ID, "snmp-community")
    SNMP_PORT_INPUT = (By.ID, "snmp-port")
    LOCATION_INPUT = (By.ID, "device-location")
    DESCRIPTION_INPUT = (By.ID, "device-description")

    # Locators – actions
    SUBMIT_BUTTON = (By.ID, "submit-device")
    CANCEL_BUTTON = (By.ID, "cancel-btn")

    # Locators – feedback
    SUCCESS_TOAST = (By.CSS_SELECTOR, ".toast-success")
    ERROR_TOAST = (By.CSS_SELECTOR, ".toast-error")
    FIELD_ERROR = (By.CSS_SELECTOR, ".field-error-message")
    SNMP_COMMUNITY_ERROR = (By.CSS_SELECTOR, "#snmp-community ~ .field-error-message")

    def open(self):
        super().open("/devices/add")

    # -- Form helpers --------------------------------------------------------

    @allure.step("Fill device hostname: {hostname}")
    def enter_hostname(self, hostname: str):
        self.type_text(self.HOSTNAME_INPUT, hostname)

    @allure.step("Fill device IP address: {ip_address}")
    def enter_ip_address(self, ip_address: str):
        self.type_text(self.IP_ADDRESS_INPUT, ip_address)

    @allure.step("Select device type: {device_type}")
    def select_device_type(self, device_type: str):
        select = Select(self.wait_for_visible(self.DEVICE_TYPE_SELECT))
        select.select_by_visible_text(device_type)

    @allure.step("Select SNMP version: {version}")
    def select_snmp_version(self, version: str):
        select = Select(self.wait_for_visible(self.SNMP_VERSION_SELECT))
        select.select_by_visible_text(version)

    @allure.step("Fill SNMP community string: {community}")
    def enter_snmp_community(self, community: str):
        self.type_text(self.SNMP_COMMUNITY_INPUT, community)

    @allure.step("Fill SNMP port: {port}")
    def enter_snmp_port(self, port: str):
        self.type_text(self.SNMP_PORT_INPUT, port)

    @allure.step("Fill device location: {location}")
    def enter_location(self, location: str):
        self.type_text(self.LOCATION_INPUT, location)

    @allure.step("Fill device description: {description}")
    def enter_description(self, description: str):
        self.type_text(self.DESCRIPTION_INPUT, description)

    @allure.step("Submit the Add Device form")
    def submit(self):
        self.click(self.SUBMIT_BUTTON)

    # -- Composite actions ---------------------------------------------------

    @allure.step("Add a new device with all required fields")
    def add_device(
        self,
        hostname: str,
        ip_address: str,
        device_type: str = "Router",
        snmp_version: str = "v2c",
        snmp_community: str = "public",
        snmp_port: str = "161",
        location: str = "",
        description: str = "",
    ):
        self.enter_hostname(hostname)
        self.enter_ip_address(ip_address)
        self.select_device_type(device_type)
        self.select_snmp_version(snmp_version)
        self.enter_snmp_community(snmp_community)
        self.enter_snmp_port(snmp_port)
        if location:
            self.enter_location(location)
        if description:
            self.enter_description(description)
        self.submit()

    # -- Assertions helpers --------------------------------------------------

    def get_success_toast_text(self) -> str:
        return self.get_toast_message(self.SUCCESS_TOAST)

    def get_error_toast_text(self) -> str:
        return self.get_toast_message(self.ERROR_TOAST)

    def get_snmp_community_error(self) -> str:
        return self.get_text(self.SNMP_COMMUNITY_ERROR)

    def is_snmp_community_error_visible(self) -> bool:
        return self.is_element_visible(self.SNMP_COMMUNITY_ERROR)
