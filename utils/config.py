"""
Config loader — reads test_data/test_config.yaml (with fallback to .env) and exposes typed config values.
"""
import os
import yaml
CONFIG_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "test_data", "test_config.yaml")

_yaml_data = {}
if os.path.exists(CONFIG_FILE):
    with open(CONFIG_FILE, "r", encoding="utf-8") as f:
        _yaml_data = yaml.safe_load(f) or {}


class Config:
    # 1. WebUI
    webui_cfg = _yaml_data.get("webui", {})
    BASE_URL: str = webui_cfg.get("base_url", "http://192.168.10.88:8080")
    ADMIN_USERNAME: str = webui_cfg.get("username", "admin")
    ADMIN_PASSWORD: str = webui_cfg.get("password", "")

    # 2. LANforge
    lf_cfg = _yaml_data.get("lanforge", {})
    LANFORGE_IP: str = lf_cfg.get("ip", "192.168.10.68")
    LANFORGE_PORT: str = str(lf_cfg.get("port", "4001"))
    REALM: int = int(lf_cfg.get("realm", 25))


    # 3. Setup Installation Resources
    setup_cfg = _yaml_data.get("setup_installation", {})
    VERIFY_CLUSTERED: bool = setup_cfg.get("verify_clustered", True)


    # 4. Upgrade
    up_cfg = _yaml_data.get("upgrade", {})
    WINDOWS_UPGRADE_VER: str = up_cfg.get("windows_target_version", "5.5.3")
    LINUX_UPGRADE_VER: str = up_cfg.get("linux_target_version", "5.5.3")
    MAC_UPGRADE_VER: str = up_cfg.get("mac_target_version", "5.5.3")

    # 5. Configuration Testcases
    conf_cfg = _yaml_data.get("configuration", {})
    dctrl_cfg = _yaml_data.get("device_controls", {})
    UPSTREAM: str = conf_cfg.get("upstream", "")       # Upstream manager IP shown in modal
    UPSTREAM_IP: str = UPSTREAM                         # alias
    POST_CONFIG_CONNECTION_WAIT_SEC: int = int(
        conf_cfg.get("post_config_connection_wait_sec") or
        conf_cfg.get("wait_seconds") or
        dctrl_cfg.get("connectivity_wait_sec") or
        dctrl_cfg.get("action_timeout_sec") or
        90
    )

    SECURITY_PROFILES: dict = conf_cfg.get("security_profiles", {})

    @classmethod
    def get_security_configs(cls):
        """
        Returns a list of dicts: [{'security': 'Open', 'ssid': '...', 'password': '...'}, ...]
        Reads from security_profiles in test_config.yaml.
        """
        profiles = []
        if cls.SECURITY_PROFILES and isinstance(cls.SECURITY_PROFILES, dict):
            for sec_name, sec_data in cls.SECURITY_PROFILES.items():
                sec_type = sec_data.get("security", sec_name)
                pwd = sec_data.get("password", "")
                profiles.append({
                    "security": sec_type,
                    "ssid": sec_data.get("ssid", "tplink"),
                    "password": pwd
                })
        else:
            profiles = [{
                "security": "WPA2",
                "ssid": cls.conf_cfg.get("ssid", "tplink"),
                "password": cls.conf_cfg.get("password", "123456789")
            }]
        return profiles

    # Dynamic fallbacks for single property accesses evaluated at class definition
    _all_sec_configs = []
    if SECURITY_PROFILES and isinstance(SECURITY_PROFILES, dict):
        for sec_name, sec_data in SECURITY_PROFILES.items():
            _all_sec_configs.append({
                "security": sec_data.get("security", sec_name),
                "ssid": sec_data.get("ssid", "tplink"),
                "password": sec_data.get("password", "")
            })
    else:
        _all_sec_configs = [{
            "security": "WPA2",
            "ssid": conf_cfg.get("ssid", "tplink"),
            "password": conf_cfg.get("password", "123456789")
        }]

    _default_prof = _all_sec_configs[0] if _all_sec_configs else {}
    SSID: str = _default_prof.get("ssid", "tplink")
    SECURITY: str = _default_prof.get("security", "WPA2")
    WIFI_PASSWORD: str = _default_prof.get("password", "123456789")
    SECURITIES: list = [p["security"] for p in _all_sec_configs]

    # Target OS list
    raw_target_os = conf_cfg.get("target_os", "Android, Windows, Linux, Mac, All Devices")
    if isinstance(raw_target_os, str):
        TARGET_OS_LIST = [os_name.strip() for os_name in raw_target_os.split(",") if os_name.strip()]
    elif isinstance(raw_target_os, list):
        TARGET_OS_LIST = raw_target_os
    else:
        TARGET_OS_LIST = ["Android", "Windows", "Linux", "Mac", "All Devices"]

    # 6. Android Controls
    actrl_cfg = _yaml_data.get("android_controls", {})
    APP_VERSION: str = actrl_cfg.get("app_version", "5.5.3")
    PACKAGE_NAME: str = actrl_cfg.get("package_name", "com.candela.wecan")
    SCREEN_MIRROR_TIMEOUT: int = int(actrl_cfg.get("screen_mirror_timeout_sec", 20))
    APP_INSTALL_TIMEOUT: int = int(actrl_cfg.get("app_install_timeout_sec", 40))
    APP_UNINSTALL_TIMEOUT: int = int(actrl_cfg.get("app_uninstall_timeout_sec", 40))
    APP_START_TIMEOUT: int = int(actrl_cfg.get("app_start_timeout_sec", 60))
    APP_STOP_TIMEOUT: int = int(actrl_cfg.get("app_stop_timeout_sec", 60))

    # 7. Device Controls
    dctrl_cfg = _yaml_data.get("device_controls", {})
    ACTION_TIMEOUT: int = int(dctrl_cfg.get("action_timeout_sec", 30))
    POST_ACTION_STABILIZATION: int = int(dctrl_cfg.get("post_action_stabilization_sec", 10))
    CONNECTIVITY_WAIT_SEC: int = int(dctrl_cfg.get("connectivity_wait_sec", 90))
    REBOOT_TIMEOUT_SEC: int = int(dctrl_cfg.get("reboot_timeout_sec", 120))
    WIFI_ENABLE_TIMEOUT_SEC: int = int(dctrl_cfg.get("wifi_enable_timeout_sec", 90))
    WIFI_DISABLE_TIMEOUT_SEC: int = int(dctrl_cfg.get("wifi_disable_timeout_sec", 90))
    FORGET_NETWORK_TIMEOUT_SEC: int = int(dctrl_cfg.get("forget_network_timeout_sec", 90))

    # 8. Filters
    flt_cfg = _yaml_data.get("filters", {})
    FILTER_OS: str = flt_cfg.get("target_os", "Android")
    FILTER_SSID: str = flt_cfg.get("target_ssid", "Candela-WPA2-Test")
    FILTER_CONNECTIVITY: str = flt_cfg.get("target_connectivity", "Connected")
    FILTER_APP_STATE: str = flt_cfg.get("target_app_state", "Running")

    # 9. Throughput
    tp_cfg = _yaml_data.get("throughput", {})
    THROUGHPUT_DURATION: int = int(tp_cfg.get("duration_minutes", 1))
    THROUGHPUT_PACKET_SIZE: int = int(tp_cfg.get("packet_size_bytes", 1500))
    THROUGHPUT_INCREMENT_CAPACITY: str = tp_cfg.get("increment_capacity", None)
    RESULTS_SOURCE_DIR: str = tp_cfg.get("results_source_dir", "/home/lanforge/local/interop-webGUI/results")
    REPORTS_TARGET_DIR: str = tp_cfg.get("reports_target_dir", "reports/results")

    @classmethod
    def _parse_list(cls, val, default_str):
        raw = val if val is not None else default_str
        if isinstance(raw, str):
            return [x.strip() for x in raw.split(",") if x.strip()]
        if isinstance(raw, (list, tuple)):
            return [str(x).strip() for x in raw]
        return [str(raw)]

    @classmethod
    def get_per_client_combinations(cls):
        """Generates test combinations for Per-Client load scenario."""
        # If intended_rates_mbps is configured but per_client_rates_mbps is not, treat per-client as disabled
        if "intended_rates_mbps" in cls.tp_cfg and "per_client_rates_mbps" not in cls.tp_cfg:
            return [{"label": "disabled", "dummy": True}]

        rates_val = cls.tp_cfg.get("per_client_rates_mbps")
        if rates_val is None:
            # If both rate keys are absent, fallback to default "10"
            if "intended_rates_mbps" not in cls.tp_cfg:
                rates_val = "10"
            else:
                return [{"label": "disabled", "dummy": True}]

        durations = cls._parse_list(cls.tp_cfg.get("durations_minutes") or cls.tp_cfg.get("duration_minutes"), "1")
        traffic_types = cls._parse_list(cls.tp_cfg.get("traffic_types"), "tcp, udp")
        directions = cls._parse_list(cls.tp_cfg.get("directions"), "dl, ul, bi")
        rates = cls._parse_list(rates_val, "10")

        combinations = []
        for dur_str in durations:
            dur_int = int(dur_str) if dur_str.isdigit() else 1
            for t_type in traffic_types:
                for dir_val in directions:
                    for rate_str in rates:
                        rate_int = int(rate_str) if rate_str.isdigit() else 10
                        combinations.append({
                            "duration": dur_int,
                            "traffic_type": t_type.lower(),
                            "direction": dir_val.lower(),
                            "rate": rate_int,
                            "load_type": "per-client",
                            "label": f"{dur_int}m_{t_type.upper()}_{dir_val.upper()}_{rate_int}Mbps"
                        })
        return combinations

    @classmethod
    def get_intended_combinations(cls):
        """Generates test combinations for Intended load scenario."""
        # If per_client_rates_mbps is configured but intended_rates_mbps is not, treat intended as disabled
        if "per_client_rates_mbps" in cls.tp_cfg and "intended_rates_mbps" not in cls.tp_cfg:
            return [{"label": "disabled", "dummy": True}]

        rates_val = cls.tp_cfg.get("intended_rates_mbps")
        if rates_val is None:
            # If both rate keys are absent, fallback to default "1000"
            if "per_client_rates_mbps" not in cls.tp_cfg:
                rates_val = "1000"
            else:
                return [{"label": "disabled", "dummy": True}]

        durations = cls._parse_list(cls.tp_cfg.get("durations_minutes") or cls.tp_cfg.get("duration_minutes"), "1")
        traffic_types = cls._parse_list(cls.tp_cfg.get("traffic_types"), "tcp, udp")
        directions = cls._parse_list(cls.tp_cfg.get("directions"), "dl, ul, bi")
        rates = cls._parse_list(rates_val, "1000")

        combinations = []
        for dur_str in durations:
            dur_int = int(dur_str) if dur_str.isdigit() else 1
            for t_type in traffic_types:
                for dir_val in directions:
                    for rate_str in rates:
                        rate_int = int(rate_str) if rate_str.isdigit() else 1000
                        combinations.append({
                            "duration": dur_int,
                            "traffic_type": t_type.lower(),
                            "direction": dir_val.lower(),
                            "rate": rate_int,
                            "load_type": "intended",
                            "label": f"{dur_int}m_{t_type.upper()}_{dir_val.upper()}_{rate_int}Mbps"
                        })
        return combinations

    @classmethod
    def get_throughput_test_combinations(cls):
        """Returns all throughput test combinations across both Per-Client and Intended load scenarios."""
        return cls.get_per_client_combinations() + cls.get_intended_combinations()

    # 10. Interoperability Test Configuration
    ia_cfg = _yaml_data.get("interop", {})
    INTEROP_PACKET_SIZE: int = int(ia_cfg.get("packet_size_bytes", 1500))

    @classmethod
    def get_interop_test_combinations(cls):
        """Generates test combinations for Interoperability performance tests."""
        durations = cls._parse_list(cls.ia_cfg.get("durations_minutes"), "1")
        traffic_types = cls._parse_list(cls.ia_cfg.get("traffic_types"), "tcp, udp")
        directions = cls._parse_list(cls.ia_cfg.get("directions"), "dl, ul, bi")
        rates = cls._parse_list(cls.ia_cfg.get("rates_mbps"), "10")

        combinations = []
        for dur_str in durations:
            dur_int = int(dur_str) if dur_str.isdigit() else 1
            for t_type in traffic_types:
                for dir_val in directions:
                    for rate_str in rates:
                        rate_int = int(rate_str) if rate_str.isdigit() else 10
                        combinations.append({
                            "duration": dur_int,
                            "traffic_type": t_type.lower(),
                            "direction": dir_val.lower(),
                            "rate": rate_int,
                            "label": f"{dur_int}m_{t_type.upper()}_{dir_val.upper()}_{rate_int}Mbps"
                        })
        return combinations

    # 11. Real Browser Test Configuration
    rb_cfg = _yaml_data.get("real_browser", {})
    REAL_BROWSER_TARGET_URL: str = rb_cfg.get("target_url", "https://www.google.com")
    REAL_BROWSER_EPFV: int = int(rb_cfg.get("expected_pass_fail_value", 1))

    @classmethod
    def get_real_browser_test_combinations(cls):
        """Generates test combinations for Real Browser performance tests."""
        durations = cls._parse_list(cls.rb_cfg.get("durations_minutes"), "1")
        counts = cls._parse_list(cls.rb_cfg.get("request_counts"), "1")
        url = cls.REAL_BROWSER_TARGET_URL

        combinations = []
        for dur_str in durations:
            dur_int = int(dur_str) if dur_str.isdigit() else 1
            for count_str in counts:
                count_int = int(count_str) if count_str.isdigit() else 1
                combinations.append({
                    "duration": dur_int,
                    "target_url": url,
                    "count": count_int,
                    "epfv": cls.REAL_BROWSER_EPFV,
                    "label": f"{dur_int}m_Google_Cnt{count_int}"
                })
        return combinations

    # 12. Video Streaming Test Configuration
    vs_cfg = _yaml_data.get("video_streaming", {})
    DASH_URL: str = vs_cfg.get("dash_url", "https://dash.akamaized.net/akamai/bbb_30fps/bbb_30fps.mpd")
    PROGRESSIVE_URL: str = vs_cfg.get("progressive_url", "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/BigBuckBunny.mp4")
    HLS_URL: str = vs_cfg.get("hls_url", "https://test-streams.mux.dev/x36xhzz/x36xhzz.m3u8")

    @classmethod
    def get_url_for_media_source(cls, target_source: str) -> str:
        """Returns the configured URL for a specific media source type."""
        src = target_source.strip().lower()
        if src == "dash":
            return cls.DASH_URL or cls.vs_cfg.get("dash_url", "")
        elif src == "progressive":
            return cls.PROGRESSIVE_URL or cls.vs_cfg.get("progressive_url", "")
        elif src == "hls":
            return cls.HLS_URL or cls.vs_cfg.get("hls_url", "")
        return cls.vs_cfg.get("video_url", "https://www.youtube.com/watch?v=dQw4w9WgXcQ")

    @classmethod
    def _get_video_combinations_by_source(cls, target_source):
        durations = cls._parse_list(cls.vs_cfg.get("durations_minutes"), "1")
        qualities = cls._parse_list(cls.vs_cfg.get("media_qualities"), "1080p")
        url = cls.get_url_for_media_source(target_source)

        combinations = []
        for dur_str in durations:
            dur_int = int(dur_str) if dur_str.isdigit() else 1
            for q_val in qualities:
                combinations.append({
                    "duration": dur_int,
                    "video_url": url,
                    "media_source": target_source,
                    "media_quality": q_val.lower(),
                    "label": f"{dur_int}m_{target_source.upper()}_{q_val.upper()}"
                })
        return combinations

    @classmethod
    def get_video_streaming_dash_combinations(cls):
        """Generates test combinations for DASH video streaming scenario."""
        return cls._get_video_combinations_by_source("dash")

    @classmethod
    def get_video_streaming_progressive_combinations(cls):
        """Generates test combinations for Progressive video streaming scenario."""
        return cls._get_video_combinations_by_source("progressive")

    @classmethod
    def get_video_streaming_hls_combinations(cls):
        """Generates test combinations for HLS video streaming scenario."""
        return cls._get_video_combinations_by_source("hls")

    @classmethod
    def get_video_streaming_test_combinations(cls):
        """Generates all configured Video Streaming performance combinations."""
        sources = cls._parse_list(cls.vs_cfg.get("media_sources"), "dash, progressive, hls")
        all_combos = []
        for src in sources:
            src_clean = src.strip().lower()
            if src_clean in ["dash", "progressive", "hls", "smooth", "rtsp"]:
                all_combos.extend(cls._get_video_combinations_by_source(src_clean))
        return all_combos

    # 13. QoS Test Configuration
    qos_cfg = _yaml_data.get("qos", {})

    @classmethod
    def get_qos_test_combinations(cls):
        """Generates test combinations for Quality of Service (QoS) performance tests."""
        durations = cls._parse_list(cls.qos_cfg.get("durations_minutes"), "1")
        traffic_types = cls._parse_list(cls.qos_cfg.get("traffic_types"), "tcp, udp")
        directions = cls._parse_list(cls.qos_cfg.get("directions"), "dl, ul, bi")
        rates = cls._parse_list(cls.qos_cfg.get("rates_mbps"), "10")
        tos_values = cls._parse_list(cls.qos_cfg.get("tos_values"), "VO, VI, BE, BK")

        combinations = []
        for dur_str in durations:
            dur_int = int(dur_str) if dur_str.isdigit() else 1
            for t_type in traffic_types:
                for dir_val in directions:
                    for rate_str in rates:
                        rate_int = int(rate_str) if rate_str.isdigit() else 10
                        combinations.append({
                            "duration": dur_int,
                            "traffic_type": t_type.lower(),
                            "direction": dir_val.lower(),
                            "rate": rate_int,
                            "tos_list": tos_values,
                            "label": f"{dur_int}m_{t_type.upper()}_{dir_val.upper()}_{rate_int}Mbps"
                        })
        return combinations

    # 14. Ping Test Configuration
    ping_cfg = _yaml_data.get("ping", {})
    PING_PORT_TARGET_IP: str = ping_cfg.get("port_target_ip", "")
    PING_CUSTOM_TARGET: str = ping_cfg.get("custom_target", "www.google.com")
    PING_DELAY_SECONDS: int = int(ping_cfg.get("packet_delay_seconds", 1))

    @classmethod
    def get_ping_test_combinations(cls):
        """Generates test combinations for Ping latency & packet delivery performance tests."""
        durations = cls._parse_list(cls.ping_cfg.get("durations_minutes"), "1")
        target_types = cls._parse_list(cls.ping_cfg.get("target_types"), "port, custom")
        delay_sec = cls.PING_DELAY_SECONDS
        port_ip = cls.PING_PORT_TARGET_IP or cls.UPSTREAM
        custom_target = cls.PING_CUSTOM_TARGET

        combinations = []
        for dur_str in durations:
            dur_int = int(dur_str) if dur_str.isdigit() else 1
            for t_type in target_types:
                t_type_clean = t_type.strip().lower()
                target_val = port_ip if t_type_clean == "port" else custom_target
                combinations.append({
                    "duration": dur_int,
                    "delay_seconds": delay_sec,
                    "target_type": t_type_clean,
                    "target_value": target_val,
                    "label": f"{dur_int}m_Ping_{t_type_clean.upper()}_{delay_sec}sDelay"
                })
        return combinations

    # 15. Mixed Traffic Test Configuration
    mt_cfg = _yaml_data.get("mixed_traffic", {})

    @classmethod
    def get_mixed_traffic_test_combinations(cls):
        """Generates test combinations for Mixed Traffic performance tests."""
        execution_types = cls._parse_list(cls.mt_cfg.get("execution_types"), "series, parallel")
        tests_list = cls._parse_list(cls.mt_cfg.get("tests_to_select"), "ping, qos, ftp, http, multicast")
        
        # Parallel duration
        p_dur_str = cls.mt_cfg.get("parallel_duration_minutes", "1")
        p_dur = int(p_dur_str) if str(p_dur_str).isdigit() else 1

        # Sub-test params
        ping_params = {
            "target": cls.mt_cfg.get("ping_target", cls.UPSTREAM),
            "interval": int(cls.mt_cfg.get("ping_interval_seconds", 1)),
            "duration": int(cls.mt_cfg.get("ping_duration_minutes", 1)),
        }

        qos_params = {
            "tos_list": cls._parse_list(cls.mt_cfg.get("qos_tos"), "VO, VI, BE, BK"),
            "traffic_type": cls.mt_cfg.get("qos_traffic_type", "tcp"),
            "direction": cls.mt_cfg.get("qos_direction", "dl"),
            "rate": int(cls.mt_cfg.get("qos_rate_mbps", 10)),
            "duration": int(cls.mt_cfg.get("qos_duration_minutes", 1)),
        }

        ftp_params = {
            "file_size": int(cls.mt_cfg.get("ftp_file_size_mb", 100)),
            "duration": int(cls.mt_cfg.get("ftp_duration_minutes", 1)),
        }

        http_params = {
            "file_size": int(cls.mt_cfg.get("http_file_size_mb", 50)),
            "duration": int(cls.mt_cfg.get("http_duration_minutes", 1)),
        }

        mc_params = {
            "tos": cls.mt_cfg.get("multicast_tos", "VI"),
            "rate": int(cls.mt_cfg.get("multicast_rate_mbps", 10)),
            "duration": int(cls.mt_cfg.get("multicast_duration_minutes", 1)),
        }

        combinations = []
        for exec_type in execution_types:
            exec_clean = exec_type.strip().lower()
            if exec_clean in ["series", "parallel"]:
                combinations.append({
                    "exec_type": exec_clean,
                    "parallel_duration": p_dur,
                    "tests_list": tests_list,
                    "ping_params": ping_params,
                    "qos_params": qos_params,
                    "ftp_params": ftp_params,
                    "http_params": http_params,
                    "mc_params": mc_params,
                    "label": f"Mixed_{exec_clean.upper()}"
                })
        return combinations

    # 16. Port Reset Test Configuration
    port_reset_cfg = _yaml_data.get("port_reset", {})

    @classmethod
    def get_port_reset_test_combinations(cls):
        """Generates test combinations for Port Reset performance tests."""
        dut_name = cls.port_reset_cfg.get("dut_name", "AP")
        counts = cls._parse_list(cls.port_reset_cfg.get("reset_counts"), "5")
        intervals = cls._parse_list(cls.port_reset_cfg.get("reset_intervals_seconds"), "10")
        releases = cls._parse_list(cls.port_reset_cfg.get("android_releases"), "11, 12, 13, 14, 15, 16")
        
        ssid = cls.port_reset_cfg.get("ssid") or cls.SSID
        security = cls.port_reset_cfg.get("security") or cls.SECURITY
        password = cls.port_reset_cfg.get("password") or cls.WIFI_PASSWORD

        combinations = []
        for cnt in counts:
            cnt_int = int(cnt) if str(cnt).isdigit() else 5
            for interval in intervals:
                interval_int = int(interval) if str(interval).isdigit() else 10
                combinations.append({
                    "resets_count": cnt_int,
                    "reset_interval": interval_int,
                    "dut_name": dut_name,
                    "releases_list": releases,
                    "ssid": ssid,
                    "security": security,
                    "password": password,
                    "label": f"{cnt_int}Resets_{interval_int}sInterval"
                })
        return combinations

    # 17. Execution Parameters
    params_cfg = _yaml_data.get("test_params", {})
    HEADLESS: bool = os.getenv("HEADLESS", str(params_cfg.get("headless", "false"))).lower() == "true"
    DEFAULT_TIMEOUT: int = int(os.getenv("DEFAULT_TIMEOUT", params_cfg.get("timeout_ms", 30000)))
