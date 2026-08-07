# 🚀 Interop WebUI Automation User Guide

Welcome to the **Interop WebUI Automation Suite**! 

This guide provides step-by-step instructions to set up dependencies, run test suites, filter test cases using `-k` (keyword) or `-m` (marker) flags, and generate reports.

---

## 📦 Prerequisites & Installation (Run First!)

Before running tests for the first time, install the required Python dependencies and the Playwright Firefox driver:

### 1. Install Python Dependencies
```bash
pip install -r requirements.txt
```

### 2. Install Playwright Firefox Browser
```bash
playwright install firefox
```
> [!IMPORTANT]
> **Why Firefox?** Screen mirroring streams use unencrypted WebSockets (`ws://`). Chromium blocks these due to strict cross-origin/mixed-content policies, whereas Firefox permits the stream buffers to load inside our dynamically converted iframe elements. Therefore, **always run the tests with `--browser firefox`**.

---

## 📌 Framework Test Structure Overview

The core automation is organized into **2 Main Test Categories**:

1. ⚙️ **Configuration Tests** (`tests/configuration/test_configuration.py`)
   - Applies Wi-Fi configuration (SSID, Security, Password) to specific OS types or all devices at once.
   - Test cases: `configure_android`, `configure_windows`, `configure_linux`, `configure_mac`, `configure_all`.

2. 🎮 **Controls Tests** (`tests/controls/`)
   - **Android Specific Controls** (`tests/controls/test_android_controls.py`):
     - Actions that run exclusively on Android devices: `screen_mirror`, `install_app`, `remove_app`, `start_app`, `stop_app`.
   - **General Device Controls** (`tests/controls/test_device_controls.py`):
     - Actions that apply across all OS types at once: `reboot_all`, `disable_wifi`, `enable_wifi`, `clear_wifi`.

---

