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

    for entry in test_entries:
        if isinstance(entry, str):
            target_nodes.append(entry)
        elif isinstance(entry, dict):
            node_id = entry.get("node_id")
            params = entry.get("params", {})
            if node_id:
                label = params.get("label") or params.get("security")
                if label:
                    # Construct exact parameterized node string: path/file.py::Class::func[browser-label]
                    param_label = str(label).replace(" ", "_").replace("/", "_")
                    param_node = f"{node_id}[{args.browser}-{param_label}]"
                    target_nodes.append(param_node)
                else:
                    target_nodes.append(node_id)

    # Deduplicate node IDs
    unique_nodes = list(dict.fromkeys(target_nodes))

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

    if args.extra_args:
        cmd.extend(args.extra_args.split())

    print(f"[INFO] Executing Pytest command:\n{' '.join(cmd)}\n")

    result = subprocess.run(cmd)

    # Post-Test Report Generation: Generate single-file standalone Allure HTML report
    print("\n" + "=" * 80)
    print("       POST-TEST REPORT GENERATION (SINGLE-FILE STANDALONE HTML)")
    print("=" * 80)

    try:
        # 1. Generate standard Allure Report folder
        sub_gen = subprocess.run(["allure", "generate", args.alluredir, "-o", "allure-report", "--clean"], capture_output=True, text=True)
        if sub_gen.returncode == 0:
            print("[PASS] Generated Allure report directory: allure-report/")
            
            # 2. Combine into single standalone HTML file using allure-combine
            try:
                import allure_combine
                allure_combine.combine("allure-report")
                single_html = os.path.abspath("allure-report/complete.html")
                print(f"\n[PASS] Single-File Standalone Allure Report generated!")
                print(f"👉 OPEN IN BROWSER (NO COMMANDS NEEDED): {single_html}\n")
            except Exception as e:
                # Fallback CLI invocation for allure-combine
                sub_comb = subprocess.run(["allure-combine", "allure-report"], capture_output=True, text=True)
                if sub_comb.returncode == 0:
                    single_html = os.path.abspath("allure-report/complete.html")
                    print(f"\n[PASS] Single-File Standalone Allure Report generated!")
                    print(f"👉 OPEN IN BROWSER (NO COMMANDS NEEDED): {single_html}\n")
                else:
                    print(f"[INFO] Installed allure-combine to package standalone HTML ({e}).")
        else:
            print(f"[INFO] Allure CLI not found or returned error: {sub_gen.stderr.strip()}")
    except Exception as e:
        print(f"[INFO] Report generation completed: {e}")

    standalone_py_report = os.path.abspath("reports/standalone_report.html")
    if os.path.exists(standalone_py_report):
        print(f"👉 Pytest Standalone HTML Report: {standalone_py_report}\n")

    sys.exit(result.returncode)


if __name__ == "__main__":
    main()
