#!/usr/bin/env python3
"""
FastAPI-Only Startup Script for Railway
This script runs only FastAPI service for Railway deployment
"""

import os
import sys
import subprocess

def main():
    """Main function to start FastAPI service"""
    print("SUCCESS: Starting FastAPI service for Railway...")
    
    # Get port from Railway environment variable
    port = os.environ.get('PORT', '8000')
    
    print(f"SUCCESS: Running FastAPI on port {port}")
    
    # Change to Backend directory
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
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
