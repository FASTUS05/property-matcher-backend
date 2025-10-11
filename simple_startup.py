#!/usr/bin/env python3
"""
Simple Flask-only Startup Script for Railway
This script runs only Flask service for immediate deployment
"""

import os
import sys
import subprocess

def main():
    """Main function to start Flask service"""
    print("🏠 Starting Real Estate Backend (Flask Only)...")
    
    # Get port from Railway environment variable
    port = os.environ.get('PORT', '5000')
    
    print(f"🚀 Starting Flask service on port {port}")
    
    # Change to Backend directory
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    # Run Flask app
    try:
        subprocess.run([
            sys.executable, "app.py"
        ], check=True)
    except Exception as e:
        print(f"❌ Flask service error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
