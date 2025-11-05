# Alignment and Diarization - asrtool

## Overview

This document describes the advanced features of **word-level alignment** (WhisperX) and **speaker diarization** (pyannote.audio) integrated into asrtool.

## New Features

### 1. **Word-Level Alignment (WhisperX)**
- Precise timestamps for each individual word
- Improved subtitle synchronization
- Enables word-based search and navigation
- Foundation for "karaoke-style" subtitles

### 2. **Speaker Diarization (pyannote.audio)**
- Identifies who speaks at each moment
- Automatic speaker labeling (SPK_00, SPK_01, etc.)
- Useful for interviews, conversations, webinars
- Projects to both segment and word levels

### 3. **Word-by-Word WebVTT Export**
- One cue per word with precise timing
- Includes speaker label if available
- Compatible with modern players
- Perfect for detailed analysis

## Installation

### Prerequisites

#### 1. PyTorch with CUDA Support

You need PyTorch installed with GPU support. Adjust according to your CUDA version:

```bash
# For CUDA 12.1 (check your version with: nvidia-smi)
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121

# For CUDA 11.8
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# For CPU (not recommended, very slow)
pip install torch torchvision torchaudio
```

#### 2. Main Dependencies

```bash
pip install whisperx==3.1.1 transformers==4.44.2 accelerate==0.34.2
pip install pyannote.audio==3.3.1
pip install numpy==1.26.4
```

Or install everything from requirements.txt:

```bash
pip install -r requirements.txt
```

### Hugging Face Token Configuration

Pyannote.audio diarization models are "gated" (require authorization).

#### Step 1: Create Hugging Face Account
1. Visit https://huggingface.co
2. Create a free account

#### Step 2: Request Model Access
1. Go to https://huggingface.co/pyannote/speaker-diarization-3.1
2. Click "Accept license" or "Request access"
3. Wait for approval (usually instant)

#### Step 3: Get Token
1. Go to https://huggingface.co/settings/tokens
2. Create a new token with read permissions
3. Copy the token (format: `hf_xxxxxxxxxxxxxxxxxxxxxxxxxxxxx`)

#### Step 4: Configure in .env

```bash
HUGGING_FACE_TOKEN=hf_your_token_here
DIARIZATION_MODEL=pyannote/speaker-diarization-3.1
```

## Usage

### Basic Commands

#### Word-Level Alignment Only

```bash
asrtool transcribe --input video.mp4 --lang es --align
```

**Generated outputs:**
- `video.srt` - Standard segment-based subtitles
- `video.aligned.json` - Segments with words and timestamps
- `video.words.vtt` - WebVTT with one cue per word

#### Diarization Only

```bash
asrtool transcribe --input video.mp4 --lang es --diarize
```

**Generated outputs:**
- `video.srt` - Standard subtitles
- `video.diarization.json` - Speaker map with timestamps
- `video.spk.json` - Segments with speaker label
- `video.spk.srt` - Subtitles with `[SPK_00]` prefix

#### Alignment + Diarization (Complete)

```bash
asrtool transcribe --input video.mp4 --lang es --align --diarize
```

**Generated outputs:**
- `video.srt` - Basic subtitles
- `video.aligned.json` - Words with timestamps
- `video.diarization.json` - Speaker map
- `video.spk.json` - Segments with speaker
- `video.spk.srt` - Subtitles with speaker
- `video.words.vtt` - **Word-by-word WebVTT with speaker**

#### Full Pipeline (Alignment + Diarization + Translation)

```bash
asrtool transcribe \
  --input "Leccion_01.mp4" \
  --lang es \
  --outputs srt,md,json \
  --align \
  --diarize \
  --translate \
  --to en \
  --mt-backend claude \
  --edit-final
```

## Output Examples

### 1. `.aligned.json` File (Alignment)

```json
{
  "segments": [
    {
      "start": 0.5,
      "end": 3.2,
      "text": "Hola bienvenidos al curso de trading",
      "words": [
        {"word": "Hola", "start": 0.5, "end": 0.8},
        {"word": "bienvenidos", "start": 0.9, "end": 1.5},
        {"word": "al", "start": 1.6, "end": 1.7},
        {"word": "curso", "start": 1.8, "end": 2.1},
        {"word": "de", "start": 2.2, "end": 2.3},
        {"word": "trading", "start": 2.4, "end": 3.2}
      ]
    }
  ]
}
```

### 2. `.diarization.json` File (Speaker Map)

```json
{
  "diarization": [
    {"start": 0.0, "end": 15.5, "speaker": "SPK_00"},
    {"start": 15.5, "end": 28.3, "speaker": "SPK_01"},
    {"start": 28.3, "end": 42.1, "speaker": "SPK_00"}
  ]
}
```

### 3. `.spk.srt` File (Subtitles with Speaker)

```
1
00:00:00,500 --> 00:00:03,200
[SPK_00] Hola bienvenidos al curso de trading

2
00:00:03,500 --> 00:00:07,800
[SPK_00] Hoy vamos a ver el concepto de POC

3
00:00:15,500 --> 00:00:19,200
[SPK_01] ¿Podrías explicar qué es el VWAP?
```

### 4. `.words.vtt` File (Word-by-Word WebVTT)

```
WEBVTT

1
00:00:00.500 --> 00:00:00.800
SPK_00: Hola

2
00:00:00.900 --> 00:00:01.500
SPK_00: bienvenidos

3
00:00:01.600 --> 00:00:01.700
SPK_00: al

4
00:00:01.800 --> 00:00:02.100
SPK_00: curso
```

## Use Cases

### 1. **Educational Videos with Multiple Instructors**

