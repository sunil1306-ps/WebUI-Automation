"""
LANforge Helper Utility — Encapsulates SSH curl queries to the LANforge REST JSON API for backend validation.
Path: utils/lanforge_helper.py
"""
import json
import subprocess
import time
from utils.config import Config


class LanforgeHelper:
    @staticmethod
    def run_ssh_cmd(cmd: str) -> str:
        """Execute a command on the LANforge machine via SSH and return stdout."""
        ssh_target = f"lanforge@{Config.LANFORGE_IP}"  # Connect to the LANforge Manager IP
        if not Config.LANFORGE_IP or not ssh_target or "@" not in ssh_target:
            # Fallback to standard ct521b-da65
            ssh_target = "lanforge@ct521b-da65"

        full_cmd = ["ssh", "-o", "StrictHostKeyChecking=no", ssh_target, cmd]
        try:
            res = subprocess.run(full_cmd, capture_output=True, text=True, timeout=15)
            if res.returncode == 0:
                return res.stdout.strip()
            else:
                print(f"[WARNING] SSH command returned non-zero code {res.returncode}. Stderr: {res.stderr}")
                return ""
        except subprocess.TimeoutExpired:
            print(f"[WARNING] SSH command timed out: {cmd}")
            return ""
        except Exception as e:
            print(f"[WARNING] Failed executing SSH command: {e}")
            return ""

    @classmethod
    def query_endpoint(cls, endpoint: str) -> dict:
        """Query a LANforge REST JSON API endpoint via SSH curl."""
        # Ensure endpoint starts with a slash
        if not endpoint.startswith("/"):
            endpoint = "/" + endpoint

        curl_cmd = f"curl -s http://localhost:8080{endpoint}"
        stdout = cls.run_ssh_cmd(curl_cmd)
        if not stdout:
            return {}

        try:
            return json.loads(stdout)
        except json.JSONDecodeError:
            # Check if it was a NOT_FOUND or empty table response
            if "NOT_FOUND" in stdout or "empty" in stdout:
                return {"interfaces": []}
            print(f"[WARNING] Failed parsing JSON from endpoint {endpoint}. Output: {stdout[:200]}")
            return {}

    @classmethod
    def get_layer3_cross_connects(cls) -> list:
        """Get list of all Layer-3 cross-connects currently present on the system."""
        data = cls.query_endpoint("/cx/")
        cx_list = []
        interfaces = data.get("interfaces", [])
        for item in interfaces:
            for cx_name, info in item.items():
                cx_list.append({
                    "name": cx_name,
                    "state": info.get("state", ""),
                    "tx_bytes": int(info.get("tx bytes", 0)),
                    "rx_bytes": int(info.get("rx bytes", 0)),
                    "tx_rate": int(info.get("tx rate (bps)", 0)),
                    "rx_rate": int(info.get("rx rate (bps)", 0)),
                    "type": "L3"
                })
        return cx_list

    @classmethod
    def get_generic_cross_connects(cls) -> list:
        """Get list of all Generic cross-connects (Type 13 - Ping) currently present on the system."""
        data = cls.query_endpoint("/cx/")
        cx_list = []
        interfaces = data.get("interfaces", [])
        for item in interfaces:
            for cx_name, info in item.items():
                is_generic = "Generic" in info.get("type", "") or info.get("type_code") == 13 or "13" in str(info.get("type", ""))
                if is_generic or cx_name.startswith("ping_") or "ping" in cx_name.lower():
                    cx_list.append({
                        "name": cx_name,
                        "state": info.get("state", ""),
                        "tx_bytes": int(info.get("tx bytes", 0)),
                        "rx_bytes": int(info.get("rx bytes", 0)),
                        "type": "Generic"
                    })
        return cx_list

    @classmethod
    def get_layer4_cross_connects(cls) -> list:
        """Get list of all Layer 4-7 cross-connects (HTTP, FTP, Video, etc.)."""
        data = cls.query_endpoint("/layer4/")
        cx_list = []
        interfaces = data.get("interfaces", [])
        for item in interfaces:
            for cx_name, info in item.items():
                cx_list.append({
                    "name": cx_name,
                    "state": info.get("state", ""),
                    "tx_bytes": int(info.get("bytes-rd", 0)) + int(info.get("bytes-wr", 0)),
                    "rx_bytes": int(info.get("bytes-rd", 0)),
                    "type": "L4"
                })
        return cx_list

    @classmethod
    def get_voip_cross_connects(cls) -> list:
        """Get list of all VoIP cross-connects."""
        data = cls.query_endpoint("/voip/")
        cx_list = []
        interfaces = data.get("interfaces", [])
        for item in interfaces:
            for cx_name, info in item.items():
                cx_list.append({
                    "name": cx_name,
                    "state": info.get("state", ""),
                    "type": "VoIP"
                })
        return cx_list

    @classmethod
    def get_all_cross_connects(cls) -> list:
        """Aggregates all cross-connects across L3, L4, VoIP, and Generic types."""
        all_cxs = []
        try:
            all_cxs.extend(cls.get_layer3_cross_connects())
        except Exception:
            pass
        try:
            all_cxs.extend(cls.get_layer4_cross_connects())
        except Exception:
            pass
        try:
            all_cxs.extend(cls.get_voip_cross_connects())
        except Exception:
            pass
        return all_cxs

    @classmethod
    def validate_throughput_backend(cls, prev_cxs: list, timeout_sec: int = 15) -> bool:
        """
        Validates that a new Throughput Layer-3 cross-connect was created,
        is in RUNNING state, and is actively transmitting traffic (bytes increasing).
        """
        print("[BACKEND] Initiating Throughput backend validation...")
        
        new_cx = None
        start_time = time.time()
        
        prev_names = {cx["name"] for cx in prev_cxs}
        
        while time.time() - start_time < timeout_sec:
            current_cxs = cls.get_layer3_cross_connects()
            candidates = [cx for cx in current_cxs if cx["name"] not in prev_names]
            
            # Look for throughput pattern (usually starts with 'wc_dl_', 'wc_ul_', 'wc_bi_')
            throughput_candidates = [
                cx for cx in candidates 
                if any(prefix in cx["name"].lower() for prefix in ["wc_dl_", "wc_ul_", "wc_bi_", "throughput"])
            ]
            
            if throughput_candidates:
                new_cx = throughput_candidates[0]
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

        # Check if state is RUNNING
        state = new_cx["state"]
        if "RUNNING" not in state.upper():
            for _ in range(5):
                time.sleep(2)
                current_cxs = cls.get_layer3_cross_connects()
                match = [cx for cx in current_cxs if cx["name"] == cx_name]
                if match and "RUNNING" in match[0]["state"].upper():
                    state = match[0]["state"]
                    break
            else:
                print(f"[BACKEND][FAIL] Cross-connect '{cx_name}' is not running. State: '{state}'")
                return False

        print(f"[BACKEND][PASS] Cross-connect '{cx_name}' is RUNNING.")

        # Check for active traffic (bytes increasing)
        initial_bytes = 0
        current_cxs = cls.get_layer3_cross_connects()
        match = [cx for cx in current_cxs if cx["name"] == cx_name]
        if match:
            initial_bytes = match[0]["tx_bytes"] + match[0]["rx_bytes"]

        print(f"[BACKEND] Initial byte counter for '{cx_name}': {initial_bytes} bytes.")
        
        time.sleep(4)
        
        current_cxs = cls.get_layer3_cross_connects()
        match = [cx for cx in current_cxs if cx["name"] == cx_name]
        if not match:
            print(f"[BACKEND][FAIL] Cross-connect '{cx_name}' disappeared during traffic test.")
            return False
            
        final_bytes = match[0]["tx_bytes"] + match[0]["rx_bytes"]
        rate_bps = max(match[0]["tx_rate"], match[0]["rx_rate"])
        
        print(f"[BACKEND] Current byte counter for '{cx_name}': {final_bytes} bytes (rate: {rate_bps} bps).")
        
        if final_bytes > initial_bytes or rate_bps > 100000:
            print(f"[BACKEND][PASS] Active traffic verified! Transmitted {final_bytes - initial_bytes} additional bytes on '{cx_name}'.")
            return True
        else:
            print(f"[BACKEND][FAIL] Stalled traffic detected. Byte counter did not increase on '{cx_name}'.")
            return False
