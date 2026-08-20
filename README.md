# 🚀 Interop WebUI Automation User Guide

Welcome to the **Interop WebUI Automation Suite**! 

This guide provides step-by-step instructions to set up dependencies, configure test suites, run tests via short-name commands, execute performance matrix runs (Throughput, Interoperability, Real Browser, Video Streaming), and view visual reports with embedded PDF reports and execution logs.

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

The core automation is organized into **5 Main Test Categories**:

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

5. 🎬 **Video Streaming Performance Tests** (`tests/video_streaming/test_video_streaming.py`)
   - Validates DUT performance with real devices streaming video using **DASH**, **Progressive**, and **HLS** streaming.
   - Test suites:
     - `TestVideoStreamingDash` (`-m dash`): DASH streaming tests.
     - `TestVideoStreamingProgressive` (`-m progressive`): Progressive streaming tests.
     - `TestVideoStreamingHls` (`-m hls`): HLS streaming tests.

6. 🌐 **Real Browser Performance Tests** (`tests/real_browser/test_real_browser.py`)
   - Validates DUT performance when real devices access target websites (e.g. `https://www.google.com`) using real browser traffic.
   - Test cases: `test_real_browser_android`, `test_real_browser_windows`, `test_real_browser_linux`, `test_real_browser_mac`, `test_real_browser_all_devices`.

---

## 💡 Understanding Pytest Flags (`-k` vs `-m`)

| Flag | Stands For | Description & Usage | Example |
|---|---|---|---|
| **`-k`** | **Keyword** | Filters tests by matching **substring patterns** in test function names or file paths. | `pytest -k "video_streaming_dash_android" --browser firefox -v -s`<br>`pytest -k "video_streaming_hls_all_devices" --browser firefox -v -s` |
| **`-m`** | **Marker** | Filters tests by `@pytest.mark.<name>` decorators applied in Python code (`p0`, `throughput`, `per_client`, `intended`, `interop`, `video_streaming`, `dash`, `progressive`, `hls`, `real_browser`, `controls`, `configuration`). | `pytest -m dash --browser firefox -v -s`<br>`pytest -m progressive --browser firefox -v -s`<br>`pytest -m hls --browser firefox -v -s` |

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

# 2. Video Streaming Test Matrix Inputs
video_streaming:
  video_url: "https://www.youtube.com/watch?v=dQw4w9WgXcQ" # Video URL
  durations_minutes: "1"                                   # Test duration(s) in minutes
  media_sources: "dash, progressive, hls"                 # dash, progressive, hls
  media_qualities: "1080p"                                 # 4k, 8k, 1080p, 720p, 360p
  results_source_dir: "/home/lanforge/local/interop-webGUI/results"
  reports_target_dir: "reports/results"
```

---

## 🎯 Step 2: Trigger Performance Test Suites

### A. Video Streaming Performance Tests (DASH, Progressive, HLS)
```bash
# 1. DASH Video Streaming Tests
pytest -k video_streaming_dash_android --browser firefox -v -s
pytest -k video_streaming_dash_all_devices --browser firefox -v -s
pytest -m dash --browser firefox -v -s

# 2. Progressive Video Streaming Tests
pytest -k video_streaming_progressive_android --browser firefox -v -s
pytest -k video_streaming_progressive_all_devices --browser firefox -v -s
pytest -m progressive --browser firefox -v -s

# 3. HLS Video Streaming Tests
pytest -k video_streaming_hls_android --browser firefox -v -s
pytest -k video_streaming_hls_all_devices --browser firefox -v -s
pytest -m hls --browser firefox -v -s

# 4. Run entire Video Streaming suite (all media sources)
pytest -m video_streaming --browser firefox -v -s
```

### B. Real Browser Performance Tests
```bash
pytest -k real_browser_android --browser firefox -v -s
pytest -k real_browser_all_devices --browser firefox -v -s
pytest -m real_browser --browser firefox -v -s
```

### C. Interoperability Performance Tests
```bash
pytest -k interoperability_android --browser firefox -v -s
pytest -k interoperability_all_devices --browser firefox -v -s
pytest -m interop --browser firefox -v -s
```

### D. Throughput Performance Tests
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
* Contains the full test report directory and generated PDF report (`throughput.pdf` / `video_streaming.pdf`).

---

## 📑 Quick Execution Cheatsheet

```bash
# --- Video Streaming Tests ---
pytest -m dash --browser firefox -v -s
pytest -m progressive --browser firefox -v -s
pytest -m hls --browser firefox -v -s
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
