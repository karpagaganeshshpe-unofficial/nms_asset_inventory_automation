# NMS Asset Inventory – Test Automation Suite

Automated end-to-end tests for a Network Management System (NMS) "Add New Device" workflow and global inventory verification, built with **pytest + Selenium** and enriched with **Allure Reports**.

---

## Project Structure

```
nms_asset_inventory_automation/
├── config/
│   ├── __init__.py
│   └── config.py              # Central configuration (env-driven)
├── pages/
│   ├── __init__.py
│   ├── base_page.py           # BasePage – shared Selenium helpers
│   ├── login_page.py          # LoginPage POM
│   ├── dashboard_page.py      # DashboardPage POM
│   ├── add_device_page.py     # AddDevicePage POM
│   └── inventory_page.py      # InventoryPage POM
├── tests/
│   ├── __init__.py
│   ├── test_add_device.py     # Add New Device workflow tests
│   ├── test_snmp_community_validation.py  # SNMP field validation
│   └── test_inventory.py      # Inventory listing & search tests
├── utils/
│   ├── __init__.py
│   └── test_data.py           # Random data generators
├── conftest.py                # Session fixtures, hooks, screenshot on failure
├── pytest.ini                 # pytest configuration & markers
├── requirements.txt           # Python dependencies
├── .env.example               # Environment variable template
├── .gitignore
└── README.md
```

## Key Features

| Feature | Detail |
|---|---|
| **Page Object Model** | Each page is abstracted into its own class under `pages/` |
| **Session-scoped Login/Logout** | `conftest.py` logs in once, yields the authenticated driver, and logs out at teardown |
| **Allure Reporting** | Every test step, assertion, and failure screenshot is attached to a rich HTML report |
| **Headless Execution** | Controlled via `HEADLESS=true` env var – ready for CI/CD pipelines |
| **SNMP Validation** | Parameterised tests verify the UI rejects invalid community strings (XSS, SQL fragments, null bytes, etc.) |
| **Random Test Data** | `Faker` generates unique hostnames, IPs, and locations to avoid collisions |

---

## Prerequisites

- Python 3.10+
- Google Chrome or Firefox
- Allure CLI (`brew install allure` on macOS)

## Setup

```bash
# 1. Create & activate a virtual environment
python -m venv .venv
source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment
cp .env.example .env
# Edit .env with your NMS URL and credentials
```

## Running Tests

```bash
# Run all tests (headless by default)
pytest

# Run only smoke tests
pytest -m smoke

# Run SNMP community string validation tests
pytest -m snmp_validation

# Run inventory-related tests
pytest -m inventory

# Run with visible browser (override headless)
HEADLESS=false pytest

# Run with a specific browser
BROWSER=firefox pytest
```

## Generating Allure Reports

```bash
# 1. Run tests (results go to reports/allure-results/)
pytest

# 2. Generate and open the HTML report
allure serve reports/allure-results
```

## CI/CD Integration

The suite is designed for headless execution. In a CI pipeline:

```yaml
# Example GitHub Actions step
- name: Run NMS automation tests
  env:
    HEADLESS: "true"
    NMS_BASE_URL: ${{ secrets.NMS_URL }}
    NMS_USERNAME: ${{ secrets.NMS_USER }}
    NMS_PASSWORD: ${{ secrets.NMS_PASS }}
  run: |
    pip install -r requirements.txt
    pytest --alluredir=reports/allure-results
```

## Test Markers

| Marker | Purpose |
|---|---|
| `smoke` | Critical path tests – run on every build |
| `regression` | Extended validation – run nightly |
| `snmp_validation` | SNMP community string field-level checks |
| `inventory` | Device inventory listing and search tests |
