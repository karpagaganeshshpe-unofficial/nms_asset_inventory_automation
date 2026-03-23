"""
Mock NMS Web Application
========================
A lightweight Flask app simulating an NMS UI with login, dashboard,
add-device, and inventory pages.  Used exclusively for running the
Selenium test suite locally without a real NMS instance.
"""
import re
import html
from flask import (
    Flask, request, redirect, url_for, session, render_template_string,
)

app = Flask(__name__)
app.secret_key = "mock-nms-secret-key-for-testing"

# In-memory device store (reset per server start)
devices: list[dict] = []

# SNMP community string validation: letters, digits, hyphen, underscore, dot; 1-255 chars
SNMP_COMMUNITY_RE = re.compile(r"^[A-Za-z0-9._-]{1,255}$")

# ─── HTML Templates ──────────────────────────────────────────────────────────

BASE_CSS = """
<style>
  body { font-family: Arial, sans-serif; margin: 0; background: #f4f6f9; }
  nav { background: #1a2332; color: #fff; padding: 10px 20px; display: flex; gap: 20px; align-items: center; }
  nav a { color: #8fc9ff; text-decoration: none; }
  .container { max-width: 960px; margin: 30px auto; padding: 20px; background: #fff; border-radius: 8px; box-shadow: 0 1px 4px rgba(0,0,0,.1); }
  input, select, textarea { width: 100%; padding: 8px; margin: 4px 0 12px; box-sizing: border-box; border: 1px solid #ccc; border-radius: 4px; }
  button, .btn { padding: 10px 20px; border: none; border-radius: 4px; cursor: pointer; font-size: 14px; }
  .btn-primary { background: #0066cc; color: #fff; }
  .btn-secondary { background: #6c757d; color: #fff; }
  table { width: 100%; border-collapse: collapse; margin-top: 10px; }
  th, td { text-align: left; padding: 10px; border-bottom: 1px solid #eee; }
  th { background: #f0f0f0; }
  .toast-success { background: #28a745; color: #fff; padding: 12px 20px; border-radius: 4px; margin-bottom: 16px; }
  .toast-error   { background: #dc3545; color: #fff; padding: 12px 20px; border-radius: 4px; margin-bottom: 16px; }
  .field-error-message { color: #dc3545; font-size: 13px; margin: -8px 0 10px; }
  .login-error-message { color: #dc3545; margin-bottom: 10px; }
  .no-results-message { color: #888; padding: 20px; text-align: center; }
  label { font-weight: bold; display: block; margin-top: 4px; }
</style>
"""

LOGIN_TEMPLATE = """
<!DOCTYPE html><html><head><title>NMS Login</title>""" + BASE_CSS + """</head><body>
<div class="container" style="max-width:400px; margin-top:100px;">
  <h2>NMS Login</h2>
  {% if error %}<div class="login-error-message">{{ error }}</div>{% endif %}
  <form method="post">
    <label for="username">Username</label>
    <input type="text" id="username" name="username">
    <label for="password">Password</label>
    <input type="password" id="password" name="password">
    <button type="submit" id="login-btn" class="btn btn-primary">Login</button>
  </form>
</div></body></html>
"""

DASHBOARD_TEMPLATE = """
<!DOCTYPE html><html><head><title>NMS Dashboard</title>""" + BASE_CSS + """</head><body>
<nav>
  <strong>NMS</strong>
  <a href="/devices/inventory">Inventory</a>
  <a href="/devices/add">Add Device</a>
  <span style="margin-left:auto">
    <span id="user-menu" style="cursor:pointer">&#9660; {{ session.get('user','') }}</span>
  </span>
</nav>
<!-- Hidden logout link revealed by JS when user-menu is clicked -->
<div id="logout-container" style="position:absolute;right:20px;top:42px;background:#fff;border:1px solid #ccc;border-radius:4px;padding:8px;display:none;">
  <a href="/logout" id="logout-link">Logout</a>
</div>
<script>
  document.getElementById('user-menu').addEventListener('click', function() {
    var el = document.getElementById('logout-container');
    el.style.display = el.style.display === 'none' ? 'block' : 'none';
  });
</script>
<div class="container">
  <h1 class="dashboard-title">Network Management Dashboard</h1>
  <p>Monitored devices: <strong>{{ device_count }}</strong></p>
</div>
</body></html>
"""

