#!/usr/bin/env python3
"""
Energy Insights Dashboard Launcher
Simple script to run the Streamlit dashboard with proper setup
"""

import subprocess
import sys
import os

def main():
    """Launch the Streamlit dashboard"""
    print("🚀 Starting Energy Insights Dashboard...")
    print("📊 Loading energy consumption data...")
    print("⚡ Initializing interactive visualizations...")
    print()
    
    # Check if app.py exists
    if not os.path.exists("app.py"):
        print("❌ Error: app.py not found in current directory")
        sys.exit(1)
    
    # Run streamlit
    try:
        subprocess.run([sys.executable, "-m", "streamlit", "run", "app.py"], check=True)
    except subprocess.CalledProcessError:
        print("❌ Error: Failed to run Streamlit dashboard")
        print("💡 Make sure you have installed the requirements:")
        print("   pip install -r requirements.txt")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n👋 Dashboard stopped by user")

if __name__ == "__main__":
    main()
