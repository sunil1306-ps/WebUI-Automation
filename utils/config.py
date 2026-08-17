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
    LANFORGE_IP: str = lf_cfg.get("ip", "192.168.10.88")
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
    UPSTREAM: str = conf_cfg.get("upstream", "")       # Upstream manager IP shown in modal
    UPSTREAM_IP: str = UPSTREAM                         # alias
    SSID: str = conf_cfg.get("ssid", "tplink")
    WIFI_PASSWORD: str = conf_cfg.get("password", "123456789")

    # Parse comma-separated securities into list
    raw_securities = conf_cfg.get("securities", "Open, WPA2, WPA3, OWE, WPA2/WPA3")
    if isinstance(raw_securities, str):
        SECURITIES = [s.strip() for s in raw_securities.split(",") if s.strip()]
    elif isinstance(raw_securities, list):
        SECURITIES = raw_securities
    else:
        SECURITIES = ["WPA2"]

    # Legacy single security fallback
    SECURITY: str = SECURITIES[0] if SECURITIES else conf_cfg.get("security", "WPA2")

    # Parse comma-separated target OS types into list
    raw_target_os = conf_cfg.get("target_os", "Android, Windows, Linux, Mac, All Devices")
    if isinstance(raw_target_os, str):
        TARGET_OS_LIST = [os_name.strip() for os_name in raw_target_os.split(",") if os_name.strip()]
    elif isinstance(raw_target_os, list):
        TARGET_OS_LIST = raw_target_os
    else:
        TARGET_OS_LIST = ["Android", "Windows", "Linux", "Mac", "All Devices"]

    SECURITY_PROFILES: dict = conf_cfg.get("security_profiles", {})

    @classmethod
    def get_security_configs(cls):
        """
        Returns a list of dicts: [{'security': 'Open', 'ssid': '...', 'password': '...'}, ...]
        Reads from security_profiles if present, otherwise constructs from SECURITIES, SSID, and WIFI_PASSWORD.
        """
        profiles = []
        if cls.SECURITY_PROFILES and isinstance(cls.SECURITY_PROFILES, dict):
            for sec_name, sec_data in cls.SECURITY_PROFILES.items():
                sec_type = sec_data.get("security", sec_name)
                pwd = sec_data.get("password", "" if sec_type.lower() in ("open", "open security", "owe") else cls.WIFI_PASSWORD)
                profiles.append({
                    "security": sec_type,
                    "ssid": sec_data.get("ssid", cls.SSID),
                    "password": pwd
                })
        else:
            for sec in cls.SECURITIES:
                pwd = "" if sec.lower() in ("open", "open security", "owe") else cls.WIFI_PASSWORD
                profiles.append({
                    "security": sec,
                    "ssid": cls.SSID,
                    "password": pwd
                })
        return profiles

    # 6. Android Controls
    actrl_cfg = _yaml_data.get("android_controls", {})
    APP_VERSION: str = actrl_cfg.get("app_version", "1.0.4")
    PACKAGE_NAME: str = actrl_cfg.get("package_name", "com.candelatech.interop")
    SCREEN_MIRROR_TIMEOUT: int = int(actrl_cfg.get("screen_mirror_timeout_sec", 20))

    # 7. Device Controls
    dctrl_cfg = _yaml_data.get("device_controls", {})
    ACTION_TIMEOUT: int = int(dctrl_cfg.get("action_timeout_sec", 30))
    POST_ACTION_STABILIZATION: int = int(dctrl_cfg.get("post_action_stabilization_sec", 10))

    # 8. Filters
    flt_cfg = _yaml_data.get("filters", {})
    FILTER_OS: str = flt_cfg.get("target_os", "Android")
    FILTER_SSID: str = flt_cfg.get("target_ssid", "Candela-WPA2-Test")
    FILTER_CONNECTIVITY: str = flt_cfg.get("target_connectivity", "Connected")
    FILTER_APP_STATE: str = flt_cfg.get("target_app_state", "Running")

    # 9. Logs
    log_cfg = _yaml_data.get("logs", {})
    LOG_RESOURCE: str = log_cfg.get("target_device_resource", "1.1")

    # 10. Execution Parameters
    params_cfg = _yaml_data.get("test_params", {})
    HEADLESS: bool = os.getenv("HEADLESS", str(params_cfg.get("headless", "false"))).lower() == "true"
    DEFAULT_TIMEOUT: int = int(os.getenv("DEFAULT_TIMEOUT", params_cfg.get("timeout_ms", 30000)))
