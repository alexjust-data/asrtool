"""Export transcriptions to various formats: srt, md, json."""

from pathlib import Path
import srt
from datetime import timedelta


def write_srt(segments, out_path: Path):
    """Write transcription segments to SRT subtitle format."""
    subs = []
    for i, seg in enumerate(segments, start=1):
        subs.append(
            srt.Subtitle(
                index=i,
                start=timedelta(seconds=seg["start"]),
                end=timedelta(seconds=seg["end"]),
                content=seg["text"]
            )
        )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(srt.compose(subs), encoding="utf-8")


def write_md(segments, out_path: Path, title="Transcript"):
    """Write transcription segments to Markdown format with timestamps."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    lines = [f"# {title}", ""]
    for seg in segments:
        mm, ss = divmod(int(seg["start"]), 60)
        hh, mm = divmod(mm, 60)
        ts = f"{hh:02d}:{mm:02d}:{ss:02d}"
        lines.append(f"- **{ts}** — {seg['text']}")
    out_path.write_text("\n".join(lines), encoding="utf-8")
