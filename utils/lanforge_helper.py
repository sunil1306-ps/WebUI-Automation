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
    def get_endpoint_stats(cls) -> list:
        """Get list of all endpoints and their detailed tx/rx bytes/packets stats."""
        data = cls.query_endpoint("/endp/?fields=name,rx+bytes,tx+bytes,rx+pdus,tx+pdus")
        endp_list = []
        if not data:
            return []
            
        endpoints = data.get("endpoint", [])
        if isinstance(endpoints, list):
            for item in endpoints:
                if isinstance(item, dict):
                    for name, info in item.items():
                        if isinstance(info, dict):
                            endp_list.append({
                                "name": name,
                                "rx_bytes": int(info.get("rx bytes", 0)),
                                "tx_bytes": int(info.get("tx bytes", 0)),
                                "rx_pkts": int(info.get("rx pdus", 0)),
                                "tx_pkts": int(info.get("tx pdus", 0))
                            })
        return endp_list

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
    def identify_test_cxs(cls, prev_cxs: list, traffic_type: str, direction: str) -> list:
        """
        Identify the newly created cross-connects for this test by comparing against prev_cxs.
        Filters by traffic_type and direction suffix (e.g. '_tcp_dl').
        """
        prev_names = {cx["name"] for cx in prev_cxs}
        current_cxs = cls.get_layer3_cross_connects()
        
        candidates = [cx for cx in current_cxs if cx["name"] not in prev_names]
        match_suffix = f"_{traffic_type.lower()}_{direction.lower()}"
        
        matching = [
            cx for cx in candidates
            if match_suffix in cx["name"].lower()
        ]
        
        # If no suffix matches, but there are new candidates, return them as fallback
        if not matching and candidates:
            return candidates
        return matching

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
    def monitor_and_verify_throughput_transmission(cls, test_cxs: list, test_duration_min: int) -> tuple:
        """
        Monitors the identified cross-connects during the active test run.
        Polls periodically to verify:
          - Each CX transitions to a running state ('Run' / 'RUNNING').
          - Each CX actively transmits traffic (packet counter increases).
        Returns:
          - overall_success (bool): True if ALL cross-connects passed.
          - results_summary (dict): Detailed stats and pass/fail state for each CX.
        """
        if not test_cxs:
            print("[BACKEND][FAIL] No cross-connects identified for monitoring.")
            return False, {}

        cx_names = {cx["name"] for cx in test_cxs}
        print(f"[BACKEND] Starting active transmission monitoring for: {list(cx_names)}")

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

        # Calculate duration of the monitoring loop (minimum of 90 seconds or test duration - 5 seconds)
        total_test_sec = test_duration_min * 60
        monitor_duration_sec = min(90, total_test_sec - 5)
        if monitor_duration_sec < 10:
            monitor_duration_sec = total_test_sec

        print(f"[BACKEND] Will poll cross-connect stats for {monitor_duration_sec} seconds...")

        poll_interval = 5
        start_time = time.time()

        while time.time() - start_time < monitor_duration_sec:
            time.sleep(poll_interval)
            current_cxs = cls.get_layer3_cross_connects()
            
            for cx in current_cxs:
                name = cx["name"]
                if name in cx_names:
                    tracker = cx_tracker[name]
                    tracker["states"].add(cx["state"])
                    tracker["pkt_history"].append(cx["pkt_rx_a"] + cx["pkt_rx_b"])
                    tracker["bps_history"].append(cx["bps_rx_a"] + cx["bps_rx_b"])

        # Perform final analysis for each tracked cross-connect
        overall_success = True
        print("\n" + "="*80)
        print("                 BACKEND CROSS-CONNECT VALIDATION REPORT")
        print("-"*80)
        print(f"{'Cross-Connect Name':<35} | {'States Observed':<20} | {'Pkts Sent':<10} | {'Status':<8}")
        print("-"*80)

        for name, tracker in cx_tracker.items():
            states = tracker["states"]
            pkts = tracker["pkt_history"]
            bps = tracker["bps_history"]

            # 1. Check if transitioned to a running state at least once
            running_observed = any(any(s in state.upper() for s in ["RUN", "RUNNING"]) for state in states)
            
            # 2. Check for active traffic (packets increased or bitrate > 100kbps observed)
            traffic_observed = (pkts[-1] > pkts[0]) or any(b > 100000 for b in bps)
            pkts_sent = pkts[-1] - pkts[0]

            if not running_observed:
                tracker["passed"] = False
                tracker["reason"] = f"Never transitioned to running state (observed states: {list(states)})"
                overall_success = False
            elif not traffic_observed:
                tracker["passed"] = False
                tracker["reason"] = f"Running but no traffic transmitted (packets started and ended at {pkts[0]})"
                overall_success = False
            else:
                tracker["passed"] = True
                tracker["reason"] = "Active traffic verified successfully"

            status_str = "PASSED" if tracker["passed"] else "FAILED"
            states_str = ", ".join(list(states))
            print(f"{name:<35} | {states_str:<20} | {pkts_sent:<10} | {status_str:<8}")

        print("="*80 + "\n")

        # Print failure details if any
        if not overall_success:
            print("[BACKEND][FAIL] The following devices/cross-connects failed validation:")
            for name, tracker in cx_tracker.items():
                if not tracker["passed"]:
                    print(f"  - {name}: {tracker['reason']}")

        return overall_success, cx_tracker

    @classmethod
    def verify_sequential_transmission_at_end(cls, test_cxs: list, prev_endps: list) -> tuple:
        """
        Verifies that each identified cross-connect successfully completed its sequential run.
        Queries the final endpoint stats from LANforge and compares them to the baseline (prev_endps).
        Checks if:
          - Bytes sent/received (rx_bytes + tx_bytes) increased compared to start-of-test stats.
        """
        if not test_cxs:
            print("[BACKEND][FAIL] No cross-connects identified for sequential verification.")
            return False, {}

        # Construct endpoint names for the test cross-connects
        test_endpoints = {}
        for cx in test_cxs:
            cx_name = cx["name"]
            # Typically named {cx_name}-A and {cx_name}-B
            test_endpoints[cx_name] = [f"{cx_name}-A", f"{cx_name}-B"]

        print(f"[BACKEND] Starting final sequential verification for: {list(test_endpoints.keys())}")

        # Query final endpoint stats
        final_endps = cls.get_endpoint_stats()

        # Build maps for easy lookup
        prev_map = {ep["name"]: ep for ep in prev_endps}
        final_map = {ep["name"]: ep for ep in final_endps}

        cx_tracker = {}
        overall_success = True

        for cx_name, ep_names in test_endpoints.items():
            baseline_bytes = 0
            final_bytes = 0

            # Calculate sum of baseline rx_bytes + tx_bytes across both endpoints A and B
            for ep_name in ep_names:
                if ep_name in prev_map:
                    baseline_bytes += prev_map[ep_name]["rx_bytes"] + prev_map[ep_name]["tx_bytes"]

            # Calculate sum of final rx_bytes + tx_bytes across both endpoints A and B
            for ep_name in ep_names:
                if ep_name in final_map:
                    final_bytes += final_map[ep_name]["rx_bytes"] + final_map[ep_name]["tx_bytes"]

            bytes_sent = final_bytes - baseline_bytes
            
            # We expect a non-trivial bytes transmission (e.g. > 10 KB / 10240 bytes) to count as passed
            passed = bytes_sent > 10240
            
            cx_tracker[cx_name] = {
                "baseline_bytes": baseline_bytes,
                "final_bytes": final_bytes,
                "bytes_sent": bytes_sent,
                "passed": passed,
                "reason": "Traffic verified successfully" if passed else "No traffic detected at end of sequential test"
            }
            if not passed:
                overall_success = False

        # Print detailed report
        print("\n" + "="*80)
        print("         FINAL SEQUENTIAL CROSS-CONNECT VALIDATION REPORT (AT END)")
        print("-"*80)
        print(f"{'Cross-Connect Name':<35} | {'Start (MB)':<12} | {'End (MB)':<12} | {'Sent (MB)':<12} | {'Status':<8}")
        print("-"*80)

        for name, tracker in cx_tracker.items():
            status_str = "PASSED" if tracker["passed"] else "FAILED"
            start_mb = tracker["baseline_bytes"] / (1024 * 1024)
            end_mb = tracker["final_bytes"] / (1024 * 1024)
            sent_mb = tracker["bytes_sent"] / (1024 * 1024)
            print(f"{name:<35} | {start_mb:<12.2f} | {end_mb:<12.2f} | {sent_mb:<12.2f} | {status_str:<8}")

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
