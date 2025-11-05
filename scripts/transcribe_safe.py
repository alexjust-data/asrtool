"""Transcription script with better error handling and stability"""
import sys
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment
load_dotenv()

if len(sys.argv) < 3:
    print("Uso: python transcribe_safe.py <video> <idioma> [proyecto] [--with-diarization]")
    print("Ejemplo: python transcribe_safe.py video.mkv es SersanSystems")
    sys.exit(1)

INPUT_VIDEO = sys.argv[1]
LANG = sys.argv[2]
PROJECT = sys.argv[3] if len(sys.argv) > 3 and not sys.argv[3].startswith("--") else None

# Check for diarization flag
ENABLE_DIARIZATION = "--with-diarization" in sys.argv

# Configure paths
if PROJECT:
    MEDIA_DIR = Path(f"00_projects/{PROJECT}/media")
    BACKUP_DIR = Path(f"00_projects/{PROJECT}/outputs")
else:
    MEDIA_DIR = Path("media")
    BACKUP_DIR = None

OUTPUTS_DIR = Path(os.getenv("OUTPUTS_DIR", "outputs"))
# Crear subcarpeta transcripts/ para organizar todos los archivos generados
TRANSCRIPTS_DIR = OUTPUTS_DIR / "transcripts"

MEDIA_DIR.mkdir(parents=True, exist_ok=True)
TRANSCRIPTS_DIR.mkdir(parents=True, exist_ok=True)

print(f"[1/6] Configuracion:")
sys.stdout.flush()
print(f"  - Video: {INPUT_VIDEO}")
print(f"  - Idioma: {LANG}")
print(f"  - Diarizacion: {'SI' if ENABLE_DIARIZATION else 'NO (saltada)'}")
if PROJECT:
    print(f"  - Proyecto: {PROJECT}")
    print(f"  - Media temporal: {MEDIA_DIR}")
print(f"  - Outputs: {TRANSCRIPTS_DIR}")
if BACKUP_DIR:
    print(f"  - Backup: {BACKUP_DIR}")
sys.stdout.flush()

# Import modules
print(f"\n[2/6] Importando modulos...")
sys.stdout.flush()
from asrtool.core.media import to_wav_16k_mono
import json
from faster_whisper import WhisperModel
print(f"  OK: Modulos importados")
sys.stdout.flush()

media_path = Path(INPUT_VIDEO)
if not media_path.exists():
    print(f"ERROR: Video no existe: {INPUT_VIDEO}")
    sys.exit(1)

wav_path = MEDIA_DIR / (media_path.stem + "_16k.wav")

# Convert to WAV
if not wav_path.exists():
    print(f"\n[3/6] Convirtiendo a WAV 16kHz mono...")
    sys.stdout.flush()
    to_wav_16k_mono(media_path, wav_path)
    print(f"  OK: WAV creado: {wav_path}")
    sys.stdout.flush()
else:
    print(f"\n[3/6] Usando WAV existente: {wav_path}")
    sys.stdout.flush()

# Load model
print(f"\n[4/6] Cargando modelo Whisper...")
sys.stdout.flush()
model_name = os.getenv("ASR_MODEL", "medium")
print(f"  Modelo: {model_name}")
sys.stdout.flush()

try:
    print(f"  >>> Cargando modelo en GPU...")
    sys.stdout.flush()
    model = WhisperModel(model_name, device="cuda", compute_type="float16")
    print(f"  OK: Modelo cargado")
    sys.stdout.flush()

    # Check GPU memory
    try:
        import torch
        if torch.cuda.is_available():
            mem_allocated = torch.cuda.memory_allocated(0) / 1024**3
            mem_reserved = torch.cuda.memory_reserved(0) / 1024**3
            print(f"  GPU Memory: {mem_allocated:.2f} GB allocated, {mem_reserved:.2f} GB reserved")
            sys.stdout.flush()
    except:
        pass

