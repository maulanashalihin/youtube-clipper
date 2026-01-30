# 🎬 YouTube Clipper

Aplikasi web untuk mendownload dan memotong video YouTube dengan kualitas Full HD (1080p).

## ✨ Fitur

- 🎥 Download video YouTube dengan kualitas terbaik (sampai 1080p)
- ✂️ Potong video dari waktu tertentu (contoh: 16:35 - 18:05)
- 📊 Progress bar real-time saat proses download
- 🎨 Interface modern dan responsif
- ⚡ Proses cepat dengan ffmpeg

## 🚀 Cara Menjalankan

### 1. Install Python

Minimal **Python 3.11** (disarankan 3.11+ untuk kompatibilitas terbaik).

Cek versi Python:
```bash
python3 --version
```

Kalau belum ada, install dulu:
- **macOS**: `brew install python@3.11`
- **Ubuntu/Debian**: `sudo apt-get install python3.11 python3.11-pip`
- **Windows**: Download dari [python.org](https://python.org)

### 2. Install FFmpeg

**macOS:**
```bash
brew install ffmpeg
```

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install ffmpeg
```

**Windows:**
Download dari [https://ffmpeg.org/download.html](https://ffmpeg.org/download.html) dan tambahkan ke PATH.

### 3. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 4. Jalankan Aplikasi

**Cara 1 - Menggunakan script:**
```bash
python start.py
```

**Cara 2 - Manual:**
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### 4. Buka Browser

Akses: [http://localhost:8000](http://localhost:8000)

## 📖 Cara Penggunaan

1. **Paste URL YouTube** di kolom yang tersedia
   - Contoh: `https://www.youtube.com/watch?v=eIBUjsTFw-U`

2. **Masukkan waktu mulai dan selesai** untuk memotong video
   - Format: `MM:SS` atau `HH:MM:SS`
   - Contoh: `16:35` sampai `18:05`

3. **Klik tombol "Proses & Download"**

4. **Tunggu proses selesai**, kemudian download video hasil

## ⚠️ Batasan

- Durasi clip maksimal: **10 menit**
- Kualitas maksimal: **1080p Full HD**
- File akan dihapus otomatis setelah 1 jam

## 🛠️ Tech Stack

- **Backend**: Python + FastAPI
- **Video Download**: yt-dlp
- **Video Processing**: FFmpeg
- **Frontend**: HTML5 + CSS3 + Vanilla JavaScript

## 🚀 Deployment ke VPS

Lihat [DEPLOY.md](DEPLOY.md) untuk panduan lengkap deployment ke VPS.

### Quick Deploy (Ubuntu/Debian)

```bash
# 1. Copy files ke VPS
scp -r * root@your-vps:/opt/youtube-clipper/

# 2. SSH ke VPS dan jalankan
ssh root@your-vps
cd /opt/youtube-clipper
chmod +x deploy.sh
./deploy.sh

# 3. Start service
systemctl start youtube-clipper
```

### Deploy dengan Docker

```bash
docker-compose up -d --build
```

## 📁 Struktur Folder

```
youtube-clipper/
├── main.py              # Backend API
├── start.py             # Script untuk menjalankan
├── requirements.txt     # Python dependencies
├── static/
│   └── index.html      # Frontend UI
├── downloads/          # Folder untuk file hasil (auto-create)
└── README.md
```

## 🔧 API Endpoints

| Endpoint | Method | Deskripsi |
|----------|--------|-----------|
| `/` | GET | Halaman utama |
| `/api/video-info` | GET | Get info video YouTube |
| `/api/download` | POST | Download dan potong video |
| `/api/progress/{id}` | GET | Cek progress download |
| `/api/download-file/{filename}` | GET | Download file hasil |

## 📝 Contoh Request API

```bash
# Get video info
curl "http://localhost:8000/api/video-info?url=https://www.youtube.com/watch?v=eIBUjsTFw-U"

# Download clip
curl -X POST "http://localhost:8000/api/download" \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://www.youtube.com/watch?v=eIBUjsTFw-U",
    "start_time": "16:35",
    "end_time": "18:05"
  }'
```

## 🐛 Troubleshooting

**Error: FFmpeg not found**
- Pastikan FFmpeg sudah terinstall dan ada di PATH

**Error: Video too long**
- Durasi clip maksimal 10 menit

**Error: Download failed**
- Pastikan URL YouTube valid
- Coba refresh dan coba lagi

## 📄 License

MIT License
