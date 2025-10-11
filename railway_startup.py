#!/usr/bin/env python3
"""
Railway-specific startup script for FastAPI
This script handles Railway deployment with proper error handling
"""

import os
import sys
import subprocess

def install_playwright_browsers():
    """Install Playwright browsers for Railway"""
    try:
        print("SUCCESS: Installing Playwright browsers...")
        subprocess.run([
            sys.executable, "-m", "playwright", "install", "chromium"
        ], check=True)
        print("SUCCESS: Playwright browsers installed")
    except Exception as e:
        print(f"WARNING: Could not install Playwright browsers: {e}")
        print("WARNING: Web scraping may not work properly")

def main():
    """Main function to start FastAPI service"""
    print("SUCCESS: Starting FastAPI service for Railway...")
    
    # Get port from Railway environment variable
    port = os.environ.get('PORT', '8000')
    
    print(f"SUCCESS: Running FastAPI on port {port}")
    
    # Change to Backend directory
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    # Install Playwright browsers
    install_playwright_browsers()
    
    # Run FastAPI app
    try:
        subprocess.run([
            sys.executable, "-m", "uvicorn", 
            "api.main:app", 
            "--host", "0.0.0.0", 
            "--port", port,
            "--workers", "1"
        ], check=True)
    except Exception as e:
        print(f"ERROR: FastAPI service error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
