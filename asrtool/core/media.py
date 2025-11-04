"""Media handling: yt-dlp + ffmpeg helpers."""

from pathlib import Path
import subprocess
import shlex
import os


def ensure_dir(p: Path):
    """Create directory if it doesn't exist."""
    p.mkdir(parents=True, exist_ok=True)


def to_wav_16k_mono(src: Path, dst: Path):
    """Convert audio/video to 16kHz mono WAV using ffmpeg."""
    ensure_dir(dst.parent)
    cmd = f'ffmpeg -y -i "{src}" -vn -ac 1 -ar 16000 -c:a pcm_s16le "{dst}"'
    subprocess.check_call(shlex.split(cmd))


def download_youtube_audio(url: str, out_dir: Path) -> Path:
    """Download audio from YouTube URL using yt-dlp."""
    ensure_dir(out_dir)
    # bestaudio -> convert to wav afterwards
    cmd = [
        "yt-dlp", "-f", "bestaudio",
        "--no-continue", "--no-part",
        "-o", str(out_dir / "%(title)s.%(ext)s"),
        url
    ]
    subprocess.check_call(cmd)
    # pick newest file
    files = sorted(out_dir.glob("*"), key=lambda p: p.stat().st_mtime, reverse=True)
    return files[0] if files else None


def validate_media_file(file_path: Path) -> bool:
    """Validate that file is a supported media format."""
    supported_extensions = {'.mp3', '.wav', '.m4a', '.flac', '.mp4', '.mkv', '.avi'}
    return file_path.suffix.lower() in supported_extensions
