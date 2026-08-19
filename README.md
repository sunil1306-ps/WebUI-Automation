# 🚀 Interop WebUI Automation User Guide

Welcome to the **Interop WebUI Automation Suite**! 

This guide provides step-by-step instructions to set up dependencies, configure test suites, run tests via short-name commands, execute performance matrix runs (Throughput & Interoperability), and view visual reports with embedded PDF reports and execution logs.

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

The core automation is organized into **4 Main Test Categories**:

1. ⚙️ **Configuration Tests** (`tests/configuration/test_configuration.py`)
   - Applies Wi-Fi configuration (SSID, Security, Password) to specific OS types or all devices at once.
   - Test cases: `configure_android`, `configure_windows`, `configure_linux`, `configure_mac`, `configure_all`.

2. 🎮 **Controls Tests** (`tests/controls/`)
   - **Android Specific Controls** (`tests/controls/test_android_controls.py`):
     - Actions running exclusively on Android devices: `screen_mirror`, `install_app`, `remove_app`, `start_app`, `stop_app`.
   - **General Device Controls** (`tests/controls/test_device_controls.py`):
     - Actions applying across all OS types at once: `reboot_all`, `disable_wifi`, `enable_wifi`, `clear_wifi`.

3. 🚀 **Throughput Performance Tests** (`tests/throughput/test_throughput.py`)
   - Validates DUT throughput performance across **Per-Client Load** (e.g. 10 Mbps per client) and **Intended Load** (e.g. 1 Gbps offered load) scenarios.
   - Test cases: `test_throughput_android`, `test_throughput_windows`, `test_throughput_linux`, `test_throughput_mac`, `test_throughput_all`.
   - Parameterized matrix: Durations (`durations_minutes`), Protocols (`tcp, udp`), Directions (`dl, ul, bi`), and Rates.

4. 🔄 **Interoperability Performance Tests** (`tests/interop/test_interop.py`)
   - Validates DUT interoperability performance across real devices running different supported OS types.
   - Test cases: `test_interop_android`, `test_interop_windows`, `test_interop_linux`, `test_interop_mac`, `test_interop_all`.
   - All 6 P0 scenarios: TCP Download, TCP Upload, TCP Bidirectional, UDP Download, UDP Upload, UDP Bidirectional.

---

## 💡 Understanding Pytest Flags (`-k` vs `-m`)

| Flag | Stands For | Description & Usage | Example |
|---|---|---|---|
| **`-k`** | **Keyword** | Filters tests by matching **substring patterns** in test function names or file paths. Supports Boolean logic (`and`, `or`, `not`). | `pytest -k "per_client and android" --browser firefox -v -s`<br>`pytest -k "interop_android" --browser firefox -v -s` |
| **`-m`** | **Marker** | Filters tests by `@pytest.mark.<name>` decorators applied in Python code (`p0`, `throughput`, `per_client`, `intended`, `interop`, `controls`, `configuration`). | `pytest -m interop --browser firefox -v -s`<br>`pytest -m per_client --browser firefox -v -s` |

---

## ⚙️ Step 1: Configure Settings (`test_config.yaml`)

All test parameters are managed in **one central file**: `test_data/test_config.yaml`.  
Edit this file in any text editor before running tests.

```yaml
# 1. WebUI & Manager Settings
webui:
  base_url: "http://192.168.10.96:5454"    # WebUI Address

lanforge:
  ip: "192.168.10.96"                      # Manager IP
  realm: 25                                # Realm ID

# 2. Wi-Fi Configuration Test Inputs
configuration:
  upstream: "192.168.10.96"
  ssid: "Candela-WPA2-Test"                # Target Wi-Fi SSID
  security: "WPA2"                         # Security Type (WPA2, WPA3, Open)
  password: "lanforge_password_123"        # Wi-Fi Password

# 3. Throughput Test Matrix Inputs
throughput:
  durations_minutes: "1"                   # Test duration(s) in minutes
  traffic_types: "tcp, udp"               # tcp, udp
  directions: "dl, ul, bi"                # dl, ul, bi
  per_client_rates_mbps: "10"             # Rate for Per-Client load (e.g. 10 Mbps)
  intended_rates_mbps: "1000"             # Rate for Intended load (e.g. 1000 Mbps)
  results_source_dir: "/home/lanforge/local/interop-webGUI/results"
  reports_target_dir: "reports/results"

# 4. Interoperability Test Matrix Inputs
interop:
  durations_minutes: "1"                   # Test duration(s) in minutes
  traffic_types: "tcp, udp"               # tcp, udp
  directions: "dl, ul, bi"                # dl, ul, bi
  rates_mbps: "10"                         # Rate in Mbps
  results_source_dir: "/home/lanforge/local/interop-webGUI/results"
  reports_target_dir: "reports/results"

# 5. Execution Parameters
test_params:
  headless: false                          # false = visible browser, true = background
```

