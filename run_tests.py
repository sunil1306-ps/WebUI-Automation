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

    # Group test items by repeat count (repeat_count -> [(node_id, keyword)])
    batches = {}

    for entry in test_entries:
        if isinstance(entry, str):
            node_id = entry
            func_name = entry.split("::")[-1]
            rep = args.repeat or 1
            batches.setdefault(rep, []).append((node_id, func_name))
        elif isinstance(entry, dict):
            node_id = entry.get("node_id")
            params = entry.get("params", {})
            rep = args.repeat or entry.get("repeat") or params.get("repeat") or 1
            rep = int(rep)
            if node_id:
                label = params.get("label") or params.get("security")
                if label:
                    k_str = str(label).replace(" ", "_").replace("/", "_")
                    if k_str == "WPA2":
                        k_str = "(WPA2 and not WPA3)"
                    batches.setdefault(rep, []).append((node_id, k_str))
                else:
                    func_name = node_id.split("::")[-1]
                    batches.setdefault(rep, []).append((node_id, func_name))

    overall_exit_code = 0

    for rep_count, items in batches.items():
        nodes = list(dict.fromkeys([item[0] for item in items]))
        keywords = list(dict.fromkeys([item[1] for item in items]))

        cmd = [
            sys.executable,
            "-m",
            "pytest",
            *nodes,
            f"--browser={args.browser}",
            f"--alluredir={args.alluredir}",
            "--html=reports/standalone_report.html",
            "--self-contained-html",
            "-v",
            "-s",
        ]

        if rep_count > 1:
            cmd.extend([f"--count={rep_count}"])

        if keywords:
            k_query = " or ".join(keywords)
            cmd.extend(["-k", k_query])

        if args.extra_args:
            cmd.extend(args.extra_args.split())

        print(f"[INFO] Executing Pytest command (Repeat Count: {rep_count}x):\n{' '.join(cmd)}\n")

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
