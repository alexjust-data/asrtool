# asrtool - Professional Transcription & Translation Tool

Professional-grade audio/video transcription tool with advanced features for word-level alignment, speaker diarization, and context-aware translation.

## Overview

**asrtool** is a comprehensive transcription solution that combines:
- High-quality speech recognition (faster-whisper)
- Word-level alignment (WhisperX)
- Speaker diarization (pyannote.audio)
- Professional translation (Claude Sonnet 4.5 / Ollama)
- Technical term protection with glossaries
- Multiple export formats (SRT, VTT, MD, JSON)

## Key Features

### Core Capabilities
- **Speech Recognition**: State-of-the-art Whisper large-v3 model
- **Word-Level Timestamps**: Precise alignment using WhisperX
- **Speaker Identification**: Automatic diarization with pyannote.audio
- **YouTube Support**: Direct download and transcription from URLs
- **Multi-Format Export**: SRT, WebVTT, Markdown, JSON

### Translation System
- **Premium Translation**: Claude Sonnet 4.5 integration
- **Offline Translation**: Local processing with Ollama
- **Term Protection**: Glossary-based preservation of technical terms
- **Quality Assurance**: Automatic violation detection and reporting
- **Style Editing**: Post-translation refinement without altering terminology

### Advanced Features
- **Batch Processing**: Process multiple files with scripts
- **Bilingual Output**: Generate content in source and target languages simultaneously
- **WebVTT Word-by-Word**: Individual timestamps for each word
- **Speaker Labels**: Automatic speaker tagging in subtitles

## Quick Start

### Installation

```bash
# Clone or download the repository
cd asrtool

# Install dependencies
pip install -r requirements.txt

# Configure environment variables
cp .env.example .env
# Edit .env with your API keys
```

### Two Usage Modes

**1. CLI Mode (Typer-based):**
```bash
asrtool transcribe --input video.mp4 --lang es --align --diarize
```
- `--lang`: Language code (`es`=Spanish, `en`=English, `fr`=French, etc.)

**2. Standalone Scripts Mode (Recommended for batch processing):**
```bash
# Single video transcription
# Usage: transcribe_safe.py <video> [language] [project] [--with-diarization]
.\asrtool_env\Scripts\python.exe scripts\transcribe_safe.py video.mkv es ProjectName

# Batch processing with parallel structuring
# -Language: es, en, fr, etc. (default: es)
.\scripts\process_batch.ps1 -BaseDir "path\to\videos" -Language es -ProjectName "ProjectName"

# Local structuring with Ollama
.\asrtool_env\Scripts\python.exe scripts\structure_local.py "path\to\transcript.json"
```
- Language codes: `es` (Spanish), `en` (English), `fr` (French), `de` (German), `it` (Italian), `pt` (Portuguese), etc.

**See [WORKFLOW_STANDALONE_es.md](README_docs/WORKFLOW_STANDALONE_es.md) for complete standalone scripts guide.**

## Project Structure

```
asrtool/
├── asrtool/
│   ├── core/
│   │   ├── alignment.py          # WhisperX word alignment
│   │   ├── diarize.py            # pyannote speaker diarization
│   │   ├── export.py             # SRT/MD/JSON export
│   │   ├── export_words.py       # VTT word-by-word export
│   │   ├── media.py              # Audio/video processing
│   │   ├── transcribe.py         # Whisper ASR engine
│   │   ├── translate.py          # Translation orchestration
│   │   ├── claude_backend.py     # Claude API integration
│   │   ├── ollama_backend.py     # Ollama local integration
│   │   └── qa.py                 # Quality assurance
│   └── cli.py                    # Command-line interface
├── scripts/                      # Standalone scripts
│   ├── transcribe_safe.py        # Single video transcription
│   ├── transcribe.py             # Legacy transcribe
│   ├── structure_local.py        # Ollama structuring
│   ├── structure.py              # Claude structuring
│   ├── process_batch.ps1         # Batch processing
│   └── transcribe_batch.ps1      # Legacy batch
├── glossary/
│   ├── trading_terms.txt         # Technical terms glossary
│   └── dont_translate.txt        # Protected terms list
├── README_docs/                  # Documentation files
│   ├── WORKFLOW_STANDALONE_es.md # Standalone scripts guide
│   ├── WORKFLOW_STANDALONE_en.md
│   ├── QUICK_START_es.md         # CLI quick reference
│   ├── QUICK_START_en.md
│   ├── TRANSLATION_README_es.md  # Translation guide
│   ├── TRANSLATION_README_en.md
│   ├── ALIGNMENT_DIARIZATION_README_es.md  # Advanced features
│   └── ALIGNMENT_DIARIZATION_README_en.md
├── run_transcribe.py             # Entry point for CLI
├── .env.example                  # Configuration template
└── requirements.txt              # Python dependencies
```