---

## 🎯 Step 2: Trigger Test Cases & Performance Suites

### A. Wi-Fi Configuration Tests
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

### B. Device Controls Tests
```bash
# Screen Mirror Android phones
pytest -k screen_mirror --browser firefox -v -s

# Install Interop App on Android
pytest -k install_app --browser firefox -v -s

# Remove / Uninstall Interop App from Android
pytest -k remove_app --browser firefox -v -s

# Start Interop App on Android
pytest -k start_app --browser firefox -v -s

# Stop Interop App on Android
pytest -k stop_app --browser firefox -v -s

# Reboot all devices at once
pytest -k reboot_all --browser firefox -v -s

# Disable / Enable / Clear Wi-Fi on all devices
pytest -k disable_wifi --browser firefox -v -s
pytest -k enable_wifi --browser firefox -v -s
pytest -k clear_wifi --browser firefox -v -s
```

### C. Throughput Performance Tests
```bash
# Run Android Throughput tests (Both Per-Client & Intended Load)
pytest -k throughput_android --browser firefox -v -s

# Run Android Throughput tests ONLY for Per-Client load (10 Mbps)
pytest -k "per_client and android" --browser firefox -v -s

# Run Android Throughput tests ONLY for Intended load (1000 Mbps)
pytest -k "intended and android" --browser firefox -v -s

# Run all Per-Client load Throughput tests (10 Mbps across all OS types)
pytest -k per_client --browser firefox -v -s

# Run all Intended load Throughput tests (1000 Mbps across all OS types)
pytest -k intended --browser firefox -v -s

# Run entire Throughput performance suite
pytest -m throughput --browser firefox -v -s
```

### D. Interoperability Performance Tests
```bash
# Run Android Interoperability tests
pytest -k interop_android --browser firefox -v -s

# Run Windows Interoperability tests
pytest -k interop_windows --browser firefox -v -s

# Run Linux Interoperability tests
pytest -k interop_linux --browser firefox -v -s

# Run Mac Interoperability tests
pytest -k interop_mac --browser firefox -v -s

# Run Interoperability tests across ALL devices simultaneously
pytest -k interop_all --browser firefox -v -s

# Run entire Interoperability performance suite (all 6 P0 scenarios)
pytest -m interop --browser firefox -v -s
```

---

## 🔁 Step 3: Run Repeat / Stability Tests (`pytest-repeat`)

To test system stability or run soak tests over multiple iterations, use `--count=N`:

```bash
# Repeat Android Wi-Fi Config 5 times
pytest -k configure_android --browser firefox -v -s --count=5

# Repeat Throughput Android tests 3 times
pytest -k "per_client and android" --browser firefox -v -s --count=3

# Repeat Interoperability All Devices tests 3 times
pytest -k interop_all --browser firefox -v -s --count=3
```

---

## 📊 Step 4: View Pass/Fail Reports & Preserved Artifacts

### 1. Visual HTML Test Report
After test execution, open the generated HTML report:
- File Location: **`reports/report.html`**
- Opening `report.html` in Chrome/Firefox displays:
  * **Pass / Fail status**, step durations, and execution logs.
  * Direct clickable link: **📄 PDF Report: Open throughput.pdf**
  * Expandable box: **📋 View Test Execution & WebUI Logs**

### 2. Preserved Results & PDF Reports Directory
Before test tab deletion, the suite automatically preserves WebUI result artifacts in:
* **`reports/results/<instance_name>/`**
* Contains the full test report directory and generated PDF report (`throughput.pdf` / `interop.pdf`).

### 3. Automatic Failure Screenshots
* If a test fails, Playwright automatically saves a full-page screenshot in **`screenshots/`**.
* Screenshot links are directly attached inside `reports/report.html` for instant troubleshooting.

---

## 📑 Quick Execution Cheatsheet

```bash
# --- Install Setup ---
pip install -r requirements.txt
playwright install firefox

# --- Single Test Cases ---
pytest -k configure_android --browser firefox -v -s
pytest -k install_app --browser firefox -v -s
pytest -k reboot_all --browser firefox -v -s

# --- Throughput Performance ---
pytest -k "per_client and android" --browser firefox -v -s
pytest -k "intended and android" --browser firefox -v -s
pytest -m throughput --browser firefox -v -s

# --- Interoperability Performance ---
pytest -k interop_android --browser firefox -v -s
pytest -k interop_all --browser firefox -v -s
pytest -m interop --browser firefox -v -s
```
