#!/usr/bin/env python3
"""
Unified Railway startup script for FastAPI or Flask
Starts FastAPI (main backend) or Flask (frontend) depending on env variable
"""

import os
import sys
import subprocess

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

def start_fastapi():
    """Start the FastAPI backend"""
    port = str(os.environ.get("PORT", "8000"))
    print(f"🚀 Starting FastAPI on port {port}...")
    subprocess.run([
        sys.executable, "-m", "uvicorn",
        "api.main:app", "--host", "0.0.0.0", "--port", port
    ], check=True)

def start_flask():
    """Start the Flask frontend"""
    port = str(os.environ.get("PORT", "5000"))
    print(f"🚀 Starting Flask on port {port}...")
    subprocess.run([
        sys.executable, "app.py"
    ], check=True)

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
