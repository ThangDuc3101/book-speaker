import subprocess
import sys
import os
import venv
from pathlib import Path

def check_ffmpeg():
    print("[*] Checking for FFmpeg...")
    try:
        result = subprocess.run(['ffmpeg', '-version'], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"    [OK] FFmpeg found: {result.stdout.splitlines()[0]}")
            return True
        else:
            print("    [ERROR] FFmpeg command ran but returned an error.")
            return False
    except FileNotFoundError:
        print("    [ERROR] FFmpeg not found in PATH.")
        print("    Please install FFmpeg and add it to your system PATH.")
        print("    Download: https://ffmpeg.org/download.html")
        return False

def create_venv():
    venv_dir = Path("venv")
    if venv_dir.exists():
        print("[*] Virtual environment 'venv' already exists.")
    else:
        print("[*] Creating virtual environment 'venv'...")
        try:
            venv.create("venv", with_pip=True)
            print("    [OK] venv created successfully.")
        except Exception as e:
            print(f"    [ERROR] Failed to create venv: {e}")
            return False
    return True

def main():
    print("=== Book Speaker Setup ===\n")
    
    # 1. Check FFmpeg (Critical Requirement)
    if not check_ffmpeg():
        sys.exit(1)
        
    # 2. Setup Venv
    if not create_venv():
        sys.exit(1)
        
    # 3. Instructions
    if sys.platform == "win32":
        activate_cmd = ".\\venv\\Scripts\\activate"
    else:
        activate_cmd = "source venv/bin/activate"
        
    print("\n=== Setup Complete ===")
    print("To start developing, run:")
    print(f"    {activate_cmd}")
    print("    pip install -r requirements.txt")

if __name__ == "__main__":
    main()
