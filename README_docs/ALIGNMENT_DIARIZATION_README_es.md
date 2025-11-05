# Alineación y Diarización - asrtool

## Descripción General

Este documento describe las características avanzadas de **alineación palabra a palabra** (WhisperX) y **diarización de speakers** (pyannote.audio) integradas en asrtool.

> **NOTA IMPORTANTE:** La diarización es **OPCIONAL** y está **desactivada por defecto**. Solo actívala si tu video tiene múltiples speakers (entrevistas, conversaciones, webinars). Para videos con un solo instructor/speaker, NO es necesaria.

## Características Nuevas

### 1. **Alineación Palabra a Palabra (WhisperX)**
- Timestamps precisos para cada palabra individual
- Mejora la sincronización de subtítulos
- Permite búsqueda y navegación por palabras
- Base para subtítulos tipo "karaoke"

### 2. **Diarización de Speakers (pyannote.audio) - OPCIONAL**
- Identifica quién habla en cada momento
- Etiqueta automática de speakers (SPK_00, SPK_01, etc.)
- Útil para entrevistas, conversaciones, webinars (NO necesario para videos con un solo speaker)
- Se proyecta tanto a nivel de segmento como de palabra
- **Por defecto desactivada** - Activar con flag `--diarize` (CLI) o `--with-diarization` (scripts)

### 3. **Exportación WebVTT Palabra a Palabra**
- Un cue por palabra con timing preciso
- Incluye etiqueta de speaker si está disponible
- Compatible con reproductores modernos
- Perfecto para análisis detallado

## Instalación

### Requisitos Previos

#### 1. PyTorch con Soporte CUDA

Necesitas PyTorch instalado con soporte para tu GPU. Ajusta según tu versión de CUDA:

```bash
# Para CUDA 12.1 (verifica tu versión con: nvidia-smi)
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121

# Para CUDA 11.8
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# Para CPU (no recomendado, muy lento)
pip install torch torchvision torchaudio
```

#### 2. Dependencias Principales

```bash
pip install whisperx==3.1.1 transformers==4.44.2 accelerate==0.34.2
pip install pyannote.audio==3.3.1
pip install numpy==1.26.4
```

O instala todo desde requirements.txt:

```bash
pip install -r requirements.txt
```

### Configuración de Hugging Face Token

Los modelos de diarización de pyannote.audio son "gated" (requieren autorización).

#### Paso 1: Crear cuenta en Hugging Face
1. Visita https://huggingface.co
2. Crea una cuenta gratuita

#### Paso 2: Solicitar acceso al modelo
1. Ve a https://huggingface.co/pyannote/speaker-diarization-3.1
2. Haz clic en "Accept license" o "Request access"
3. Espera la aprobación (suele ser instantánea)

#### Paso 3: Obtener token
1. Ve a https://huggingface.co/settings/tokens
2. Crea un nuevo token con permisos de lectura
3. Copia el token (formato: `hf_xxxxxxxxxxxxxxxxxxxxxxxxxxxxx`)

#### Paso 4: Configurar en .env

```bash
HUGGING_FACE_TOKEN=hf_tu_token_aqui
DIARIZATION_MODEL=pyannote/speaker-diarization-3.1
```

## Uso

### Comandos Básicos

#### CLI Mode

**Solo Alineación Palabra a Palabra:**

```bash
asrtool transcribe --input video.mp4 --lang es --align
```

**Alineación + Diarización (solo si hay múltiples speakers):**

```bash
asrtool transcribe --input video.mp4 --lang es --align --diarize
```

#### Standalone Scripts Mode (Recomendado)

**Solo Alineación (sin diarización - default):**

```bash
.\asrtool_env\Scripts\python.exe scripts\transcribe_safe.py video.mkv es ProjectName
```

**Con Diarización (solo si hay múltiples speakers):**

```bash
.\asrtool_env\Scripts\python.exe scripts\transcribe_safe.py video.mkv es ProjectName --with-diarization
```

---

### Salidas Generadas

