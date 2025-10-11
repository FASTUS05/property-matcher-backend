#!/usr/bin/env python3
"""
Railway Deployment Startup Script
This script runs both FastAPI and Flask services simultaneously
"""

import os
import sys
import subprocess
import threading
import time
import signal
from multiprocessing import Process

def run_fastapi():
    """Run FastAPI service on port 8000"""
    try:
        print("SUCCESS: Starting FastAPI service on port 8000...")
        os.chdir(os.path.dirname(os.path.abspath(__file__)))
        
        # Check if required modules are available
        try:
            import playwright
            print("SUCCESS: Playwright is available")
        except ImportError:
            print("WARNING: Playwright not available, FastAPI will have limited functionality")
        
        subprocess.run([
            sys.executable, "-m", "uvicorn", 
            "api.main:app", 
            "--host", "0.0.0.0", 
            "--port", "8000",
            "--workers", "1"
        ], check=True)
    except Exception as e:
        print(f"ERROR: FastAPI service error: {e}")
        print("TIP: Try running: pip install playwright python-dotenv")

def run_flask():
    """Run Flask service on port 5000"""
    try:
        print("SUCCESS: Starting Flask service on port 5000...")
        os.chdir(os.path.dirname(os.path.abspath(__file__)))
        subprocess.run([
            sys.executable, "app.py"
        ], check=True)
    except Exception as e:
        print(f"ERROR: Flask service error: {e}")

def run_auth_service():
    """Run Auth service on port 8001"""
    try:
        print("SUCCESS: Starting Auth service on port 8001...")
        os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "auth_service"))
        subprocess.run([
            sys.executable, "-m", "uvicorn", 
            "app:app", 
            "--host", "0.0.0.0", 
            "--port", "8001",
            "--workers", "1"
        ], check=True)
    except Exception as e:
        print(f"ERROR: Auth service error: {e}")

def signal_handler(signum, frame):
    """Handle shutdown signals gracefully"""
    print("\nSHUTDOWN: Shutting down services...")
    sys.exit(0)

def main():
    """Main function to start all services"""
    print("STARTING: Real Estate Backend Services...")
    
    # Set up signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Get port from Railway environment variable
    port = os.environ.get('PORT', '5000')
    
    # For Railway, we'll run Flask as the main service and FastAPI as a subprocess
    if os.environ.get('RAILWAY_ENVIRONMENT'):
        print(f"RAILWAY: Running in Railway environment on port {port}")
        
        # Start FastAPI in background
        fastapi_process = Process(target=run_fastapi)
        fastapi_process.start()
        
        # Start Auth service in background  
        auth_process = Process(target=run_auth_service)
        auth_process.start()
        
        # Wait a bit for services to start
        time.sleep(3)
        
        # Run Flask as main service (Railway will route traffic to this)
        try:
            run_flask()
        except KeyboardInterrupt:
            print("\nSHUTDOWN: Shutting down...")
            fastapi_process.terminate()
            auth_process.terminate()
            fastapi_process.join()
            auth_process.join()
    else:
        # Local development - run all services
        print("LOCAL: Running in local development mode")
        
        # Start FastAPI in background
        fastapi_thread = threading.Thread(target=run_fastapi)
        fastapi_thread.daemon = True
        fastapi_thread.start()
        
        # Start Auth service in background
        auth_thread = threading.Thread(target=run_auth_service)
        auth_thread.daemon = True
        auth_thread.start()
        
        # Wait for services to start
        time.sleep(3)
        
        # Run Flask as main service
        run_flask()

if __name__ == "__main__":
    main()
