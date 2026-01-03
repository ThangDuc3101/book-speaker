from src.ui.app import BookSpeakerApp
import sys
import subprocess

import shutil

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
