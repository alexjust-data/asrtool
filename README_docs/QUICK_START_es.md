# asrtool - Quick Start Guide

## Basic Commands

### 1. Simple Transcription
```bash
asrtool transcribe --input video.mp4 --lang es
```
**Outputs:** `video.srt`, `video.md`, `video.json`

---

### 2. Word-Level Alignment
```bash
asrtool transcribe --input "media\Leccion_01.mp4" --lang es --outputs srt,md,json --align
```
**Outputs:**
- `Leccion_01.srt` - Standard subtitles
- `Leccion_01.aligned.json` - Segments with word timestamps
- `Leccion_01.words.vtt` - WebVTT word-by-word

---

### 3. Alignment + Diarization (with Speakers)
```bash
asrtool transcribe --input "media\Leccion_01.mp4" --lang es --outputs srt,md,json --align --diarize
```
**Outputs:**
- `Leccion_01.srt` - Standard subtitles
- `Leccion_01.aligned.json` - Words with timestamps
- `Leccion_01.diarization.json` - Speaker map
- `Leccion_01.spk.json` - Segments with assigned speaker
- `Leccion_01.spk.srt` - Subtitles with `[SPK_00]` prefix
- `Leccion_01.words.vtt` - WebVTT word-by-word with speaker

---

### 4. Complete Pipeline (Alignment + Diarization + Translation)
```powershell
asrtool transcribe ^
  --input "media\Leccion_01.mp4" --lang es ^
  --outputs srt,md,json ^
  --align --diarize ^
  --translate --to en --mt-backend claude --edit-final
```

**Spanish Outputs:**
- `Leccion_01.srt` - Subtitles
- `Leccion_01.md` - Markdown
- `Leccion_01.json` - JSON metadata
- `Leccion_01.aligned.json` - Word-level alignment
- `Leccion_01.diarization.json` - Speaker map
- `Leccion_01.spk.json` - Segments with speakers
- `Leccion_01.spk.srt` - Subtitles with speakers
- `Leccion_01.words.vtt` - WebVTT word-by-word with speakers

**English Outputs (Translated):**
- `Leccion_01.en.srt` - Translated subtitles
- `Leccion_01.en.md` - Translated markdown
- `Leccion_01.en.json` - Translated JSON
- `Leccion_01.en.qa.md` - Quality Assurance report

---

## CLI Options

| Option | Description | Example |
|--------|-------------|---------|
| `--input` | File path or YouTube URL | `--input video.mp4` |
| `--lang` | Language code (es, en, fr, etc.) | `--lang es` |
| `--outputs` | Output formats | `--outputs srt,md,json` |
| `--align` | Word-level alignment (WhisperX) | `--align` |
| `--diarize` | Speaker identification (pyannote) | `--diarize` |
| `--translate` | Translate transcription | `--translate` |
| `--to` | Target language for translation | `--to en` |
| `--mt-backend` | Translation backend | `--mt-backend claude` |
| `--edit-final` | Post-translation style editing | `--edit-final` |
| `--qa` / `--no-qa` | Generate QA report (default: yes) | `--no-qa` |

---

## Batch Processing

### PowerShell Script for Windows
```powershell
# process_all.ps1
$videos = Get-ChildItem -Path "media" -Filter "Leccion_*.mp4"

foreach ($video in $videos) {
    Write-Host "Processing: $($video.Name)" -ForegroundColor Cyan

    asrtool transcribe `
        --input "$($video.FullName)" `
        --lang es `
        --outputs srt,md,json `
        --align `
        --diarize `
        --translate `
        --to en `
        --mt-backend claude `
        --edit-final

    Write-Host "Completed: $($video.Name)" -ForegroundColor Green
    Write-Host "---" -ForegroundColor Yellow
}

Write-Host "All videos processed!" -ForegroundColor Green
```

**Execute:**
```powershell
.\process_all.ps1
```

### Bash Script for Linux/Mac
```bash
#!/bin/bash
# process_all.sh

for video in media/Leccion_*.mp4; do
    echo "Processing: $video"

    asrtool transcribe \
        --input "$video" \
        --lang es \
        --outputs srt,md,json \
        --align \
        --diarize \
        --translate \
        --to en \
        --mt-backend claude \
        --edit-final

    echo "Completed: $video"
    echo "---"
done

