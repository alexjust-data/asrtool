# Translation System - asrtool

## Overview

This professional translation system integrates **Claude Sonnet 4.5** and **Ollama** to translate automatic transcriptions while maintaining accuracy of trading technical terms.

## Key Features

### 1. **Technical Term Protection**
- Glossary system to protect specific terms
- Protected tokens are not translated or modified
- Preserves exact capitalization and original form

### 2. **Multiple Translation Backends**
- **Claude** (recommended): Maximum quality, contextual precision
- **Ollama** (offline): Local translation without internet connection

### 3. **Optional Final Editing**
- Post-translation style and grammar improvement
- Without altering meaning or protected terms

### 4. **Quality Assurance (QA)**
- Automatic glossary violation report
- Protected token statistics
- Capitalization variation detection

## Installation

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

New dependencies:
- `anthropic==0.39.0` - Claude API client
- `httpx==0.27.2` - HTTP client for Ollama

### 2. Configure Environment Variables

Copy `.env.example` to `.env` and configure:

```bash
cp .env.example .env
```

#### Minimal Configuration for Claude:

```env
# Translation backend
MT_BACKEND=claude
MT_SOURCE_LANG=es
MT_TARGET_LANG=en

# Claude API
ANTHROPIC_API_KEY=sk-ant-your-api-key-here

# Glossaries
GLOSSARY_FILE=glossary/trading_terms.txt
DO_NOT_TRANSLATE_FILE=glossary/dont_translate.txt
```

#### Configuration for Ollama (offline):

```env
MT_BACKEND=ollama
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=llama3:latest
```

### 3. Prepare Glossaries

Glossary files already include common trading terms. Edit them according to your needs:

- `glossary/trading_terms.txt` - General technical terms
- `glossary/dont_translate.txt` - Terms that NEVER get translated

**Format:**
```text
# Comments with #
POC
VWAP
Kelly
S&P 500
```

## Usage

### Basic Command

```bash
asrtool transcribe --input video.mp4 --lang es --translate --to en
```

### Translation Options

| Option | Description | Example |
|--------|-------------|---------|
| `--translate` | Enable translation | `--translate` |
| `--to` | Target language | `--to en` |
| `--mt-backend` | Backend to use | `--mt-backend claude` |
| `--edit-final` | Style editing | `--edit-final` |
| `--qa / --no-qa` | QA report (default: enabled) | `--no-qa` |

### Complete Examples

#### 1. High-Quality Translation (Claude)

```bash
asrtool transcribe \
  --input "Leccion_01.mp4" \
  --lang es \
  --outputs srt,md,json \
  --translate \
  --to en \
  --mt-backend claude \
  --edit-final
```

**Generated outputs:**
- `Leccion_01.es.srt` - Spanish subtitles (original)
- `Leccion_01.es.md` - Spanish markdown
- `Leccion_01.es.json` - JSON with metadata
- `Leccion_01.en.srt` - English translated subtitles
- `Leccion_01.en.md` - Translated markdown
- `Leccion_01.en.json` - Translated JSON
- `Leccion_01.en.qa.md` - Quality report

#### 2. Offline Translation (Ollama)

```bash
asrtool transcribe \
  --input "Leccion_02.mp4" \
  --lang es \
  --translate \
  --to en \
  --mt-backend ollama
```

#### 3. Transcription Only (No Translation)

```bash
asrtool transcribe \
  --input "video.mp4" \
  --lang es \
  --outputs srt,md
```

#### 4. From YouTube with Translation

```bash
asrtool transcribe \
  --input "https://youtube.com/watch?v=..." \
  --translate \
  --to en \
  --mt-backend claude
```

## System Architecture

### Workflow

```
1. ASR Transcription (Whisper)
   ↓
2. Term protection (placeholders)
   ↓
3. Translation (Claude or Ollama)
   ↓
4. Term restoration
   ↓
5. Final editing (optional)
   ↓
6. Quality Assurance
   ↓
7. Export (SRT, MD, JSON)
```

### Modules

| File | Responsibility |
|---------|----------------|
| `translate.py` | Main orchestrator, token protection/restoration |
| `claude_backend.py` | Translation and editing with Claude API |
| `ollama_backend.py` | Translation and editing with Ollama |
| `qa.py` | Quality control, violation report |
| `cli.py` | Command-line interface |

