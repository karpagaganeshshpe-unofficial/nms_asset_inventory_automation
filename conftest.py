"""
Root conftest – session-scoped browser, login / logout fixtures, Allure hooks.
Also starts the mock NMS Flask server for local testing.
"""
import os
import threading
import time
import pytest
import allure
from urllib.request import urlopen
from urllib.error import URLError
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.firefox.service import Service as FirefoxService
from webdriver_manager.chrome import ChromeDriverManager
from webdriver_manager.firefox import GeckoDriverManager

from config.config import Config
from pages.login_page import LoginPage
from pages.dashboard_page import DashboardPage


# ---------------------------------------------------------------------------
#  Driver factory
# ---------------------------------------------------------------------------

def _build_driver() -> webdriver.Remote:
    """Create a WebDriver instance based on Config settings."""
    if Config.BROWSER == "firefox":
        opts = webdriver.FirefoxOptions()
        if Config.HEADLESS:
            opts.add_argument("--headless")
        driver = webdriver.Firefox(
            service=FirefoxService(GeckoDriverManager().install()),
            options=opts,
        )
    else:
        opts = webdriver.ChromeOptions()
        if Config.HEADLESS:
            opts.add_argument("--headless=new")
        opts.add_argument("--no-sandbox")
        opts.add_argument("--disable-dev-shm-usage")
        opts.add_argument("--window-size=1920,1080")
        driver = webdriver.Chrome(
            service=ChromeService(ChromeDriverManager().install()),
            options=opts,
        )

    driver.implicitly_wait(Config.IMPLICIT_WAIT)
    driver.maximize_window()
    return driver


# ---------------------------------------------------------------------------
#  Mock NMS server
# ---------------------------------------------------------------------------

def _start_mock_server():
    """Start the Flask mock NMS app in a daemon thread."""
    from mock_nms_app.app import app
    app.run(host="127.0.0.1", port=5000, use_reloader=False)


def _wait_for_server(url: str, timeout: int = 10):
    """Block until the mock server responds (or timeout)."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            urlopen(url, timeout=1)
            return
        except (URLError, OSError):
            time.sleep(0.3)
    raise RuntimeError(f"Mock NMS server did not start within {timeout}s")


# ---------------------------------------------------------------------------
#  Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture(scope="session", autouse=True)
def _mock_nms_server():
    """Start the mock NMS web app before the first test."""
    server_thread = threading.Thread(target=_start_mock_server, daemon=True)
    server_thread.start()
    _wait_for_server(Config.BASE_URL)
    yield


@pytest.fixture(scope="session")
def driver():
    """Session-scoped WebDriver – one browser for the entire test session."""
    _driver = _build_driver()
    yield _driver
    _driver.quit()


@pytest.fixture(scope="session")
def logged_in_driver(driver):
    """
    Log into the NMS application once per session.
    Yields the authenticated driver, then logs out when the session ends.
    """
    login_page = LoginPage(driver)
    login_page.open()
    login_page.login(Config.USERNAME, Config.PASSWORD)

    dashboard = DashboardPage(driver)
    dashboard.wait_until_loaded()

    yield driver

    # Teardown – logout
    try:
        dashboard.logout()
    except Exception:
        pass  # best-effort; browser quits in the driver fixture anyway


@pytest.fixture(autouse=True)
def _attach_screenshot_on_failure(request, driver):
    """Capture a screenshot on test failure and attach it to the Allure report."""
    yield
    if request.node.rep_call and request.node.rep_call.failed:
        os.makedirs(Config.SCREENSHOTS_DIR, exist_ok=True)
        name = request.node.nodeid.replace("/", "_").replace("::", "__")
        path = os.path.join(Config.SCREENSHOTS_DIR, f"{name}.png")
        driver.save_screenshot(path)
        allure.attach.file(
            path,
            name="failure-screenshot",
            attachment_type=allure.attachment_type.PNG,
        )


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Store test outcome on the request node so fixtures can inspect it."""
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)
