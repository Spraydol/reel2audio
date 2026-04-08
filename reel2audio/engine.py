import os
import time
import logging
import yt_dlp

logger = logging.getLogger(__name__)


def progress_callback(d: dict):
    if d.get("status") == "downloading":
        total = d.get("total_bytes") or d.get("total_bytes_estimate", 0)
        downloaded = d.get("downloaded_bytes", 0)
        if total:
            pct = downloaded / total * 100
            logger.info(f"[downloading] {pct:.1f}%")
    elif d.get("status") == "finished":
        logger.info("[finished] Converting to m4a...")


def download(url: str, output_dir: str = "./downloads", cookies_path: str = None) -> dict:
    os.makedirs(output_dir, exist_ok=True)

    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": os.path.join(output_dir, "%(title)s.%(ext)s"),
        "quiet": False,
        "progress_hooks": [progress_callback],
        "postprocessors": [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "m4a",
            "preferredquality": "0",
        }],
    }

    if cookies_path:
        ydl_opts["cookiefile"] = cookies_path

    for attempt in range(3):
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                title = info.get("title", "audio")
                file_path = os.path.join(output_dir, f"{title}.m4a")
                if os.path.exists(file_path) and os.path.getsize(file_path) > 0:
                    return {"status": "success", "file_path": file_path, "error_msg": None}
                return {"status": "error", "file_path": None, "error_msg": "Output file missing or empty."}
        except yt_dlp.utils.DownloadError as e:
            logger.warning(f"Attempt {attempt + 1} failed: {e}")
            if attempt < 2:
                time.sleep(2 ** attempt)
            else:
                return {"status": "error", "file_path": None, "error_msg": str(e)}
        except FileNotFoundError:
            return {"status": "error", "file_path": None, "error_msg": "ffmpeg not found. Please install ffmpeg and add it to PATH."}
