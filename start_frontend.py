#!/usr/bin/env python3
"""
Simple script to start the Companion server and open the frontend.
"""

import subprocess
import time
import webbrowser
import os
import sys
from pathlib import Path

def main():
    print("🚀 Starting Companion Frontend...")
    print("=" * 50)
    
    # Get the current directory
    current_dir = Path(__file__).parent
    frontend_path = current_dir / "frontend.html"
    
    # Check if frontend.html exists
    if not frontend_path.exists():
        print("❌ Error: frontend.html not found!")
        print(f"Expected location: {frontend_path}")
        return
    
    print("✅ Frontend file found!")
    print(f"📁 Location: {frontend_path}")
    
    # Start the server in background
    print("\n🔧 Starting Companion server...")
    try:
        # Start the server process
        server_process = subprocess.Popen([
            sys.executable, "-m", "uvicorn", "app.main:app", 
            "--host", "0.0.0.0", "--port", "8001", "--reload"
        ], cwd=current_dir)
        
        print("✅ Server started successfully!")
        print("🌐 Server URL: http://localhost:8001")
        
        # Wait a bit for server to start
        print("⏳ Waiting for server to be ready...")
        time.sleep(3)
        
        # Open the frontend in browser
        print("\n🌐 Opening frontend in browser...")
        frontend_url = f"file://{frontend_path.absolute()}"
        webbrowser.open(frontend_url)
        
        print("✅ Frontend opened in browser!")
        print("\n📋 Instructions:")
        print("1. The frontend should now be open in your browser")
        print("2. You can chat with Kety using the interface")
        print("3. The server is running on http://localhost:8001")
        print("4. Press Ctrl+C to stop the server")
        
        # Keep the script running
        try:
            server_process.wait()
        except KeyboardInterrupt:
            print("\n🛑 Stopping server...")
            server_process.terminate()
            print("✅ Server stopped!")
            
    except Exception as e:
        print(f"❌ Error starting server: {e}")
        print("\n💡 Make sure you have:")
        print("1. Installed dependencies: pip install -r requirements.txt")
        print("2. Redis server is running")
        print("3. All required environment variables are set")

if __name__ == "__main__":
    main() 