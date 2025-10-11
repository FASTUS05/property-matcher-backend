#!/usr/bin/env python3
"""
Unified Railway startup script for FastAPI or Flask
Starts FastAPI (main backend) or Flask (frontend) depending on env variable
Includes built-in health check for Railway
"""

import os
import sys
import subprocess
import time
import requests


def install_playwright_browsers():
    """Install Playwright browsers for web scraping (optional)"""
    try:
        print("Installing Playwright browsers...")
        subprocess.run(
            [sys.executable, "-m", "playwright", "install", "chromium"],
            check=True
        )
        print("Playwright browsers installed successfully ✅")
    except Exception as e:
        print(f"⚠️ Skipping Playwright install: {e}")


def check_health(port: str):
    """Check local health endpoint to confirm the app started"""
    url = f"http://127.0.0.1:{port}/health"
    print(f"🔍 Checking health at {url} ...")

    for i in range(20):  # retry up to 20 times (approx 40 seconds)
        try:
            response = requests.get(url)
            if response.status_code == 200:
                print("✅ Health check passed! App is running successfully.")
                return True
        except Exception:
            pass
        print(f"⏳ Waiting for service to start... ({i+1}/20)")
        time.sleep(2)

    print("❌ Health check failed after multiple attempts.")
    return False


def start_fastapi():
    """Start the FastAPI backend"""
    port = str(os.environ.get("PORT", "8000"))
    print(f"🚀 Starting FastAPI on port {port}...")

    # Start FastAPI server as subprocess
    process = subprocess.Popen([
        sys.executable, "-m", "uvicorn",
        "api.main:app", "--host", "0.0.0.0", "--port", port
    ])

    # Wait until health check passes
    if check_health(port):
        process.wait()
    else:
        process.terminate()
        sys.exit(1)


def start_flask():
    """Start the Flask frontend"""
    port = str(os.environ.get("PORT", "5000"))
    print(f"🚀 Starting Flask on port {port}...")

    process = subprocess.Popen([sys.executable, "app.py"])

    if check_health(port):
        process.wait()
    else:
        process.terminate()
        sys.exit(1)


def main():
    service = os.environ.get("RUN_SERVICE", "fastapi").lower()
    print(f"RUN_SERVICE={service}")

    # Install browsers (optional)
    install_playwright_browsers()

    # Run the selected service
    if service == "flask":
        start_flask()
    else:
        start_fastapi()


if __name__ == "__main__":
    main()
