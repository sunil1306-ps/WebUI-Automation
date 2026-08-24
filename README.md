# 🚀 Interop WebUI Automation User Guide

Welcome to the **Interop WebUI Automation Suite**! 

This guide provides step-by-step instructions to set up dependencies, configure test suites, run tests via short-name commands, execute performance matrix runs (Throughput, Interoperability, Real Browser, Video Streaming, QoS, Ping, Mixed Traffic, Port Reset), and view visual reports with embedded PDF reports and execution logs.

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

The core automation is organized into **9 Main Test Categories**:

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
   - Test cases: `test_interoperability_android`, `test_interoperability_windows`, `test_interoperability_linux`, `test_interoperability_mac`, `test_interoperability_all_devices`.
   - All 6 P0 scenarios: TCP Download, TCP Upload, TCP Bidirectional, UDP Download, UDP Upload, UDP Bidirectional.

5. 📶 **QoS (Quality of Service) Performance Tests** (`tests/qos/test_qos.py`)
   - Validates DUT QoS handling for **TCP/UDP Download, Upload, and Bidirectional** traffic using Voice (VO), Video (VI), Best Effort (BE), Background (BK) traffic classification.
   - Test cases: `test_qos_android`, `test_qos_windows`, `test_qos_linux`, `test_qos_mac`, `test_qos_all`.

6. 🏓 **Ping Latency & Packet Delivery Tests** (`tests/ping/test_ping.py`)
   - Validates DUT latency and packet delivery using ping traffic to an **IP address (Port)** or **DNS hostname (Custom)** at a 1-second interval.
   - Test cases: `test_ping_android`, `test_ping_windows`, `test_ping_linux`, `test_ping_mac`, `test_ping_all`.

7. 🎬 **Video Streaming Performance Tests** (`tests/video_streaming/test_video_streaming.py`)
   - Validates DUT performance with real devices streaming video across **DASH**, **Progressive**, and **HLS** media sources.
   - Test cases: `test_video_streaming_android`, `test_video_streaming_windows`, `test_video_streaming_linux`, `test_video_streaming_mac`, `test_video_streaming_all`.

8. 🌐 **Real Browser Performance Tests** (`tests/real_browser/test_real_browser.py`)
   - Validates DUT performance when real devices access target websites (e.g. `https://www.google.com`) using real browser traffic.
   - Test cases: `test_real_browser_android`, `test_real_browser_windows`, `test_real_browser_linux`, `test_real_browser_mac`, `test_real_browser_all_devices`.

9. 🌪️ **Mixed Traffic Performance Tests** (`tests/mixed_traffic/test_mixed_traffic.py`)
   - Validates DUT performance when all supported traffic types (Ping, QoS, FTP, HTTP, Multicast) are executed sequentially ("series") or concurrently ("parallel") across real devices.
   - Test cases: `test_mixed_traffic_android`, `test_mixed_traffic_windows`, `test_mixed_traffic_linux`, `test_mixed_traffic_mac`, `test_mixed_traffic_all`.

10. 🔌 **Port Reset Tests** (`tests/port_reset/test_port_reset.py`)
    - Validates DUT behavior when real-device ports are reset and verifies that the devices recover to expected operational state.
    - Test cases: `test_port_reset_android`, `test_port_reset_windows`, `test_port_reset_linux`, `test_port_reset_mac`, `test_port_reset_all`.

---

## ⚙️ Step 1: Configure Settings (`test_config.yaml`)

All test parameters are managed in **one central file**: `test_data/test_config.yaml`.  
Edit this file in any text editor before running tests.

```yaml
# Port Reset Configuration Example
port_reset:
  dut_name: "AP"
  reset_counts: "5"
  reset_intervals_seconds: "10"
  android_releases: "11, 12, 13, 14, 15, 16"
```

---

## 🎯 Step 2: Trigger Performance Test Suites

