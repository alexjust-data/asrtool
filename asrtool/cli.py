"""CLI interface for asrtool."""

import typer
from pathlib import Path
from rich import print
from dotenv import load_dotenv
import os
from asrtool.core.media import to_wav_16k_mono, download_youtube_audio
from asrtool.core.transcribe import transcribe_wav, write_json
from asrtool.core.export import write_srt, write_md
from asrtool.core.translate import translate_segments, load_glossaries
from asrtool.core.qa import check_protected_tokens, write_report
from asrtool.core.alignment import align_words
from asrtool.core.diarize import diarize_audio, assign_speakers_to_segments, assign_speakers_to_words
from asrtool.core.export_words import write_vtt_words, write_srt_with_speakers

app = typer.Typer(add_completion=False)
load_dotenv()

MEDIA_DIR = Path(os.getenv("MEDIA_DIR", "media"))
OUTPUTS_DIR = Path(os.getenv("OUTPUTS_DIR", "outputs"))


@app.command()
def transcribe(
    input: str = typer.Argument(..., help="Ruta local o URL de YouTube"),
    lang: str = typer.Option(None, help="Idioma del audio ('es','en',...)"),
    outputs: str = typer.Option("srt,md,json", help="srt,md,json"),
    translate: bool = typer.Option(False, help="Traducir segments"),
    to: str = typer.Option(None, help="Idioma destino"),
    mt_backend: str = typer.Option(None, help="claude | ollama"),
    edit_final: bool = typer.Option(False, help="Edición final (estilo)"),
    qa: bool = typer.Option(True, help="QA report al traducir"),
    align: bool = typer.Option(False, help="Alinear a nivel palabra (WhisperX)"),
    diarize: bool = typer.Option(False, help="Diarización (pyannote)"),
):
    """Transcribe audio/video from local file or YouTube."""
    outputs_set = set([o.strip() for o in outputs.split(",") if o.strip()])
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)

    # Ingesta
    if input.startswith("http"):
        print("[cyan]Descargando audio de la URL...[/cyan]")
        media_path = download_youtube_audio(input, MEDIA_DIR)
    else:
        media_path = Path(input)
        if not media_path.exists():
            raise FileNotFoundError(input)

    wav_path = MEDIA_DIR / (media_path.stem + "_16k.wav")
    print("[cyan]Normalizando a WAV 16k mono...[/cyan]")
    to_wav_16k_mono(media_path, wav_path)

    print("[cyan]Transcribiendo...[/cyan]")
    result = transcribe_wav(wav_path, language=lang)
    segments = result["segments"]
    source_language = result.get("language", lang or "auto")

    base = OUTPUTS_DIR / media_path.stem
    base.parent.mkdir(parents=True, exist_ok=True)

    # Export básicos en idioma fuente
    if "json" in outputs_set:
        write_json(result, base.with_suffix(".json"))
    if "srt" in outputs_set:
        write_srt(segments, base.with_suffix(".srt"))
    if "md" in outputs_set:
        write_md(segments, base.with_suffix(".md"), title=media_path.stem)

    # --- Alineación palabra a palabra ---
    seg_words = None
    if align:
        print("[cyan]Alineando palabras (WhisperX)...[/cyan]")
        seg_words = align_words(wav_path, segments, language=source_language)
        # Guardamos alineación
        write_json({"segments": seg_words}, base.with_name(base.stem + ".aligned.json"))

    # --- Diarización ---
    diar = None
    if diarize:
        print("[cyan]Diarizando (pyannote)...[/cyan]")
        diar = diarize_audio(wav_path)
        write_json({"diarization": diar}, base.with_name(base.stem + ".diarization.json"))

        # Asignar speakers a segmentos y/o palabras
        print("[cyan]Asignando speakers a segmentos/palabras...[/cyan]")
        seg_spk = assign_speakers_to_segments(segments, diar)
        write_json({"segments": seg_spk}, base.with_name(base.stem + ".spk.json"))
        if seg_words:
            seg_words = assign_speakers_to_words(seg_words, diar)  # enriquece "words" con speaker

        # Export SRT con etiqueta [SPK_xx]
        write_srt_with_speakers(seg_spk, base.with_name(base.stem + ".spk.srt"))

    # --- Export VTT palabra a palabra ---
    if seg_words:
        print("[cyan]Exportando WebVTT palabra-a-palabra...[/cyan]")
        write_vtt_words(seg_words, base.with_name(base.stem + ".words.vtt"))

    # --- Traducción (igual que antes) ---
    if translate:
        target_lang = to or os.getenv("MT_TARGET_LANG", "en")
        backend = mt_backend or os.getenv("MT_BACKEND", "claude")

        print(f"[cyan]Traduciendo → {target_lang} con backend {backend} ...[/cyan]")
        translated = translate_segments(
            segments,
            backend=backend,
            source_lang=source_language,
            target_lang=target_lang,
            edit_final=edit_final
        )

        result_tr = {
            "language_source": source_language,
            "language_target": target_lang,
            "segments": [{**seg, "text": seg["text_translated"]} for seg in translated]
        }

        if qa:
            _, dnt = load_glossaries()
            rep = check_protected_tokens(
                [{**s, "text_translated": s["text"]} for s in result_tr["segments"]],
                dnt,
                field="text_translated"
            )
            write_report(rep, base.with_name(base.stem + f".{target_lang}.qa.md"))

        if "json" in outputs_set:
            write_json(result_tr, base.with_name(base.stem + f".{target_lang}.json"))
        if "srt" in outputs_set:
            write_srt(result_tr["segments"], base.with_name(base.stem + f".{target_lang}.srt"))
        if "md" in outputs_set:
            write_md(result_tr["segments"], base.with_name(base.stem + f".{target_lang}.md"), title=media_path.stem + f" [{target_lang}]")

    print("[green]Listo.[/green]")
    print(f"[bold]Outputs:[/bold] {OUTPUTS_DIR.resolve()}")


@app.command()
def version():
    """Show version information."""
    from asrtool import __version__
    print(f"[bold cyan]asrtool[/bold cyan] version {__version__}")


if __name__ == "__main__":
    app()
