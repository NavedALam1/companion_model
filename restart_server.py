import subprocess
import time
import os
import signal
import sys

def restart_server():
    """Restart the FastAPI server"""
    print("Restarting Companion server...")
    
    # Kill any existing server process
    try:
        # On Windows, find and kill the process
        result = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq python.exe'], 
                              capture_output=True, text=True)
        if 'app.main' in result.stdout:
            print("Killing existing server...")
            subprocess.run(['taskkill', '/F', '/IM', 'python.exe'], 
                         capture_output=True)
            time.sleep(2)
    except Exception as e:
        print(f"Could not kill existing process: {e}")
    
    # Start the server
    print("Starting new server...")
    subprocess.Popen([sys.executable, '-m', 'app.main'], 
                    cwd=os.getcwd())
    
    print("Server restarted! Wait a few seconds and then test again.")

if __name__ == "__main__":
    restart_server() 