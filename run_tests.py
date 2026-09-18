#!/usr/bin/env python3
"""
Single-Command Test Suite Runner for LANforge WebUI Automation
Path: run_tests.py

Usage:
  python run_tests.py --suite sanity
  python run_tests.py --suite regression
  python run_tests.py --suite sanity --browser firefox
"""

import argparse
import os
import subprocess
import sys
import yaml


def load_suites_config(config_path="test_suites.yaml"):
    """Load suite definitions from YAML file."""
    if not os.path.exists(config_path):
        print(f"[ERROR] Suite configuration file not found: {config_path}")
        sys.exit(1)
        
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def get_keyword_filter(label: str) -> str:
    """Builds a precise pytest -k keyword filter for security profiles and parameter labels."""
    if not label:
        return ""
    lbl = str(label).strip()
    lbl_clean = lbl.replace(" ", "_")
    upper_val = lbl_clean.upper()

    if upper_val in ["WPA2", "PSK2"]:
        return "(WPA2 and not (WPA3 or Mixed))"
    elif upper_val in ["WPA3", "PSK3"]:
        return "(WPA3 and not (WPA2 or Mixed))"
    elif upper_val in ["WPA", "PSK"]:
        return "(WPA and not (WPA2 or WPA3))"
    elif upper_val in ["WPA2/WPA3", "WPA2_WPA3", "WPA2/WPA3_MIXED", "WPA2_WPA3_MIXED"] or ("WPA2" in upper_val and "WPA3" in upper_val):
        return "(WPA2 and WPA3)"
    else:
        return lbl_clean


def main():
    parser = argparse.ArgumentParser(description="LANforge WebUI Automation Suite Runner")
    parser.add_argument("--suite", choices=["sanity", "regression"], required=True, help="Suite to run: sanity or regression")
    parser.add_argument("--browser", default="firefox", help="Browser to use (default: firefox)")
    parser.add_argument("--alluredir", default="allure-results", help="Allure results output directory (default: allure-results)")
    parser.add_argument("--repeat", type=int, default=None, help="Global repeat count for all tests in suite (e.g. --repeat 3)")
    parser.add_argument("--extra-args", default="", help="Extra Pytest arguments")
    parser.add_argument("--no-serve", action="store_true", help="Do not automatically launch Allure report server after test completion")
    args = parser.parse_args()

    suites_data = load_suites_config("test_suites.yaml")
    suite_cfg = suites_data.get(args.suite)

    if not suite_cfg:
        print(f"[ERROR] Suite '{args.suite}' not defined in test_suites.yaml.")
        sys.exit(1)

    print("\n" + "=" * 80)
    print(f"       RUNNING SUITE: {args.suite.upper()}")
    print(f"       Description  : {suite_cfg.get('description', 'N/A')}")
    print(f"       Browser      : {args.browser}")
    if args.repeat:
        print(f"       Global Repeat: {args.repeat}x per test")
    print("=" * 80 + "\n")

    # Collect test entries and repeat requirements
    test_entries = suite_cfg.get("tests", [])
    if not test_entries:
        print(f"[ERROR] No tests defined for suite '{args.suite}'.")
        sys.exit(1)

    # Initialize fresh allure results folder
    import shutil
    if os.path.exists(args.alluredir):
        shutil.rmtree(args.alluredir, ignore_errors=True)
    os.makedirs(args.alluredir, exist_ok=True)

    total_tests = len(test_entries)
    overall_exit_code = 0

    # Execute each test entry strictly in the sequential order defined in test_suites.yaml
    for idx, entry in enumerate(test_entries, 1):
        if isinstance(entry, str):
            node_id = entry
            label = None
            rep = args.repeat or 1
        elif isinstance(entry, dict):
            node_id = entry.get("node_id")
            params = entry.get("params", {})
            label = params.get("label") or params.get("security")
            rep = args.repeat or entry.get("repeat") or params.get("repeat") or 1
            rep = int(rep)
        else:
            continue

        if not node_id:
            continue

        cmd = [
            sys.executable,
            "-m",
            "pytest",
            node_id,
            f"--browser={args.browser}",
            f"--alluredir={args.alluredir}",
            "-v",
            "-s",
        ]

        if rep > 1:
            cmd.extend([f"--count={rep}"])

        if label:
            k_filter = get_keyword_filter(label)
            if k_filter:
                cmd.extend(["-k", k_filter])

        if args.extra_args:
            cmd.extend(args.extra_args.split())

        step_name = f"{node_id.split('::')[-1]} [{label}]" if label else node_id.split('::')[-1]
        print("\n" + "-" * 80)
        print(f"  STEP {idx}/{total_tests}: {step_name} (Repeat: {rep}x)")
        print(f"  Command: {' '.join(cmd)}")
        print("-" * 80 + "\n")

        res = subprocess.run(cmd)
        if res.returncode != 0:
            overall_exit_code = res.returncode

    # Post-Test Report Generation & Automatic Direct Allure Opening
    print("\n" + "=" * 80)
    print("       LAUNCHING INTERACTIVE ALLURE REPORT")
    print("=" * 80)

    # Automatically generate allure-report folder
    try:
        subprocess.run(["allure", "generate", args.alluredir, "-o", "allure-report", "--clean"], capture_output=True, text=True)
    except Exception:
        pass

    if not args.no_serve:
        print("[INFO] Opening full interactive Allure Dashboard directly in browser...")
        try:
            subprocess.run(["allure", "serve", args.alluredir])
        except FileNotFoundError:
            # Fallback to local python server if allure CLI is not in PATH
            if os.path.exists("allure-report"):
                import webbrowser
                allure_dir = os.path.abspath("allure-report")
                os.chdir(allure_dir)
                webbrowser.open("http://localhost:8080")
                subprocess.run([sys.executable, "-m", "http.server", "8080"])
    else:
        print(f"[INFO] Allure report generated. Run 'python open_report.py' anytime to view.")

    sys.exit(overall_exit_code)


if __name__ == "__main__":
    main()
