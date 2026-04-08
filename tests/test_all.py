import pytest
from unittest.mock import patch, MagicMock
from reel2audio.validator import validate_and_clean
from reel2audio.engine import download


# --- Validator Tests ---

def test_valid_reel_url():
    ok, url = validate_and_clean("https://www.instagram.com/reel/ABC123/?igshid=xyz")
    assert ok
    assert "igshid" not in url

def test_valid_tv_url():
    ok, url = validate_and_clean(" https://www.instagram.com/tv/ABC123/ ")
    assert ok

def test_rejects_photo_post():
    ok, _ = validate_and_clean("https://www.instagram.com/p/ABC123/ ")
    assert not ok

def test_rejects_non_instagram():
    ok, _ = validate_and_clean("https://www.youtube.com/watch?v=abc")
    assert not ok

def test_rejects_malformed():
    ok, _ = validate_and_clean("not-a-url")
    assert not ok


# --- Engine Tests ---

def test_engine_success(tmp_path):
    fake_file = tmp_path / "test.m4a"
    fake_file.write_bytes(b"fake audio data")

    with patch("yt_dlp.YoutubeDL") as MockYDL:
        instance = MockYDL.return_value.__enter__.return_value
        instance.extract_info.return_value = {"title": "test"}

        with patch("os.path.exists", return_value=True), \
             patch("os.path.getsize", return_value=1024):
            result = download(" https://www.instagram.com/reel/ABC123/ ", output_dir=str(tmp_path))

    assert result["status"] == "success"

def test_engine_missing_ffmpeg(tmp_path):
    with patch("yt_dlp.YoutubeDL") as MockYDL:
        instance = MockYDL.return_value.__enter__.return_value
        instance.extract_info.side_effect = FileNotFoundError

        result = download("https://www.instagram.com/reel/ABC123/ ", output_dir=str(tmp_path))

    assert result["status"] == "error"
    assert "ffmpeg" in result["error_msg"]

def test_engine_retries_on_download_error(tmp_path):
    import yt_dlp
    with patch("yt_dlp.YoutubeDL") as MockYDL, patch("time.sleep"):
        instance = MockYDL.return_value.__enter__.return_value
        instance.extract_info.side_effect = yt_dlp.utils.DownloadError("rate limited")

        result = download("https://www.instagram.com/reel/ABC123/ ", output_dir=str(tmp_path))

    assert result["status"] == "error"
    assert instance.extract_info.call_count == 3
