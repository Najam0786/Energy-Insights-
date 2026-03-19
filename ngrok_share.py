"""
🚀 ngrok sharing script - Make your local app public like Railway API

Instructions:
1. Install ngrok: pip install pyngrok
2. Run this script
3. Share the public URL with anyone!
"""

import subprocess
import time
from pyngrok import ngrok
import streamlit as st
import socket

def get_public_url():
    """Get public URL using ngrok"""
    
    # Kill any existing ngrok processes
    try:
        subprocess.run(['taskkill', '/F', '/IM', 'ngrok.exe'], capture_output=True)
    except:
        pass
    
    # Start ngrok tunnel
    public_url = ngrok.connect(8501)
    
    print("🌐 === PUBLIC SHARING SETUP ===")
    print(f"📱 Your app is now PUBLIC!")
    print(f"🔗 Share this URL: {public_url}")
    print(f"🌍 Works from ANYWHERE in the world!")
    print(f"🚀 Just like Railway API!")
    print(f"⏰ URL will stay active while this script runs")
    print(f"🛑 Press Ctrl+C to stop sharing")
    print("=" * 40)
    
    return public_url

def get_local_ip():
    """Get local IP for local sharing"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "localhost"

if __name__ == "__main__":
    print("🚀 Starting public sharing for your Bill Calculator...")
    print("📋 This will make your local app accessible from anywhere!")
    print()
    
    # Get sharing URLs
    local_ip = get_local_ip()
    public_url = get_public_url()
    
    print(f"🏠 Local Network URL: http://{local_ip}:8501")
    print(f"🌍 Public URL (ngrok): {public_url}")
    print()
    print("💡 Share the PUBLIC URL with your audience!")
    print("📱 They can access it from anywhere in the world!")
    print("🎯 Just like your Railway API approach!")
    
    try:
        # Keep the script running to maintain the tunnel
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n🛑 Stopping public sharing...")
        ngrok.disconnect(public_url)
        print("✅ Sharing stopped!")