#### Sin Diarización (Default)
- `video.srt` - Subtítulos normales por segmento
- `video.aligned.json` - Segmentos con palabras y timestamps
- `video.words.vtt` - WebVTT con un cue por palabra

#### Con Diarización (Flag `--diarize` o `--with-diarization`)
- `video.srt` - Subtítulos básicos
- `video.aligned.json` - Palabras con timestamps
- `video.diarization.json` - Mapa de speakers
- `video.spk.json` - Segmentos con speaker
- `video.spk.srt` - Subtítulos con `[SPK_00]` prefijo
- `video.words.vtt` - **WebVTT palabra a palabra con speaker**

#### Pipeline Completo (Alineación + Diarización + Traducción)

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

## Ejemplos de Salidas

### 1. Archivo `.aligned.json` (Alineación)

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

### 2. Archivo `.diarization.json` (Mapa de Speakers)

```json
{
  "diarization": [
    {"start": 0.0, "end": 15.5, "speaker": "SPK_00"},
    {"start": 15.5, "end": 28.3, "speaker": "SPK_01"},
    {"start": 28.3, "end": 42.1, "speaker": "SPK_00"}
  ]
}
```

### 3. Archivo `.spk.srt` (Subtítulos con Speaker)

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

### 4. Archivo `.words.vtt` (WebVTT Palabra a Palabra)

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

## Casos de Uso

### 1. **Videos Educativos con Múltiples Instructores**

```bash
asrtool transcribe \
  --input "clase_magistral.mp4" \
  --lang es \
  --align \
  --diarize
```

**Beneficios:**
- Identifica automáticamente cada instructor
- Subtítulos etiquetados por speaker
- Búsqueda palabra por palabra
- Análisis de participación (quién habla más)

### 2. **Entrevistas y Podcasts**

```bash
asrtool transcribe \
  --input "podcast_ep01.mp3" \
  --lang es \
  --diarize \
  --translate \
  --to en
```

**Beneficios:**
- Diferencia entrevistador vs entrevistado
- Transcripción bilingüe con speakers
- Permite extraer citas por persona

### 3. **Análisis Detallado de Trading (Tu Caso)**

```bash
asrtool transcribe \
  --input "Leccion_05_OrderFlow.mp4" \
  --lang es \
  --align \
  --translate \
  --to en \
  --mt-backend claude
```

**Beneficios:**
- Timing preciso para sincronizar con gráficas
- Términos técnicos protegidos (POC, VWAP)
- Búsqueda de conceptos específicos por timestamp
- Traducción sin perder precisión técnica

### 4. **Subtítulos de Alta Calidad para YouTube**

```bash
asrtool transcribe \
  --input "https://youtube.com/watch?v=..." \
  --align \
  --outputs srt,vtt
```

**Beneficios:**
- VTT con timing perfecto palabra por palabra
- Compatible con reproductores modernos
- Permite búsqueda dentro del video

## Comparación de Formatos

| Formato | Nivel | Speakers | Caso de Uso |
|---------|-------|----------|-------------|
| `.srt` | Segmento (~5-10s) | No | Subtítulos estándar |
| `.spk.srt` | Segmento | Sí | Subtítulos con identificación de quién habla |
| `.words.vtt` | Palabra (~0.2-0.5s) | Sí (opcional) | Búsqueda precisa, karaoke, análisis |
| `.aligned.json` | Palabra | No | Procesamiento programático |
| `.spk.json` | Segmento | Sí | Análisis de participación |

## Rendimiento y Recursos

### Tiempos de Procesamiento Aproximados

Para un video de **10 minutos** en GPU RTX 3080:

| Etapa | Tiempo | GPU VRAM |
|-------|--------|----------|
| Transcripción (Whisper) | ~2 min | 4 GB |
| Alineación (WhisperX) | ~30 seg | 2 GB |
| Diarización (pyannote) | ~1 min | 3 GB |
| Traducción (Claude API) | ~30 seg | N/A (API) |
| **Total** | **~4 min** | **~5 GB pico** |

