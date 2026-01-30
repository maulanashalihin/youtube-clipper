#!/usr/bin/env python3
"""
YouTube Clipper - Startup Script
"""

import subprocess
import sys
import os

def check_ffmpeg():
    """Check if ffmpeg is installed"""
    try:
        result = subprocess.run(
            ["ffmpeg", "-version"],
            capture_output=True,
            text=True
        )
        return result.returncode == 0
    except FileNotFoundError:
        return False

def install_requirements():
    """Install required packages"""
    print("📦 Installing requirements...")
    subprocess.run(
        [sys.executable, "-m", "pip", "install", "-r", "requirements.txt"],
        check=True
    )
    print("✅ Requirements installed!")

def main():
    print("🎬 YouTube Clipper - Starting up...")
    print("=" * 50)
    
    # Check ffmpeg
    if not check_ffmpeg():
        print("❌ FFmpeg tidak ditemukan!")
        print("Silakan install FFmpeg terlebih dahulu:")
        print("")
        print("  macOS: brew install ffmpeg")
        print("  Ubuntu/Debian: sudo apt-get install ffmpeg")
        print("  Windows: Download dari https://ffmpeg.org/download.html")
        sys.exit(1)
    
    print("✅ FFmpeg ditemukan!")
    
    # Install requirements if needed
    try:
        import fastapi
        import yt_dlp
    except ImportError:
        install_requirements()
    
    # Create downloads directory
    os.makedirs("downloads", exist_ok=True)
    
    print("🚀 Starting server...")
    print("Buka browser dan akses: http://localhost:8000")
    print("=" * 50)
    
    # Run server
    subprocess.run([
        sys.executable, "-m", "uvicorn", 
        "main:app", 
        "--host", "0.0.0.0", 
        "--port", "8000",
        "--reload"
    ])

if __name__ == "__main__":
    main()
