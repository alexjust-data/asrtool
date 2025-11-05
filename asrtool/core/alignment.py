# asrtool/core/align.py
from __future__ import annotations
from pathlib import Path
from typing import List, Dict, Any
import os
import whisperx

def align_words(wav_path: Path, segments: List[Dict[str, Any]], language: str | None = None, device: str | None = None):
    """
    Recibe:
      - wav_path: audio 16k mono (lo generas ya en tu pipeline)
      - segments: [{"start": float, "end": float, "text": str}, ...] (salida de faster-whisper)
      - language: código idioma ("es", "en", etc.)
    Devuelve:
      - segments_words: como segments pero cada uno con "words": [{"word": str, "start": float, "end": float}]
    """
    device = device or os.getenv("ASR_DEVICE", "cuda")
    audio = whisperx.load_audio(str(wav_path))

    # 1) Modelo de alineación por idioma
    model_a, metadata = whisperx.load_align_model(language_code=language or "es", device=device)

    # 2) Alinear
    # whisperx.align espera 'segments' con campos "start","end","text"
    aligned = whisperx.align(segments, model_a, metadata, audio, device, return_char_alignments=False)

    # 'aligned' tiene segments con 'words'
    # Normalizamos formato de salida
    out = []
    for seg in aligned["segments"]:
        words = []
        for w in seg.get("words", []) or []:
            if w.get("start") is not None and w.get("end") is not None:
                words.append({"word": w.get("word","").strip(), "start": float(w["start"]), "end": float(w["end"])})
        out.append({
            "start": float(seg["start"]),
            "end": float(seg["end"]),
            "text": seg.get("text","").strip(),
            "words": words
        })
    return out