```bash
asrtool transcribe \
  --input "lecture.mp4" \
  --lang es \
  --align \
  --diarize
```

**Benefits:**
- Automatically identifies each instructor
- Speaker-labeled subtitles
- Word-by-word search
- Participation analysis (who speaks more)

### 2. **Interviews and Podcasts**

```bash
asrtool transcribe \
  --input "podcast_ep01.mp3" \
  --lang es \
  --diarize \
  --translate \
  --to en
```

**Benefits:**
- Differentiates interviewer vs interviewee
- Bilingual transcription with speakers
- Enables quote extraction by person

### 3. **Detailed Trading Analysis (Your Case)**

```bash
asrtool transcribe \
  --input "Leccion_05_OrderFlow.mp4" \
  --lang es \
  --align \
  --translate \
  --to en \
  --mt-backend claude
```

**Benefits:**
- Precise timing for chart synchronization
- Protected technical terms (POC, VWAP)
- Specific concept search by timestamp
- Translation without losing technical precision

### 4. **High-Quality Subtitles for YouTube**

```bash
asrtool transcribe \
  --input "https://youtube.com/watch?v=..." \
  --align \
  --outputs srt,vtt
```

**Benefits:**
- VTT with perfect word-by-word timing
- Compatible with modern players
- Enables in-video search

## Format Comparison

| Format | Level | Speakers | Use Case |
|---------|-------|----------|-------------|
| `.srt` | Segment (~5-10s) | No | Standard subtitles |
| `.spk.srt` | Segment | Yes | Subtitles with speaker identification |
| `.words.vtt` | Word (~0.2-0.5s) | Yes (optional) | Precise search, karaoke, analysis |
| `.aligned.json` | Word | No | Programmatic processing |
| `.spk.json` | Segment | Yes | Participation analysis |

## Performance and Resources

### Approximate Processing Times

For a **10-minute video** on RTX 3080 GPU:

| Stage | Time | GPU VRAM |
|-------|--------|----------|
| Transcription (Whisper) | ~2 min | 4 GB |
| Alignment (WhisperX) | ~30 sec | 2 GB |
| Diarization (pyannote) | ~1 min | 3 GB |
| Translation (Claude API) | ~30 sec | N/A (API) |
| **Total** | **~4 min** | **~5 GB peak** |

### Hardware Requirements

| Feature | Recommended GPU | Minimum VRAM | CPU Alternative |
|---------|-----------------|-------------|-----------------|
| Whisper large-v3 | RTX 3060+ | 6 GB | Possible (very slow) |
| WhisperX | RTX 3060+ | 4 GB | Possible |
| Pyannote | RTX 3060+ | 4 GB | Not recommended |

## Troubleshooting

### Error: "WhisperX not installed"

**Solution:**
```bash
pip install whisperx==3.1.1 transformers==4.44.2 accelerate==0.34.2
```

### Error: "Missing HUGGING_FACE_TOKEN"

**Solution:**
1. Get token at https://huggingface.co/settings/tokens
2. Accept license at https://huggingface.co/pyannote/speaker-diarization-3.1
3. Add to `.env`:
```bash
HUGGING_FACE_TOKEN=hf_your_token_here
```

### Error: "CUDA out of memory"

**Solution 1 - Use smaller model:**
```bash
# In .env
ASR_MODEL=large-v2  # or medium
```

**Solution 2 - Process shorter videos:**
```bash
# Split video into 10-min chunks with ffmpeg
ffmpeg -i video.mp4 -c copy -segment_time 600 -f segment video_part_%03d.mp4
```

**Solution 3 - Use CPU (slow):**
```bash
# In .env
ASR_DEVICE=cpu
ASR_COMPUTE=int8
```

### Speakers Incorrectly Identified

**Problem:** SPK_00 and SPK_01 get mixed or switched.

**Solution:**
- Pyannote relies on acoustic features (pitch, timbre)
- If speakers are very similar, it may confuse them
- Consider manually post-processing `.diarization.json`
- Improves with better audio quality (separate microphones)

### Words Without Timestamps

**Problem:** Some words in `.words.vtt` have missing timestamps.

**Solution:**
- This can occur with poor audio quality
- WhisperX requires clear audio for proper alignment
- Improvement: pre-process audio with noise reduction
- Verify that the specified language is correct

## Future Improvements (Roadmap)

- [ ] Export translated SRT with speakers
- [ ] Custom speaker labels (real name vs SPK_00)
- [ ] Speaker clustering by similarity
- [ ] Alignment for translation (translated word + timestamp)
- [ ] Speaker embeddings for reuse across multiple videos
- [ ] Overlap detection (when 2 people speak simultaneously)

## Recommended Workflow for Video Series

For your 17 trading videos:

```bash
#!/bin/bash
# Process all videos with full pipeline

for video in Leccion_*.mp4; do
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

**Outputs per video:**
- `Leccion_XX.srt` - Spanish subtitles
- `Leccion_XX.spk.srt` - Spanish subtitles with speakers
- `Leccion_XX.words.vtt` - Word-by-word WebVTT
- `Leccion_XX.aligned.json` - Words with timestamps
- `Leccion_XX.diarization.json` - Speaker map
- `Leccion_XX.en.srt` - English translated subtitles
- `Leccion_XX.en.md` - English markdown
- `Leccion_XX.en.qa.md` - Quality report

## References

- **WhisperX:** https://github.com/m-bain/whisperX
- **pyannote.audio:** https://github.com/pyannote/pyannote-audio
- **Hugging Face:** https://huggingface.co/pyannote/speaker-diarization-3.1
- **WebVTT Spec:** https://www.w3.org/TR/webvtt1/

---

**Version:** 0.2.0
**Last Updated:** 2025-01-04