## Configuration

### Environment Variables

Key variables in `.env`:

```env
# ASR Configuration
ASR_MODEL=medium              # Options: large-v3, medium, large-v2
ASR_DEVICE=cuda
ASR_COMPUTE=float16

# Translation (optional)
MT_BACKEND=claude
MT_SOURCE_LANG=es
MT_TARGET_LANG=en

# Local Structuring (Ollama)
OLLAMA_MODEL=gpt-oss:20b     # Model for structure_local.py

# API Keys
ANTHROPIC_API_KEY=sk-ant-your-key-here
HUGGING_FACE_TOKEN=hf_your-token-here

# Glossaries
GLOSSARY_FILE=glossary/trading_terms.txt
DO_NOT_TRANSLATE_FILE=glossary/dont_translate.txt
```

### Hardware Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| GPU | NVIDIA GTX 1060 (6GB) | RTX 3060+ (12GB) |
| RAM | 16 GB | 32 GB |
| Storage | 20 GB | 50 GB+ |
| CUDA | 11.8+ | 12.1+ |

### Dependencies

**Core:**
- Python 3.11+
- PyTorch with CUDA support
- faster-whisper 1.0.3
- ffmpeg (system dependency)

**Advanced:**
- whisperx 3.1.1 (word alignment)
- pyannote.audio 3.3.1 (diarization)
- anthropic 0.39.0 (Claude translation)
- httpx 0.27.2 (Ollama translation)

## Use Cases

### Educational Content
- Lecture transcription with speaker identification
- Multi-language subtitle generation
- Searchable video archives

### Business & Media
- Interview transcription with speaker labels
- Podcast transcription and translation
- Webinar documentation

### Technical Content
- Trading tutorial transcription (preserving technical terms)
- Technical presentation documentation
- API documentation from video tutorials

### Accessibility
- Automated subtitle generation for videos
- Multi-language content accessibility
- Hearing-impaired content adaptation

## Command Reference

### CLI Options

| Option | Description |
|--------|-------------|
| `--input` | Input file path or YouTube URL |
| `--lang` | Source language code (e.g., es, en) |
| `--outputs` | Output formats (srt,md,json,vtt) |
| `--align` | Enable word-level alignment |
| `--diarize` | Enable speaker diarization |
| `--translate` | Enable translation |
| `--to` | Target language code |
| `--mt-backend` | Translation backend (claude/ollama) |
| `--edit-final` | Apply style editing to translation |
| `--qa` | Generate quality assurance report |

### Example Commands

**Transcription Only:**
```bash
asrtool transcribe --input video.mp4 --lang es
```

**With Word Alignment:**
```bash
asrtool transcribe --input video.mp4 --lang es --align
```

**With Speakers:**
```bash
asrtool transcribe --input video.mp4 --lang es --align --diarize
```

**Full Pipeline:**
```bash
asrtool transcribe \
  --input video.mp4 --lang es \
  --outputs srt,md,json \
  --align --diarize \
  --translate --to en \
  --mt-backend claude --edit-final
```

## Output Formats

### Standard Outputs
- **SRT**: Standard subtitle format for video players
- **Markdown**: Human-readable transcript with timestamps
- **JSON**: Machine-readable format with full metadata

