#!/bin/bash
# Deployment script for YouTube Clipper

set -e

echo "🎬 YouTube Clipper - Deployment Script"
echo "======================================="

# Configuration
APP_NAME="youtube-clipper"
APP_DIR="/opt/$APP_NAME"
USER="www-data"

# Check if running as root
if [ "$EUID" -ne 0 ]; then 
    echo "❌ Please run as root or with sudo"
    exit 1
fi

# Install dependencies
echo "📦 Installing dependencies..."
apt-get update

# Install Python
apt-get install -y python3 python3-venv python3-pip curl

# Install FFmpeg
echo "🎥 Installing FFmpeg..."
apt-get install -y ffmpeg

# Verify FFmpeg installation
if ! command -v ffmpeg &> /dev/null; then
    echo "❌ FFmpeg installation failed"
    exit 1
fi
ffmpeg -version | head -1

# Create app directory
echo "📁 Creating app directory..."
mkdir -p $APP_DIR
cd $APP_DIR

# Create Python virtual environment
echo "🐍 Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install Python packages
echo "📥 Installing Python packages..."
pip install --upgrade pip
pip install -r requirements.txt

# Create downloads directory
mkdir -p downloads
chown -R $USER:$USER downloads

# Setup systemd service (optional)
if [ -f "youtube-clipper.service" ]; then
    echo "🔧 Setting up systemd service..."
    cp youtube-clipper.service /etc/systemd/system/
    systemctl daemon-reload
    systemctl enable youtube-clipper
    echo "Service installed. Start with: sudo systemctl start youtube-clipper"
fi

# Setup Caddy (optional)
if command -v caddy &> /dev/null && [ -f "Caddyfile" ]; then
    echo "🌐 Setting up Caddy..."
    cp Caddyfile /etc/caddy/
    systemctl reload caddy
fi

echo ""
echo "✅ Deployment completed!"
echo ""
echo "Next steps:"
echo "1. Edit configuration if needed"
echo "2. Start the service: sudo systemctl start youtube-clipper"
echo "3. Check status: sudo systemctl status youtube-clipper"
echo "4. View logs: sudo journalctl -u youtube-clipper -f"