ADD_DEVICE_TEMPLATE = """
<!DOCTYPE html><html><head><title>Add Device</title>""" + BASE_CSS + """</head><body>
<nav>
  <strong>NMS</strong>
  <a href="/devices/inventory">Inventory</a>
  <a href="/devices/add">Add Device</a>
  <span style="margin-left:auto">
    <span id="user-menu" style="cursor:pointer">&#9660; {{ session.get('user','') }}</span>
  </span>
</nav>
<div id="logout-container" style="position:absolute;right:20px;top:42px;background:#fff;border:1px solid #ccc;border-radius:4px;padding:8px;display:none;">
  <a href="/logout" id="logout-link">Logout</a>
</div>
<script>
  document.getElementById('user-menu').addEventListener('click', function() {
    var el = document.getElementById('logout-container');
    el.style.display = el.style.display === 'none' ? 'block' : 'none';
  });
</script>
<div class="container">
  <h2>Add New Device</h2>
  {% if success %}<div class="toast-success">{{ success }}</div>{% endif %}
  {% if error %}<div class="toast-error">{{ error }}</div>{% endif %}
  <form method="post">
    <label for="device-hostname">Hostname *</label>
    <input type="text" id="device-hostname" name="hostname" value="{{ form.hostname }}">
    {% if field_errors.hostname %}<div class="field-error-message">{{ field_errors.hostname }}</div>{% endif %}

    <label for="device-ip">IP Address *</label>
    <input type="text" id="device-ip" name="ip_address" value="{{ form.ip_address }}">
    {% if field_errors.ip_address %}<div class="field-error-message">{{ field_errors.ip_address }}</div>{% endif %}

    <label for="device-type">Device Type</label>
    <select id="device-type" name="device_type">
      <option {% if form.device_type=='Router' %}selected{% endif %}>Router</option>
      <option {% if form.device_type=='Switch' %}selected{% endif %}>Switch</option>
      <option {% if form.device_type=='Firewall' %}selected{% endif %}>Firewall</option>
      <option {% if form.device_type=='Access Point' %}selected{% endif %}>Access Point</option>
      <option {% if form.device_type=='Server' %}selected{% endif %}>Server</option>
      <option {% if form.device_type=='Load Balancer' %}selected{% endif %}>Load Balancer</option>
    </select>

    <label for="snmp-version">SNMP Version</label>
    <select id="snmp-version" name="snmp_version">
      <option {% if form.snmp_version=='v1' %}selected{% endif %}>v1</option>
      <option {% if form.snmp_version=='v2c' %}selected{% endif %}>v2c</option>
      <option {% if form.snmp_version=='v3' %}selected{% endif %}>v3</option>
    </select>

    <label for="snmp-community">SNMP Community String *</label>
    <input type="text" id="snmp-community" name="snmp_community" value="{{ form.snmp_community }}">
    {% if field_errors.snmp_community %}<div class="field-error-message">{{ field_errors.snmp_community }}</div>{% endif %}

    <label for="snmp-port">SNMP Port</label>
    <input type="text" id="snmp-port" name="snmp_port" value="{{ form.snmp_port or '161' }}">

    <label for="device-location">Location</label>
    <input type="text" id="device-location" name="location" value="{{ form.location }}">

    <label for="device-description">Description</label>
    <textarea id="device-description" name="description" rows="3">{{ form.description }}</textarea>

    <div style="display:flex; gap:10px; margin-top:10px;">
      <button type="submit" id="submit-device" class="btn btn-primary">Add Device</button>
      <a href="/dashboard" id="cancel-btn" class="btn btn-secondary">Cancel</a>
    </div>
  </form>
</div></body></html>
"""

