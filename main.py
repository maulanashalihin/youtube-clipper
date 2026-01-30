import os
import re
import asyncio
import shutil
from pathlib import Path
from datetime import datetime
from typing import Optional

from fastapi import FastAPI, HTTPException, BackgroundTasks, Query
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import yt_dlp

# Setup directories
DOWNLOAD_DIR = Path("downloads")
DOWNLOAD_DIR.mkdir(exist_ok=True)

app = FastAPI(title="YouTube Clipper", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Store download progress
download_progress = {}


class ClipRequest(BaseModel):
    url: str
    start_time: str  # Format: MM:SS atau HH:MM:SS
    end_time: str    # Format: MM:SS atau HH:MM:SS


def time_to_seconds(time_str: str) -> int:
    """Convert time string (MM:SS or HH:MM:SS) to seconds"""
    parts = time_str.split(":")
    if len(parts) == 2:
        minutes, seconds = parts
        return int(minutes) * 60 + int(seconds)
    elif len(parts) == 3:
        hours, minutes, seconds = parts
        return int(hours) * 3600 + int(minutes) * 60 + int(seconds)
    else:
        raise ValueError("Invalid time format. Use MM:SS or HH:MM:SS")


def format_seconds(seconds: int) -> str:
    """Format seconds to HH:MM:SS"""
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    secs = seconds % 60
    if hours > 0:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"


def cleanup_old_files():
    """Remove files older than 1 hour"""
    now = datetime.now().timestamp()
    for file in DOWNLOAD_DIR.iterdir():
        if file.is_file():
            file_age = now - file.stat().st_mtime
            if file_age > 3600:  # 1 hour
                try:
                    file.unlink()
                except Exception:
                    pass


@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve the frontend"""
    html_content = Path("static/index.html").read_text(encoding="utf-8")
    return HTMLResponse(content=html_content)


@app.get("/api/video-info")
async def get_video_info(url: str):
    """Get video information without downloading"""
    try:
        ydl_opts = {
            "quiet": True,
            "no_warnings": True,
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            
            # Get available formats with video and audio
            formats = []
            for f in info.get("formats", []):
                if f.get("vcodec") != "none" and f.get("acodec") != "none":
                    formats.append({
                        "format_id": f.get("format_id"),
                        "quality": f.get("quality_label", "unknown"),
                        "resolution": f.get("resolution", "unknown"),
                        "ext": f.get("ext"),
                    })
            
            # Sort by quality (highest first)
            quality_order = {"2160p": 5, "1440p": 4, "1080p": 3, "720p": 2, "480p": 1, "360p": 0}
            formats.sort(key=lambda x: quality_order.get(x["quality"], -1), reverse=True)
            
            return {
                "title": info.get("title"),
                "duration": info.get("duration"),
                "duration_string": format_seconds(info.get("duration", 0)),
                "thumbnail": info.get("thumbnail"),
                "uploader": info.get("uploader"),
                "formats": formats[:10],  # Top 10 best formats
            }
            
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error fetching video info: {str(e)}")


@app.post("/api/download")
async def download_clip(request: ClipRequest, background_tasks: BackgroundTasks):
    """Download and clip YouTube video"""
    try:
        # Validate times
        start_seconds = time_to_seconds(request.start_time)
        end_seconds = time_to_seconds(request.end_time)
        
        if start_seconds >= end_seconds:
            raise HTTPException(status_code=400, detail="Start time must be before end time")
        
        if end_seconds - start_seconds > 600:  # Max 10 minutes
            raise HTTPException(status_code=400, detail="Clip duration cannot exceed 10 minutes")
        
        # Create unique filename
        video_id = f"clip_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{os.urandom(4).hex()}"
        output_file = DOWNLOAD_DIR / f"{video_id}.mp4"
        temp_file = DOWNLOAD_DIR / f"{video_id}_temp.mkv"
        
        download_id = video_id
        download_progress[download_id] = {
            "status": "downloading",
            "progress": 0,
            "message": "Starting download..."
        }
        
        def progress_hook(d):
            if d["status"] == "downloading":
                percent = d.get("downloaded_bytes", 0) / d.get("total_bytes", 1) * 100
                download_progress[download_id]["progress"] = min(int(percent * 0.5), 50)  # First 50% for download
                download_progress[download_id]["message"] = f"Downloading... {percent:.1f}%"
            elif d["status"] == "finished":
                download_progress[download_id]["status"] = "processing"
                download_progress[download_id]["progress"] = 50
                download_progress[download_id]["message"] = "Processing video..."
        
        # Download best quality video with audio
        ydl_opts = {
            "format": "bestvideo[ext=mp4][height<=1080]+bestaudio[ext=m4a]/best[ext=mp4][height<=1080]/best",
            "merge_output_format": "mkv",
            "outtmpl": str(temp_file),
            "progress_hooks": [progress_hook],
            "quiet": True,
            "no_warnings": True,
        }
        
        # Download full video first
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([request.url])
        
        download_progress[download_id]["progress"] = 60
        download_progress[download_id]["message"] = "Cutting video..."
        
        # Use ffmpeg to cut the video
        duration = end_seconds - start_seconds
        start_time_str = format_seconds(start_seconds)
        
        # FFmpeg command to cut video
        cmd = [
            "ffmpeg",
            "-y",  # Overwrite output
            "-ss", start_time_str,  # Start time
            "-i", str(temp_file),   # Input file
            "-t", str(duration),    # Duration
            "-c", "copy",           # Copy streams (fast, no re-encoding)
            str(output_file)
        ]
        
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        
        stdout, stderr = await process.communicate()
        
        if process.returncode != 0:
            # Try with re-encoding if copy fails
            cmd = [
                "ffmpeg",
                "-y",
                "-ss", start_time_str,
                "-i", str(temp_file),
                "-t", str(duration),
                "-c:v", "libx264",
                "-preset", "fast",
                "-crf", "18",
                "-c:a", "aac",
                "-b:a", "192k",
                str(output_file)
            ]
            
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            await process.communicate()
        
        # Cleanup temp file
        if temp_file.exists():
            temp_file.unlink()
        
        download_progress[download_id]["status"] = "completed"
        download_progress[download_id]["progress"] = 100
        download_progress[download_id]["message"] = "Done!"
        download_progress[download_id]["filename"] = output_file.name
        download_progress[download_id]["download_url"] = f"/api/download-file/{output_file.name}"
        
        # Cleanup old files in background
        background_tasks.add_task(cleanup_old_files)
        
        return {
            "success": True,
            "download_id": download_id,
            "filename": output_file.name,
            "download_url": f"/api/download-file/{output_file.name}"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        download_progress[download_id]["status"] = "error"
        download_progress[download_id]["message"] = str(e)
        raise HTTPException(status_code=500, detail=f"Error processing video: {str(e)}")


@app.get("/api/progress/{download_id}")
async def get_progress(download_id: str):
    """Get download progress"""
    if download_id not in download_progress:
        raise HTTPException(status_code=404, detail="Download not found")
    return download_progress[download_id]


@app.get("/api/download-file/{filename}")
async def download_file(filename: str):
    """Download the processed file"""
    file_path = DOWNLOAD_DIR / filename
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(
        path=file_path,
        filename=filename,
        media_type="video/mp4"
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
