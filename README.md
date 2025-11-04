# asrtool

Universal transcription CLI (local files, YouTube) with faster-whisper.

## Features

- 🎥 YouTube audio download with yt-dlp
- 📁 Local audio/video file transcription
- 🤖 Powered by faster-whisper (Whisper optimized)
- 📝 Multiple output formats: SRT, Markdown, JSON
- 🎯 Voice Activity Detection (VAD) for better accuracy
- ⚡ GPU acceleration support (CUDA)

## Installation

```bash
pip install -e .
```

## Usage

### Transcribe a local file

```bash
asrtool transcribe --input path/to/video.mp4 --lang es
```

### Transcribe from YouTube

```bash
asrtool transcribe --input "https://youtube.com/watch?v=..." --outputs srt,md,json
```

### Options

- `--input`: Local file path or YouTube URL (required)
- `--lang`: Force language code (e.g., 'es', 'en'). Auto-detect if not specified
- `--outputs`: Comma-separated list of formats: srt, md, json (default: "srt,md,json")

## Configuration

Edit `.env` file to customize:

```env
ASR_MODEL=large-v3        # Whisper model size
ASR_DEVICE=cuda           # cuda or cpu
ASR_COMPUTE=float16       # float16, int8
MEDIA_DIR=media           # Downloaded/temp media
OUTPUTS_DIR=outputs       # Transcription outputs
```

## Requirements

- Python 3.11+
- ffmpeg (for audio processing)
- CUDA-capable GPU (optional, for faster processing)

## License

MIT
