"""
Utility helpers for test data generation used across the NMS test suite.
"""
import random
import string
from faker import Faker

fake = Faker()


def random_hostname(prefix: str = "DEV") -> str:
    """Generate a unique hostname like DEV-ABC-1234."""
    suffix = fake.unique.bothify("???-####").upper()
    return f"{prefix}-{suffix}"


def random_private_ip() -> str:
    """Return a random RFC-1918 private IPv4 address."""
    return fake.ipv4_private()


def random_valid_community(length: int = 12) -> str:
    """Return a random SNMP community string using only allowed characters."""
    allowed = string.ascii_letters + string.digits + "-_."
    return "".join(random.choices(allowed, k=length))


DEVICE_TYPES = ["Router", "Switch", "Firewall", "Access Point", "Server", "Load Balancer"]


def random_device_type() -> str:
    return random.choice(DEVICE_TYPES)