## Glossaries

### trading_terms.txt
Technical terms that must be preserved:
- Order Flow, POC, VWAP
- Kelly Criterion, R:R, TP1/TP2
- Indicators: EMA, RSI, MACD
- Instruments: ES, NQ, S&P 500

### dont_translate.txt
Terms that NEVER get translated:
- Abbreviations: POC, VWAP, RSI
- Tickers: ES, NQ, NASDAQ
- Technical acronyms: PnL, DCA, CFD

**Note:** Longer terms are protected first (automatic sorting by length).

## Quality Assurance (QA)

The QA report includes:

```markdown
# QA Report

- Total chars: 15234

## Protected tokens presence
- POC: 12
- VWAP: 8
- Kelly: 5
- ES: 23

## Case/variant warnings
- seg 42 token VWAP: text where "vwap" appears in lowercase...
```

**Interpretation:**
- `Total chars`: Total translated characters
- `Protected tokens presence`: How many times each term appears
- `Case/variant warnings`: Detected capitalization variations

## Comparison: Claude vs Ollama

| Feature | Claude | Ollama |
|----------------|--------|--------|
| **Quality** | Excellent | Good |
| **Context** | Very long (200k tokens) | Limited (4-32k) |
| **Speed** | Fast (API) | Variable (local) |
| **Cost** | Included in Max subscription | Free |
| **Connection** | Requires internet | Offline |
| **Technical precision** | Superior | Acceptable |
| **Glossary respect** | Excellent | Variable |

### When to Use Each

**Claude (Recommended):**
- Technical/professional content
- "Final" quality translation
- You need maximum precision
- You have stable connection

**Ollama:**
- No internet connection
- Drafts or quick tests
- Total privacy (local)
- Pre-translation for cost savings

## Recommended Workflow for 17 Videos

### Complete Pipeline

```bash
# 1. Transcribe and translate each video
for video in Leccion_*.mp4; do
  asrtool transcribe \
    --input "$video" \
    --lang es \
    --outputs srt,md,json \
    --translate \
    --to en \
    --mt-backend claude \
    --edit-final
done

# 2. Review QA reports
cat outputs/*.en.qa.md

# 3. Adjust glossaries as needed
# Edit glossary/trading_terms.txt if you find new terms

# 4. Re-translate only problematic videos if necessary
```

## Output File Structure

```
outputs/
├── Leccion_01.srt              # Original subtitles (ES)
├── Leccion_01.md               # Original markdown (ES)
├── Leccion_01.json             # Original metadata
├── Leccion_01.en.srt           # Translated subtitles (EN)
├── Leccion_01.en.md            # Translated markdown (EN)
├── Leccion_01.en.json          # Translated metadata
└── Leccion_01.en.qa.md         # Quality report
```

## Troubleshooting

### Error: "Missing ANTHROPIC_API_KEY"
**Solution:** Configure your API key in `.env`:
```env
ANTHROPIC_API_KEY=sk-ant-...
```

### Error: Ollama not responding
**Solution:**
1. Verify Ollama is running: `ollama serve`
2. Download the model: `ollama pull llama3`
3. Verify connection: `curl http://localhost:11434/api/generate`

### Protected terms appear translated
**Solution:**
1. Verify terms are in `dont_translate.txt`
2. Ensure capitalization is exact
3. Review QA report for variants
4. Add variants to glossary if necessary

### Low quality translation
**Solution:**
1. Use `--mt-backend claude` instead of ollama
2. Add `--edit-final` to improve style
3. Enrich glossary with technical context
4. For Ollama, try larger models: `gemma2`, `mistral`

## Future Improvements (Optional)

If you want to expand the system:

1. **WhisperX**: Word-by-word alignment
2. **Pyannote.audio**: Diarization (identify who speaks)
3. **Batch processing**: Translate multiple videos in parallel
4. **Automatic summaries**: Generate summaries with Claude
5. **Automatic chapters**: Thematic segmentation
6. **Dynamic glossary**: Automatic detection of new terms

## Support and Contributions

To report issues or suggest improvements, contact the developer or open an issue in the project repository.

---

**Version:** 0.2.0
**Last Updated:** 2025-01-04
