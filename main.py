from src.ui.app import BookSpeakerApp
import sys
import subprocess
import os

import shutil

# PyInstaller creates a temp folder and stores path in _MEIPASS
# Add it to PATH so ffmpeg can be found
if getattr(sys, 'frozen', False):
    # Running in PyInstaller bundle
    bundle_dir = sys._MEIPASS
    # Add bundle dir to PATH so subprocess can find ffmpeg/ffplay
    os.environ['PATH'] = bundle_dir + os.pathsep + os.environ.get('PATH', '')

def check_ffmpeg():
    # F7 Fix: Use shutil.which for cleaner check
    return shutil.which("ffmpeg") is not None

def main():
    if not check_ffmpeg():
        print("CRITICAL ERROR: FFmpeg not found.")
        print("Please install FFmpeg to use Book Speaker.")
        sys.exit(1)

    app = BookSpeakerApp()
    app.run()

if __name__ == "__main__":
    main()
