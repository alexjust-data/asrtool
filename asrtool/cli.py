"""CLI interface for asrtool."""

import typer
from pathlib import Path
from rich import print
from dotenv import load_dotenv
import os
from asrtool.core.media import to_wav_16k_mono, download_youtube_audio
from asrtool.core.transcribe import transcribe_wav, write_json
from asrtool.core.export import write_srt, write_md

app = typer.Typer(add_completion=False)
load_dotenv()

MEDIA_DIR = Path(os.getenv("MEDIA_DIR", "media"))
OUTPUTS_DIR = Path(os.getenv("OUTPUTS_DIR", "outputs"))


@app.command()
def transcribe(
    input: str = typer.Option(..., help="Local file path OR YouTube URL"),
    lang: str = typer.Option(None, help="Force language code, e.g. 'es'"),
    outputs: str = typer.Option("srt,md,json", help="Comma list: srt,md,json")
):
    """Transcribe audio/video from local file or YouTube."""
    outputs_set = set([o.strip() for o in outputs.split(",") if o.strip()])
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)

    # detect source type
    if input.startswith("http"):
        print("[cyan]Downloading audio from URL...[/cyan]")
        media_path = download_youtube_audio(input, MEDIA_DIR)
    else:
        media_path = Path(input)
        if not media_path.exists():
            raise FileNotFoundError(input)

    wav_path = MEDIA_DIR / (media_path.stem + "_16k.wav")
    print("[cyan]Normalizing to WAV 16k mono...[/cyan]")
    to_wav_16k_mono(media_path, wav_path)

    print("[cyan]Transcribing...[/cyan]")
    result = transcribe_wav(wav_path, language=lang)
    segments = result["segments"]

    base = OUTPUTS_DIR / media_path.stem
    base.parent.mkdir(parents=True, exist_ok=True)

    if "json" in outputs_set:
        write_json(result, base.with_suffix(".json"))
    if "srt" in outputs_set:
        write_srt(segments, base.with_suffix(".srt"))
    if "md" in outputs_set:
        write_md(segments, base.with_suffix(".md"), title=media_path.stem)

    print("[green]Done.[/green]")
    print(f"[bold]Outputs in:[/bold] {OUTPUTS_DIR.resolve()}")


@app.command()
def version():
    """Show version information."""
    from asrtool import __version__
    print(f"[bold cyan]asrtool[/bold cyan] version {__version__}")


if __name__ == "__main__":
    app()
