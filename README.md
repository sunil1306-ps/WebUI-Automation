# 🚀 Interop WebUI Automation Suite — Comprehensive User & Execution Guide

Welcome to the **Interop WebUI Automation Framework**!

This framework provides an end-to-end, hands-free automation solution for testing LANforge WebUI performance, device controls, Wi-Fi security provisioning, and multi-OS interoperability across **Android**, **Windows**, **Mac**, and **Linux** real devices.

---

## 📋 Table of Contents
1. [📦 Prerequisites & Allure CLI Installation Guide](#-prerequisites--allure-cli-installation-guide)
2. [⚙️ Central Configuration Breakdown (`test_config.yaml`)](#️-central-configuration-breakdown-test_configyaml)
   - [1. WebUI & Infrastructure Configuration](#1-webui--infrastructure-configuration)v
   - [2. Setup & Clustering Verification Configuration](#2-setup--clustering-verification-configuration)
   - [3. Device Upgrade Configuration](#3-device-upgrade-configuration)
   - [4. Wi-Fi Security Configuration](#4-wi-fi-security-configuration)
   - [5. Android Specific Controls Configuration](#5-android-specific-controls-configuration)
   - [6. General Device Controls Configuration](#6-general-device-controls-configuration)
   - [7. Device Filter Configuration](#7-device-filter-configuration)
   - [8. Diagnostic Logs Configuration](#8-diagnostic-logs-configuration)
   - [9. Throughput Performance Configuration](#9-throughput-performance-configuration)
   - [10. Interoperability Performance Configuration](#10-interoperability-performance-configuration)
   - [11. Real Browser Performance Configuration](#11-real-browser-performance-configuration)
   - [12. Video Streaming Performance Configuration](#12-video-streaming-performance-configuration)
   - [13. Quality of Service (QoS) Performance Configuration](#13-quality-of-service-qos-performance-configuration)
   - [14. Ping Latency Configuration](#14-ping-latency-configuration)
   - [15. Mixed Traffic Performance Configuration](#15-mixed-traffic-performance-configuration)
   - [16. Port Reset Performance Configuration](#16-port-reset-performance-configuration)
3. [🚀 Single-Command Test Suite Runner (Sanity, Regression & Custom Suites)](#-single-command-test-suite-runner-sanity-regression--custom-suites)
   - [1. Running Pre-Configured Test Suites](#1-running-pre-configured-test-suites)
   - [2. Auto-Opening Interactive Allure Reports](#2-auto-opening-interactive-allure-reports)
   - [3. Re-Opening Reports Anytime (`open_report.py`)](#3-re-opening-reports-anytime-open_reportpy)
   - [4. How to Add a New Test Entry to an Existing Suite](#4-how-to-add-a-new-test-entry-to-an-existing-suite)
   - [5. How to Create a Brand New Custom Test Suite](#5-how-to-create-a-brand-new-custom-test-suite)
4. [💻 Comprehensive Test Execution Commands (Module-by-Module)](#-comprehensive-test-execution-commands-module-by-module)
5. [🎯 Pytest Markers & Keyword Filtering Guide](#-pytest-markers--keyword-filtering-guide)
6. [🔄 Iterative & Repeated Test Execution Guide](#-iterative--repeated-test-execution-guide)
7. [📊 Dedicated Allure Report Guide (Run, Generate, Serve, Save & View Later)](#-dedicated-allure-report-guide-run-generate-serve-save--view-later)

---

## 📦 Prerequisites & Allure CLI Installation Guide

### 1. Install Python & Virtual Environment
Ensure **Python 3.9+** is installed on your system.

```bash
# Create a python virtual environment (recommended)
python -m venv venv

# Activate on Linux/macOS:
source venv/bin/activate

# Activate on Windows (PowerShell):
.\venv\Scripts\Activate.ps1
```

### 2. Install Framework Python Dependencies
Install all required libraries specified in `requirements.txt`:

```bash
pip install -r requirements.txt
```

### 3. Install Playwright Firefox Browser Driver
Install the Firefox browser binary required for Playwright:

```bash
playwright install firefox
```

> [!IMPORTANT]
> **Why Firefox?** Screen mirroring streams use unencrypted WebSockets (`ws://`). Chromium blocks these due to strict cross-origin/mixed-content security policies, whereas Firefox permits the stream buffers to load inside our dynamically converted `<iframe>` elements. Always run tests with `--browser firefox`.

---

### 📊 Allure Command-Line Interface (CLI) Installation

To compile and view interactive Allure HTML reports, you must install the **Allure CLI** tool on your system.

#### 🪟 Windows Installation
- **Option A (Scoop - Recommended)**:
  ```powershell
  scoop install allure
  ```
- **Option B (Chocolatey)**:
  ```powershell
  choco install allure
  ```
- **Option C (Manual Zip Download)**:
  1. Download the latest `allure-N.N.N.zip` release from [Allure GitHub Releases](https://github.com/allure-framework/allure2/releases).
  2. Extract to `C:\Program Files\allure`.
  3. Add `C:\Program Files\allure\bin` to your System Environment Path variable.

#### 🐧 Fedora Linux Installation
- **Option A (DNF Copr Repository - Recommended)**:
  ```bash
  sudo dnf copr enable qameta/allure
  sudo dnf install allure
  ```
- **Option B (DNF Package Manager & Manual Tarball)**:
  ```bash
  sudo dnf install wget tar java-17-openjdk -y
  wget https://github.com/allure-framework/allure2/releases/download/2.30.0/allure-2.30.0.tgz
  sudo tar -zxvf allure-2.30.0.tgz -C /opt/
  sudo ln -s /opt/allure-2.30.0/bin/allure /usr/bin/allure
  ```

#### 🍎 macOS Installation
- **Homebrew**:
  ```bash
  brew install allure
  ```

Verify Allure CLI installation:
```bash
allure --version
```

---

## ⚙️ Central Configuration Breakdown (`test_config.yaml`)

All test parameters are centrally managed in `test_data/test_config.yaml`. Below is the complete section-by-section breakdown of every configuration block.

---

### 1. WebUI & Infrastructure Configuration

```yaml
webui:
  base_url: "http://192.168.10.68:5454"      # Interop WebUI URL
  username: "tester@lanforge.com"           # WebUI Username
  password: "lanforge"                      # WebUI Password

lanforge:
  ip: "192.168.10.68"                       # Manager IP address
  port: "4001"                              # Manager CLI Port
  realm: 25                                 # Target Realm ID
```

- **`webui.base_url`** *(EDITABLE)*: The HTTP URL of the target LANforge Interop WebUI server. Change the IP and Port (`5454`) to match your testbed server.
- **`webui.username` & `webui.password`** *(EDITABLE)*: WebUI login authentication credentials.
- **`lanforge.ip`** *(EDITABLE)*: LANforge Manager IP address used for live backend JSON API polling (`/cx/all`, `/layer4/`, `/generic/`).
- **`lanforge.port`** *(DO NOT EDIT)*: LANforge Manager CLI Port (default `4001`).
- **`lanforge.realm`** *(EDITABLE)*: Target Realm ID (default `25`).

---

### 2. Setup & Clustering Verification Configuration

```yaml
setup_installation:
  verify_clustered: true                     # Dynamically check for clustered devices in WebUI table
```

- **`verify_clustered`** *(EDITABLE)*: Set to `true` to verify that multi-resource clustered devices appear in the WebUI table; set to `false` for standalone setups.

---

### 3. Device Upgrade Configuration

```yaml
upgrade:
  windows_target_version: "5.5.3"            # Target version for Windows upgrade
  linux_target_version: "5.5.3"              # Target version for Linux upgrade
  mac_target_version: "5.5.3"                # Target version for Mac upgrade
  windows_resource: "3"                      # Windows device resource ID
  linux_resource: "2"                        # Linux device resource ID
  mac_resource: "4"                          # Mac device resource ID
```

- **`*_target_version`** *(EDITABLE)*: Target software release version string to provision during upgrade tests.
- **`*_resource`** *(EDITABLE)*: LANforge resource ID corresponding to each desktop operating system.

---

### 4. Wi-Fi Security Configuration

```yaml
configuration:
  upstream: "192.168.0.51"                  # Upstream interface IP/Name
  target_os: "Android, Windows, Linux, Mac, All Devices"
  iterations: 1                             # Test loop iterations
  inter_iteration_delay_sec: 10             # Delay between iterations
  post_config_connection_wait_sec: 90       # Post-provisioning wait time in seconds
  security_profiles:
    Open:
      ssid: "tplink"
      security: "Open"
      password: ""
    WPA2:
      ssid: "tplink"
      security: "WPA2"
      password: "123456789"
    WPA3:
      ssid: "tplink"
      security: "WPA3"
      password: "123456789"
    WPA2_WPA3:
      ssid: "tplink"
      security: "WPA2/WPA3"
      password: "123456789"
```

- **`upstream`** *(EDITABLE)*: Upstream interface IP or port name selected in the Configure Wi-Fi modal.
- **`post_config_connection_wait_sec`** *(EDITABLE)*: Time allowed (in seconds) for clients to connect and obtain an IPv4 address before connectivity validation (default `90s`).
- **`security_profiles`** *(EDITABLE)*: Map of security profiles (`Open`, `WPA`, `WPA2`, `WPA3`, `WPA2/WPA3`). Edit `ssid` and `password` for your test AP.

---

### 5. Android Specific Controls Configuration

```yaml
android_controls:
  target_os: "Android"
  app_version: "5.5.3"                       # App version string for Install App test
  package_name: "com.candela.wecan"          # Package name for verification
  screen_mirror_timeout_sec: 20              # Timeout waiting for screen mirror frame
```

- **`app_version`** *(EDITABLE)*: Version string typed into the Install App modal.
- **`package_name`** *(EDITABLE)*: Android package name checked via `adb shell pm list packages`.
- **`screen_mirror_timeout_sec`** *(EDITABLE)*: Max time to wait for screen mirror WebSockets stream buffer.

---

### 6. General Device Controls Configuration

```yaml
device_controls:
  target_os: "All Devices"                   # Android, Windows, Linux, Mac, All Devices
  action_timeout_sec: 30                     # Timeout for controls execution
  post_action_stabilization_sec: 10          # Wait time after action trigger
```

- **`target_os`** *(EDITABLE)*: Default OS filter applied during controls tests.
- **`action_timeout_sec`** *(EDITABLE)*: Timeout in seconds for trigger button visibility.
- **`post_action_stabilization_sec`** *(EDITABLE)*: Stabilization pause after triggering reboot or Wi-Fi state change.

---

### 7. Device Filter Configuration

```yaml
filters:
  target_os: "Android"                       # OS filter target
  target_ssid: "NETGEAR_wpa2"                # SSID filter target
  target_connectivity: "Connected"           # Connected / Disconnected
  target_app_state: "Running"                # Running / Stopped
```

- **`target_os` & `target_ssid`** *(EDITABLE)*: Expected values used to test dashboard search and filter controls.

---

### 8. Diagnostic Logs Configuration

```yaml
logs:
  target_device_resource: "1.1"              # Resource ID for device specific logs
  android_resource: "1.10"                   # Android device resource ID
  max_log_lines: 100                        # Log snippet retrieval limit
```

- **`target_device_resource`** *(EDITABLE)*: Resource ID targeted for log retrieval verification.

---

### 9. Throughput Performance Configuration

```yaml
throughput:
  durations_minutes: "1"                     # Test duration(s) in minutes (e.g. "1" or "1, 5")
  traffic_types: "tcp, udp"                 # Protocols: tcp, udp
  directions: "dl, ul, bi"                  # Directions: dl (download), ul (upload), bi (bidirectional)
  per_client_rates_mbps: "10"               # Rate(s) for Per-Client load scenario (e.g. 10 Mbps)
  intended_rates_mbps: "1000"               # Rate(s) for Intended load scenario (e.g. 1000 Mbps / 1 Gbps)
  packet_size_bytes: 1500                    # Packet payload size in bytes
  results_source_dir: "/home/lanforge/local/interop-webGUI/results"   # WebUI generated results directory
  reports_target_dir: "reports/results"                               # Project target directory to preserve results
```

- **`durations_minutes`** *(EDITABLE)*: Test duration in minutes (e.g., `"1"` or `"5"`).
- **`per_client_rates_mbps`** *(EDITABLE)*: Offered traffic rate per client device in Mbps (e.g., `"10"`).
- **`intended_rates_mbps`** *(EDITABLE)*: Total aggregate load rate offered in Mbps (e.g., `"1000"` for 1 Gbps).
- **`results_source_dir`** *(DO NOT EDIT)*: Absolute path where LANforge WebUI writes raw test instance report folders.
- **`reports_target_dir`** *(DO NOT EDIT)*: Local directory where framework preserves PDFs and logs.

---

### 10. Interoperability Performance Configuration

```yaml
interop:
  durations_minutes: "1"                     # Test duration(s) in minutes
  traffic_types: "tcp, udp"                 # tcp, udp
  directions: "dl, ul, bi"                  # dl, ul, bi
  rates_mbps: "10"                           # Rate in Mbps per client
  packet_size_bytes: 1500                    # Packet payload size in bytes
  results_source_dir: "/home/lanforge/local/interop-webGUI/results"
  reports_target_dir: "reports/results"
```

- **`rates_mbps`** *(EDITABLE)*: Fixed transmission rate per client cross-connect during Interop tests.

---

### 11. Real Browser Performance Configuration

```yaml
real_browser:
  target_url: "https://www.google.com"      # Target URL accessed by real browser
  durations_minutes: "1"                     # Test duration(s) in minutes
  request_counts: "1"                       # Webpage load request count
  expected_pass_fail_value: 1               # EPFV threshold
  results_source_dir: "/home/lanforge/local/interop-webGUI/results"
  reports_target_dir: "reports/results"
```

- **`target_url`** *(EDITABLE)*: Public or local HTTP/HTTPS website URL accessed by client real browsers.
- **`request_counts`** *(EDITABLE)*: Number of webpage fetch requests initiated per iteration.

---

### 12. Video Streaming Performance Configuration

```yaml
video_streaming:
  media_sources: "dash, progressive, hls"                 # Selected media source types
  durations_minutes: "1"                                   # Test duration(s) in minutes
  media_qualities: "1080p"                                 # Resolution: 4k, 1080p, 720p, 360p
  dash_url: "https://dash.akamaized.net/akamai/bbb_30fps/bbb_30fps.mpd"
  progressive_url: "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/BigBuckBunny.mp4"
  hls_url: "https://test-streams.mux.dev/x36xhzz/x36xhzz.m3u8"
  results_source_dir: "/home/lanforge/local/interop-webGUI/results"
  reports_target_dir: "reports/results"
```

- **`media_sources`** *(EDITABLE)*: Streaming protocols to execute (`dash`, `progressive`, `hls`).
- **`media_qualities`** *(EDITABLE)*: Target video resolution (`1080p`, `720p`, `4k`).
- **`*_url`** *(EDITABLE)*: Direct HTTP URLs for DASH MPD manifest, Progressive MP4 video, and HLS M3U8 master playlist.

---

### 13. Quality of Service (QoS) Performance Configuration

```yaml
qos:
  durations_minutes: "1"                     # Test duration(s) in minutes
  traffic_types: "tcp, udp"                 # tcp, udp
  directions: "dl, ul, bi"                  # dl, ul, bi
  rates_mbps: "10"                           # Rate in Mbps per ToS
  tos_values: "VO, VI, BE, BK"              # Voice, Video, Best Effort, Background
  results_source_dir: "/home/lanforge/local/interop-webGUI/results"
  reports_target_dir: "reports/results"
```

- **`tos_values`** *(EDITABLE)*: Traffic ToS classification categories evaluated (`VO`=Voice, `VI`=Video, `BE`=Best Effort, `BK`=Background).

---

### 14. Ping Latency Configuration

```yaml
ping:
  target_types: "port, custom"               # port (upstream dropdown) or custom (DNS/IP input)
  durations_minutes: "1"                     # Test duration(s) in minutes
  packet_delay_seconds: 1                    # Delay between ICMP echo requests in seconds
  port_target_ip: "192.168.10.68"           # Upstream IP selected when target_type is 'port'
  custom_target: "www.google.com"           # IP address or DNS hostname filled when target_type is 'custom'
  results_source_dir: "/home/lanforge/local/interop-webGUI/results"
  reports_target_dir: "reports/results"
```

- **`target_types`** *(EDITABLE)*: Ping target mode (`port` uses upstream interface IP dropdown; `custom` uses hostname/IP text input).
- **`packet_delay_seconds`** *(EDITABLE)*: Delay interval in seconds between ICMP ping requests (default `1s`).

---

### 15. Mixed Traffic Performance Configuration

```yaml
mixed_traffic:
  execution_types: "series, parallel"        # Series (sequential) or Parallel (concurrent)
  tests_to_select: "ping, qos, ftp, http, multicast" # Selected sub-tests
  parallel_duration_minutes: "1"             # Duration for parallel execution
  
  # Sub-test Parameters
  ping_target: "192.168.10.68"
  ping_interval_seconds: 1
  qos_tos: "VO, VI, BE, BK"
  qos_traffic_type: "tcp"
  qos_direction: "dl"
  qos_rate_mbps: 10
  ftp_file_size_mb: 100
  http_file_size_mb: 50
  multicast_tos: "VI"
  multicast_rate_mbps: 10
  results_source_dir: "/home/lanforge/local/interop-webGUI/results"
  reports_target_dir: "reports/results"
```

- **`execution_types`** *(EDITABLE)*: `series` runs sub-tests one after another; `parallel` executes all 5 sub-tests simultaneously.
- **`tests_to_select`** *(EDITABLE)*: Sub-tests included in mixed traffic run (`ping, qos, ftp, http, multicast`).

---

### 16. Port Reset Performance Configuration

```yaml
port_reset:
  dut_name: "AP"                             # DUT name placeholder
  reset_counts: "5"                          # Number of port resets
  reset_intervals_seconds: "10"              # Interval between resets in seconds
  android_releases: "11, 12, 13, 14, 15, 16" # Target Android SDK versions to check
  ssid: ""                                   # Optional override SSID
  security: ""                               # Optional override security
  password: ""                               # Optional override password
```

- **`reset_counts`** *(EDITABLE)*: Number of consecutive interface reset cycles to trigger (e.g. `"5"`).
- **`reset_intervals_seconds`** *(EDITABLE)*: Delay interval between resets in seconds (e.g. `"10"`).

---

## 🚀 Single-Command Test Suite Runner (Sanity, Regression & Custom Suites)

The framework includes a high-level, single-command runner script (`run_tests.py`) that reads pre-configured test suite bundles from **`test_suites.yaml`**. 

This eliminates the need to remember complex `-k` or `-m` Pytest flags and guarantees that **only the exact test cases and parameter combinations specified in your QA CSV sheets are executed**.

---

### 1. Running Pre-Configured Test Suites

Run entire suites with a single, simple command:

```bash
# 1. Run the P0 Sanity Core Suite (Matches QA Automation Sheet2 CSV):
python run_tests.py --suite sanity

# 2. Run the Full P0 Regression Suite (Matches QA Automation Regression CSV):
python run_tests.py --suite regression

# 3. Pass custom browser option (default: firefox):
python run_tests.py --suite sanity --browser firefox
```

---

### 2. Auto-Opening Interactive Allure Reports

When `run_tests.py` completes execution, it **automatically launches the interactive Allure Dashboard** directly in your default web browser!

- Automatically compiles raw test data into the Allure report format.
- Spins up an internal local server to avoid browser CORS/fetch security errors (`file://` restriction).
- *(Optional)* To disable automatic browser opening after long runs, pass `--no-serve`:
  ```bash
  python run_tests.py --suite regression --no-serve
  ```

---

### 3. Re-Opening Reports Anytime (`open_report.py`)

If you want to re-open the interactive Allure Report at any time later without re-running the test suite, run:

```bash
python open_report.py
```

This immediately opens the interactive Allure Dashboard in your web browser.

---

### 4. How to Add a New Test Entry to an Existing Suite

To add a new test case or specific parameter combination to `sanity` or `regression`, open `test_suites.yaml` and add an entry under the `tests:` array for that suite:

#### Example A: Adding a simple test without specific parameters
```yaml
sanity:
  description: "P0 Sanity Core Suite"
  browser: "firefox"
  tests:
    # Add your new test function node_id:
    - node_id: "tests/controls/test_controls.py::TestControls::test_CT_06_reboot_all_devices"
```

#### Example B: Adding a test case with a specific parameter variation
```yaml
regression:
  description: "Full P0 Regression Suite"
  browser: "firefox"
  tests:
    # Add a throughput test entry targeting a specific parameter combination label:
    - node_id: "tests/throughput/test_throughput.py::TestThroughputPerClient::test_throughput_all_devices"
      params: { traffic_type: "tcp", direction: "dl", load: "10", label: "TCP_DL_10Mbps" }
```

#### Example C: Repeating a specific test case multiple times directly in `test_suites.yaml`
```yaml
sanity:
  description: "P0 Sanity Core Suite"
  browser: "firefox"
  tests:
    # Run WPA2 Wi-Fi Configuration 3 consecutive times:
    - node_id: "tests/configuration/test_configuration.py::TestConfiguration::test_configure_all_devices"
      params: { security: "WPA2", label: "WPA2" }
      repeat: 3
```

> [!TIP]
> **Global Repeat via CLI**: You can also repeat ALL test cases in a suite $N$ times by passing `--repeat N` to `run_tests.py`:
> ```bash
> python run_tests.py --suite sanity --repeat 3
> ```

---

### 5. How to Create a Brand New Custom Test Suite

You can easily define your own custom test suite bundles (e.g. `smoke`, `overnight`, `interop_only`) in `test_suites.yaml`:

1. Open `test_suites.yaml`.
2. Add a new top-level suite block:

```yaml
smoke:
  description: "Quick 2-minute Smoke Test Suite"
  browser: "firefox"
  tests:
    - node_id: "tests/configuration/test_configuration.py::TestConfiguration::test_configure_all_devices"
      params: { security: "WPA2", label: "WPA2" }
    - node_id: "tests/ping/test_ping.py::TestPing::test_ping_all_devices"

overnight:
  description: "Long-Duration Stability Suite"
  browser: "firefox"
  tests:
    - node_id: "tests/mixed_traffic/test_mixed_traffic.py::TestMixedTraffic::test_mixed_traffic_all_devices"
    - node_id: "tests/throughput/test_throughput.py::TestThroughputIntended::test_throughput_all_devices"
      params: { traffic_type: "tcp", direction: "dl", load: "1000", label: "TCP_DL_1000Mbps" }
```

3. Run your new custom suite with `run_tests.py`:

```bash
python run_tests.py --suite smoke
python run_tests.py --suite overnight
```

---

## 💻 Comprehensive Test Execution Commands (Module-by-Module)

> [!IMPORTANT]
> **Saving Execution Results for Allure Reporting**:
> To capture and save raw execution data for Allure report generation, **always append `--alluredir=allure-results`** to any `pytest` command below!
>
> **Example**:
> ```bash
> pytest tests/throughput/test_throughput.py -k "throughput_all_devices" --alluredir=allure-results --browser firefox -v -s
> ```
> This automatically writes all Markdown validation matrices, attached PDF reports, screenshots, and logs into `allure-results/`.

> [!TIP]
> Always include `--browser firefox -v -s` in your pytest CLI execution commands.

---

### 1. Throughput Performance Tests
**File**: `tests/throughput/test_throughput.py`

```bash
# --- Android Devices ---
pytest tests/throughput/test_throughput.py -k "throughput_android" --browser firefox -v -s

# --- Windows Devices ---
pytest tests/throughput/test_throughput.py -k "throughput_windows" --browser firefox -v -s

# --- Mac Devices ---
pytest tests/throughput/test_throughput.py -k "throughput_mac" --browser firefox -v -s

# --- Linux Devices ---
pytest tests/throughput/test_throughput.py -k "throughput_linux" --browser firefox -v -s

# --- All Devices (Multi-Device Simultaneous) ---
pytest tests/throughput/test_throughput.py -k "throughput_all_devices" --browser firefox -v -s

# --- Specific Sub-Test Variation (e.g. TCP Download 1000Mbps) ---
pytest tests/throughput/test_throughput.py -k "TCP_DL_1000Mbps" --browser firefox -v -s

# --- Run Entire Throughput Suite via Marker ---
pytest -m throughput --browser firefox -v -s
```

---

### 2. Quality of Service (QoS) Performance Tests
**File**: `tests/qos/test_qos.py`

```bash
# --- Android Devices ---
pytest tests/qos/test_qos.py -k "qos_android" --browser firefox -v -s

# --- Windows Devices ---
pytest tests/qos/test_qos.py -k "qos_windows" --browser firefox -v -s

# --- Mac Devices ---
pytest tests/qos/test_qos.py -k "qos_mac" --browser firefox -v -s

# --- Linux Devices ---
pytest tests/qos/test_qos.py -k "qos_linux" --browser firefox -v -s

# --- All Devices ---
pytest tests/qos/test_qos.py -k "qos_all_devices" --browser firefox -v -s

# --- Specific Sub-Test Variation (e.g. UDP Bidirectional 10Mbps) ---
pytest tests/qos/test_qos.py -k "UDP_BI_10Mbps" --browser firefox -v -s

# --- Run Entire QoS Suite via Marker ---
pytest -m qos --browser firefox -v -s
```

---

### 3. Ping Latency & Packet Delivery Tests
**File**: `tests/ping/test_ping.py`

```bash
# --- Android Devices ---
pytest tests/ping/test_ping.py -k "ping_android" --browser firefox -v -s

# --- Windows Devices ---
pytest tests/ping/test_ping.py -k "ping_windows" --browser firefox -v -s

# --- Mac Devices ---
pytest tests/ping/test_ping.py -k "ping_mac" --browser firefox -v -s

# --- Linux Devices ---
pytest tests/ping/test_ping.py -k "ping_linux" --browser firefox -v -s

# --- All Devices ---
pytest tests/ping/test_ping.py -k "ping_all_devices" --browser firefox -v -s

# --- Specific Variation (e.g. Custom Target Hostname) ---
pytest tests/ping/test_ping.py -k "Ping_CUSTOM" --browser firefox -v -s

# --- Run Entire Ping Suite via Marker ---
pytest -m ping --browser firefox -v -s
```

---

### 4. Interoperability Performance Tests
**File**: `tests/interop/test_interop.py`

```bash
# --- Android Devices ---
pytest tests/interop/test_interop.py -k "interoperability_android" --browser firefox -v -s

# --- Windows Devices ---
pytest tests/interop/test_interop.py -k "interoperability_windows" --browser firefox -v -s

# --- Mac Devices ---
pytest tests/interop/test_interop.py -k "interoperability_mac" --browser firefox -v -s

# --- Linux Devices ---
pytest tests/interop/test_interop.py -k "interoperability_linux" --browser firefox -v -s

# --- All Devices ---
pytest tests/interop/test_interop.py -k "interoperability_all_devices" --browser firefox -v -s

# --- Specific Variation (e.g. TCP Upload 10Mbps) ---
pytest tests/interop/test_interop.py -k "TCP_UL_10Mbps" --browser firefox -v -s

# --- Run Entire Interoperability Suite via Marker ---
pytest -m interop --browser firefox -v -s
```

---

### 5. Video Streaming Performance Tests
**File**: `tests/video_streaming/test_video_streaming.py`

```bash
# --- Android Devices ---
pytest tests/video_streaming/test_video_streaming.py -k "video_streaming_android" --browser firefox -v -s

# --- Windows Devices ---
pytest tests/video_streaming/test_video_streaming.py -k "video_streaming_windows" --browser firefox -v -s

# --- Mac Devices ---
pytest tests/video_streaming/test_video_streaming.py -k "video_streaming_mac" --browser firefox -v -s

# --- Linux Devices ---
pytest tests/video_streaming/test_video_streaming.py -k "video_streaming_linux" --browser firefox -v -s

# --- All Devices ---
pytest tests/video_streaming/test_video_streaming.py -k "video_streaming_all_devices" --browser firefox -v -s

# --- Specific Stream Protocol Variation (e.g. DASH 1080P) ---
pytest tests/video_streaming/test_video_streaming.py -k "DASH_1080P" --browser firefox -v -s

# --- Run Entire Video Streaming Suite via Marker ---
pytest -m video_streaming --browser firefox -v -s
```

---

### 6. Real Browser Performance Tests
**File**: `tests/real_browser/test_real_browser.py`

```bash
# --- Android Devices ---
pytest tests/real_browser/test_real_browser.py -k "real_browser_android" --browser firefox -v -s

# --- Windows Devices ---
pytest tests/real_browser/test_real_browser.py -k "real_browser_windows" --browser firefox -v -s

# --- Mac Devices ---
pytest tests/real_browser/test_real_browser.py -k "real_browser_mac" --browser firefox -v -s

# --- Linux Devices ---
pytest tests/real_browser/test_real_browser.py -k "real_browser_linux" --browser firefox -v -s

# --- All Devices ---
pytest tests/real_browser/test_real_browser.py -k "real_browser_all_devices" --browser firefox -v -s

# --- Run Entire Real Browser Suite via Marker ---
pytest -m real_browser --browser firefox -v -s
```

---

### 7. Mixed Traffic Performance Tests
**File**: `tests/mixed_traffic/test_mixed_traffic.py`

```bash
# --- Android Devices (Series) ---
pytest tests/mixed_traffic/test_mixed_traffic.py -k "mixed_traffic_android and Mixed_SERIES" --browser firefox -v -s

# --- All Devices (Series Execution Mode) ---
pytest tests/mixed_traffic/test_mixed_traffic.py -k "mixed_traffic_all_devices and Mixed_SERIES" --browser firefox -v -s

# --- All Devices (Parallel Concurrent Mode) ---
pytest tests/mixed_traffic/test_mixed_traffic.py -k "mixed_traffic_all_devices and Mixed_PARALLEL" --browser firefox -v -s

# --- Run Entire Mixed Traffic Suite via Marker ---
pytest -m mixed_traffic --browser firefox -v -s
```

---

### 8. Port Reset Performance Tests
**File**: `tests/port_reset/test_port_reset.py`

```bash
# --- Android Devices ---
pytest tests/port_reset/test_port_reset.py -k "port_reset_android" --browser firefox -v -s

# --- Windows Devices ---
pytest tests/port_reset/test_port_reset.py -k "port_reset_windows" --browser firefox -v -s

# --- Mac Devices ---
pytest tests/port_reset/test_port_reset.py -k "port_reset_mac" --browser firefox -v -s

# --- Linux Devices ---
pytest tests/port_reset/test_port_reset.py -k "port_reset_linux" --browser firefox -v -s

# --- All Devices ---
pytest tests/port_reset/test_port_reset.py -k "port_reset_all_devices" --browser firefox -v -s

# --- Run Entire Port Reset Suite via Marker ---
pytest -m port_reset --browser firefox -v -s
```

---

### 9. Device Controls & Actions Tests
**Files**: `tests/controls/test_controls.py`, `test_android_controls.py`, `test_device_controls.py`

```bash
# --- Device Connectivity Verification (3/3 Connected Check) ---
pytest tests/controls/test_controls.py -k "test_CT_00_device_connectivity_all_devices" --browser firefox -v -s

# --- Android Screen Mirroring ---
pytest tests/controls/test_android_controls.py -k "test_screen_mirror" --browser firefox -v -s

# --- Android App Install / Uninstall / Start / Stop ---
pytest tests/controls/test_android_controls.py -k "test_install_app" --browser firefox -v -s
pytest tests/controls/test_android_controls.py -k "test_remove_app" --browser firefox -v -s
pytest tests/controls/test_android_controls.py -k "test_start_app" --browser firefox -v -s
pytest tests/controls/test_android_controls.py -k "test_stop_app" --browser firefox -v -s

# --- General Device Controls Across All OS Types (Reboot / Wi-Fi Enable / Disable / Clear) ---
pytest tests/controls/test_device_controls.py -k "test_reboot_all_devices" --browser firefox -v -s
pytest tests/controls/test_device_controls.py -k "test_disable_wifi" --browser firefox -v -s
pytest tests/controls/test_device_controls.py -k "test_enable_wifi" --browser firefox -v -s
pytest tests/controls/test_device_controls.py -k "test_clear_wifi" --browser firefox -v -s

# --- Run Entire Controls Suite via Marker ---
pytest -m controls --browser firefox -v -s
```

---

### 10. Wi-Fi Security Configuration Tests
**File**: `tests/configuration/test_configuration.py`

```bash
# --- Configure Android Devices (Across All Security Profiles: Open, WPA2, WPA3, OWE) ---
pytest tests/configuration/test_configuration.py -k "test_configure_android" --browser firefox -v -s

# --- Configure Windows Devices ---
pytest tests/configuration/test_configuration.py -k "test_configure_windows" --browser firefox -v -s

# --- Configure Mac Devices ---
pytest tests/configuration/test_configuration.py -k "test_configure_mac" --browser firefox -v -s

# --- Configure Linux Devices ---
pytest tests/configuration/test_configuration.py -k "test_configure_linux" --browser firefox -v -s

# --- Configure All Devices Simultaneously ---
pytest tests/configuration/test_configuration.py -k "test_configure_all_devices" --browser firefox -v -s

# --- Run Entire Configuration Suite via Marker ---
pytest -m configuration --browser firefox -v -s
```

---


## 🎯 Pytest Markers & Keyword Filtering Guide

### 1. Using Pytest Markers (`-m`)
Markers allow you to execute targeted sub-suites cleanly.

| Marker Name | Target Test Suite |
| :--- | :--- |
| `-m throughput` | Runs all Throughput performance tests |
| `-m qos` | Runs all QoS performance tests |
| `-m ping` | Runs all Ping latency tests |
| `-m interop` | Runs all Interoperability performance tests |
| `-m video_streaming` | Runs all Video Streaming performance tests |
| `-m real_browser` | Runs all Real Browser performance tests |
| `-m mixed_traffic` | Runs all Mixed Traffic performance tests |
| `-m port_reset` | Runs all Port Reset performance tests |
| `-m controls` | Runs all Device Control & Screen Mirror tests |
| `-m configuration` | Runs all Wi-Fi Security Configuration tests |
| `-m p0` | Runs all Critical Priority 0 sanity test cases |
| `-m p1` | Runs all Priority 1 regression test cases |

**Examples**:
```bash
# Run only P0 critical sanity tests across all modules
pytest -m p0 --browser firefox -v -s

# Run P0 tests strictly within Throughput module
pytest -m "p0 and throughput" --browser firefox -v -s

# Exclude P1 regression tests
pytest -m "not p1" --browser firefox -v -s
```

---

### 2. Using Keyword Filtering (`-k`)
The `-k` flag matches substring patterns in test function names, parameters, and labels.

**Examples**:
```bash
# Run all tests matching 'android'
pytest -k "android" --browser firefox -v -s

# Run all tests matching 'firefox', '10Mbps', but excluding 'bi'
pytest -k "firefox and 10Mbps and not bi" --browser firefox -v -s

# Run a specific parameterized variation
pytest -k "1m_TCP_DL_1000Mbps" --browser firefox -v -s
```

---

### 3. Running Custom Groups / Choices of Testcases
You can group and combine multiple test files or directories in a single command line:

```bash
# Run Throughput and QoS test suites together
pytest tests/throughput/ tests/qos/ --browser firefox -v -s

# Run all 'all_devices' testcases across Performance modules
pytest -k "all_devices" --browser firefox -v -s
```

---

## 🔄 Iterative & Repeated Test Execution Guide

To test stability or reproduce transient behavior, you can run test cases iteratively using the `pytest-repeat` plugin (pre-installed in `requirements.txt`).

### 1. Repeat an Individual Test $N$ Times
Use the `--count=N` flag:

```bash
# Run Screen Mirror test 5 times consecutively
pytest tests/controls/test_android_controls.py -k "test_screen_mirror" --count=5 -s

# Run TCP Download Throughput test 3 times
pytest tests/throughput/test_throughput.py -k "TCP_DL_10Mbps" --count=3 -s
```

### 2. Controlling Repeat Scope
Use `--repeat-scope` to determine how fixture setup/teardown is handled across iterations:
- `--repeat-scope=function` *(Default)*: Re-executes fixture setup (e.g. fresh browser context) on every iteration.
- `--repeat-scope=session`: Keeps single browser session open across all repeated iterations.

```bash
pytest tests/controls/test_device_controls.py -k "test_reboot_all_devices" --count=3 --repeat-scope=function -s
```

---

## 📊 Dedicated Allure Report Guide (Run, Generate, Serve, Save & View Later)

Allure provides interactive visual reports with embedded **Markdown Validation Matrix tables**, **PDF Reports**, **Screenshots**, and **Complete Execution Logs**.

---

### 1. How to Run Tests and Generate Raw Allure Results
To capture raw execution data, append `--alluredir=allure-results` to your `pytest` command:

```bash
# Run entire test suite and generate raw allure results in allure-results folder
pytest --alluredir=allure-results --browser firefox -v -s

# Run specific module (e.g. Throughput) and output allure results
pytest -m throughput --alluredir=allure-results --browser firefox -v -s
```

This creates raw JSON, TXT, PNG, and PDF data files inside `allure-results/`.

---

### 2. How to Build & Generate Static Allure HTML Reports
Convert raw `allure-results` into a standalone, viewable HTML report directory (`allure-report`):

```bash
# Build static HTML report inside allure-report/ directory
allure generate allure-results -o allure-report --clean
```

> [!NOTE]
> The `--clean` flag wipes previous output in `allure-report` so only the latest run data is built.

---

### 3. How to Serve & View Live Allure Reports Immediately
To instantly spin up a local web server and open the report in your default browser:

```bash
# Spin up local server and automatically pop up browser
allure serve allure-results
```

This automatically compiles raw results and launches a temporary web server (e.g. `http://127.0.0.1:45321`).

---

### 4. How to Save and Archive Allure Reports for Long-Term Storage
To save execution reports permanently for historical auditing:

```bash
# Option A: Save report to a timestamped folder
allure generate allure-results -o /tmp/reports/2026-08-31_run/allure-report --clean

# Option B: Archive the compiled allure-report directory as a zip
tar -czvf allure-report_2026-08-31.tar.gz allure-report/
```

---

### 5. How to View Previously Saved / Archived Allure Reports Later

Once an Allure report has been saved to disk, you can open and view it anytime using either of the following two methods:

#### Method A: Using Allure CLI `open` Command
```bash
# Open saved allure-report directory in browser
allure open allure-report

# Open a timestamped saved report
allure open /tmp/reports/2026-08-31_run/allure-report
```

#### Method B: Using Python built-in HTTP Server (No Allure CLI needed on viewing machine)
```bash
# Host the saved allure-report directory on port 8080
python -m http.server 8080 --directory allure-report
```
Then open your browser and navigate to: `http://localhost:8080` (or `http://<SERVER_IP>:8080`).
