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
    print("=" * 80 + "\n")

    # Collect test targets
    test_entries = suite_cfg.get("tests", [])
    if not test_entries:
        print(f"[ERROR] No tests defined for suite '{args.suite}'.")
        sys.exit(1)

    target_nodes = []
    k_expressions = []

    for entry in test_entries:
        if isinstance(entry, str):
            target_nodes.append(entry)
            func_name = entry.split("::")[-1]
            k_expressions.append(func_name)
        elif isinstance(entry, dict):
            node_id = entry.get("node_id")
            params = entry.get("params", {})
            if node_id:
                target_nodes.append(node_id)
                label = params.get("label") or params.get("security")
                if label:
                    k_str = str(label).replace(" ", "_").replace("/", "_")
                    k_expressions.append(k_str)
                else:
                    func_name = node_id.split("::")[-1]
                    k_expressions.append(func_name)

    # Deduplicate node IDs and keywords
    unique_nodes = list(dict.fromkeys(target_nodes))
    unique_keywords = list(dict.fromkeys(k_expressions))

    cmd = [
        sys.executable,
        "-m",
        "pytest",
        *unique_nodes,
        f"--browser={args.browser}",
        f"--alluredir={args.alluredir}",
        "--html=reports/standalone_report.html",
        "--self-contained-html",
        "-v",
        "-s",
    ]

    if unique_keywords:
        k_query = " or ".join(unique_keywords)
        cmd.extend(["-k", k_query])

    if args.extra_args:
        cmd.extend(args.extra_args.split())

    print(f"[INFO] Executing Pytest command:\n{' '.join(cmd)}\n")

    result = subprocess.run(cmd)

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

    sys.exit(result.returncode)


if __name__ == "__main__":
    main()
