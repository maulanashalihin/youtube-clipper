# 🚀 Deployment Guide - YouTube Clipper

Panduan lengkap untuk deploy YouTube Clipper ke VPS.

## 📋 Prerequisites

- VPS dengan OS: Ubuntu 20.04/22.04 LTS (recommended)
- RAM minimal: 1GB (2GB+ recommended untuk video HD)
- Storage: Minimal 10GB free space
- Domain (optional tapi recommended untuk HTTPS)

---

## 🔧 Method 1: Manual Deployment (Recommended)

### Step 1: Setup VPS

```bash
# SSH ke VPS
ssh root@your-vps-ip

# Update system
apt-get update && apt-get upgrade -y

# Install dependencies
apt-get install -y python3 python3-pip python3-venv ffmpeg curl git

# Verify installations
python3 --version
ffmpeg -version | head -1
```

### Step 2: Create App Directory

```bash
# Create directory
mkdir -p /opt/youtube-clipper
cd /opt/youtube-clipper

# Clone/copy files (if using git)
git clone <your-repo> .

# OR copy files manually using scp from local:
# scp -r * root@your-vps-ip:/opt/youtube-clipper/
```

### Step 3: Setup Python Environment

```bash
cd /opt/youtube-clipper

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# Create downloads folder
mkdir -p downloads
chmod 755 downloads
```

### Step 4: Run the App

**Option A: Direct run (for testing)**
```bash
cd /opt/youtube-clipper
source venv/bin/activate
uvicorn main:app --host 0.0.0.0 --port 8000
```

**Option B: Using systemd service (recommended for production)**

```bash
# Copy service file
cp youtube-clipper.service /etc/systemd/system/

# Edit service file if needed (change user, paths, etc.)
nano /etc/systemd/system/youtube-clipper.service

# Reload systemd
systemctl daemon-reload

# Enable and start service
systemctl enable youtube-clipper
systemctl start youtube-clipper

# Check status
systemctl status youtube-clipper

# View logs
journalctl -u youtube-clipper -f
```

---

## 🐳 Method 2: Docker Deployment

### Step 1: Install Docker & Docker Compose

```bash
# Install Docker
curl -fsSL https://get.docker.com | sh

# Install Docker Compose
apt-get install -y docker-compose-plugin

# OR old way:
apt-get install -y docker-compose

# Add user to docker group
usermod -aG docker $USER
newgrp docker
```

### Step 2: Deploy with Docker

```bash
cd /opt/youtube-clipper

# Build and run
docker-compose up -d --build

# Check logs
docker-compose logs -f

# Stop
docker-compose down

# Restart
docker-compose restart
```

### Docker with Nginx (for production)

```bash
# Edit docker-compose.yml to enable nginx profile
# Then run:
docker-compose --profile with-nginx up -d --build
```

---

## 🌐 Method 3: Setup Reverse Proxy with SSL

### Using Caddy (Recommended - Auto HTTPS)

```bash
# Install Caddy
apt-get install -y debian-keyring debian-archive-keyring apt-transport-https
curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/gpg.key' | gpg --dearmor -o /usr/share/keyrings/caddy-stable-archive-keyring.gpg
curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/debian.deb.txt' | tee /etc/apt/sources.list.d/caddy-stable.list
apt-get update
apt-get install -y caddy

# Copy config
cp Caddyfile /etc/caddy/

# Edit your domain
nano /etc/caddy/Caddyfile
# Change 'your-domain.com' to your actual domain

# Reload Caddy
systemctl reload caddy

# Enable Caddy
systemctl enable caddy
```

### Using Nginx

```bash
# Install Nginx
apt-get install -y nginx

# Copy config
cp nginx.conf /etc/nginx/

# Test config
nginx -t

# Reload Nginx
systemctl reload nginx

# Enable Nginx
systemctl enable nginx
```

### SSL with Certbot (Nginx)

```bash
# Install Certbot
apt-get install -y certbot python3-certbot-nginx

# Obtain certificate
certbot --nginx -d your-domain.com

# Auto-renewal test
certbot renew --dry-run
```

---

## 🔒 Security Considerations

### 1. Firewall (UFW)

```bash
# Install and enable UFW
apt-get install -y ufw
ufw default deny incoming
ufw default allow outgoing

# Allow SSH, HTTP, HTTPS
ufw allow ssh
ufw allow 80/tcp
ufw allow 443/tcp

# Enable firewall
ufw enable

# Check status
ufw status
```

### 2. Rate Limiting

The nginx config includes rate limiting:
- API endpoints: 5 requests/minute
- Downloads: 10 requests/minute

### 3. File Cleanup

The app automatically cleans files older than 1 hour. For additional cleanup:

