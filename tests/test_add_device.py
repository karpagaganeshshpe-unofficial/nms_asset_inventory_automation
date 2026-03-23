"""
Tests: Add New Device workflow – happy path and validation.
"""
import allure
import pytest
from faker import Faker

from pages.add_device_page import AddDevicePage
from pages.inventory_page import InventoryPage

fake = Faker()


@allure.epic("NMS Asset Inventory")
@allure.feature("Add New Device")
class TestAddNewDevice:
    """Verify the complete 'Add New Device' workflow."""

    @pytest.fixture(autouse=True)
    def _setup(self, logged_in_driver):
        self.driver = logged_in_driver
        self.add_device_page = AddDevicePage(self.driver)
        self.inventory_page = InventoryPage(self.driver)

    # -- Happy-path tests ---------------------------------------------------

    @allure.story("Add router and verify in inventory")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    @pytest.mark.inventory
    def test_add_router_appears_in_inventory(self):
        """Add a new router and confirm it shows up in the global inventory."""
        hostname = f"RTR-{fake.unique.bothify('???-####')}".upper()
        ip_address = fake.ipv4_private()

        self.add_device_page.open()
        self.add_device_page.add_device(
            hostname=hostname,
            ip_address=ip_address,
            device_type="Router",
            snmp_version="v2c",
            snmp_community="public",
            snmp_port="161",
            location=fake.city(),
            description=f"Automated test device – {hostname}",
        )

        toast_text = self.add_device_page.get_success_toast_text()
        assert "successfully" in toast_text.lower(), (
            f"Expected success toast, got: {toast_text}"
        )
        self.add_device_page.take_screenshot(f"success_toast_{hostname}")

        # Verify in inventory
        self.inventory_page.open()
        self.inventory_page.wait_until_loaded()
        assert self.inventory_page.is_device_present(hostname), (
            f"Device '{hostname}' not found in inventory after creation"
        )

    @allure.story("Add switch and verify in inventory")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    @pytest.mark.inventory
    def test_add_switch_appears_in_inventory(self):
        """Add a new switch and confirm it shows up in the global inventory."""
        hostname = f"SW-{fake.unique.bothify('???-####')}".upper()
        ip_address = fake.ipv4_private()

        self.add_device_page.open()
        self.add_device_page.add_device(
            hostname=hostname,
            ip_address=ip_address,
            device_type="Switch",
            snmp_version="v2c",
            snmp_community="private",
            snmp_port="161",
            location=fake.city(),
        )

        toast_text = self.add_device_page.get_success_toast_text()
        assert "successfully" in toast_text.lower()
        self.add_device_page.take_screenshot(f"success_toast_{hostname}")

        self.inventory_page.open()
        self.inventory_page.wait_until_loaded()
        assert self.inventory_page.is_device_present(hostname)

    @allure.story("Add firewall with SNMPv3")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.regression
    @pytest.mark.inventory
    def test_add_firewall_snmpv3(self):
        """Add a firewall using SNMP v3 and verify inventory listing."""
        hostname = f"FW-{fake.unique.bothify('???-####')}".upper()
        ip_address = fake.ipv4_private()

        self.add_device_page.open()
        self.add_device_page.add_device(
            hostname=hostname,
            ip_address=ip_address,
            device_type="Firewall",
            snmp_version="v3",
            snmp_community="secureComm123",
            snmp_port="161",
            location=fake.city(),
            description="SNMPv3 firewall – automated test",
        )

        toast_text = self.add_device_page.get_success_toast_text()
        assert "successfully" in toast_text.lower()

        self.inventory_page.open()
        self.inventory_page.wait_until_loaded()
        assert self.inventory_page.is_device_present(hostname)

    # -- Negative / validation tests ----------------------------------------

    @allure.story("Duplicate hostname rejected")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.regression
    def test_duplicate_hostname_shows_error(self):
        """Submitting a device with an already-existing hostname should fail."""
        hostname = f"DUP-{fake.unique.bothify('???-####')}".upper()
        ip1 = fake.ipv4_private()
        ip2 = fake.ipv4_private()

        # First creation – should succeed
        self.add_device_page.open()
        self.add_device_page.add_device(hostname=hostname, ip_address=ip1)
        self.add_device_page.get_success_toast_text()

        # Second creation with same hostname – should fail
        self.add_device_page.open()
        self.add_device_page.add_device(hostname=hostname, ip_address=ip2)
        error_text = self.add_device_page.get_error_toast_text()
        assert "already exists" in error_text.lower() or "duplicate" in error_text.lower(), (
            f"Expected duplicate error, got: {error_text}"
        )

    @allure.story("Empty required fields rejected")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.regression
    def test_empty_hostname_shows_validation_error(self):
        """Submitting the form without a hostname should show a validation error."""
        self.add_device_page.open()
        self.add_device_page.enter_ip_address(fake.ipv4_private())
        self.add_device_page.submit()

        error_text = self.add_device_page.get_error_toast_text()
        assert "required" in error_text.lower() or "hostname" in error_text.lower(), (
            f"Expected required-field error, got: {error_text}"
        )