except Exception as e:
    print(f"  ERROR cargando modelo: {e}")
    sys.stdout.flush()
    import traceback
    traceback.print_exc()
    sys.stdout.flush()
    sys.exit(1)

# Transcribe
print(f"\n[5/6] Transcribiendo (esto toma 20-30 minutos)...")
sys.stdout.flush()
print(f"  Archivo: {wav_path.stat().st_size / 1024**2:.1f} MB")
sys.stdout.flush()
print(f"  GPU debe estar al 90-100%")
sys.stdout.flush()

try:
    print(f"\n  >>> Iniciando model.transcribe()...")
    sys.stdout.flush()

    segments_gen, info = model.transcribe(
        str(wav_path),
        language=LANG,
        vad_filter=True,
        vad_parameters=dict(min_silence_duration_ms=500),
        beam_size=5
    )

    print(f"  >>> model.transcribe() retorno el generator")
    print(f"  >>> Info detectada - Idioma: {info.language}, Duracion: {info.duration:.1f}s")
    sys.stdout.flush()

    print(f"\n  >>> Procesando segmentos (iterando sobre generator)...")
    sys.stdout.flush()

    segments = []
    seg_count = 0

    try:
        for i, seg in enumerate(segments_gen):
            seg_count = i + 1

            try:
                seg_dict = {
                    "start": float(seg.start),
                    "end": float(seg.end),
                    "text": seg.text.strip()
                }
                segments.append(seg_dict)

                if seg_count % 50 == 0:
                    print(f"    >>> {seg_count} segmentos procesados... (ultimo: {seg.start:.1f}s-{seg.end:.1f}s)")
                    sys.stdout.flush()

            except Exception as seg_err:
                print(f"    !!! ERROR procesando segmento {seg_count}: {seg_err}")
                sys.stdout.flush()
                continue

    except Exception as iter_err:
        print(f"\n  !!! ERROR durante iteracion en segmento {seg_count}: {iter_err}")
        import traceback
        traceback.print_exc()
        sys.stdout.flush()

        if seg_count > 0:
            print(f"  >>> Continuando con {seg_count} segmentos procesados hasta ahora...")
            sys.stdout.flush()
        else:
            raise

    print(f"\n  >>> Transcripcion completada exitosamente")
    sys.stdout.flush()
    print(f"    Idioma: {info.language}")
    print(f"    Duracion: {info.duration:.1f}s")
    print(f"    Segmentos totales: {len(segments)}")
    sys.stdout.flush()

except Exception as e:
    print(f"\n  !!! ERROR FATAL durante transcripcion: {e}")
    print(f"  !!! Tipo de error: {type(e).__name__}")
    sys.stdout.flush()
    import traceback
    traceback.print_exc()
    sys.stdout.flush()
    sys.exit(1)

# Save basic outputs
print(f"\n[6/6] Guardando archivos basicos...")
sys.stdout.flush()
base = TRANSCRIPTS_DIR / media_path.stem

# JSON
result = {"language": info.language, "duration": info.duration, "segments": segments}
json_path = base.with_suffix(".json")
json_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"  OK: {json_path.name}")
sys.stdout.flush()

# SRT
def format_timestamp(seconds):
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds % 1) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"

srt_lines = []
for i, seg in enumerate(segments, 1):
    srt_lines.append(f"{i}")
    srt_lines.append(f"{format_timestamp(seg['start'])} --> {format_timestamp(seg['end'])}")
    srt_lines.append(seg['text'])
    srt_lines.append("")

srt_path = base.with_suffix(".srt")
srt_path.write_text("\n".join(srt_lines), encoding="utf-8")
print(f"  OK: {srt_path.name}")
sys.stdout.flush()

