"""
Tests: SNMP Community String field validation.

RFC 1157 defines community strings as octet strings.  Most NMS UIs restrict
the allowed character set to prevent injection and protocol-level issues.
These tests verify the UI rejects strings containing disallowed special
characters while accepting valid ones.
"""
import allure
import pytest

from pages.add_device_page import AddDevicePage


# Characters that SNMP community strings should NOT contain per typical NMS
# validation rules (control chars, quotes, backslashes, spaces at boundaries).
INVALID_COMMUNITY_STRINGS = [
    pytest.param("comm@unity!", id="at-sign-and-exclamation"),
    pytest.param('comm"unity', id="double-quote"),
    pytest.param("comm'unity", id="single-quote"),
    pytest.param("comm\\unity", id="backslash"),
    pytest.param("comm unity", id="embedded-space"),
    pytest.param("comm<script>", id="angle-brackets-xss"),
    pytest.param("comm;DROP TABLE", id="semicolon-sql-fragment"),
    pytest.param("", id="empty-string"),
    pytest.param(" ", id="whitespace-only"),
    pytest.param("a" * 256, id="exceeds-max-length-255"),
]

VALID_COMMUNITY_STRINGS = [
    pytest.param("public", id="default-public"),
    pytest.param("private", id="default-private"),
    pytest.param("MyComm_2024", id="alphanumeric-underscore"),
    pytest.param("snmp-read-only", id="alphanumeric-hyphen"),
    pytest.param("Comm.String.V2", id="alphanumeric-dot"),
    pytest.param("a" * 255, id="max-length-255"),
]


@allure.epic("NMS Asset Inventory")
@allure.feature("SNMP Community String Validation")
class TestSnmpCommunityValidation:
    """Validate the SNMP Community String field rejects disallowed input."""

    @pytest.fixture(autouse=True)
    def _setup(self, logged_in_driver):
        self.driver = logged_in_driver
        self.add_device_page = AddDevicePage(self.driver)
        self.add_device_page.open()

    # -- Invalid community strings should trigger a UI error ----------------

    @allure.story("Reject invalid SNMP community strings")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.snmp_validation
    @pytest.mark.parametrize("community", INVALID_COMMUNITY_STRINGS)
    def test_invalid_snmp_community_shows_error(self, community: str):
        """The UI must show a field-level error for disallowed characters."""
        self.add_device_page.enter_snmp_community(community)
        # Tab away or submit to trigger validation
        self.add_device_page.submit()

        assert self.add_device_page.is_snmp_community_error_visible(), (
            f"Expected validation error for community string: {community!r}"
        )

        error_msg = self.add_device_page.get_snmp_community_error()
        assert any(
            keyword in error_msg.lower()
            for keyword in ("invalid", "special character", "not allowed", "required")
        ), f"Unexpected error message: {error_msg}"

        self.add_device_page.take_screenshot(
            f"snmp_invalid_{community[:20].replace(chr(0), 'NULL')}"
        )

    # -- Valid community strings should NOT trigger an error ----------------

    @allure.story("Accept valid SNMP community strings")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.snmp_validation
    @pytest.mark.parametrize("community", VALID_COMMUNITY_STRINGS)
    def test_valid_snmp_community_no_error(self, community: str):
        """The UI must accept well-formed community strings without errors."""
        self.add_device_page.enter_snmp_community(community)
        self.add_device_page.submit()

        assert not self.add_device_page.is_snmp_community_error_visible(), (
            f"Unexpected validation error for valid community string: {community!r}"
        )
