# asrtool/core/export_words.py
from __future__ import annotations
from typing import List, Dict
from pathlib import Path

def _fmt_ts_vtt(t: float) -> str:
    # VTT: HH:MM:SS.mmm
    ms = int(round((t - int(t)) * 1000.0))
    s = int(t) % 60
    m = (int(t) // 60) % 60
    h = int(t) // 3600
    return f"{h:02d}:{m:02d}:{s:02d}.{ms:03d}"

def _fmt_ts_srt(t: float) -> str:
    # SRT: HH:MM:SS,mmm
    ms = int(round((t - int(t)) * 1000.0))
    s = int(t) % 60
    m = (int(t) // 60) % 60
    h = int(t) // 3600
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

def write_vtt_words(segments_with_words: List[Dict], out_path: Path):
    """
    Un cue por palabra: permite "karaoke" y precisión de búsqueda.
    """
    out_path.parent.mkdir(parents=True, exist_ok=True)
    lines = ["WEBVTT", ""]
    idx = 1
    for seg in segments_with_words:
        spk = seg.get("speaker")
        for w in seg.get("words", []) or []:
            if not w.get("word"):
                continue
            t1 = _fmt_ts_vtt(w["start"])
            t2 = _fmt_ts_vtt(w["end"])
            label = f"{spk}: " if spk else ""
            lines.append(f"{idx}")
            lines.append(f"{t1} --> {t2}")
            lines.append(f"{label}{w['word']}")
            lines.append("")  # blank line
            idx += 1
    out_path.write_text("\n".join(lines), encoding="utf-8")

def write_srt_with_speakers(segments: List[Dict], out_path: Path):
    """
    SRT por segmento, anteponiendo [SPK_xx] cuando esté disponible.
    """
    out_path.parent.mkdir(parents=True, exist_ok=True)
    lines = []
    for i, seg in enumerate(segments, start=1):
        t1 = _fmt_ts_srt(seg["start"])
        t2 = _fmt_ts_srt(seg["end"])
        spk = seg.get("speaker")
        text = seg.get("text","")
        if spk:
            text = f"[{spk}] {text}"
        lines.append(f"{i}")
        lines.append(f"{t1} --> {t2}")
        lines.append(text)
        lines.append("")
    out_path.write_text("\n".join(lines), encoding="utf-8")