# MD
md_lines = [f"# {base.stem}\n"]
for seg in segments:
    start_min = int(seg['start'] // 60)
    start_sec = int(seg['start'] % 60)
    end_min = int(seg['end'] // 60)
    end_sec = int(seg['end'] % 60)
    md_lines.append(f"## {start_min:02d}:{start_sec:02d} - {end_min:02d}:{end_sec:02d}")
    md_lines.append(seg['text'])
    md_lines.append("")

md_path = base.with_suffix(".md")
md_path.write_text("\n".join(md_lines), encoding="utf-8")
print(f"  OK: {md_path.name}")
sys.stdout.flush()

# NARRATIVE TXT (texto puro sin timestamps)
narrative_text = " ".join(seg['text'].strip() for seg in segments if seg['text'].strip())
# Limpiar espacios multiples
narrative_text = " ".join(narrative_text.split())

narrative_path = base.with_suffix(".narrative.txt")
narrative_path.write_text(narrative_text, encoding="utf-8")
print(f"  OK: {narrative_path.name} (texto narrativo puro)")
sys.stdout.flush()

# Alignment
print(f"\n[OPCIONAL] Alineando palabras con WhisperX...")
sys.stdout.flush()
try:
    from asrtool.core.alignment import align_words
    seg_words = align_words(wav_path, segments, language=info.language)
    aligned_path = base.with_name(base.stem + ".aligned.json")
    aligned_path.write_text(json.dumps({"segments": seg_words}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"  OK: {aligned_path.name}")
    sys.stdout.flush()
except Exception as e:
    print(f"  ADVERTENCIA: Alineacion fallo: {e}")
    sys.stdout.flush()
    seg_words = segments

# Diarization (opcional)
if ENABLE_DIARIZATION:
    print(f"\n[OPCIONAL] Diarizando con pyannote...")
    sys.stdout.flush()
    try:
        from asrtool.core.diarize import diarize_audio, assign_speakers_to_segments
        diar = diarize_audio(wav_path)

        diar_path = base.with_name(base.stem + ".diarization.json")
        diar_path.write_text(json.dumps({"diarization": diar}, ensure_ascii=False, indent=2), encoding="utf-8")

        seg_spk = assign_speakers_to_segments(segments, diar)
        spk_json_path = base.with_name(base.stem + ".spk.json")
        spk_json_path.write_text(json.dumps({"segments": seg_spk}, ensure_ascii=False, indent=2), encoding="utf-8")

        # SRT with speakers
        srt_spk_lines = []
        for i, seg in enumerate(seg_spk, 1):
            srt_spk_lines.append(f"{i}")
            srt_spk_lines.append(f"{format_timestamp(seg['start'])} --> {format_timestamp(seg['end'])}")
            speaker = seg.get('speaker', 'SPK_00')
            srt_spk_lines.append(f"[{speaker}] {seg['text']}")
            srt_spk_lines.append("")

        spk_srt_path = base.with_name(base.stem + ".spk.srt")
        spk_srt_path.write_text("\n".join(srt_spk_lines), encoding="utf-8")

        print(f"  OK: Diarizacion completada")
        sys.stdout.flush()
    except Exception as e:
        print(f"  ADVERTENCIA: Diarizacion fallo: {e}")
        sys.stdout.flush()
else:
    print(f"\n[SALTADO] Diarizacion (usar --with-diarization para activar)")
    sys.stdout.flush()

# Backup if project configured
if BACKUP_DIR:
    print(f"\n[BONUS] Copiando a backup del proyecto...")
    sys.stdout.flush()
    import shutil
    backup_video_dir = BACKUP_DIR / media_path.parent.name / "transcripts"
    backup_video_dir.mkdir(parents=True, exist_ok=True)

    for file in TRANSCRIPTS_DIR.glob(f"{media_path.stem}.*"):
        dest = backup_video_dir / file.name
        shutil.copy2(file, dest)

    print(f"  OK: Backup en {backup_video_dir}")
    sys.stdout.flush()

print(f"\n{'='*60}")
print(f"COMPLETADO EXITOSAMENTE")
print(f"{'='*60}")
print(f"Archivos generados en: {TRANSCRIPTS_DIR.resolve()}")
print(f"Total de archivos: {len(list(TRANSCRIPTS_DIR.glob(f'{media_path.stem}.*')))}")
sys.stdout.flush()
