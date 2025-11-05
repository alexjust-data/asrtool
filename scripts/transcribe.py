"""Script parametrizable para transcribir videos."""
import sys
from pathlib import Path
from dotenv import load_dotenv
import os
import shutil

if len(sys.argv) < 2:
    print("Uso: python transcribe.py <ruta_video> [idioma] [proyecto] [--with-diarization]")
    print("Ejemplo: python transcribe.py video.mkv es")
    print("Ejemplo con proyecto: python transcribe.py video.mkv es SersanSystems")
    print("Ejemplo con diarizacion: python transcribe.py video.mkv es SersanSystems --with-diarization")
    sys.exit(1)

# Load env
load_dotenv()

# Import core functions
from asrtool.core.media import to_wav_16k_mono
from asrtool.core.transcribe import transcribe_wav, write_json
from asrtool.core.export import write_srt, write_md
from asrtool.core.alignment import align_words

# Configuration from arguments
INPUT_VIDEO = sys.argv[1]
LANG = sys.argv[2] if len(sys.argv) > 2 else "es"
PROJECT = sys.argv[3] if len(sys.argv) > 3 and not sys.argv[3].startswith("--") else os.getenv("PROJECT_NAME", None)

# Check for diarization flag
ENABLE_DIARIZATION = "--with-diarization" in sys.argv

if ENABLE_DIARIZATION:
    from asrtool.core.diarize import diarize_audio, assign_speakers_to_segments, assign_speakers_to_words
    from asrtool.core.export_words import write_vtt_words, write_srt_with_speakers

# Si hay proyecto, organizar por proyecto
if PROJECT:
    MEDIA_DIR = Path(f"00_projects/{PROJECT}/media")
    BACKUP_DIR = Path(f"00_projects/{PROJECT}/outputs")
else:
    MEDIA_DIR = Path("media")
    BACKUP_DIR = None

OUTPUTS_DIR = Path(os.getenv("OUTPUTS_DIR", "outputs"))
# Crear subcarpeta transcripts/ para organizar todos los archivos generados
TRANSCRIPTS_DIR = OUTPUTS_DIR / "transcripts"

print(f"[1/5] Configuracion:")
print(f"  - Video: {INPUT_VIDEO}")
print(f"  - Idioma: {LANG}")
print(f"  - Diarizacion: {'SI' if ENABLE_DIARIZATION else 'NO (saltada)'}")
if PROJECT:
    print(f"  - Proyecto: {PROJECT}")
    print(f"  - Media temporal: {MEDIA_DIR}")
print(f"  - Outputs: {TRANSCRIPTS_DIR}")
if BACKUP_DIR:
    print(f"  - Backup: {BACKUP_DIR}")

# Create directories
MEDIA_DIR.mkdir(exist_ok=True)
TRANSCRIPTS_DIR.mkdir(parents=True, exist_ok=True)

media_path = Path(INPUT_VIDEO)
if not media_path.exists():
    print(f"ERROR: El archivo {INPUT_VIDEO} no existe")
    sys.exit(1)

wav_path = MEDIA_DIR / (media_path.stem + "_16k.wav")

print(f"\n[2/5] Convirtiendo a WAV 16kHz mono...")
to_wav_16k_mono(media_path, wav_path)
print(f"  OK: WAV creado: {wav_path}")

print(f"\n[3/5] Transcribiendo con Whisper ...")
result = transcribe_wav(wav_path, language=LANG)
segments = result["segments"]
source_language = result.get("language", LANG or "auto")
print(f"  OK: Transcripcion completada: {len(segments)} segmentos")

base = TRANSCRIPTS_DIR / media_path.stem

print(f"\n[4/5] Exportando formatos basicos...")
write_json(result, base.with_suffix(".json"))
write_srt(segments, base.with_suffix(".srt"))
write_md(segments, base.with_suffix(".md"), title=media_path.stem)

# NARRATIVE TXT (texto puro sin timestamps)
narrative_text = " ".join(seg['text'].strip() for seg in segments if seg.get('text', '').strip())
narrative_text = " ".join(narrative_text.split())  # Limpiar espacios
narrative_path = base.with_suffix(".narrative.txt")
with open(narrative_path, 'w', encoding='utf-8') as f:
    f.write(narrative_text)

print(f"  OK: Exportados: JSON, SRT, MD, NARRATIVE")

print(f"\n[5/5] Alineando palabras con WhisperX...")
seg_words = align_words(wav_path, segments, language=source_language)
write_json({"segments": seg_words}, base.with_name(base.stem + ".aligned.json"))
print(f"  OK: Alineacion completada")

if ENABLE_DIARIZATION:
    print(f"\n[OPCIONAL] Diarizando con pyannote...")
    diar = diarize_audio(wav_path)
    write_json({"diarization": diar}, base.with_name(base.stem + ".diarization.json"))

    seg_spk = assign_speakers_to_segments(segments, diar)
    write_json({"segments": seg_spk}, base.with_name(base.stem + ".spk.json"))

    seg_words_spk = assign_speakers_to_words(seg_words, diar)
    print(f"  OK: Diarizacion completada")

    print(f"\n[OPCIONAL] Exportando formatos con speakers...")
    write_srt_with_speakers(seg_spk, base.with_name(base.stem + ".spk.srt"))
    write_vtt_words(seg_words_spk, base.with_name(base.stem + ".words.vtt"))
    print(f"  OK: Exportados: Speaker SRT, Words VTT")
else:
    print(f"\n[SALTADO] Diarizacion (usar --with-diarization para activar)")

print(f"\nCOMPLETADO")
print(f"   Archivos generados en: {TRANSCRIPTS_DIR.resolve()}")

# Copiar a backup si hay proyecto configurado
if BACKUP_DIR:
    print(f"\n[BACKUP] Copiando archivos al backup del proyecto...")
    backup_video_dir = BACKUP_DIR / media_path.parent.name / "transcripts"
    backup_video_dir.mkdir(parents=True, exist_ok=True)

    # Copiar todos los archivos generados
    for file in TRANSCRIPTS_DIR.glob(f"{media_path.stem}.*"):
        dest = backup_video_dir / file.name
        shutil.copy2(file, dest)
        print(f"  OK: {file.name} -> {backup_video_dir}")

    print(f"  Backup completado en: {backup_video_dir.resolve()}")
