# 🎬 YouTube Clipper

Aplikasi web untuk mendownload dan memotong video YouTube dengan kualitas Full HD (1080p). Dijalankan di komputer/laptop kamu sendiri.

## ✨ Fitur

- 🎥 Download video YouTube dengan kualitas terbaik (sampai 1080p)
- ✂️ Potong video dari waktu tertentu (contoh: 16:35 - 18:05)
- 📝 Download subtitle (SRT, VTT, TXT) - manual & auto-generated
- 📊 Progress bar real-time saat proses download
- 🎨 Interface modern dan responsif
- ⚡ Proses cepat dengan ffmpeg
- 🔒 Aman - berjalan di lokal, data tidak keluar dari komputer

## 🚀 Cara Install & Jalankan (Local)

### Prerequisites

Pastikan sudah install:
- **Python 3.11+** → [Download Python](https://www.python.org/downloads/)
- **FFmpeg** → [Download FFmpeg](https://ffmpeg.org/download.html)

### Step-by-Step

#### 1. Clone atau Download Repo

```bash
git clone https://github.com/maulanashalihin/youtube-clipper.git
cd youtube-clipper
```

Atau download ZIP dan extract.

#### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

Atau kalau pakai `pip3`:

```bash
pip3 install -r requirements.txt
```

#### 3. Jalankan Aplikasi

```bash
python start.py
```

Atau:

```bash
python3 start.py
```

#### 4. Buka di Browser

Buka: **http://localhost:8000**

## 🖥️ Panduan per OS

### Windows

1. **Install Python 3.11+**
   - Download dari [python.org](https://www.python.org/downloads/)
   - Centang "Add Python to PATH" saat install

2. **Install FFmpeg**
   - Download dari [gyan.dev](https://www.gyan.dev/ffmpeg/builds/)
   - Extract ke `C:\ffmpeg`
   - Tambah `C:\ffmpeg\bin` ke PATH

3. **Jalankan**
   ```cmd
   pip install -r requirements.txt
   python start.py
   ```

### macOS

```bash
# Install Homebrew (kalau belum punya)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install Python & FFmpeg
brew install python@3.11 ffmpeg

# Clone & run
git clone https://github.com/maulanashalihin/youtube-clipper.git
cd youtube-clipper
pip3 install -r requirements.txt
python3 start.py
```

### Ubuntu/Debian

```bash
# Update & install dependencies
sudo apt-get update
sudo apt-get install python3.11 python3-pip ffmpeg

# Clone & run
git clone https://github.com/maulanashalihin/youtube-clipper.git
cd youtube-clipper
pip3 install -r requirements.txt
python3 start.py
```

## 📖 Cara Penggunaan

### ✂️ Video Clipper

1. **Paste URL YouTube** di kolom yang tersedia
   - Contoh: `https://www.youtube.com/watch?v=eIBUjsTFw-U`

2. **Masukkan waktu mulai dan selesai** untuk memotong video
   - Format: `MM:SS` atau `HH:MM:SS`
   - Contoh: `16:35` sampai `18:05`

3. **Klik tombol "Proses & Download"**

4. **Tunggu proses selesai**, kemudian download video hasil

### 📝 Subtitle Downloader

1. **Pilih tab "Subtitle Downloader"**

2. **Paste URL YouTube**

3. **Pilih subtitle** yang tersedia (manual atau auto-generated)

4. **Pilih format**: SRT, VTT, atau TXT (plain text)

5. **Klik Download**

## ⚠️ Batasan

- Durasi clip maksimal: **10 menit**
- Kualitas maksimal: **1080p Full HD**
- File hasil tersimpan di folder `downloads/` dan dihapus otomatis setelah 1 jam

## 🛠️ Tech Stack

- **Backend**: Python + FastAPI
- **Video Download**: yt-dlp
- **Video Processing**: FFmpeg
- **Frontend**: HTML5 + CSS3 + Vanilla JavaScript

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

## 🐛 Troubleshooting

### "Python tidak ditemukan"
```bash
# Coba pakai python3
python3 --version
python3 start.py
```

### "FFmpeg not found"
- Pastikan FFmpeg sudah terinstall
- Cek dengan: `ffmpeg -version`
- Pastikan FFmpeg ada di PATH sistem

### "pip: command not found"
```bash
# macOS/Linux
python3 -m pip install -r requirements.txt

# Windows
python -m pip install -r requirements.txt
```

### "Port 8000 sudah digunakan"
```bash
# Ubah port di start.py atau jalankan manual:
uvicorn main:app --host 0.0.0.0 --port 8001 --reload
```

### Error saat download video
- Pastikan URL YouTube valid dan bisa diakses
- Cek koneksi internet
- Beberapa video mungkin terkena region lock

## 📄 License

MIT License