INVENTORY_TEMPLATE = """
<!DOCTYPE html><html><head><title>Device Inventory</title>""" + BASE_CSS + """</head><body>
<nav>
  <strong>NMS</strong>
  <a href="/devices/inventory">Inventory</a>
  <a href="/devices/add">Add Device</a>
  <span style="margin-left:auto">
    <span id="user-menu" style="cursor:pointer">&#9660; {{ session.get('user','') }}</span>
  </span>
</nav>
<div id="logout-container" style="position:absolute;right:20px;top:42px;background:#fff;border:1px solid #ccc;border-radius:4px;padding:8px;display:none;">
  <a href="/logout" id="logout-link">Logout</a>
</div>
<script>
  document.getElementById('user-menu').addEventListener('click', function() {
    var el = document.getElementById('logout-container');
    el.style.display = el.style.display === 'none' ? 'block' : 'none';
  });
</script>
<div class="container">
  <h2>Device Inventory</h2>
  <div style="display:flex; gap:10px; margin-bottom:16px;">
    <input type="text" id="inventory-search" name="q" value="{{ query }}" placeholder="Search by hostname..." style="margin:0;">
    <button id="inventory-search-btn" class="btn btn-primary" onclick="doSearch()">Search</button>
    <button id="refresh-inventory" class="btn btn-secondary" onclick="window.location.href='/devices/inventory'">Refresh</button>
  </div>
  <script>
    function doSearch() {
      var q = document.getElementById('inventory-search').value;
      window.location.href = '/devices/inventory?q=' + encodeURIComponent(q);
    }
    document.getElementById('inventory-search').addEventListener('keydown', function(e) {
      if (e.key === 'Enter') { e.preventDefault(); doSearch(); }
    });
  </script>
  {% if filtered|length == 0 and query %}
    <div class="no-results-message">No devices found matching "{{ query }}".</div>
  {% endif %}
  <table id="inventory-table">
    <thead><tr><th>Hostname</th><th>IP Address</th><th>Type</th><th>SNMP</th><th>Location</th></tr></thead>
    <tbody>
      {% for d in filtered %}
      <tr>
        <td class="hostname">{{ d.hostname }}</td>
        <td class="ip-address">{{ d.ip_address }}</td>
        <td>{{ d.device_type }}</td>
        <td>{{ d.snmp_version }}</td>
        <td>{{ d.location }}</td>
      </tr>
      {% endfor %}
    </tbody>
  </table>
</div></body></html>
"""


# ─── Routes ──────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    if session.get("user"):
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        if username == "admin" and password == "changeme":
            session["user"] = username
            return redirect(url_for("dashboard"))
        error = "Invalid username or password."
    return render_template_string(LOGIN_TEMPLATE, error=error)


@app.route("/dashboard")
def dashboard():
    if not session.get("user"):
        return redirect(url_for("login"))
    return render_template_string(
        DASHBOARD_TEMPLATE, session=session, device_count=len(devices)
    )


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/devices/add", methods=["GET", "POST"])
def add_device():
    if not session.get("user"):
        return redirect(url_for("login"))

    success = None
    error = None
    field_errors: dict[str, str] = {}
    form: dict[str, str] = {
        "hostname": "", "ip_address": "", "device_type": "Router",
        "snmp_version": "v2c", "snmp_community": "", "snmp_port": "161",
        "location": "", "description": "",
    }

    if request.method == "POST":
        form = {k: request.form.get(k, "") for k in form}

        # ── Validation ─────────────────────────────────────────────
        hostname = form["hostname"].strip()
        ip_address = form["ip_address"].strip()
        snmp_community = form["snmp_community"]

        if not hostname:
            field_errors["hostname"] = "Hostname is required."
        if not ip_address:
            field_errors["ip_address"] = "IP address is required."

        # SNMP community validation
        if not snmp_community or not snmp_community.strip():
            field_errors["snmp_community"] = "SNMP community string is required."
        elif not SNMP_COMMUNITY_RE.match(snmp_community):
            field_errors["snmp_community"] = (
                "Invalid SNMP community string: special characters are not allowed. "
                "Only letters, digits, hyphens, underscores, and dots (max 255 chars)."
            )

        # Duplicate hostname check
        if hostname and any(d["hostname"] == hostname for d in devices):
            error = f"Device with hostname '{html.escape(hostname)}' already exists (duplicate)."

        if field_errors:
            error = error or "Hostname is required. Please fix the highlighted field errors."
        elif not error:
            devices.append({
                "hostname": hostname,
                "ip_address": ip_address,
                "device_type": form["device_type"],
                "snmp_version": form["snmp_version"],
                "snmp_community": snmp_community,
                "snmp_port": form["snmp_port"],
                "location": form["location"],
                "description": form["description"],
            })
            success = f"Device '{html.escape(hostname)}' added successfully."
            form = {k: "" for k in form}
            form["device_type"] = "Router"
            form["snmp_version"] = "v2c"
            form["snmp_port"] = "161"

    return render_template_string(
        ADD_DEVICE_TEMPLATE,
        session=session, success=success, error=error,
        field_errors=field_errors, form=form,
    )


@app.route("/devices/inventory")
def inventory():
    if not session.get("user"):
        return redirect(url_for("login"))
    query = request.args.get("q", "").strip()
    if query:
        filtered = [d for d in devices if query.lower() in d["hostname"].lower()]
    else:
        filtered = list(devices)
    return render_template_string(
        INVENTORY_TEMPLATE, session=session, filtered=filtered, query=query,
    )


# ─── Entry point (for manual testing) ────────────────────────────────────────

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
