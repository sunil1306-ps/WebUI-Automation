#!/usr/bin/env python3
"""
Interactive Allure Report Launcher
Path: open_report.py

Usage:
  python open_report.py
"""

import os
import sys
import subprocess
import webbrowser


def main():
    allure_results = "allure-results"
    allure_report = "allure-report"

    print("\n" + "=" * 80)
    print("       OPENING INTERACTIVE ALLURE REPORT")
    print("=" * 80 + "\n")

    # If Allure CLI is available, run allure serve
    try:
        print("[INFO] Launching Allure server...")
        subprocess.run(["allure", "serve", allure_results])
        sys.exit(0)
    except FileNotFoundError:
        pass

    # Fallback to python http.server if allure CLI is not in PATH
    if os.path.exists(allure_report):
        print("[INFO] Opening Allure report via local server at http://localhost:8080...")
        allure_dir = os.path.abspath(allure_report)
        os.chdir(allure_dir)
        webbrowser.open("http://localhost:8080")
        subprocess.run([sys.executable, "-m", "http.server", "8080"])
    else:
        print("[ERROR] Neither allure-results nor allure-report directory found.")
        sys.exit(1)


if __name__ == "__main__":
    main()