### Requisitos de Hardware

| Feature | GPU Recomendada | VRAM Mínima | CPU Alternativa |
|---------|-----------------|-------------|-----------------|
| Whisper large-v3 | RTX 3060+ | 6 GB | Posible (muy lento) |
| WhisperX | RTX 3060+ | 4 GB | Posible |
| Pyannote | RTX 3060+ | 4 GB | No recomendado |

## Troubleshooting

### Error: "WhisperX no está instalado"

**Solución:**
```bash
pip install whisperx==3.1.1 transformers==4.44.2 accelerate==0.34.2
```

### Error: "Falta HUGGING_FACE_TOKEN"

**Solución:**
1. Obtén token en https://huggingface.co/settings/tokens
2. Acepta licencia en https://huggingface.co/pyannote/speaker-diarization-3.1
3. Añade a `.env`:
```bash
HUGGING_FACE_TOKEN=hf_tu_token_aqui
```

### Error: "CUDA out of memory"

**Solución 1 - Usa modelo más pequeño:**
```bash
# En .env
ASR_MODEL=large-v2  # o medium
```

**Solución 2 - Procesa videos más cortos:**
```bash
# Divide video en chunks de 10 min con ffmpeg
ffmpeg -i video.mp4 -c copy -segment_time 600 -f segment video_part_%03d.mp4
```

**Solución 3 - Usa CPU (lento):**
```bash
# En .env
ASR_DEVICE=cpu
ASR_COMPUTE=int8
```

### Speakers mal identificados

**Problema:** SPK_00 y SPK_01 se mezclan o cambian.

**Solución:**
- Pyannote se basa en características acústicas (tono, timbre)
- Si los speakers son muy similares, puede confundirlos
- Considera post-procesar manualmente el `.diarization.json`
- Mejora con audio de mejor calidad (micrófonos separados)

### Palabras sin timestamps

**Problema:** Algunas palabras en `.words.vtt` tienen timestamps faltantes.

**Solución:**
- Esto puede ocurrir con audio de mala calidad
- WhisperX requiere audio claro para alinear correctamente
- Mejora: pre-procesa audio con noise reduction
- Verifica que el idioma especificado sea correcto

## Mejoras Futuras (Roadmap)

- [ ] Exportar SRT traducido con speakers
- [ ] Etiquetas personalizadas de speakers (nombre real vs SPK_00)
- [ ] Clustering de speakers por similaridad
- [ ] Alineación para traducción (palabra traducida + timestamp)
- [ ] Embeddings de speakers para reutilizar en múltiples videos
- [ ] Detección de solapamiento (cuando 2 personas hablan simultáneamente)

## Workflow Recomendado para Serie de Videos

Para tus 17 videos de trading:

```bash
#!/bin/bash
# Procesa todos los videos con pipeline completo

for video in Leccion_*.mp4; do
  echo "Procesando: $video"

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

  echo "Completado: $video"
  echo "---"
done

echo "¡Todos los videos procesados!"
```

**Salidas por video:**
- `Leccion_XX.srt` - Subtítulos español
- `Leccion_XX.spk.srt` - Subtítulos español con speakers
- `Leccion_XX.words.vtt` - WebVTT palabra a palabra
- `Leccion_XX.aligned.json` - Palabras con timestamps
- `Leccion_XX.diarization.json` - Mapa de speakers
- `Leccion_XX.en.srt` - Subtítulos inglés traducidos
- `Leccion_XX.en.md` - Markdown inglés
- `Leccion_XX.en.qa.md` - Informe de calidad

## Referencias

- **WhisperX:** https://github.com/m-bain/whisperX
- **pyannote.audio:** https://github.com/pyannote/pyannote-audio
- **Hugging Face:** https://huggingface.co/pyannote/speaker-diarization-3.1
- **WebVTT Spec:** https://www.w3.org/TR/webvtt1/

---

**Versión:** 0.2.0
**Última actualización:** 2025-01-04
