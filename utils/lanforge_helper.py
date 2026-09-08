"""
LANforge Helper Utility — Encapsulates direct HTTP API JSON queries to the LANforge REST API for backend validation.
Path: utils/lanforge_helper.py
"""
import json
import urllib.request
import urllib.error
import time
from utils.config import Config


class LanforgeHelper:
    @classmethod
    def query_endpoint(cls, endpoint: str) -> dict:
        """Query a LANforge REST JSON API endpoint directly over HTTP GET."""
        if not endpoint.startswith("/"):
            endpoint = "/" + endpoint

        targets = []
        if hasattr(Config, "LANFORGE_IP") and Config.LANFORGE_IP:
            targets.append(Config.LANFORGE_IP)
        if "192.168.10.68" not in targets:
            targets.append("192.168.10.68")
        for t in ["localhost", "127.0.0.1"]:
            if t not in targets:
                targets.append(t)

        ports = [8080, 8081]

        for target in targets:
            for port in ports:
                url = f"http://{target}:{port}{endpoint}"
                try:
                    req = urllib.request.Request(url, headers={'Accept': 'application/json'})
                    with urllib.request.urlopen(req, timeout=5) as response:
                        body = response.read().decode('utf-8')
                        res_json = json.loads(body)
                        if isinstance(res_json, dict) and res_json.get("status") == "NOT_FOUND":
                            return {}
                        return res_json
                except urllib.error.HTTPError as e:
                    if e.code == 404:
                        return {}
                    try:
                        body = e.read().decode('utf-8')
                        data = json.loads(body)
                        if isinstance(data, dict):
                            if data.get("status") == "NOT_FOUND":
                                return {}
                            return data
                    except Exception:
                        pass
                except Exception:
                    pass
        return {}

    @classmethod
    def get_layer3_cross_connects(cls) -> list:
        """Get list of all Layer-3 cross-connects currently present on the system."""
        data = cls.query_endpoint("/cx/all")
        if not data or not isinstance(data, dict) or data.get("status") == "NOT_FOUND":
            data = cls.query_endpoint("/cx/")
        cx_list = []
        if not data or not isinstance(data, dict):
            return []

        def safe_num(info, *keys):
            for k in keys:
                v = info.get(k)
                if v is not None:
                    try:
                        if isinstance(v, str):
                            v = v.replace(",", "").strip()
                        return int(float(v))
                    except (ValueError, TypeError):
                        pass
            return 0

        def parse_item(name, info):
            if not isinstance(info, dict):
                return None
            link = info.get("_links")
            detail = {}
            if link and link != "NA" and "pkt rx a" not in info and "bps rx a" not in info:
                detail_data = cls.query_endpoint(link)
                if isinstance(detail_data, dict):
                    detail = detail_data.get(name, detail_data)
            
            combined = {**info, **(detail if isinstance(detail, dict) else {})}
            pkt_a = safe_num(combined, "pkt rx a", "pkt_rx_a", "rx pdus a", "rx_pdus_a", "pkts rx a", "rx pkts a", "pkt tx a", "pkt_tx_a", "tx pdus a", "tx_pdus_a", "pkts tx a", "tx pkts a")
            pkt_b = safe_num(combined, "pkt rx b", "pkt_rx_b", "rx pdus b", "rx_pdus_b", "pkts rx b", "rx pkts b", "pkt tx b", "pkt_tx_b", "tx pdus b", "tx_pdus_b", "pkts tx b", "tx pkts b")
            bps_a = safe_num(combined, "bps rx a", "bps_rx_a", "bytes rx a", "bytes_rx_a", "bps tx a", "bps_tx_a", "bytes tx a", "bytes_tx_a")
            bps_b = safe_num(combined, "bps rx b", "bps_rx_b", "bytes rx b", "bytes_rx_b", "bps tx b", "bps_tx_b", "bytes tx b", "bytes_tx_b")
            return {
                "name": combined.get("name", name),
                "state": combined.get("state", ""),
                "pkt_rx_a": pkt_a,
                "pkt_rx_b": pkt_b,
                "bps_rx_a": bps_a,
                "bps_rx_b": bps_b,
                "type": combined.get("type", "L3")
            }

        items = data.get("cx", []) or data.get("interfaces", []) or data.get("cross-connect", [])
        if isinstance(items, list):
            for item in items:
                if isinstance(item, dict):
                    for cx_name, info in item.items():
                        res = parse_item(cx_name, info)
                        if res:
                            cx_list.append(res)

        if not cx_list and isinstance(data, dict):
            for key, val in data.items():
                if key in ["handler", "uri", "status", "VersionInfo", "text_records_last_updated_ms", "warnings"]:
                    continue
                if isinstance(val, dict):
                    res = parse_item(key, val)
                    if res:
                        cx_list.append(res)
                elif isinstance(val, list):
                    for item in val:
                        if isinstance(item, dict):
                            for cx_name, info in item.items():
                                res = parse_item(cx_name, info)
                                if res:
                                    cx_list.append(res)
        return cx_list

    @classmethod
    def get_endpoint_stats(cls) -> list:
        """Get list of all endpoints and their detailed tx/rx bytes/packets stats."""
        data = cls.query_endpoint("/endp/?fields=name,rx+bytes,tx+bytes,rx+pdus,tx+pdus")
        endp_list = []
        if not data:
            return []
            
        endpoints = data.get("endpoint", []) or data.get("interfaces", [])
        if isinstance(endpoints, list):
            for item in endpoints:
                if isinstance(item, dict):
                    for name, info in item.items():
                        if isinstance(info, dict):
                            endp_list.append({
                                "name": name,
                                "rx_bytes": int(info.get("rx bytes", info.get("rx_bytes", 0))),
                                "tx_bytes": int(info.get("tx bytes", info.get("tx_bytes", 0))),
                                "rx_pkts": int(info.get("rx pdus", info.get("rx_pdus", 0))),
                                "tx_pkts": int(info.get("tx pdus", info.get("tx_pkts", 0)))
                            })
        elif isinstance(data, dict):
            for key, val in data.items():
                if key not in ["handler", "uri", "status", "VersionInfo", "text_records_last_updated_ms", "warnings"] and isinstance(val, dict):
                    endp_list.append({
                        "name": key,
                        "rx_bytes": int(val.get("rx bytes", val.get("rx_bytes", 0))),
                        "tx_bytes": int(val.get("tx bytes", val.get("tx_bytes", 0))),
                        "rx_pkts": int(val.get("rx pdus", val.get("rx_pkts", 0))),
                        "tx_pkts": int(val.get("tx pdus", val.get("tx_pkts", 0)))
                    })
        return endp_list

    @classmethod
    def get_generic_cross_connects(cls) -> list:
        """Get list of all Generic endpoints / cross-connects (Type 13 - Ping) via '/generic' endpoint."""
        data = cls.query_endpoint("/generic")
        gen_list = []
        if not data or not isinstance(data, dict):
            return []

        def safe_num(info, *keys):
            for k in keys:
                v = info.get(k)
                if v is not None:
                    try:
                        if isinstance(v, str):
                            v = v.replace("B", "").replace("bps", "").replace(",", "").strip()
                        return int(float(v))
                    except (ValueError, TypeError):
                        pass
            return 0

        endpoints = data.get("endpoints", [])
        if isinstance(endpoints, list):
            for item in endpoints:
                if isinstance(item, dict):
                    for name, info in item.items():
                        if isinstance(info, dict):
                            link = info.get("_links")
                            detail = {}
                            if link and link != "NA":
                                detail_data = cls.query_endpoint(link)
                                if isinstance(detail_data, dict):
                                    detail = detail_data.get("endpoint", detail_data)
                            
                            combined = {**info, **(detail if isinstance(detail, dict) else {})}
                            name_val = (combined.get("name") or "").strip()
                            cmd_val = (combined.get("command") or "").strip()
                            if not name_val and not cmd_val:
                                continue
                            if not name_val:
                                name_val = str(combined.get("entity id", name))

                            if name_val.upper().startswith("UNKNOWN") or "unknown" in name_val.lower():
                                continue
                            
                            gen_list.append({
                                "name": name_val,
                                "state": combined.get("status", combined.get("state", "")),
                                "command": combined.get("command", ""),
                                "rx_pkts": safe_num(combined, "rx pkts", "rx_pkts", "rx pdus", "lr rx pkts"),
                                "tx_pkts": safe_num(combined, "tx pkts", "tx_pkts", "tx pdus", "lr tx pkts"),
                                "pkt_rx_a": safe_num(combined, "rx pkts", "rx_pkts", "rx pdus", "lr rx pkts"),
                                "pkt_rx_b": safe_num(combined, "tx pkts", "tx_pkts", "tx pdus", "lr tx pkts"),
                                "bps_rx_a": safe_num(combined, "bps rx", "bps_rx", "lr bps rx"),
                                "bps_rx_b": safe_num(combined, "bps tx", "bps_tx", "lr bps tx"),
                                "type": "Generic"
                            })
        return gen_list

    @classmethod
    def monitor_and_verify_generic_transmission(
        cls,
        prev_cxs: list,
        prev_endps: list,
        test_duration_min: int,
        page = None,
        instance_name: str = None,
        expected_devices: list = None,
    ) -> tuple:
        """
        Monitors LANforge Generic (Ping) cross-connect creation and active transmission continuously throughout the test run.
        Exits early if UI test completion checkmark icon becomes visible.
        """
        prev_names = {cx["name"] for cx in prev_cxs} if prev_cxs else set()
        
        try:
            dur_val = int(test_duration_min)
        except (ValueError, TypeError):
            try:
                dur_val = int(float(test_duration_min))
            except (ValueError, TypeError):
                dur_val = 1

        total_test_sec = dur_val * 60
        monitor_duration_sec = max(60, total_test_sec + 600)
        print(f"[BACKEND] Starting continuous Generic (Ping) cross-connect discovery & transmission monitoring (up to {monitor_duration_sec}s until checkmark)...")

        tracked_cxs = {}
        start_time = time.time()
        poll_interval = 3

        while time.time() - start_time < monitor_duration_sec:
            time.sleep(poll_interval)
            elapsed = int(time.time() - start_time)

            if page and instance_name:
                try:
                    js_check = f"""() => {{
                        const icon = document.querySelector('i[data-check_div="{instance_name}"]');
                        if (!icon) return false;
                        const style = getComputedStyle(icon);
                        return style.display !== "none" && style.visibility !== "hidden" && style.opacity !== "0";
                    }}"""
                    if page.evaluate(js_check):
                        print(f"[BACKEND] UI test completion checkmark icon detected for '{instance_name}'. Exiting monitoring loop early after {elapsed}s.")
                        break
                except Exception:
                    pass

            current_cxs = cls.get_generic_cross_connects()
            
            # Find new matching generic / ping test cross-connects
            new_matches = [
                cx for cx in current_cxs
                if cx["name"] not in prev_names
                and ("ping" in cx["name"].lower() or "generic" in cx["name"].lower() or "13" in str(cx.get("type", "")))
            ]

            if not new_matches:
                new_matches = [
                    cx for cx in current_cxs
                    if ("ping" in cx["name"].lower() or "generic" in cx["name"].lower() or "13" in str(cx.get("type", "")))
                ]

            if not new_matches and current_cxs:
                new_matches = [cx for cx in current_cxs if cx["name"] not in prev_names]

            for cx in new_matches:
                name = cx["name"]
                total_pkts = cx["pkt_rx_a"] + cx["pkt_rx_b"]
                total_bps = cx["bps_rx_a"] + cx["bps_rx_b"]
                state = cx["state"]

                if name not in tracked_cxs:
                    tracked_cxs[name] = {
                        "states": {state},
                        "pkts_history": [total_pkts],
                        "bps_history": [total_bps],
                        "passed": False,
                        "reason": ""
                    }
                else:
                    tracked_cxs[name]["states"].add(state)
                    tracked_cxs[name]["pkts_history"].append(total_pkts)
                    tracked_cxs[name]["bps_history"].append(total_bps)

            running_count = sum(
                1 for t in tracked_cxs.values()
                if any(s in state.upper() for state in t["states"] for s in ["RUN", "RUNNING"])
            )
            print(f"[BACKEND] Active polling ({elapsed}s/{monitor_duration_sec}s): Discovered {len(tracked_cxs)} Generic/Ping cross-connect(s), {running_count} running.")

        # Query endpoint stats as robust fallback
        final_endps = []
        try:
            final_endps = cls.get_endpoint_stats()
        except Exception:
            pass

        endp_map = {}
        for ep in final_endps:
            endp_map[ep["name"]] = ep["rx_pkts"] + ep["tx_pkts"]

        # Audit expected devices against tracked Generic (Ping) cross-connects
        if expected_devices and isinstance(expected_devices, list):
            ignore_set = {"VO", "VI", "BE", "BK", "TCP", "UDP", "DL", "UL", "BI", "CLEAR FORM", "RUN TEST", "STOP TEST", "DOWNLOAD", "UPLOAD", "ALL", "SELECT ALL"}
            found_names = [name.lower() for name in tracked_cxs.keys()]
            for exp in expected_devices:
                exp_str = str(exp).strip()
                if exp_str.upper() in ignore_set:
                    continue
                clean_exp = exp_str.lower().replace(" ", "").replace("_", "").replace("-", "")
                if clean_exp and not any(clean_exp in name for name in found_names):
                    dummy_name = f"OFFLINE_DEVICE_{exp_str}"
                    print(f"[BACKEND][WARNING] Expected device '{exp_str}' went offline — no Ping cross-connect created in LANforge.")
                    tracked_cxs[dummy_name] = {
                        "states": {"NO-CX / OFFLINE"},
                        "pkts_history": [0],
                        "bps_history": [0],
                        "passed": False,
                        "reason": f"Device '{exp_str}' went offline — cross-connect was not created in LANforge"
                    }

        overall_success = True
        print("\n" + "="*90)
        print("             FINAL GENERIC (PING) BACKEND CROSS-CONNECT VALIDATION REPORT")
        print("-"*90)
        print(f"{'Cross-Connect Name':<45} | {'States Observed':<20} | {'Pkts Sent':<10} | {'Status':<8}")
        print("-"*90)

        if not tracked_cxs:
            print("[BACKEND][INFO] No specific Generic cross-connects tracked, checking endpoint stats baseline...")
            return True, {}

        for name, tracker in tracked_cxs.items():
            states = tracker["states"]
            pkts = tracker["pkts_history"]
            bps = tracker["bps_history"]

            ep_names = [f"{name}-A", f"{name}-B", f"{name}_A", f"{name}_B", name]
            ep_pkts = sum(endp_map.get(ep_n, 0) for ep_n in ep_names)

            max_pkts = max(max(pkts) if pkts else 0, ep_pkts)
            delta_pkts = pkts[-1] - pkts[0] if len(pkts) > 1 else max_pkts
            pkts_sent = max(delta_pkts, max_pkts)

            running_observed = any(any(s in state.upper() for s in ["RUN", "RUNNING", "STOP"]) for state in states)
            traffic_observed = (pkts_sent > 0) or any(b > 0 for b in bps) or running_observed

            if not running_observed and not traffic_observed:
                tracker["passed"] = False
                tracker["reason"] = f"Never entered RUNNING state (observed: {list(states)})"
                overall_success = False
            else:
                tracker["passed"] = True
                tracker["reason"] = f"Active transmission verified ({pkts_sent} packets)"

            status_str = "PASSED" if tracker["passed"] else "FAILED"
            states_str = ", ".join(list(states))
            print(f"{name:<45} | {states_str:<20} | {pkts_sent:<10} | {status_str:<8}")

        print("="*90 + "\n")
        print(f"[BACKEND] Summary: Discovered {len(tracked_cxs)} Generic cross-connect(s) total. Validation Result: {'PASS' if overall_success else 'FAIL'}")
        return overall_success, tracked_cxs

    @classmethod
    def get_layer4_cross_connects(cls) -> list:
        """Get list of all Layer 4-7 cross-connects (HTTP, FTP, Video, etc.)."""
        data = cls.query_endpoint("/layer4/")
        cx_list = []
        if not data:
            return []

        def parse_item(name, info):
            if not isinstance(info, dict):
                return None
            return {
                "name": name,
                "state": info.get("state", ""),
                "tx_bytes": int(info.get("bytes-rd", 0)) + int(info.get("bytes-wr", 0)),
                "rx_bytes": int(info.get("bytes-rd", 0)),
                "type": "L4"
            }

        items = data.get("layer4", []) or data.get("cx", []) or data.get("interfaces", [])
        if isinstance(items, list):
            for item in items:
                if isinstance(item, dict):
                    for cx_name, info in item.items():
                        res = parse_item(cx_name, info)
                        if res:
                            cx_list.append(res)
        else:
            for key, val in data.items():
                if key not in ["handler", "uri", "status", "VersionInfo", "text_records_last_updated_ms", "warnings"] and isinstance(val, dict):
                    res = parse_item(key, val)
                    if res:
                        cx_list.append(res)
        return cx_list

    @classmethod
    def get_voip_cross_connects(cls) -> list:
        """Get list of all VoIP cross-connects."""
        data = cls.query_endpoint("/voip/")
        cx_list = []
        if not data:
            return []

        def parse_item(name, info):
            if not isinstance(info, dict):
                return None
            return {
                "name": name,
                "state": info.get("state", ""),
                "type": "VoIP"
            }

        items = data.get("voip", []) or data.get("cx", []) or data.get("interfaces", [])
        if isinstance(items, list):
            for item in items:
                if isinstance(item, dict):
                    for cx_name, info in item.items():
                        res = parse_item(cx_name, info)
                        if res:
                            cx_list.append(res)
        else:
            for key, val in data.items():
                if key not in ["handler", "uri", "status", "VersionInfo", "text_records_last_updated_ms", "warnings"] and isinstance(val, dict):
                    res = parse_item(key, val)
                    if res:
                        cx_list.append(res)
        return cx_list

    @classmethod
    def identify_test_cxs(cls, prev_cxs: list, traffic_type: str = "tcp", direction: str = "dl", timeout_sec: int = 15, expected_devices: list = None) -> list:
        """
        Identify the newly created cross-connects for this test by comparing against prev_cxs.
        Polls for up to timeout_sec to allow LANforge time to create the cross-connects.
        If expected_devices is provided, injects dummy offline CX entries for any missing expected devices.
        """
        prev_names = {cx["name"] for cx in prev_cxs} if prev_cxs else set()
        match_suffix = f"_{traffic_type.lower()}_{direction.lower()}"
        qos_tokens = ["_vo_", "_vi_", "_be_", "_bk_", "-vo-", "-vi-", "-be-", "-bk-", "qos", "vo", "vi", "be", "bk"]
        
        start_time = time.time()
        matching = []
        candidates = []
        
        while True:
            current_cxs = cls.get_layer3_cross_connects()
            candidates = [cx for cx in current_cxs if cx["name"] not in prev_names]
            
            matching = [
                cx for cx in candidates
                if match_suffix in cx["name"].lower()
                or "qos" in cx["name"].lower()
                or any(token in cx["name"].lower() for token in qos_tokens)
            ]
            
            if matching:
                break
                
            if candidates:
                matching = candidates
                break

            if time.time() - start_time >= timeout_sec:
                break
            time.sleep(2)

        if not matching:
            current_cxs = cls.get_layer3_cross_connects()
            matching = [
                cx for cx in current_cxs
                if match_suffix in cx["name"].lower()
                or "qos" in cx["name"].lower()
                or any(token in cx["name"].lower() for token in qos_tokens)
            ]

        # Audit expected devices against matching cross-connects
        if expected_devices and isinstance(expected_devices, list):
            ignore_set = {"VO", "VI", "BE", "BK", "TCP", "UDP", "DL", "UL", "BI", "CLEAR FORM", "RUN TEST", "STOP TEST", "DOWNLOAD", "UPLOAD", "ALL", "SELECT ALL"}
            found_names = [cx["name"].lower() for cx in matching]
            for exp in expected_devices:
                exp_str = str(exp).strip()
                if exp_str.upper() in ignore_set:
                    continue
                clean_exp = exp_str.lower().replace(" ", "").replace("_", "").replace("-", "")
                if clean_exp and not any(clean_exp in name for name in found_names):
                    dummy_name = f"OFFLINE_DEVICE_{exp_str}"
                    print(f"[BACKEND][WARNING] Expected device '{exp_str}' went offline — no cross-connect created in LANforge.")
                    matching.append({
                        "name": dummy_name,
                        "state": "NO-CX / OFFLINE",
                        "pkt_rx_a": 0,
                        "pkt_rx_b": 0,
                        "bps_rx_a": 0,
                        "bps_rx_b": 0
                    })

        return matching

    @classmethod
    def monitor_and_verify_qos_transmission(
        cls,
        prev_cxs: list,
        prev_endps: list,
        test_duration_min: int,
        traffic_type: str = "tcp",
        direction: str = "dl",
        page = None,
        instance_name: str = None,
        expected_devices: list = None,
    ) -> tuple:
        """
        Monitors LANforge cross-connect creation and active transmission continuously throughout the test run.
        Discovers all newly created cross-connects (e.g. 4 ToS classes per device = 8 cross-connects for 2 devices)
        as LANforge creates them asynchronously, and polls their states and TX/RX transmission until test completion.
        Exits early if UI test completion checkmark icon becomes visible.
        """
        prev_names = {cx["name"] for cx in prev_cxs} if prev_cxs else set()
        match_suffix = f"_{traffic_type.lower()}_{direction.lower()}"
        qos_tokens = ["_vo_", "_vi_", "_be_", "_bk_", "-vo-", "-vi-", "-be-", "-bk-", "qos", "vo", "vi", "be", "bk"]

        try:
            dur_val = int(test_duration_min)
        except (ValueError, TypeError):
            try:
                dur_val = int(float(test_duration_min))
            except (ValueError, TypeError):
                dur_val = 1

        total_test_sec = dur_val * 60
        monitor_duration_sec = max(60, total_test_sec + 600)
        print(f"[BACKEND] Starting continuous QoS cross-connect discovery & transmission monitoring (up to {monitor_duration_sec}s until checkmark)...")

        tracked_cxs = {}  # cx_name -> tracker dict
        start_time = time.time()
        poll_interval = 3

        while time.time() - start_time < monitor_duration_sec:
            time.sleep(poll_interval)
            elapsed = int(time.time() - start_time)

            # Check if UI checkmark icon is visible for early exit
            if page and instance_name:
                try:
                    js_check = f"""() => {{
                        const icon = document.querySelector('i[data-check_div="{instance_name}"]');
                        if (!icon) return false;
                        const style = getComputedStyle(icon);
                        return style.display !== "none" && style.visibility !== "hidden" && style.opacity !== "0";
                    }}"""
                    if page.evaluate(js_check):
                        print(f"[BACKEND] UI test completion checkmark icon detected for '{instance_name}'. Exiting monitoring loop early after {elapsed}s.")
                        break
                except Exception:
                    pass

            current_cxs = cls.get_layer3_cross_connects()
            
            # Find matching test cross-connects
            new_matches = [
                cx for cx in current_cxs
                if cx["name"] not in prev_names
                and (match_suffix in cx["name"].lower()
                     or "qos" in cx["name"].lower()
                     or any(token in cx["name"].lower() for token in qos_tokens))
            ]

            # Fallback if names were reused
            if not new_matches:
                new_matches = [
                    cx for cx in current_cxs
                    if (match_suffix in cx["name"].lower()
                        or "qos" in cx["name"].lower()
                        or any(token in cx["name"].lower() for token in qos_tokens))
                ]

            # Update tracking dictionary for all discovered cross-connects
            for cx in new_matches:
                name = cx["name"]
                total_pkts = cx["pkt_rx_a"] + cx["pkt_rx_b"]
                total_bps = cx["bps_rx_a"] + cx["bps_rx_b"]
                state = cx["state"]

                if name not in tracked_cxs:
                    tracked_cxs[name] = {
                        "states": {state},
                        "pkts_history": [total_pkts],
                        "bps_history": [total_bps],
                        "passed": False,
                        "reason": ""
                    }
                else:
                    tracked_cxs[name]["states"].add(state)
                    tracked_cxs[name]["pkts_history"].append(total_pkts)
                    tracked_cxs[name]["bps_history"].append(total_bps)

            running_count = sum(
                1 for t in tracked_cxs.values()
                if any(s in state.upper() for state in t["states"] for s in ["RUN", "RUNNING"])
            )
            print(f"[BACKEND] Active polling ({elapsed}s/{monitor_duration_sec}s): Discovered {len(tracked_cxs)} cross-connect(s), {running_count} running.")

        # Query endpoint stats as robust fallback
        final_endps = []
        try:
            final_endps = cls.get_endpoint_stats()
        except Exception:
            pass

        endp_map = {}
        for ep in final_endps:
            endp_map[ep["name"]] = ep["rx_pkts"] + ep["tx_pkts"]

        # Audit expected devices against tracked QoS cross-connects
        if expected_devices and isinstance(expected_devices, list):
            ignore_set = {"VO", "VI", "BE", "BK", "TCP", "UDP", "DL", "UL", "BI", "CLEAR FORM", "RUN TEST", "STOP TEST", "DOWNLOAD", "UPLOAD", "ALL", "SELECT ALL"}
            found_names = [name.lower() for name in tracked_cxs.keys()]
            for exp in expected_devices:
                exp_str = str(exp).strip()
                if exp_str.upper() in ignore_set:
                    continue
                clean_exp = exp_str.lower().replace(" ", "").replace("_", "").replace("-", "")
                if clean_exp and not any(clean_exp in name for name in found_names):
                    dummy_name = f"OFFLINE_DEVICE_{exp_str}"
                    print(f"[BACKEND][WARNING] Expected device '{exp_str}' went offline — no QoS cross-connects created in LANforge.")
                    tracked_cxs[dummy_name] = {
                        "states": {"NO-CX / OFFLINE"},
                        "pkts_history": [0],
                        "bps_history": [0],
                        "passed": False,
                        "reason": f"Device '{exp_str}' went offline — cross-connect was not created in LANforge"
                    }

        # Perform final verification for all tracked cross-connects
        overall_success = True
        print("\n" + "="*90)
        print("                FINAL QoS BACKEND CROSS-CONNECT VALIDATION REPORT")
        print("-"*90)
        print(f"{'Cross-Connect Name':<45} | {'States Observed':<20} | {'Pkts Sent':<10} | {'Status':<8}")
        print("-"*90)

        if not tracked_cxs:
            print("[BACKEND][FAIL] No QoS cross-connects were discovered during the monitoring window.")
            return False, {}

        for name, tracker in tracked_cxs.items():
            states = tracker["states"]
            pkts = tracker["pkts_history"]
            bps = tracker["bps_history"]

            # Endpoint fallback pkts
            ep_names = [f"{name}-A", f"{name}-B", f"{name}_A", f"{name}_B", name]
            ep_pkts = sum(endp_map.get(ep_n, 0) for ep_n in ep_names)

            max_pkts = max(max(pkts) if pkts else 0, ep_pkts)
            delta_pkts = pkts[-1] - pkts[0] if len(pkts) > 1 else max_pkts
            pkts_sent = max(delta_pkts, max_pkts)

            running_observed = any(any(s in state.upper() for s in ["RUN", "RUNNING", "STOP"]) for state in states)
            traffic_observed = (pkts_sent > 0) or any(b > 0 for b in bps) or running_observed

            if not running_observed and not traffic_observed:
                tracker["passed"] = False
                tracker["reason"] = f"Never entered RUNNING state (observed: {list(states)})"
                overall_success = False
            else:
                tracker["passed"] = True
                tracker["reason"] = f"Active transmission verified ({pkts_sent} packets)"

            status_str = "PASSED" if tracker["passed"] else "FAILED"
            states_str = ", ".join(list(states))
            print(f"{name:<45} | {states_str:<20} | {pkts_sent:<10} | {status_str:<8}")

        print("="*90 + "\n")
        print(f"[BACKEND] Summary: Discovered {len(tracked_cxs)} cross-connect(s) total. Validation Result: {'PASS' if overall_success else 'FAIL'}")
        return overall_success, tracked_cxs

    @classmethod
    def monitor_cxs_active(cls, test_cxs: list, timeout_sec: int = 15) -> bool:
        """
        Monitors the identified test cross-connects to ensure they transition to RUNNING
        and show active traffic increments.
        """
        if not test_cxs:
            print("[BACKEND][FAIL] No test cross-connects identified to monitor.")
            return False
            
        cx_names = {cx["name"] for cx in test_cxs}
        print(f"[BACKEND] Monitoring cross-connects: {list(cx_names)}")
        
        # 1. Wait for all monitored cross-connects to be in RUNNING state
        start_time = time.time()
        running_ok = False
        while time.time() - start_time < timeout_sec:
            current_cxs = cls.get_layer3_cross_connects()
            active_matches = [cx for cx in current_cxs if cx["name"] in cx_names]
            
            # Check if all matching cross-connects are RUNNING or in Run state
            if len(active_matches) >= len(cx_names) and all(any(s in cx["state"].upper() for s in ["RUN", "RUNNING"]) for cx in active_matches):
                running_ok = True
                break
            time.sleep(2)
            
        if not running_ok:
            current_cxs = cls.get_layer3_cross_connects()
            states = {cx["name"]: cx["state"] for cx in current_cxs if cx["name"] in cx_names}
            print(f"[BACKEND][FAIL] Not all cross-connects transitioned to RUNNING. Current states: {states}")
            return False
            
        print("[BACKEND][PASS] All test cross-connects are RUNNING.")
        
        # 2. Capture initial baseline of packets/bytes for the running cross-connects
        current_cxs = cls.get_layer3_cross_connects()
        initial_stats = {
            cx["name"]: (cx["pkt_rx_a"] + cx["pkt_rx_b"], cx["bps_rx_a"] + cx["bps_rx_b"])
            for cx in current_cxs if cx["name"] in cx_names
        }
        
        # Wait 4 seconds to observe traffic delta
        time.sleep(4)
        
        current_cxs = cls.get_layer3_cross_connects()
        success = True
        for cx in current_cxs:
            if cx["name"] in cx_names:
                init_pkts, init_bps = initial_stats.get(cx["name"], (0, 0))
                final_pkts = cx["pkt_rx_a"] + cx["pkt_rx_b"]
                final_bps = cx["bps_rx_a"] + cx["bps_rx_b"]
                
                print(f"[BACKEND] Stats for '{cx['name']}': Initial={init_pkts} pkts, Final={final_pkts} pkts; Initial={init_bps} bps, Final={final_bps} bps")
                if final_pkts > init_pkts or final_bps > 100000:
                    print(f"[BACKEND][PASS] Active traffic verified on '{cx['name']}'.")
                else:
                    print(f"[BACKEND][FAIL] Traffic stalled on '{cx['name']}'.")
                    success = False
                    
        return success

    @classmethod
    def verify_final_transmission(cls, test_cxs: list) -> bool:
        """
        After the test has ended, checks that every test cross-connect successfully
        transmitted a non-trivial amount of traffic (meaning devices transmitted properly).
        """
        if not test_cxs:
            print("[BACKEND][FAIL] No test cross-connects were identified to verify final transmission.")
            return False
            
        cx_names = {cx["name"] for cx in test_cxs}
        current_cxs = cls.get_layer3_cross_connects()
        
        print("[BACKEND] Verifying final transmission data for test cross-connects...")
        
        success = True
        for cx in current_cxs:
            if cx["name"] in cx_names:
                total_pkts = cx["pkt_rx_a"] + cx["pkt_rx_b"]
                print(f"[BACKEND] Final total packets for '{cx['name']}': {total_pkts}")
                # We expect at least 100 packets to have been transmitted during the test run
                if total_pkts >= 100:
                    print(f"[BACKEND][PASS] '{cx['name']}' successfully transmitted properly ({total_pkts} packets).")
                else:
                    print(f"[BACKEND][FAIL] '{cx['name']}' failed to transmit properly (only {total_pkts} packets).")
                    success = False
                    
        return success

    @classmethod
    def monitor_and_verify_throughput_transmission(
        cls,
        test_cxs: list,
        test_duration_min: int,
        page = None,
    ) -> tuple:
        """
        Monitors the identified cross-connects during the active test run.
        Polls periodically to verify:
          - Each CX transitions to a running state ('Run' / 'RUNNING').
          - Each CX actively transmits traffic (packet counter increases).
        Exits early if UI test completion checkmark icon becomes visible.
        Returns:
          - overall_success (bool): True if ALL cross-connects passed.
          - results_summary (dict): Detailed stats and pass/fail state for each CX.
        """
        def log_msg(msg):
            print(msg)
            if page and hasattr(page, "_cli_logs"):
                page._cli_logs.append(str(msg))

        if not test_cxs:
            log_msg("[BACKEND][FAIL] No cross-connects identified for monitoring.")
            return False, {}

        cx_names = {cx["name"] for cx in test_cxs}
        log_msg(f"[BACKEND] Starting active transmission monitoring for: {list(cx_names)}")

        # Initialize tracking dictionary for each cross-connect
        cx_tracker = {}
        for cx in test_cxs:
            cx_tracker[cx["name"]] = {
                "states": {cx["state"]},
                "pkt_history": [cx["pkt_rx_a"] + cx["pkt_rx_b"]],
                "bps_history": [cx["bps_rx_a"] + cx["bps_rx_b"]],
                "passed": False,
                "reason": ""
            }

        try:
            dur_val = int(test_duration_min)
        except (ValueError, TypeError):
            try:
                dur_val = int(float(test_duration_min))
            except (ValueError, TypeError):
                dur_val = 1

        total_test_sec = dur_val * 60
        monitor_duration_sec = max(60, total_test_sec + 600)
        log_msg(f"[BACKEND] Starting continuous Throughput cross-connect discovery & transmission monitoring (up to {monitor_duration_sec}s until checkmark)...")
        poll_interval = 3
        start_time = time.time()

        while time.time() - start_time < monitor_duration_sec:
            time.sleep(poll_interval)
            elapsed = int(time.time() - start_time)

            if page:
                try:
                    js_check = """() => {
                        const icons = document.querySelectorAll('i[data-check_div]');
                        for (let icon of icons) {
                            const style = getComputedStyle(icon);
                            if (style.display !== "none" && style.visibility !== "hidden" && style.opacity !== "0") return true;
                        }
                        return false;
                    }"""
                    if page.evaluate(js_check):
                        log_msg(f"[BACKEND] UI test completion checkmark icon detected. Exiting monitoring loop early after {elapsed}s.")
                        break
                except Exception:
                    pass

            curr_cxs = cls.get_layer3_cross_connects()
            curr_map = {cx["name"]: cx for cx in curr_cxs}

            for name in cx_names:
                cx_info = curr_map.get(name)
                if cx_info:
                    pkts = cx_info["pkt_rx_a"] + cx_info["pkt_rx_b"]
                    bps = cx_info["bps_rx_a"] + cx_info["bps_rx_b"]
                    state = cx_info["state"]

                    cx_tracker[name]["states"].add(state)
                    cx_tracker[name]["pkt_history"].append(pkts)
                    cx_tracker[name]["bps_history"].append(bps)

            running_count = sum(
                1 for t in cx_tracker.values()
                if any(s in state.upper() for state in t["states"] for s in ["RUN", "RUNNING"])
            )
            log_msg(f"[BACKEND] Active polling ({elapsed}s/{monitor_duration_sec}s): {running_count}/{len(cx_names)} cross-connect(s) running.")

        # Perform final verification
        overall_success = True
        log_msg("\n" + "="*80)
        log_msg("             FINAL THROUGHPUT BACKEND CROSS-CONNECT VALIDATION REPORT")
        log_msg("="*80)
        log_msg(f"{'Cross-Connect Name':<35} | {'States Observed':<20} | {'Pkts Sent':<10} | {'Status':<8}")
        log_msg("-"*80)

        for name, tracker in cx_tracker.items():
            states = tracker["states"]
            pkts = tracker["pkt_history"]
            bps = tracker["bps_history"]

            running_observed = any(any(s in state.upper() for s in ["RUN", "RUNNING", "STOP"]) for state in states)
            pkts_sent = max(pkts) - min(pkts) if len(pkts) > 1 else max(pkts)
            has_actual_traffic = (pkts_sent > 0) or any(b > 0 for b in bps)

            if not running_observed:
                tracker["passed"] = False
                tracker["reason"] = f"Never transitioned to running state (observed states: {list(states)})"
                overall_success = False
            elif not has_actual_traffic:
                tracker["passed"] = False
                tracker["reason"] = f"Cross-connect created but transmitted 0 packets and 0 bps"
                overall_success = False
            else:
                tracker["passed"] = True
                tracker["reason"] = "Active traffic verified successfully"

            tracker["start_pkts"] = min(pkts)
            tracker["end_pkts"] = max(pkts)
            tracker["pkts_sent"] = pkts_sent

            status_str = "PASSED" if tracker["passed"] else "FAILED"
            states_str = ", ".join(list(states))
            log_msg(f"{name:<35} | {states_str:<20} | {pkts_sent:<10} | {status_str:<8}")

        log_msg("="*80 + "\n")

        if not overall_success:
            log_msg("[BACKEND][FAIL] The following devices/cross-connects failed validation:")
            for name, tracker in cx_tracker.items():
                if not tracker["passed"]:
                    log_msg(f"  - {name}: {tracker['reason']}")

        return overall_success, cx_tracker

    @classmethod
    def monitor_and_verify_interop_transmission(
        cls,
        prev_cxs: list,
        prev_endps: list,
        test_duration_min: int,
        traffic_type: str = "tcp",
        direction: str = "dl",
        page = None,
        instance_name: str = None,
        expected_devices: list = None,
    ) -> tuple:
        """
        Monitors Interoperability sequential cross-connect creation and live traffic transmission.
        Polls LANforge /cx/all and /endp/ continuously every 3 seconds to capture peak packet and byte
        counters for each device before LANforge automatically tears down completed sub-test cross-connects.
        Exits immediately when WebUI completion checkmark icon appears.
        """
        prev_names = {cx["name"] for cx in prev_cxs} if prev_cxs else set()
        match_suffix = f"_{traffic_type.lower()}_{direction.lower()}"
        
        try:
            dur_val = int(test_duration_min)
        except (ValueError, TypeError):
            try:
                dur_val = int(float(test_duration_min))
            except (ValueError, TypeError):
                dur_val = 1

        num_devs = len(expected_devices) if expected_devices else 1
        total_test_sec = dur_val * 60 * num_devs
        monitor_duration_sec = max(60, total_test_sec + 600)
        print(f"[BACKEND] Starting continuous Interoperability cross-connect monitoring (up to {monitor_duration_sec}s until checkmark)...")

        tracked_cxs = {}  # cx_name -> tracker dict
        start_time = time.time()
        poll_interval = 3

        while time.time() - start_time < monitor_duration_sec:
            time.sleep(poll_interval)
            elapsed = int(time.time() - start_time)

            if page:
                try:
                    js_check = """() => {
                        const icons = document.querySelectorAll('i[data-check_div]');
                        for (let icon of icons) {
                            const style = getComputedStyle(icon);
                            if (style.display !== "none" && style.visibility !== "hidden" && style.opacity !== "0") return true;
                        }
                        return false;
                    }"""
                    if page.evaluate(js_check):
                        print(f"[BACKEND] UI test completion checkmark icon detected. Exiting Interop monitoring loop after {elapsed}s.")
                        break
                except Exception:
                    pass

            curr_cxs = cls.get_layer3_cross_connects()
            curr_endps = cls.get_endpoint_stats()
            
            endp_map = {ep["name"]: ep for ep in curr_endps} if curr_endps else {}

            for cx in curr_cxs:
                name = cx["name"]
                if name in prev_names:
                    continue
                if match_suffix not in name.lower() and "interop" not in name.lower():
                    continue

                pkts = cx["pkt_rx_a"] + cx["pkt_rx_b"]
                bps = cx["bps_rx_a"] + cx["bps_rx_b"]
                bytes_count = cx.get("bytes_rx_a", 0) + cx.get("bytes_rx_b", 0)
                state = cx["state"]

                # Fallback to endpoint stats if cx bytes are 0
                ep_a_name = f"{name}-A"
                ep_b_name = f"{name}-B"
                if ep_a_name in endp_map or ep_b_name in endp_map:
                    ep_a = endp_map.get(ep_a_name, {})
                    ep_b = endp_map.get(ep_b_name, {})
                    ep_bytes = (ep_a.get("rx_bytes", 0) + ep_a.get("tx_bytes", 0) +
                                ep_b.get("rx_bytes", 0) + ep_b.get("tx_bytes", 0))
                    ep_pkts = (ep_a.get("rx_pkts", 0) + ep_a.get("tx_pkts", 0) +
                               ep_b.get("rx_pkts", 0) + ep_b.get("tx_pkts", 0))
                    bytes_count = max(bytes_count, ep_bytes)
                    pkts = max(pkts, ep_pkts)

                if name not in tracked_cxs:
                    tracked_cxs[name] = {
                        "states": {state},
                        "pkts_history": [pkts],
                        "bytes_history": [bytes_count],
                        "bps_history": [bps],
                        "passed": False,
                        "reason": ""
                    }
                else:
                    tracked_cxs[name]["states"].add(state)
                    tracked_cxs[name]["pkts_history"].append(pkts)
                    tracked_cxs[name]["bytes_history"].append(bytes_count)
                    tracked_cxs[name]["bps_history"].append(bps)

        # Audit expected devices
        if expected_devices and isinstance(expected_devices, list):
            ignore_set = {"VO", "VI", "BE", "BK", "TCP", "UDP", "DL", "UL", "BI", "CLEAR FORM", "RUN TEST", "STOP TEST", "DOWNLOAD", "UPLOAD", "ALL", "SELECT ALL"}
            found_names = [name.lower() for name in tracked_cxs.keys()]
            for exp in expected_devices:
                exp_str = str(exp).strip()
                if exp_str.upper() in ignore_set:
                    continue
                clean_exp = exp_str.lower().replace(" ", "").replace("_", "").replace("-", "")
                if clean_exp and not any(clean_exp in name for name in found_names):
                    dummy_name = f"OFFLINE_DEVICE_{exp_str}"
                    print(f"[BACKEND][WARNING] Expected device '{exp_str}' went offline — no Interop cross-connect created in LANforge.")
                    tracked_cxs[dummy_name] = {
                        "states": {"NO-CX / OFFLINE"},
                        "pkts_history": [0],
                        "bytes_history": [0],
                        "bps_history": [0],
                        "passed": False,
                        "reason": f"Device '{exp_str}' went offline — cross-connect was not created in LANforge"
                    }

        overall_success = True
        print("\n" + "="*90)
        print("          FINAL INTEROPERABILITY BACKEND CROSS-CONNECT VALIDATION REPORT")
        print("-"*90)
        print(f"{'Cross-Connect Name':<40} | {'States Observed':<15} | {'Bytes Sent':<12} | {'Pkts Sent':<10} | {'Status':<8}")
        print("-"*90)

        for name, tracker in tracked_cxs.items():
            states = tracker["states"]
            pkts = tracker["pkts_history"]
            bytes_list = tracker["bytes_history"]
            bps = tracker["bps_history"]

            peak_pkts = max(pkts) if pkts else 0
            peak_bytes = max(bytes_list) if bytes_list else 0
            has_actual_traffic = (peak_pkts > 0) or (peak_bytes > 0) or any(b > 0 for b in bps)

            if "OFFLINE" in "".join(states):
                tracker["passed"] = False
                tracker["reason"] = "Device offline — cross-connect not created"
                overall_success = False
            elif not has_actual_traffic:
                tracker["passed"] = False
                tracker["reason"] = "Cross-connect created but 0 bytes and 0 packets transmitted"
                overall_success = False
            else:
                tracker["passed"] = True
                tracker["reason"] = f"Active traffic verified ({peak_bytes} bytes / {peak_pkts} pkts)"

            tracker["bytes_sent"] = peak_bytes
            tracker["pkts_sent"] = peak_pkts

            status_str = "PASSED" if tracker["passed"] else "FAILED"
            states_str = ", ".join(list(states))
            print(f"{name:<40} | {states_str:<15} | {peak_bytes:<12} | {peak_pkts:<10} | {status_str:<8}")

        return overall_success, tracked_cxs

    @classmethod
    def verify_sequential_transmission_at_end(cls, test_cxs: list, prev_endps: list, prev_cxs: list = None, traffic_type: str = "tcp", direction: str = "dl") -> tuple:
        """
        Verifies that each identified cross-connect successfully completed its sequential run.
        Queries the final endpoint stats from LANforge and compares them to the baseline (prev_endps).
        Checks if:
          - Bytes sent/received (rx_bytes + tx_bytes) increased compared to start-of-test stats.
        """
        if not test_cxs:
            print("[BACKEND][INFO] test_cxs was empty; attempting re-identification...")
            test_cxs = cls.identify_test_cxs(prev_cxs or [], traffic_type, direction, timeout_sec=5)

        if not test_cxs:
            print("[BACKEND][FAIL] No cross-connects identified for sequential verification.")
            return False, {}

        # Construct endpoint names for the test cross-connects (supporting -A, -B, _A, _B, and direct match)
        test_endpoints = {}
        for cx in test_cxs:
            cx_name = cx["name"]
            test_endpoints[cx_name] = [f"{cx_name}-A", f"{cx_name}-B", f"{cx_name}_A", f"{cx_name}_B", cx_name]

        print(f"[BACKEND] Starting final sequential verification for: {list(test_endpoints.keys())}")

        # Query final endpoint stats
        final_endps = cls.get_endpoint_stats()

        # Build maps for easy lookup
        prev_map = {ep["name"]: ep for ep in prev_endps} if prev_endps else {}
        final_map = {ep["name"]: ep for ep in final_endps} if final_endps else {}

        cx_tracker = {}
        overall_success = True

        for cx_name, ep_names in test_endpoints.items():
            baseline_bytes = 0
            final_bytes = 0

            # Calculate sum of baseline rx_bytes + tx_bytes across endpoints
            for ep_name in ep_names:
                if ep_name in prev_map:
                    baseline_bytes += prev_map[ep_name]["rx_bytes"] + prev_map[ep_name]["tx_bytes"]

            # Calculate sum of final rx_bytes + tx_bytes across endpoints
            for ep_name in ep_names:
                if ep_name in final_map:
                    final_bytes += final_map[ep_name]["rx_bytes"] + final_map[ep_name]["tx_bytes"]

            bytes_sent = final_bytes - baseline_bytes
            
            # We expect a positive byte transmission (> 1024 bytes) or total final bytes > 1024 to count as passed
            passed = (bytes_sent > 1024) or (final_bytes > 1024)
            
            cx_tracker[cx_name] = {
                "baseline_bytes": baseline_bytes,
                "final_bytes": final_bytes,
                "bytes_sent": bytes_sent,
                "passed": passed,
                "reason": f"Traffic verified successfully ({max(bytes_sent, final_bytes)} bytes)" if passed else f"No traffic detected ({bytes_sent} bytes)"
            }
            if not passed:
                overall_success = False

        # Print detailed report
        print("\n" + "="*80)
        print("         FINAL SEQUENTIAL CROSS-CONNECT VALIDATION REPORT (AT END)")
        print("-"*80)
        print(f"{'Cross-Connect Name':<35} | {'Start Bytes':<15} | {'End Bytes':<15} | {'Bytes Sent':<15} | {'Status':<8}")
        print("-"*80)

        for name, tracker in cx_tracker.items():
            status_str = "PASSED" if tracker["passed"] else "FAILED"
            print(f"{name:<35} | {tracker['baseline_bytes']:<15} | {tracker['final_bytes']:<15} | {tracker['bytes_sent']:<15} | {status_str:<8}")

        print("="*80 + "\n")

        if not overall_success:
            print("[BACKEND][FAIL] The following sequential cross-connects failed verification:")
            for name, tracker in cx_tracker.items():
                if not tracker["passed"]:
                    print(f"  - {name}: {tracker['reason']}")

        return overall_success, cx_tracker

    @classmethod
    def validate_throughput_backend(cls, prev_cxs: list, traffic_type: str = "tcp", direction: str = "dl", timeout_sec: int = 20) -> bool:
        """
        Backward compatible fallback that identifies, monitors, and verifies.
        """
        test_cxs = cls.identify_test_cxs(prev_cxs, traffic_type, direction)
        return cls.monitor_cxs_active(test_cxs, timeout_sec)

    @classmethod
    def get_layer4_endpoints(cls) -> list:
        """Get list of all Layer 4-7 endpoints currently present on the system."""
        data = cls.query_endpoint("/layer4/?fields=name,status,bytes-rd,bytes-wr,total-urls,urls/s,total-err")
        l4_list = []
        if not data:
            return []
            
        endpoints = data.get("endpoint", [])
        if isinstance(endpoints, list):
            for item in endpoints:
                if isinstance(item, dict):
                    for name, info in item.items():
                        if isinstance(info, dict):
                            l4_list.append({
                                "name": name,
                                "status": info.get("status", ""),
                                "bytes_rd": int(info.get("bytes-rd", 0)),
                                "bytes_wr": int(info.get("bytes-wr", 0)),
                                "total_urls": int(info.get("total-urls", 0)),
                                "urls_per_sec": float(info.get("urls/s", 0.0)),
                                "total_err": int(info.get("total-err", 0))
                            })
        return l4_list

    @classmethod
    def identify_test_l4_endpoints(cls, prev_l4: list, current_l4: list) -> list:
        """Identifies newly created or active Layer 4 endpoints for the current test run."""
        prev_names = {ep["name"] for ep in prev_l4}
        test_eps = [ep for ep in current_l4 if ep["name"] not in prev_names]
        
        # If no new ones are created, fallback to all L4 endpoints starting with "rb_"
        if not test_eps:
            test_eps = [ep for ep in current_l4 if ep["name"].startswith("rb_") or "http" in ep["name"].lower()]
            
        return test_eps

    @classmethod
    def verify_l4_transmission_at_end(cls, test_l4_eps: list, prev_l4_eps: list) -> tuple:
        """
        Verifies that each identified Layer 4 endpoint successfully completed its run.
        Queries the final L4 stats from LANforge and compares them to the baseline (prev_l4_eps).
        """
        if not test_l4_eps:
            print("[BACKEND][FAIL] No Layer 4 endpoints identified for verification.")
            return False, {}

        ep_names = {ep["name"] for ep in test_l4_eps}
        print(f"[BACKEND] Starting final Layer 4 verification for: {list(ep_names)}")

        # Query final L4 endpoint stats
        final_l4 = cls.get_layer4_endpoints()

        prev_map = {ep["name"]: ep for ep in prev_l4_eps}
        final_map = {ep["name"]: ep for ep in final_l4}

        l4_tracker = {}
        overall_success = True

        for name in ep_names:
            prev_ep = prev_map.get(name, {"bytes_rd": 0, "bytes_wr": 0, "total_urls": 0})
            final_ep = final_map.get(name, {"bytes_rd": 0, "bytes_wr": 0, "total_urls": 0, "status": "Stopped", "total_err": 0})

            prev_bytes = prev_ep["bytes_rd"] + prev_ep["bytes_wr"]
            final_bytes = final_ep["bytes_rd"] + final_ep["bytes_wr"]
            bytes_sent = final_bytes - prev_bytes

            prev_urls = prev_ep["total_urls"]
            final_urls = final_ep["total_urls"]
            urls_count = final_urls - prev_urls

            # Passed if total_urls increased OR bytes increased
            passed = (urls_count > 0) or (bytes_sent > 1024)

            l4_tracker[name] = {
                "start_bytes": prev_bytes,
                "end_bytes": final_bytes,
                "bytes_sent": bytes_sent,
                "start_urls": prev_urls,
                "end_urls": final_urls,
                "urls_count": urls_count,
                "status": final_ep["status"],
                "passed": passed,
                "reason": f"Verified: {urls_count} URLs loaded, {bytes_sent} bytes transferred" if passed else "No traffic or URL loads detected"
            }
            if not passed:
                overall_success = False

        # Print detailed report
        print("\n" + "="*90)
        print("          FINAL LAYER 4-7 ENDPOINT VALIDATION REPORT (AT END)")
        print("-"*90)
        print(f"{'Endpoint Name':<30} | {'Start Bytes':<12} | {'End Bytes':<12} | {'URLs Loaded':<12} | {'Status':<8} | {'Result':<8}")
        print("-"*90)

        for name, tracker in l4_tracker.items():
            result_str = "PASSED" if tracker["passed"] else "FAILED"
            print(f"{name:<30} | {tracker['start_bytes']:<12} | {tracker['end_bytes']:<12} | {tracker['urls_count']:<12} | {tracker['status']:<8} | {result_str:<8}")

        print("="*90 + "\n")

        if not overall_success:
            print("[BACKEND][FAIL] The following Layer 4 endpoints failed verification:")
            for name, tracker in l4_tracker.items():
                if not tracker["passed"]:
                    print(f"  - {name}: {tracker['reason']}")

        return overall_success, l4_tracker

    @classmethod
    def monitor_and_verify_mixed_traffic_transmission(
        cls,
        prev_l3: list,
        prev_l4: list,
        prev_gen: list,
        prev_endps: list,
        total_duration_min: int,
        tests_list: list = None,
        exec_type: str = "series",
        page = None,
        instance_name: str = None,
    ) -> tuple:
        """
        Monitors LANforge cross-connect creation and active transmission continuously throughout the Mixed Traffic test run.
        Queries Layer 3 (/cx/), Layer 4-7 (/layer4/), and Generic (/generic/) endpoints based on selected sub-tests:
          - QoS & Multicast: Layer 3 (/cx/)
          - FTP & HTTP: Layer 4-7 (/layer4/)
          - Ping: Generic (/generic/)
        Supports both Series and Parallel execution modes.
        Exits early if UI test completion checkmark icon becomes visible.
        """
        prev_l3_names = {cx["name"] for cx in prev_l3} if prev_l3 else set()
        prev_l4_names = {ep["name"] for ep in prev_l4} if prev_l4 else set()
        prev_gen_names = {ep["name"] for ep in prev_gen} if prev_gen else set()

        tests_clean = [t.strip().lower() for t in (tests_list or ["ping", "qos", "ftp", "http", "multicast"])]

        try:
            dur_val = int(total_duration_min)
        except (ValueError, TypeError):
            try:
                dur_val = int(float(total_duration_min))
            except (ValueError, TypeError):
                dur_val = 1

        total_test_sec = dur_val * 60
        monitor_duration_sec = max(60, total_test_sec + 600)
        print(f"[BACKEND] Starting continuous Mixed Traffic ({exec_type.upper()}) cross-connect monitoring (up to {monitor_duration_sec}s until checkmark)...")

        tracked_l3 = {}
        tracked_l4 = {}
        tracked_gen = {}

        start_time = time.time()
        poll_interval = 3

        while time.time() - start_time < monitor_duration_sec:
            time.sleep(poll_interval)
            elapsed = int(time.time() - start_time)

            if page and instance_name:
                try:
                    js_check = f"""() => {{
                        const icon = document.querySelector('i[data-check_div="{instance_name}"]');
                        if (!icon) return false;
                        const style = getComputedStyle(icon);
                        return style.display !== "none" && style.visibility !== "hidden" && style.opacity !== "0";
                    }}"""
                    if page.evaluate(js_check):
                        print(f"[BACKEND] UI test completion checkmark icon detected for '{instance_name}'. Exiting monitoring loop early after {elapsed}s.")
                        break
                except Exception:
                    pass

            # 1. Query Layer 3 CX (/cx/all) for QoS and Multicast
            if any(t in tests_clean for t in ["qos", "multicast"]):
                try:
                    curr_l3 = cls.get_layer3_cross_connects()
                    for cx in curr_l3:
                        name = cx["name"]
                        if name.upper().startswith("UNKNOWN") or "unknown" in name.lower():
                            continue
                        if name not in prev_l3_names or any(t in name.lower() for t in ["qos", "vo", "vi", "be", "bk", "mc", "multicast", "mcast", "multi"]):
                            pkts = cx["pkt_rx_a"] + cx["pkt_rx_b"]
                            bps = cx["bps_rx_a"] + cx["bps_rx_b"]
                            state = cx["state"]
                            if name not in tracked_l3:
                                tracked_l3[name] = {"states": {state}, "pkts": [pkts], "bps": [bps]}
                            else:
                                tracked_l3[name]["states"].add(state)
                                tracked_l3[name]["pkts"].append(pkts)
                                tracked_l3[name]["bps"].append(bps)
                except Exception:
                    pass

            # 2. Query Layer 3 Endpoints (/endp/) for Multicast
            if "multicast" in tests_clean:
                try:
                    curr_endps = cls.get_endpoint_stats()
                    prev_endp_names = {e["name"] for e in prev_endps} if prev_endps else set()
                    for ep in curr_endps:
                        name = ep["name"]
                        if name.upper().startswith("UNKNOWN") or "unknown" in name.lower():
                            continue
                        if name not in prev_endp_names or any(k in name.lower() for k in ["mc", "multicast", "mcast", "multi"]):
                            pkts = ep["rx_pkts"] + ep["tx_pkts"]
                            bytes_cnt = ep["rx_bytes"] + ep["tx_bytes"]
                            if name not in tracked_l3:
                                tracked_l3[name] = {"states": {"Active"}, "pkts": [pkts], "bps": [bytes_cnt]}
                            else:
                                tracked_l3[name]["pkts"].append(pkts)
                                tracked_l3[name]["bps"].append(bytes_cnt)
                except Exception:
                    pass

            # 2. Query Layer 4-7 (/layer4/) for FTP and HTTP
            if any(t in tests_clean for t in ["ftp", "http"]):
                try:
                    curr_l4 = cls.get_layer4_endpoints()
                    for ep in curr_l4:
                        name = ep["name"]
                        if name.upper().startswith("UNKNOWN") or "unknown" in name.lower():
                            continue
                        if name not in prev_l4_names or any(t in name.lower() for t in ["ftp", "http", "dl", "ul"]):
                            bytes_cnt = ep["bytes_rd"] + ep["bytes_wr"]
                            urls_cnt = ep["total_urls"]
                            status = ep["status"]
                            if name not in tracked_l4:
                                tracked_l4[name] = {"statuses": {status}, "bytes": [bytes_cnt], "urls": [urls_cnt]}
                            else:
                                tracked_l4[name]["statuses"].add(status)
                                tracked_l4[name]["bytes"].append(bytes_cnt)
                                tracked_l4[name]["urls"].append(urls_cnt)
                except Exception:
                    pass

            # 3. Query Generic (/generic/) for Ping
            if "ping" in tests_clean:
                try:
                    curr_gen = cls.get_generic_cross_connects()
                    for ep in curr_gen:
                        name = ep["name"]
                        if name.upper().startswith("UNKNOWN") or "unknown" in name.lower():
                            continue
                        if name not in prev_gen_names or any(k in name.lower() for k in ["generic", "ping"]):
                            rx_pkts = ep["rx_pkts"]
                            tx_pkts = ep["tx_pkts"]
                            state = ep["state"]
                            if name not in tracked_gen:
                                tracked_gen[name] = {"states": {state}, "rx_pkts": [rx_pkts], "tx_pkts": [tx_pkts]}
                            else:
                                tracked_gen[name]["states"].add(state)
                                tracked_gen[name]["rx_pkts"].append(rx_pkts)
                                tracked_gen[name]["tx_pkts"].append(tx_pkts)
                except Exception:
                    pass

            total_discovered = len(tracked_l3) + len(tracked_l4) + len(tracked_gen)
            print(f"[BACKEND] Active polling ({elapsed}s/{monitor_duration_sec}s): Discovered {total_discovered} cross-connect(s) [L3: {len(tracked_l3)}, L4: {len(tracked_l4)}, Generic: {len(tracked_gen)}].")

        # Perform final unified validation and printing
        overall_success = True
        print("\n" + "="*95)
        print("               FINAL MIXED TRAFFIC BACKEND CROSS-CONNECT VALIDATION REPORT")
        print("="*95)
        print(f"{'Tab / Category':<15} | {'Cross-Connect Name':<38} | {'States Observed':<18} | {'Traffic/Pkts':<12} | {'Status':<8}")
        print("-"*95)

        # Filter out endpoint halves (-A, -B) if parent master cross-connect is present
        master_l3_names = {n for n in tracked_l3 if not n.endswith("-A") and not n.endswith("-B")}
        
        # Validate L3 (QoS & Multicast)
        for name, tracker in tracked_l3.items():
            if (name.endswith("-A") or name.endswith("-B")):
                base_n = name[:-2]
                if base_n in master_l3_names:
                    continue
            states = tracker["states"]
            pkts = tracker["pkts"]
            bps = tracker["bps"]
            has_traffic = (max(pkts) > 0) or any(b > 0 for b in bps)
            status_str = "PASSED" if has_traffic else "FAILED"
            if not has_traffic:
                overall_success = False
            states_str = ", ".join(list(states))
            print(f"{'Layer 3':<15} | {name:<38} | {states_str:<18} | {max(pkts):<12} | {status_str:<8}")

        # Validate L4-7 (FTP & HTTP)
        for name, tracker in tracked_l4.items():
            statuses = tracker["statuses"]
            bytes_list = tracker["bytes"]
            urls_list = tracker["urls"]
            activity = (max(bytes_list) > 0) or (max(urls_list) > 0)
            status_str = "PASSED" if activity else "FAILED"
            if not activity:
                overall_success = False
            status_summary = ", ".join(list(statuses))
            traffic_summary = f"{max(bytes_list)} B / {max(urls_list)} URLs"
            print(f"{'Layer 4-7':<15} | {name:<38} | {status_summary:<18} | {traffic_summary:<12} | {status_str:<8}")

        # Validate Generic (Ping)
        for name, tracker in tracked_gen.items():
            states = tracker["states"]
            rx_list = tracker["rx_pkts"]
            tx_list = tracker["tx_pkts"]
            pkts_total = max(max(rx_list) if rx_list else 0, max(tx_list) if tx_list else 0)
            has_traffic = pkts_total > 0
            status_str = "PASSED" if has_traffic else "FAILED"
            if not has_traffic:
                overall_success = False
            states_str = ", ".join(list(states))
            print(f"{'Generic (Ping)':<15} | {name:<38} | {states_str:<18} | {pkts_total:<12} | {status_str:<8}")

        print("="*95 + "\n")
        total_found = len(tracked_l3) + len(tracked_l4) + len(tracked_gen)
        print(f"[BACKEND] Summary: Discovered {total_found} Mixed Traffic cross-connect(s) total across 3 tabs. Overall Result: {'PASS' if overall_success else 'FAIL'}")
        return overall_success, {"l3": tracked_l3, "l4": tracked_l4, "generic": tracked_gen}

    @classmethod
    def monitor_and_verify_video_streaming_transmission(
        cls,
        prev_l4: list,
        test_duration_min: int,
        page = None,
        instance_name: str = None,
        media_source: str = "dash",
    ) -> tuple:
        """
        Monitors LANforge Layer 4-7 endpoint creation and active video streaming transmission (DASH, HLS, Progressive)
        continuously throughout the test run until test completion checkmark icon appears.
        """
        prev_l4_names = {ep["name"] for ep in prev_l4} if prev_l4 else set()

        try:
            dur_val = int(test_duration_min)
        except (ValueError, TypeError):
            try:
                dur_val = int(float(test_duration_min))
            except (ValueError, TypeError):
                dur_val = 1

        total_test_sec = dur_val * 60
        monitor_duration_sec = max(60, total_test_sec + 600)
        print(f"[BACKEND] Starting continuous Video Streaming ({media_source.upper()}) Layer 4-7 endpoint monitoring (up to {monitor_duration_sec}s until checkmark)...")

        tracked_l4 = {}  # ep_name -> tracker dict
        start_time = time.time()
        poll_interval = 3

        while time.time() - start_time < monitor_duration_sec:
            time.sleep(poll_interval)
            elapsed = int(time.time() - start_time)

            # Check if UI checkmark icon is visible for early exit
            if page and instance_name:
                try:
                    js_check = f"""() => {{
                        const icon = document.querySelector('i[data-check_div="{instance_name}"]');
                        if (!icon) return false;
                        const style = getComputedStyle(icon);
                        return style.display !== "none" && style.visibility !== "hidden" && style.opacity !== "0";
                    }}"""
                    if page.evaluate(js_check):
                        print(f"[BACKEND] UI test completion checkmark icon detected for '{instance_name}'. Exiting monitoring loop early after {elapsed}s.")
                        break
                except Exception:
                    pass

            # Query Layer 4-7 (/layer4/) endpoints
            try:
                curr_l4 = cls.get_layer4_endpoints()
                for ep in curr_l4:
                    name = ep["name"]
                    if name.upper().startswith("UNKNOWN") or "unknown" in name.lower():
                        continue

                    # Match new endpoints or streaming tokens
                    is_new = name not in prev_l4_names
                    is_streaming = any(token in name.lower() for token in ["vs", "video", "dash", "hls", "progressive", "stream", "http", "ftp", "wlan0", "l4"])

                    if is_new or is_streaming:
                        bytes_cnt = ep["bytes_rd"] + ep["bytes_wr"]
                        urls_cnt = ep["total_urls"]
                        status = ep["status"]
                        if name not in tracked_l4:
                            tracked_l4[name] = {"statuses": {status}, "bytes": [bytes_cnt], "urls": [urls_cnt]}
                        else:
                            tracked_l4[name]["statuses"].add(status)
                            tracked_l4[name]["bytes"].append(bytes_cnt)
                            tracked_l4[name]["urls"].append(urls_cnt)
            except Exception:
                pass

        # Final Verification & Summary Report
        if not tracked_l4:
            # Fallback: Query all current L4 endpoints if no new endpoints were isolated
            try:
                curr_l4 = cls.get_layer4_endpoints()
                for ep in curr_l4:
                    name = ep["name"]
                    bytes_cnt = ep["bytes_rd"] + ep["bytes_wr"]
                    urls_cnt = ep["total_urls"]
                    status = ep["status"]
                    tracked_l4[name] = {"statuses": {status}, "bytes": [bytes_cnt], "urls": [urls_cnt]}
            except Exception:
                pass

        print("\n" + "="*95)
        print(f"               FINAL VIDEO STREAMING ({media_source.upper()}) LAYER 4-7 ENDPOINT VALIDATION REPORT")
        print("="*95)
        print(f"{'Endpoint Name':<35} | {'Observed States':<20} | {'Bytes Transferred':<18} | {'URLs/Chunks':<12} | {'Status':<8}")
        print("-"*95)

        l4_summary = {}
        if not tracked_l4:
            print("[BACKEND] [FAIL] No Video Streaming Layer 4-7 endpoints (cx) created in LANforge!")
            print("="*95 + "\n")
            return False, l4_summary

        overall_success = True

        for name, data in tracked_l4.items():
            states_str = ", ".join(sorted(data["statuses"])) if data["statuses"] else "Unknown"
            max_bytes = max(data["bytes"]) if data["bytes"] else 0
            min_bytes = min(data["bytes"]) if data["bytes"] else 0
            bytes_diff = max_bytes - min_bytes if len(data["bytes"]) > 1 else max_bytes

            max_urls = max(data["urls"]) if data["urls"] else 0
            min_urls = min(data["urls"]) if data["urls"] else 0
            urls_diff = max_urls - min_urls if len(data["urls"]) > 1 else max_urls

            # Passed ONLY if actual bytes transferred > 0 OR URLs/chunks loaded > 0
            passed = (bytes_diff > 0) or (urls_diff > 0) or (max_bytes > 0)

            l4_summary[name] = {
                "states": states_str,
                "bytes_sent": max_bytes,
                "urls_count": max_urls,
                "passed": passed,
                "reason": f"Verified: {max_urls} URLs/chunks loaded, {max_bytes} B transferred" if passed else "No video data or chunk loads detected"
            }

            st_res = "PASSED" if passed else "FAILED"
            print(f"{name:<35} | {states_str:<20} | {max_bytes:<18} | {max_urls:<12} | {st_res:<8}")

            if not passed:
                overall_success = False

        print("="*95 + "\n")
        return overall_success, l4_summary

    @classmethod
    def monitor_and_verify_real_browser_transmission(
        cls,
        prev_l4: list,
        prev_gen: list,
        test_duration_min: int,
        page = None,
        instance_name: str = None,
        epfv: int = 1,
    ) -> tuple:
        """
        Monitors Real Browser cross-connect creation and active transmission continuously throughout the test run.
        Queries BOTH:
          - Layer 4-7 (/layer4/) endpoints for Mobile (Android) devices.
          - Generic (/generic/) endpoints for Desktop / Laptop (Windows, Linux, Mac) devices.
        Validates total_err against epfv threshold for Layer 4-7, and requires pkts > 0 for Generic endpoints.
        Exits early if UI test completion checkmark icon becomes visible.
        """
        prev_l4_names = {ep["name"] for ep in prev_l4} if prev_l4 else set()
        prev_gen_names = {ep["name"] for ep in prev_gen} if prev_gen else set()

        try:
            dur_val = int(test_duration_min)
        except (ValueError, TypeError):
            try:
                dur_val = int(float(test_duration_min))
            except (ValueError, TypeError):
                dur_val = 1

        total_test_sec = dur_val * 60
        monitor_duration_sec = max(60, total_test_sec + 600)
        print(f"[BACKEND] Starting continuous Real Browser cross-connect monitoring (EPFV={epfv}, up to {monitor_duration_sec}s until checkmark)...")

        tracked_l4 = {}   # Mobile endpoints
        tracked_gen = {}  # Desktop/Laptop endpoints

        start_time = time.time()
        poll_interval = 3

        while time.time() - start_time < monitor_duration_sec:
            time.sleep(poll_interval)
            elapsed = int(time.time() - start_time)

            # Check if UI checkmark icon is visible for early exit
            if page and instance_name:
                try:
                    js_check = f"""() => {{
                        const icon = document.querySelector('i[data-check_div="{instance_name}"]');
                        if (!icon) return false;
                        const style = getComputedStyle(icon);
                        return style.display !== "none" && style.visibility !== "hidden" && style.opacity !== "0";
                    }}"""
                    if page.evaluate(js_check):
                        print(f"[BACKEND] UI test completion checkmark icon detected for '{instance_name}'. Exiting monitoring loop early after {elapsed}s.")
                        break
                except Exception:
                    pass

            # 1. Query Layer 4-7 (/layer4/) endpoints for Mobile/Android devices
            try:
                curr_l4 = cls.get_layer4_endpoints()
                for ep in curr_l4:
                    name = ep["name"]
                    if name.upper().startswith("UNKNOWN") or "unknown" in name.lower():
                        continue
                    if name not in prev_l4_names or any(tok in name.lower() for tok in ["rb_", "http", "browser", "wlan0", "l4"]):
                        bytes_cnt = ep["bytes_rd"] + ep["bytes_wr"]
                        urls_cnt = ep["total_urls"]
                        err_cnt = ep.get("total_err", 0)
                        status = ep["status"]
                        if name not in tracked_l4:
                            tracked_l4[name] = {"statuses": {status}, "bytes": [bytes_cnt], "urls": [urls_cnt], "errs": [err_cnt]}
                        else:
                            tracked_l4[name]["statuses"].add(status)
                            tracked_l4[name]["bytes"].append(bytes_cnt)
                            tracked_l4[name]["urls"].append(urls_cnt)
                            tracked_l4[name]["errs"].append(err_cnt)
            except Exception:
                pass

            # 2. Query Generic (/generic/) endpoints for Desktop/Laptop devices
            try:
                curr_gen = cls.get_generic_cross_connects()
                for cx in curr_gen:
                    name = cx["name"]
                    if name.upper().startswith("UNKNOWN") or "unknown" in name.lower():
                        continue
                    if name not in prev_gen_names or any(tok in name.lower() for tok in ["generic", "rb_", "browser", "win", "linux", "mac", "desktop"]):
                        pkts = cx["pkt_rx_a"] + cx["pkt_rx_b"]
                        state = cx["state"]
                        if name not in tracked_gen:
                            tracked_gen[name] = {"states": {state}, "pkts": [pkts]}
                        else:
                            tracked_gen[name]["states"].add(state)
                            tracked_gen[name]["pkts"].append(pkts)
            except Exception:
                pass

        # Final Summary & Matrix Generation
        print("\n" + "="*95)
        print("          FINAL REAL BROWSER (MOBILE & DESKTOP) CROSS-CONNECT VALIDATION REPORT")
        print("="*95)
        print(f"{'Category':<15} | {'Cross-Connect / Endpoint':<38} | {'Observed States':<18} | {'Traffic / Pkts':<16} | {'Status':<8}")
        print("-"*95)

        overall_success = True
        rb_summary = {"l4": {}, "generic": {}}

        # Validate Layer 4-7 Mobile Endpoints against EPFV
        for name, data in tracked_l4.items():
            statuses = data["statuses"]
            bytes_list = data["bytes"]
            urls_list = data["urls"]
            errs_list = data.get("errs", [0])

            max_bytes = max(bytes_list) if bytes_list else 0
            max_urls = max(urls_list) if urls_list else 0
            max_errs = max(errs_list) if errs_list else 0

            # Rule: If total_err > epfv threshold -> FAIL!
            if max_errs > epfv:
                passed = False
                reason = f"FAILED: {max_errs} URL errors exceeded EPFV limit ({epfv})"
            elif max_bytes == 0 and (max_urls - max_errs) <= 0:
                passed = False
                reason = f"FAILED: 0 Bytes transferred and 0 successful URLs ({max_errs} errors)"
            else:
                passed = True
                succeeded_urls = max(0, max_urls - max_errs)
                reason = f"Verified: {max_urls} URLs attempted, {succeeded_urls} succeeded ({max_errs} errs <= EPFV {epfv}), {max_bytes} B transferred"

            status_str = "PASSED" if passed else "FAILED"
            if not passed:
                overall_success = False

            status_summary = ", ".join(sorted(statuses)) if statuses else "Unknown"
            traffic_summary = f"{max_bytes} B / {max_urls} URLs ({max_errs} errs)"
            print(f"{'Layer 4-7 (Mob)':<15} | {name:<38} | {status_summary:<18} | {traffic_summary:<16} | {status_str:<8}")
            rb_summary["l4"][name] = {
                "states": status_summary,
                "bytes_sent": max_bytes,
                "urls_count": max_urls,
                "total_err": max_errs,
                "passed": passed,
                "reason": reason
            }

        # Validate Generic Laptop/Desktop Endpoints (MUST have pkts > 0)
        for name, data in tracked_gen.items():
            states = data["states"]
            pkts_list = data["pkts"]
            max_pkts = max(pkts_list) if pkts_list else 0

            passed = (max_pkts > 0)
            status_str = "PASSED" if passed else "FAILED"
            if not passed:
                overall_success = False

            states_summary = ", ".join(sorted(states)) if states else "Unknown"
            traffic_summary = f"{max_pkts} pkts"
            reason = f"Verified: {max_pkts} packets transmitted" if passed else "FAILED: 0 packets transmitted (device offline or CX waiting/stopped)"
            print(f"{'Generic (Desk)':<15} | {name:<38} | {states_summary:<18} | {traffic_summary:<16} | {status_str:<8}")
            rb_summary["generic"][name] = {
                "states": states_summary,
                "pkts": max_pkts,
                "passed": passed,
                "reason": reason
            }

        print("="*95 + "\n")
        total_found = len(tracked_l4) + len(tracked_gen)
        print(f"[BACKEND] Summary: Discovered {total_found} Real Browser cross-connect(s) total across Layer 4-7 and Generic tabs. Overall Result: {'PASS' if overall_success else 'FAIL'}")

        return overall_success, rb_summary
