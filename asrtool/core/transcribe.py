"""Transcription using faster-whisper pipeline."""

from faster_whisper import WhisperModel
from pathlib import Path
from dotenv import load_dotenv
import os
import json

load_dotenv()


def get_model():
    """Load Whisper model with configuration from .env."""
    model_name = os.getenv("ASR_MODEL", "large-v3")
    device = os.getenv("ASR_DEVICE", "cuda")
    compute = os.getenv("ASR_COMPUTE", "float16")
    return WhisperModel(model_name, device=device, compute_type=compute)


def transcribe_wav(wav_path: Path, language: str | None = None):
    """Transcribe WAV file using faster-whisper with VAD filtering."""
    model = get_model()
    seg_iter, info = model.transcribe(
        str(wav_path),
        language=language,
        vad_filter=True,
        vad_parameters=dict(min_silence_duration_ms=500)
    )
    segments = []
    for s in seg_iter:
        segments.append({
            "start": float(s.start),
            "end": float(s.end),
            "text": s.text.strip()
        })
    return {"language": info.language, "duration": info.duration, "segments": segments}


def write_json(obj, path: Path):
    """Write object to JSON file with proper encoding."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")
