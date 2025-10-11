#!/usr/bin/env python3
"""
Simple Test Script for Running Services Separately
This script helps you run FastAPI and Flask services in separate terminals
"""

import os
import sys
import subprocess
import time

def run_fastapi_only():
    """Run only FastAPI service"""
    print("SUCCESS: Starting FastAPI service on port 8000...")
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    try:
        subprocess.run([
            sys.executable, "-m", "uvicorn", 
            "api.main:app", 
            "--host", "0.0.0.0", 
            "--port", "8000",
            "--reload"
        ], check=True)
    except Exception as e:
        print(f"ERROR: FastAPI service error: {e}")

def run_flask_only():
    """Run only Flask service"""
    print("SUCCESS: Starting Flask service on port 5000...")
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    try:
        subprocess.run([
            sys.executable, "app.py"
        ], check=True)
    except Exception as e:
        print(f"ERROR: Flask service error: {e}")

def main():
    """Main function"""
    print("CHOOSE: Which service to run?")
    print("1. FastAPI only (port 8000)")
    print("2. Flask only (port 5000)")
    print("3. Both services (recommended)")
    
    choice = input("Enter your choice (1/2/3): ").strip()
    
    if choice == "1":
        run_fastapi_only()
    elif choice == "2":
        run_flask_only()
    elif choice == "3":
        print("SUCCESS: Starting both services...")
        print("FastAPI will run on port 8000")
        print("Flask will run on port 5000")
        print("Open two terminals and run:")
        print("Terminal 1: python run_services.py --fastapi")
        print("Terminal 2: python run_services.py --flask")
    else:
        print("ERROR: Invalid choice. Please run again.")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        if sys.argv[1] == "--fastapi":
            run_fastapi_only()
        elif sys.argv[1] == "--flask":
            run_flask_only()
        else:
            print("ERROR: Invalid argument. Use --fastapi or --flask")
    else:
        main()