## 📋 Table of Contents
1. [Prerequisites & Installation](#-prerequisites--installation-run-first)
2. [Understanding Pytest Flags (`-k` vs `-m`)](#-understanding-pytest-flags--k-vs--m)
3. [Step 1: Configure Settings (`test_config.yaml`)](#-step-1-configure-settings-test_configyaml)
4. [Step 2: Trigger Single Tests (Short Names)](#-step-2-trigger-single-tests-short-names)
5. [Step 3: Trigger Test Groups & Categories](#-step-3-trigger-test-groups--categories)
6. [Step 4: Run Repeat / Stability Tests (`pytest-repeat`)](#-step-4-run-repeat--stability-tests-pytest-repeat)
7. [Step 5: View Pass/Fail Reports & Screenshots](#-step-5-view-passfail-reports--screenshots)
8. [Full Commands & Short Names Cheatsheet](#-full-commands--short-names-cheatsheet)

---

## 💡 Understanding Pytest Flags (`-k` vs `-m`)

| Flag | Stands For | Description & Usage | Example |
|---|---|---|---|
| **`-k`** | **Keyword** | Filters tests by matching **substring patterns** in test function names or file paths. Supports Boolean logic (`and`, `or`, `not`). | `pytest -k "test_install_app" --browser firefox -v -s`<br>`pytest -k "configure and not mac" --browser firefox -v -s` |
| **`-m`** | **Marker** | Filters tests by `@pytest.mark.<name>` decorators applied in Python code (`p0`, `controls`, `configuration`). | `pytest -m p0 --browser firefox -v -s`<br>`pytest -m controls --browser firefox -v -s` |

---

## ⚙️ Step 1: Configure Settings (`test_config.yaml`)

All test parameters are managed in **one central file**: `test_data/test_config.yaml`.  
Edit this file in any text editor before running tests.

```yaml
# 1. WebUI & Manager Settings
webui:
  base_url: "http://192.168.10.88:8080"    # WebUI Address

lanforge:
  ip: "192.168.10.88"                      # Manager IP
  realm: 25                                # Realm ID

# 2. Wi-Fi Configuration Test Inputs
configuration:
  upstream: "192.168.10.88"
  ssid: "Candela-WPA2-Test"                # Target Wi-Fi SSID
  security: "WPA2"                         # Security Type (WPA2, WPA3, Open)
  password: "lanforge_password_123"        # Wi-Fi Password

# 3. Android Controls Test Inputs
android_controls:
  app_version: "1.0.4"                     # Version for Install App test
  package_name: "com.candela.wecan"

# 4. Execution Parameters
test_params:
  headless: false                          # false = visible browser, true = background
```

---

## 🎯 Step 2: Trigger Single Tests (Short Names)

Run any **single testcase** using `-k "short_name"` with the Firefox browser:

### A. Single Configuration Tests
```bash
# Apply Wi-Fi config to Android phones only
pytest -k configure_android --browser firefox -v -s

# Apply Wi-Fi config to Windows laptops only
pytest -k configure_windows --browser firefox -v -s

# Apply Wi-Fi config to Linux laptops only
pytest -k configure_linux --browser firefox -v -s

# Apply Wi-Fi config to Mac laptops only
pytest -k configure_mac --browser firefox -v -s

# Apply Wi-Fi config to ALL OS devices at once
pytest -k configure_all --browser firefox -v -s
```

### B. Single Android-Specific Controls Tests
```bash
# Screen Mirror Android phones
pytest -k screen_mirror --browser firefox -v -s

# Install Interop App on Android (Uninstall -> Install cycle)
pytest -k install_app --browser firefox -v -s

# Remove / Uninstall Interop App from Android
pytest -k remove_app --browser firefox -v -s

# Start Interop App on Android
pytest -k start_app --browser firefox -v -s

# Stop Interop App on Android
pytest -k stop_app --browser firefox -v -s
```

### C. Single General Controls Tests (All OS)
```bash
# Reboot all devices at once
pytest -k reboot_all --browser firefox -v -s

# Disable Wi-Fi on all devices at once
pytest -k disable_wifi --browser firefox -v -s

# Enable Wi-Fi on all devices at once
pytest -k enable_wifi --browser firefox -v -s

# Clear/Forget Wi-Fi on all devices at once
pytest -k clear_wifi --browser firefox -v -s
```

---

## 📁 Step 3: Trigger Test Groups & Categories

To run an **entire category, file, or marker** at once:

### 1. Run All Wi-Fi Configuration Tests
```bash
pytest tests/configuration/test_configuration.py --browser firefox -v -s
```

### 2. Run All Android-Specific Controls Tests
```bash
pytest tests/controls/test_android_controls.py --browser firefox -v -s
```

### 3. Run All General Device Controls Tests
```bash
pytest tests/controls/test_device_controls.py --browser firefox -v -s
```

### 4. Run All Controls (Android + General)
```bash
pytest tests/controls/ --browser firefox -v -s
```

### 5. Run Group by Marker (`-m`)
```bash
# Run all Configuration marker tests
pytest -m configuration --browser firefox -v -s

# Run all Controls marker tests
pytest -m controls --browser firefox -v -s

# Run all Priority 0 (P0) critical sanity tests
pytest -m p0 --browser firefox -v -s
```

---

## 🔁 Step 4: Run Repeat / Stability Tests (`pytest-repeat`)

To test system stability or run soak tests over multiple iterations, use `--count=N` (where `N` is the number of repeats):

### Examples:

1. **Repeat Android Wi-Fi Config 5 times**:
   ```bash
   pytest -k configure_android --browser firefox -v -s --count=5
   ```

2. **Repeat Install App test 3 times** (each iteration performs Uninstall $\rightarrow$ Install $\rightarrow$ ADB validation):
   ```bash
   pytest -k install_app --browser firefox -v -s --count=3
   ```

3. **Repeat Reboot All Devices 3 times**:
   ```bash
   pytest -k reboot_all --browser firefox -v -s --count=3
   ```

4. **Repeat Entire Configuration Suite 5 times**:
   ```bash
   pytest tests/configuration/test_configuration.py --browser firefox -v -s --count=5
   ```

---

## 📊 Step 5: View Pass/Fail Reports & Screenshots

### 1. Visual HTML Test Report
After test execution, open the generated HTML report:
- File Location: **`reports/report.html`**
- Double-click `report.html` to view in Chrome, Edge, or Firefox.
- Displays **Pass / Fail status**, step durations, and error logs.

### 2. Automatic Failure Screenshots
- If a test fails, Playwright automatically saves a full-page screenshot in **`screenshots/`**.
- Screenshot links are directly attached inside `reports/report.html` for instant troubleshooting.

---

## 📑 Full Commands & Short Names Cheatsheet

```bash
# --- Install Setup ---
pip install -r requirements.txt
playwright install firefox

# --- Single Test Cases ---
pytest -k configure_android --browser firefox -v -s
pytest -k configure_windows --browser firefox -v -s
pytest -k configure_linux --browser firefox -v -s
pytest -k configure_mac --browser firefox -v -s
pytest -k configure_all --browser firefox -v -s

pytest -k screen_mirror --browser firefox -v -s
pytest -k install_app --browser firefox -v -s
pytest -k remove_app --browser firefox -v -s
pytest -k start_app --browser firefox -v -s
pytest -k stop_app --browser firefox -v -s

pytest -k reboot_all --browser firefox -v -s
pytest -k disable_wifi --browser firefox -v -s
pytest -k enable_wifi --browser firefox -v -s
pytest -k clear_wifi --browser firefox -v -s

# --- Repeat Runs ---
pytest -k configure_android --browser firefox -v -s --count=5
pytest -k install_app --browser firefox -v -s --count=3
pytest -k reboot_all --browser firefox -v -s --count=3

# --- Test Groups ---
pytest tests/configuration/test_configuration.py --browser firefox -v -s
pytest tests/controls/test_android_controls.py --browser firefox -v -s
pytest tests/controls/test_device_controls.py --browser firefox -v -s
pytest tests/controls/ --browser firefox -v -s
```