echo "All videos processed!"
```

**Execute:**
```bash
chmod +x process_all.sh
./process_all.sh
```

---

## Quick Configuration

### Minimal .env File

```env
# ASR
ASR_MODEL=large-v3
ASR_DEVICE=cuda
ASR_COMPUTE=float16

# Paths
MEDIA_DIR=media
OUTPUTS_DIR=outputs

# Translation
MT_BACKEND=claude
MT_SOURCE_LANG=es
MT_TARGET_LANG=en

# API Keys
ANTHROPIC_API_KEY=sk-ant-your-key-here
HUGGING_FACE_TOKEN=hf_your-token-here

# Glossaries
GLOSSARY_FILE=glossary/trading_terms.txt
DO_NOT_TRANSLATE_FILE=glossary/dont_translate.txt
```

---

## Practical Notes

### Performance
- **WhisperX** and **pyannote** are GPU-intensive
- Process videos in manual queue or use batch scripts
- 10-min video takes approximately 4 min (RTX 3080)
- Required VRAM: approximately 5-6 GB peak

### Speaker Accuracy
- Overlap-based projection is robust
- For higher precision: smooth with moving majority over 2-3 word window
- Very similar speakers may occasionally be confused

### Word-by-Word VTT
- Generates large files, but ideal for:
  - Advanced search engines
  - Karaoke-style subtitles
  - Detailed timing analysis
  - Precise synchronization with charts

### Privacy
- If you cannot use HuggingFace token, alternative: **NVIDIA NeMo diarization**
- More complex configuration, but fully local

---

## Quick Troubleshooting

### Error: "WhisperX not installed"
```bash
pip install whisperx==3.1.1 transformers==4.44.2 accelerate==0.34.2
```

### Error: "Missing HUGGING_FACE_TOKEN"
1. Get token: https://huggingface.co/settings/tokens
2. Accept license: https://huggingface.co/pyannote/speaker-diarization-3.1
3. Add to `.env`: `HUGGING_FACE_TOKEN=hf_...`

### Error: "CUDA out of memory"
Reduce model in `.env`:
```env
ASR_MODEL=large-v2  # or medium
```

### Speakers incorrectly identified
- Poor audio quality can confuse pyannote
- Use separate microphones if possible
- Manually post-process `.diarization.json` if necessary

---

## Real-World Usage Examples

### Case 1: Tutorial Video (Single Instructor)
```bash
asrtool transcribe ^
  --input "Tutorial_Django.mp4" --lang es ^
  --align ^
  --translate --to en --mt-backend claude
```

### Case 2: Interview (2+ Persons)
```bash
asrtool transcribe ^
  --input "CEO_Interview.mp4" --lang es ^
  --align --diarize ^
  --outputs srt,md,json
```

### Case 3: Trading Videos (Your Case - 17 Videos)
```bash
asrtool transcribe ^
  --input "Lesson_05_OrderFlow.mp4" --lang es ^
  --align --diarize ^
  --translate --to en --mt-backend claude --edit-final
```

### Case 4: YouTube to Quality Subtitles
```bash
asrtool transcribe ^
  --input "https://youtube.com/watch?v=..." ^
  --align ^
  --outputs srt,vtt
```

---

## Output File Structure

```
outputs/
├── video.srt                    # Original subtitles (segments)
├── video.md                     # Readable markdown
├── video.json                   # Complete metadata
├── video.aligned.json           # Words with timestamps
├── video.diarization.json       # Speaker map
├── video.spk.json               # Segments with speaker
├── video.spk.srt                # Subtitles with [SPK_00]
├── video.words.vtt              # WebVTT word-by-word
├── video.en.srt                 # Translation (subtitles)
├── video.en.md                  # Translation (markdown)
├── video.en.json                # Translation (metadata)
└── video.en.qa.md               # Quality report
```

---

## Resources

- **Translation Documentation:** [TRANSLATION_README.md](TRANSLATION_README.md)
- **Alignment/Diarization Documentation:** [ALIGNMENT_DIARIZATION_README.md](ALIGNMENT_DIARIZATION_README.md)
- **WhisperX Repository:** https://github.com/m-bain/whisperX
- **pyannote Repository:** https://github.com/pyannote/pyannote-audio

---

**Version:** 0.2.0
**Last Updated:** 2025-01-04