```bash
# Add to crontab for extra cleanup
echo "0 * * * * find /opt/youtube-clipper/downloads -type f -mmin +60 -delete" | crontab -
```

---

## 📊 Monitoring

### Check App Status

```bash
# If using systemd
systemctl status youtube-clipper

# View logs
journalctl -u youtube-clipper -n 100 -f

# If using Docker
docker-compose ps
docker-compose logs -f
```

### Resource Usage

```bash
# Check disk space
df -h

# Check memory
free -h

# Check CPU
top

# Check app processes
ps aux | grep python
```

---

## 🔄 Updates

### Update Application

```bash
cd /opt/youtube-clipper

# Pull latest changes (if using git)
git pull

# Update dependencies
source venv/bin/activate
pip install -r requirements.txt

# Restart service
systemctl restart youtube-clipper

# OR if using Docker
docker-compose down
docker-compose up -d --build
```

---

## 🛠️ Troubleshooting

### App won't start

```bash
# Check Python
python3 --version
which python3

# Check dependencies
pip list | grep -E "fastapi|uvicorn|yt-dlp"

# Test manually
source venv/bin/activate
python3 -c "import main; print('OK')"
uvicorn main:app --host 0.0.0.0 --port 8000
```

### FFmpeg not found

```bash
# Check FFmpeg
which ffmpeg
ffmpeg -version

# If not found, install:
apt-get install -y ffmpeg
```

### Permission denied

```bash
# Fix permissions
chown -R www-data:www-data /opt/youtube-clipper
chmod -R 755 /opt/youtube-clipper/downloads
```

### Port already in use

```bash
# Find process using port 8000
lsof -i :8000

# Kill it
kill -9 <PID>

# OR change port in service/config
```

### Video download fails

```bash
# Check yt-dlp version
yt-dlp --version

# Update yt-dlp
pip install -U yt-dlp

# Test yt-dlp directly
yt-dlp -f best "https://www.youtube.com/watch?v=..."
```

---

## 💡 Optimization Tips

### 1. Increase Swap (for low RAM VPS)

```bash
# Create 2GB swap
fallocate -l 2G /swapfile
chmod 600 /swapfile
mkswap /swapfile
swapon /swapfile

# Make permanent
echo '/swapfile none swap sw 0 0' | tee -a /etc/fstab
```

### 2. Use tmpfs for downloads (faster I/O)

```bash
# Mount downloads as tmpfs (RAM disk)
# Add to /etc/fstab:
# tmpfs /opt/youtube-clipper/downloads tmpfs size=1G,mode=0755 0 0
```

### 3. Enable gzip compression (already in nginx config)

### 4. Use CDN for static files (optional)

---

## 📁 File Structure on VPS

```
/opt/youtube-clipper/
├── main.py                 # Main application
├── requirements.txt        # Python dependencies
├── venv/                   # Virtual environment
├── downloads/              # Downloaded clips
├── logs/                   # Application logs
├── youtube-clipper.service # Systemd service file
├── nginx.conf             # Nginx config (optional)
├── Caddyfile              # Caddy config (optional)
└── Dockerfile             # Docker config (optional)
```

---

## 🌎 Domain Setup

### DNS Configuration

Point your domain to VPS IP:

```
Type: A
Name: @ (or clipper)
Value: YOUR_VPS_IP
TTL: 3600
```

Wait for DNS propagation (can take up to 24 hours, usually 5-30 minutes).

---

## ✅ Deployment Checklist

- [ ] VPS provisioned and accessible
- [ ] Domain pointing to VPS (optional)
- [ ] Dependencies installed (Python, FFmpeg)
- [ ] App files deployed to `/opt/youtube-clipper`
- [ ] Python environment set up
- [ ] Service running (systemd or Docker)
- [ ] Reverse proxy configured (optional)
- [ ] SSL certificate installed (optional)
- [ ] Firewall configured
- [ ] Tested downloading and clipping video

---

## 🆘 Getting Help

If you encounter issues:

1. Check logs: `journalctl -u youtube-clipper -f`
2. Verify FFmpeg: `ffmpeg -version`
3. Test yt-dlp: `yt-dlp --version`
4. Check ports: `netstat -tlnp | grep 8000`

---

## 💰 Cost Estimation

| Provider | Specs | Estimated Cost/Month |
|----------|-------|---------------------|
| DigitalOcean | 2GB RAM, 1 vCPU | ~$12 |
| Linode | 2GB RAM, 1 vCPU | ~$12 |
| Hetzner | 4GB RAM, 2 vCPU | ~€6 |
| AWS Lightsail | 2GB RAM, 1 vCPU | ~$10 |
| Vultr | 2GB RAM, 1 vCPU | ~$10 |

---

**Happy Deploying! 🚀**
