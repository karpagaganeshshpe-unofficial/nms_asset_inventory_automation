"""
NMS Asset Inventory Automation - Configuration Module
"""
import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Central configuration loaded from environment variables."""

    BASE_URL = os.getenv("NMS_BASE_URL", "http://127.0.0.1:5000")
    USERNAME = os.getenv("NMS_USERNAME", "admin")
    PASSWORD = os.getenv("NMS_PASSWORD", "changeme")

    HEADLESS = os.getenv("HEADLESS", "true").lower() == "true"
    BROWSER = os.getenv("BROWSER", "chrome").lower()
    IMPLICIT_WAIT = int(os.getenv("IMPLICIT_WAIT", "10"))
    EXPLICIT_WAIT = int(os.getenv("EXPLICIT_WAIT", "20"))

    SCREENSHOTS_DIR = os.path.join(
        os.path.dirname(os.path.dirname(__file__)), "screenshots"
    )
    REPORTS_DIR = os.path.join(
        os.path.dirname(os.path.dirname(__file__)), "reports"
    )
