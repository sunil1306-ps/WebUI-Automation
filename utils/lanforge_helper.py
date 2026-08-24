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

        # Try localhost first, then fallback to Config.LANFORGE_IP
        targets = ["localhost", Config.LANFORGE_IP]
        
        for target in targets:
            url = f"http://{target}:8080{endpoint}"
            try:
                req = urllib.request.Request(url, headers={'Accept': 'application/json'})
                with urllib.request.urlopen(req, timeout=5) as response:
                    body = response.read().decode('utf-8')
                    return json.loads(body)
            except urllib.error.HTTPError as e:
                # LANforge REST API returns response payload (like status NOT_FOUND) on non-200 HTTP codes (like 404/400)
                try:
                    body = e.read().decode('utf-8')
                    data = json.loads(body)
                    if data:
                        return data
                except Exception:
                    pass
            except Exception:
                # Catch connection refused, timeouts, or DNS errors and try next target
                pass
        
        print(f"[WARNING] Local HTTP GET query failed for {endpoint}")
        return {}

    @classmethod
    def get_layer3_cross_connects(cls) -> list:
        """Get list of all Layer-3 cross-connects currently present on the system."""
        # Query with fields to retrieve operational stats
        data = cls.query_endpoint("/cx/?fields=name,state,type,pkt+rx+a,pkt+rx+b,bps+rx+a,bps+rx+b")
        cx_list = []
        if not data:
            return []

        def parse_item(name, info):
            if not isinstance(info, dict):
                return None
            return {
                "name": name,
                "state": info.get("state", ""),
                "pkt_rx_a": int(info.get("pkt rx a", 0)),
                "pkt_rx_b": int(info.get("pkt rx b", 0)),
                "bps_rx_a": int(info.get("bps rx a", 0)),
                "bps_rx_b": int(info.get("bps rx b", 0)),
                "type": info.get("type", "L3")
            }

        interfaces = data.get("interfaces", [])
        if interfaces:
            for item in interfaces:
                for cx_name, info in item.items():
                    res = parse_item(cx_name, info)
                    if res:
                        cx_list.append(res)
        else:
            # Parse directly from root dictionary
            for key, val in data.items():
                if key not in ["handler", "uri", "status", "VersionInfo", "text_records_last_updated_ms", "warnings"] and isinstance(val, dict):
                    res = parse_item(key, val)
                    if res:
                        cx_list.append(res)
        return cx_list

    @classmethod
    def get_generic_cross_connects(cls) -> list:
        """Get list of all Generic cross-connects (Type 13 - Ping) currently present on the system."""
        data = cls.query_endpoint("/cx/?fields=name,state,type")
        cx_list = []
        if not data:
            return []

        def parse_item(name, info):
            if not isinstance(info, dict):
                return None
            is_generic = "Generic" in info.get("type", "") or info.get("type_code") == 13 or "13" in str(info.get("type", ""))
            if is_generic or name.startswith("ping_") or "ping" in name.lower():
                return {
                    "name": name,
                    "state": info.get("state", ""),
                    "type": "Generic"
                }
            return None

        interfaces = data.get("interfaces", [])
        if interfaces:
            for item in interfaces:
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

        interfaces = data.get("interfaces", [])
        if interfaces:
            for item in interfaces:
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

        interfaces = data.get("interfaces", [])
        if interfaces:
            for item in interfaces:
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
    def validate_throughput_backend(cls, prev_cxs: list, traffic_type: str = "tcp", direction: str = "dl", timeout_sec: int = 20) -> bool:
        """
        Validates that a new Throughput Layer-3 cross-connect was created,
        is in RUNNING state, and is actively transmitting traffic (packets/bytes increasing).
        """
        print(f"[BACKEND] Initiating Throughput backend validation for {traffic_type.upper()} {direction.upper()}...")
        
        new_cx = None
        start_time = time.time()
        
        prev_names = {cx["name"] for cx in prev_cxs}
        match_suffix = f"_{traffic_type.lower()}_{direction.lower()}"
        
        while time.time() - start_time < timeout_sec:
            current_cxs = cls.get_layer3_cross_connects()
            candidates = [cx for cx in current_cxs if cx["name"] not in prev_names]
            
            # Check for candidate matching traffic direction suffix (e.g. '_tcp_dl')
            matching_candidates = [
                cx for cx in candidates 
                if match_suffix in cx["name"].lower()
            ]
            
            if matching_candidates:
                new_cx = matching_candidates[0]
                break
            elif candidates:
                new_cx = candidates[0]
                break
                
            time.sleep(2)
            
        if not new_cx:
            print("[BACKEND][FAIL] No new Throughput cross-connect found in the backend.")
            return False
            
        cx_name = new_cx["name"]
        print(f"[BACKEND][PASS] Identified new Throughput cross-connect: '{cx_name}'")

        # Verify state is RUNNING
        state = new_cx["state"]
        if "RUNNING" not in state.upper():
            for _ in range(6):
                time.sleep(2)
                current_cxs = cls.get_layer3_cross_connects()
                match = [cx for cx in current_cxs if cx["name"] == cx_name]
                if match and "RUNNING" in match[0]["state"].upper():
                    state = match[0]["state"]
                    new_cx = match[0]
                    break
            else:
                print(f"[BACKEND][FAIL] Cross-connect '{cx_name}' is not running. State: '{state}'")
                return False

        print(f"[BACKEND][PASS] Cross-connect '{cx_name}' is RUNNING.")

        # Check for active traffic (packet counters increasing)
        initial_pkts = new_cx["pkt_rx_a"] + new_cx["pkt_rx_b"]
        initial_bps = new_cx["bps_rx_a"] + new_cx["bps_rx_b"]

        print(f"[BACKEND] Initial stats for '{cx_name}': {initial_pkts} packets, {initial_bps} bps.")
        
        # Wait 4 seconds to observe packet transmission delta
        time.sleep(4)
        
        current_cxs = cls.get_layer3_cross_connects()
        match = [cx for cx in current_cxs if cx["name"] == cx_name]
        if not match:
            print(f"[BACKEND][FAIL] Cross-connect '{cx_name}' disappeared during traffic test.")
            return False
            
        final_pkts = match[0]["pkt_rx_a"] + match[0]["pkt_rx_b"]
        final_bps = match[0]["bps_rx_a"] + match[0]["bps_rx_b"]
        
        print(f"[BACKEND] Current stats for '{cx_name}': {final_pkts} packets, {final_bps} bps.")
        
        if final_pkts > initial_pkts or final_bps > 100000:
            print(f"[BACKEND][PASS] Active traffic verified! Packet counter increased by {final_pkts - initial_pkts} on '{cx_name}'.")
            return True
        else:
            print(f"[BACKEND][FAIL] Stalled traffic detected. Packet counter did not increase on '{cx_name}'.")
            return False