### A. Port Reset Tests
```bash
# 1. Run Port Reset test for Android real devices
pytest -k port_reset_android --browser firefox -v -s

# 2. Run Port Reset test for Windows real devices
pytest -k port_reset_windows --browser firefox -v -s

# 3. Run Port Reset test across ALL real devices & OS types simultaneously
pytest -k port_reset_all --browser firefox -v -s

# 4. Run entire Port Reset performance suite
pytest -m port_reset --browser firefox -v -s
```

### B. Mixed Traffic Performance Tests
```bash
pytest -k mixed_traffic_android --browser firefox -v -s
pytest -k mixed_traffic_all --browser firefox -v -s
pytest -m mixed_traffic --browser firefox -v -s
```

### C. Ping Latency & Packet Delivery Tests
```bash
pytest -k ping_android --browser firefox -v -s
pytest -k ping_all --browser firefox -v -s
pytest -m ping --browser firefox -v -s
```

### D. QoS Performance Tests
```bash
pytest -k qos_android --browser firefox -v -s
pytest -k qos_all --browser firefox -v -s
pytest -m qos --browser firefox -v -s
```

### E. Video Streaming Performance Tests
```bash
pytest -k video_streaming_android --browser firefox -v -s
pytest -k video_streaming_all --browser firefox -v -s
pytest -m video_streaming --browser firefox -v -s
```

### F. Real Browser Performance Tests
```bash
pytest -k real_browser_android --browser firefox -v -s
pytest -k real_browser_all_devices --browser firefox -v -s
pytest -m real_browser --browser firefox -v -s
```

### G. Interoperability Performance Tests
```bash
pytest -k interoperability_android --browser firefox -v -s
pytest -k interoperability_all_devices --browser firefox -v -s
pytest -m interop --browser firefox -v -s
```

### H. Throughput Performance Tests
```bash
pytest -k "per_client and android" --browser firefox -v -s
pytest -k "intended and android" --browser firefox -v -s
pytest -m throughput --browser firefox -v -s
```

---

## 📊 Step 3: View Pass/Fail Reports & Preserved Artifacts

### 1. Visual HTML Test Report
After test execution, open the generated HTML report:
- File Location: **`reports/report.html`**
- Displays **Pass / Fail status**, step durations, and execution logs.
- Direct clickable link: **📄 PDF Report: Open throughput.pdf**
- Expandable box: **📋 View Test Execution & WebUI Logs**

### 2. Preserved Results & PDF Reports Directory
Before test tab deletion, the suite automatically preserves WebUI result artifacts in:
* **`reports/results/<instance_name>/`**
* Contains the full test report directory and generated PDF report (`throughput.pdf` / `ping.pdf`).

---

## 📑 Quick Execution Cheatsheet

```bash
# --- Port Reset Tests ---
pytest -k port_reset_android --browser firefox -v -s
pytest -k port_reset_all --browser firefox -v -s
pytest -m port_reset --browser firefox -v -s

# --- Mixed Traffic Performance Tests ---
pytest -k mixed_traffic_android --browser firefox -v -s
pytest -k mixed_traffic_all --browser firefox -v -s
pytest -m mixed_traffic --browser firefox -v -s

# --- Ping Performance Tests ---
pytest -k ping_android --browser firefox -v -s
pytest -k ping_all --browser firefox -v -s
pytest -m ping --browser firefox -v -s

# --- QoS Performance Tests ---
pytest -k qos_android --browser firefox -v -s
pytest -k qos_all --browser firefox -v -s
pytest -m qos --browser firefox -v -s

# --- Video Streaming Tests ---
pytest -k video_streaming_android --browser firefox -v -s
pytest -k video_streaming_all --browser firefox -v -s
pytest -m video_streaming --browser firefox -v -s

# --- Real Browser Traffic Tests ---
pytest -k real_browser_android --browser firefox -v -s
pytest -m real_browser --browser firefox -v -s

# --- Interoperability Performance Tests ---
pytest -k interoperability_android --browser firefox -v -s
pytest -m interop --browser firefox -v -s

# --- Throughput Performance Tests ---
pytest -k "per_client and android" --browser firefox -v -s
pytest -m throughput --browser firefox -v -s
```