### Advanced Outputs
- **aligned.json**: Word-level timestamps for precise navigation
- **words.vtt**: WebVTT with individual word timings
- **spk.srt**: Subtitles with speaker labels ([SPK_00], [SPK_01])
- **diarization.json**: Complete speaker timeline
- **qa.md**: Quality assurance report for translations

## Performance

### Processing Times (RTX 3080)

| Task | 10-min Video | 1-hour Video |
|------|--------------|--------------|
| Transcription | ~2 min | ~12 min |
| + Alignment | ~2.5 min | ~15 min |
| + Diarization | ~4 min | ~24 min |
| + Translation (API) | ~4.5 min | ~27 min |

### Resource Usage

- **GPU VRAM**: 4-6 GB peak (large-v3 + alignment + diarization)
- **CPU**: 8+ cores recommended for parallel processing
- **Disk**: ~200 MB per hour of video (all outputs)

## Troubleshooting

### Common Issues

**CUDA Out of Memory:**
- Reduce model size: `ASR_MODEL=medium` in `.env`
- Process shorter segments
- Close other GPU applications

**WhisperX Not Found:**
```bash
pip install whisperx==3.1.1 transformers==4.44.2 accelerate==0.34.2
```

**Missing HuggingFace Token:**
1. Create account at https://huggingface.co
2. Request access to pyannote/speaker-diarization-3.1
3. Generate token at https://huggingface.co/settings/tokens
4. Add to `.env`: `HUGGING_FACE_TOKEN=hf_...`

**Poor Translation Quality:**
- Use `--mt-backend claude` instead of ollama
- Add `--edit-final` flag
- Expand glossary with domain-specific terms

## Documentation

- **[WORKFLOW_STANDALONE_es.md](README_docs/WORKFLOW_STANDALONE_es.md)** / **[_en.md](README_docs/WORKFLOW_STANDALONE_en.md)**: Complete standalone scripts workflow (recommended)
- **[QUICK_START_es.md](README_docs/QUICK_START_es.md)** / **[_en.md](README_docs/QUICK_START_en.md)**: CLI quick reference and common commands
- **[TRANSLATION_README_es.md](README_docs/TRANSLATION_README_es.md)** / **[_en.md](README_docs/TRANSLATION_README_en.md)**: Detailed translation system guide
- **[ALIGNMENT_DIARIZATION_README_es.md](README_docs/ALIGNMENT_DIARIZATION_README_es.md)** / **[_en.md](README_docs/ALIGNMENT_DIARIZATION_README_en.md)**: Word alignment and speaker diarization guide

## Development

### Project Structure

The project is organized into focused modules:

- **Core Processing**: `media.py`, `transcribe.py`
- **Advanced Features**: `alignment.py`, `diarize.py`
- **Translation**: `translate.py`, `claude_backend.py`, `ollama_backend.py`
- **Export**: `export.py`, `export_words.py`
- **Quality**: `qa.py`

### Architecture

```
Input (Video/Audio/URL)
    ↓
Media Processing (ffmpeg)
    ↓
Transcription (faster-whisper)
    ↓
[Optional] Word Alignment (WhisperX)
    ↓
[Optional] Speaker Diarization (pyannote)
    ↓
[Optional] Translation (Claude/Ollama)
    ↓
[Optional] Style Editing
    ↓
Export (SRT/VTT/MD/JSON)
```

## License

MIT License - See project repository for details.

## Credits

This project integrates several excellent open-source tools:
- **Whisper** by OpenAI
- **faster-whisper** by Systran
- **WhisperX** by Max Bain
- **pyannote.audio** by Hervé Bredin
- **Claude** by Anthropic
- **Ollama** by Ollama Inc.

## Contributing

Contributions are welcome. Please ensure:
- Code follows existing style conventions
- New features include documentation
- Tests are updated appropriately
- Commit messages are clear and descriptive

## Support

For issues, feature requests, or questions:
- Review documentation files in the repository
- Check troubleshooting sections
- Open an issue with detailed information

---

**Version:** 0.2.0
**Last Updated:** 2025-01-04
**Python:** 3.11+
**License:** MIT
