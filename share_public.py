import streamlit as st
import socket
import requests
import json
from flask import Flask, Response

# Get local IP
def get_local_ip():
    try:
        # Connect to Google DNS to get local IP
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "127.0.0.1"

# Create a simple Flask proxy
app = Flask(__name__)

@app.route('/')
def proxy():
    try:
        # Forward to Streamlit
        response = requests.get('http://localhost:8501', stream=True)
        return Response(response.content, response.status_code, dict(response.headers))
    except:
        return "Streamlit app not running. Start it first with: streamlit run app_calculator.py"

if __name__ == "__main__":
    local_ip = get_local_ip()
    port = 8080
    
    print(f"🌐 Share this URL: http://{local_ip}:{port}")
    print(f"📱 Works on any device on your network!")
    print(f"🚀 Like the railway API approach!")
    
    app.run(host='0.0.0.0', port=port, debug=False)
