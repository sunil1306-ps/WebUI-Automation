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
    SSID: str = conf_cfg.get("ssid", "Candela-WPA2-Test")
    SECURITY: str = conf_cfg.get("security", "WPA2")
    WIFI_PASSWORD: str = conf_cfg.get("password", "lanforge_password_123")
    ITERATIONS: int = int(conf_cfg.get("iterations", 1))
    INTER_ITERATION_DELAY: int = int(conf_cfg.get("inter_iteration_delay_sec", 10))
    POST_ACTION_WAIT: int = int(conf_cfg.get("post_config_connection_wait_sec", 90))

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
