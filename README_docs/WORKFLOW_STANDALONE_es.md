# Flujo de Trabajo con Scripts Standalone - asrtool

## Descripción General

Esta guía documenta el uso de **scripts standalone** para procesamiento masivo de videos, estructuración local con Ollama, y generación de transcripciones organizadas.

**Diferencias con CLI:**
- **Scripts standalone**: Ejecución directa con Python, ideales para batch processing
- **CLI (typer)**: Comando `asrtool transcribe` con opciones interactivas

**Ventajas de scripts standalone:**
- ✅ Mayor control sobre directorios de salida
- ✅ Procesamiento paralelo con PowerShell Jobs
- ✅ Estructuración local con Ollama (sin costos de API)
- ✅ Generación automática de archivos `.narrative.txt`
- ✅ Organización en carpetas `transcripts/`

---

## Scripts Disponibles

### 1. `transcribe_safe.py` - Transcripción Individual

Transcribe un video individual con todas las opciones configurables.

**Uso:**
```bash
.\asrtool_env\Scripts\python.exe scripts\transcribe_safe.py <video> [idioma] [proyecto] [--with-diarization]
```

**Parámetros:**
- `<video>`: Ruta al archivo de video (mkv, mp4, avi, mov)
- `[idioma]`: Código de idioma (default: `es`)
- `[proyecto]`: Nombre del proyecto (default: valor de `PROJECT_NAME` en .env)
- `[--with-diarization]`: Flag opcional para activar diarización (default: desactivado)

**Ejemplo:**
```powershell
.\asrtool_env\Scripts\python.exe scripts\transcribe_safe.py "C:\videos\practica_03.mkv" es SersanSystems
```

**Archivos generados:**
```
video_dir/transcripts/
├── video_name.json              # Transcripción completa con metadatos
├── video_name.srt               # Subtítulos estándar
├── video_name.md                # Markdown con timestamps
├── video_name.narrative.txt     # Texto puro sin timestamps
├── video_name.aligned.json      # Alineación palabra a palabra (WhisperX)
└── [OPCIONAL] video_name.spk.json        # Con speakers (si --with-diarization)
└── [OPCIONAL] video_name.spk.srt         # SRT con speakers
└── [OPCIONAL] video_name.words.vtt       # VTT palabra a palabra
└── [OPCIONAL] video_name.diarization.json # Mapa de speakers
```

**Total archivos:** 5 (sin diarización) o 9 (con diarización)

---

### 2. `structure_local.py` - Estructuración con Ollama

Organiza transcripciones en un documento markdown estructurado por temas, usando Ollama (local, sin costos).

**Uso:**
```bash
.\asrtool_env\Scripts\python.exe scripts\structure_local.py <archivo_json>
```

**Parámetros:**
- `<archivo_json>`: Ruta al archivo JSON de transcripción generado por `transcribe_safe.py`

**Ejemplo:**
```powershell
.\asrtool_env\Scripts\python.exe scripts\structure_local.py "C:\videos\transcripts\practica_03.json"
```

**Salida:**
```
video_dir/transcripts/
└── video_name.structured.md     # Documento estructurado por temas con índice navegable
```

**Características:**
- **Modelo preferido:** `gpt-oss:20b` (configurable en `.env` con `OLLAMA_MODEL`)
- **Timeout:** 8 horas (28800 segundos) - ideal para videos largos
- **Índice navegable:** Enlaces markdown a cada sección
- **Preserva todo el texto original** con timestamps
- **Organización automática** por temas coherentes

**Formato de salida:**
```markdown
# Título del Video

## 📑 Índice
1. [Introducción](#introduccion) - [00:00]
2. [Conceptos Básicos](#conceptos-basicos) - [05:30]
...

---

## Introducción {#introduccion}

**[00:00]** Texto completo del segmento...

**[02:15]** Continúa el texto...
```

**Requisitos:**
- Ollama corriendo localmente: `ollama serve`
- Modelo instalado: `ollama pull gpt-oss:20b` (o el modelo configurado)

---

### 3. `process_batch.ps1` - Procesamiento Masivo

Procesa múltiples videos automáticamente con transcripción secuencial y estructuración paralela.

**Uso:**
```powershell
.\scripts\process_batch.ps1 -BaseDir <directorio> [-Language <idioma>] [-ProjectName <proyecto>] [-SkipStructure]
```

**Parámetros:**
- `-BaseDir`: Directorio base donde buscar videos (requerido)
- `-Language`: Idioma de transcripción (default: `es`)
- `-ProjectName`: Nombre del proyecto (default: `SersanSystems`)
- `-SkipStructure`: Flag para saltar estructuración (default: no se salta)

**Ejemplo:**
```powershell
.\scripts\process_batch.ps1 -BaseDir "C:\Users\AlexJ\Desktop\00_projects\03_cursos\03_SersansSistemas_algoritmico\02_practice\02_workshops" -ProjectName "SersanSystems"
```

**Comportamiento:**
1. Busca todos los videos (mkv, mp4, avi, mov) recursivamente en `BaseDir`
2. **Transcribe** cada video secuencialmente
3. **Lanza estructuración** en segundo plano (PowerShell Job) automáticamente
4. **Salta videos** ya procesados (si existe `transcripts/video_name.json`)
5. **Espera** a que terminen todas las estructuraciones al final

**Ventajas:**
- ✅ No bloquea la transcripción esperando estructuración
- ✅ Procesamiento paralelo eficiente
- ✅ Reanudación automática (salta videos ya procesados)
- ✅ Monitoreo en tiempo real de progreso

**Extensiones soportadas:**
- `.mkv`
- `.mp4`
- `.avi`
- `.mov`

**Salida:**
```
Directorio_Base/
├── video_01/
│   └── transcripts/
│       ├── video_01.json
│       ├── video_01.srt
│       ├── video_01.md
│       ├── video_01.narrative.txt
│       ├── video_01.aligned.json
│       └── video_01.structured.md    # Generado en paralelo
├── video_02/
│   └── transcripts/
│       ├── ...
```

---

## Configuración (.env)

### Variables Esenciales

```env
# Modelo y Runtime
ASR_MODEL=medium              # Modelo Whisper: medium (recomendado), large-v3
ASR_DEVICE=cuda               # Usar GPU NVIDIA
ASR_COMPUTE=float16           # Precisión: float16 (GPU), int8 (CPU)

# Paths
MEDIA_DIR=media               # Directorio temporal para archivos WAV
OUTPUTS_DIR=outputs           # Directorio de salidas (se sobreescribe con OUTPUTS_DIR env variable)

# Ollama (Estructuración Local)
OLLAMA_MODEL=gpt-oss:20b      # Modelo preferido para structure_local.py

# Diarización (Opcional)
HUGGING_FACE_TOKEN=hf_xxx     # Token de HuggingFace para pyannote.audio
DIARIZATION_MODEL=pyannote/speaker-diarization-3.1
```

### Recomendaciones de Hardware

| Componente | Mínimo | Recomendado |
|------------|--------|-------------|
| **GPU** | RTX 3060 (8GB VRAM) | RTX 4060+ (8GB+) |
| **RAM** | 16 GB | 32 GB |
| **Modelo Whisper** | medium | large-v3 (si tienes 12GB+ VRAM) |
| **Ollama Model** | llama3:latest (7GB) | gpt-oss:20b (13GB) |

---

## Flujo de Trabajo Completo

### Caso 1: Video Individual

```powershell
# 1. Transcribir video
.\asrtool_env\Scripts\python.exe scripts\transcribe_safe.py "practica_03.mkv" es SersanSystems

# 2. Estructurar con Ollama
.\asrtool_env\Scripts\python.exe scripts\structure_local.py "C:\path\to\transcripts\practica_03.json"
```

**Tiempo aproximado (video 2h21m en RTX 4060):**
- Transcripción: ~30-40 minutos
- Estructuración: ~20-60 minutos (depende del modelo Ollama)

---

### Caso 2: Procesamiento Masivo

```powershell
# Procesar todos los videos de un directorio
.\scripts\process_batch.ps1 -BaseDir "C:\videos\curso_trading" -ProjectName "SersanSystems"
```

**El script automáticamente:**
1. ✅ Encuentra todos los videos
2. ✅ Transcribe secuencialmente
3. ✅ Lanza estructuración en paralelo (Jobs)
4. ✅ Salta videos ya procesados
5. ✅ Espera a que terminen todas las estructuraciones

**Para 28 videos (45+ horas):**
- Transcripción total: ~15-20 horas (secuencial)
- Estructuración: Se ejecuta en paralelo (no añade tiempo significativo)

---

### Caso 3: Solo Estructuración (si ya tienes JSON)

```powershell
# Estructurar múltiples JSONs existentes
$jsons = Get-ChildItem -Path "C:\videos" -Filter "*.json" -Recurse

foreach ($json in $jsons) {
    .\asrtool_env\Scripts\python.exe scripts\structure_local.py $json.FullName
}
```

---

## Archivos Generados

### Transcripción (`transcribe_safe.py`)

| Archivo | Descripción | Tamaño Aprox. |
|---------|-------------|---------------|
| `.json` | Metadatos completos (segmentos, timestamps) | ~500 KB |
| `.srt` | Subtítulos estándar | ~150 KB |
| `.md` | Markdown con timestamps | ~200 KB |
| `.narrative.txt` | **Texto puro sin timestamps** | ~100 KB |
| `.aligned.json` | Palabras con timestamps (WhisperX) | ~2 MB |

**Total (sin diarización):** ~3 MB por video

### Estructuración (`structure_local.py`)

| Archivo | Descripción | Tamaño Aprox. |
|---------|-------------|---------------|
| `.structured.md` | Documento organizado por temas con índice | ~150 KB |

### Diarización (con `--with-diarization`)

| Archivo | Descripción | Tamaño Aprox. |
|---------|-------------|---------------|
| `.spk.json` | Segmentos con speakers | ~600 KB |
| `.spk.srt` | SRT con etiquetas [SPK_00] | ~180 KB |
| `.words.vtt` | VTT palabra a palabra con speakers | ~3 MB |
| `.diarization.json` | Mapa de speakers | ~100 KB |

**Total (con diarización):** ~7 MB por video

---

## Organización de Archivos

### Estructura de Directorios

```
00_projects/
└── SersanSystems/
    ├── 02_practice/
    │   └── 02_workshops/
    │       ├── 13-practice-03/
    │       │   ├── practica_03.mkv           # Video original
    │       │   └── transcripts/              # Salidas organizadas
    │       │       ├── practica_03.json
    │       │       ├── practica_03.srt
    │       │       ├── practica_03.md
    │       │       ├── practica_03.narrative.txt
    │       │       ├── practica_03.aligned.json
    │       │       └── practica_03.structured.md
    │       ├── 14-practice-04/
    │       │   ├── practica_04.mkv
    │       │   └── transcripts/
    │       │       └── ...
```

**Ventajas:**
- ✅ Todo en una carpeta `transcripts/` por video
- ✅ Fácil localización de archivos
- ✅ No contamina directorio del video original
- ✅ Compatible con sistemas de backup

---

## Troubleshooting

### Error: Ollama timeout

**Problema:** `ERROR: Ollama tardó demasiado (timeout)`

**Causa:** El modelo Ollama necesita más tiempo para procesar videos largos

**Solución:** El timeout ya está configurado a 8 horas (28800 seg). Si sigue fallando:
1. Usa modelo más rápido: `ollama pull llama3` y cambia `OLLAMA_MODEL=llama3:latest` en `.env`
2. Verifica que Ollama esté corriendo: `ollama serve`
3. Revisa uso de recursos: `ollama ps`

---

### Error: Proceso se detiene en [3/6]

**Problema:** Transcripción se detiene después de crear WAV

**Causa:** Modelo Whisper no descargado o insuficiente VRAM

**Solución:**
1. Cambia a modelo más pequeño en `.env`: `ASR_MODEL=medium`
2. Verifica VRAM disponible: `nvidia-smi`
3. Cierra otras aplicaciones que usen GPU

---

### Error: Videos ya procesados no se saltan

**Problema:** `process_batch.ps1` vuelve a procesar videos existentes

**Causa:** No encuentra el archivo JSON esperado

**Solución:**
1. Verifica que el JSON existe en: `video_dir/transcripts/video_name.json`
2. Verifica permisos de lectura en el directorio
3. Si el JSON existe pero está incompleto, elimínalo para reprocesar

---

### Diarización usa CPU en vez de GPU

**Problema:** Diarización muy lenta (~45 min en vez de ~5 min)

**Solución:** El script ya fuerza GPU. Verifica:
1. `torch.cuda.is_available()` retorna `True`:
   ```python
   python -c "import torch; print(torch.cuda.is_available())"
   ```
2. PyTorch instalado con CUDA:
   ```bash
   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
   ```

---

### PowerShell Jobs no terminan

**Problema:** `process_batch.ps1` muestra "Esperando..." indefinidamente

**Solución:**
1. Revisa Jobs manualmente:
   ```powershell
   Get-Job
   ```
2. Ve output de un Job específico:
   ```powershell
   Receive-Job -Id <job_id>
   ```
3. Detén Jobs si están colgados:
   ```powershell
   Stop-Job -Id <job_id>
   Remove-Job -Id <job_id>
   ```

---

## Comparación: Scripts Standalone vs CLI

| Característica | Scripts Standalone | CLI (typer) |
|----------------|-------------------|-------------|
| **Ejecución** | `python scripts/transcribe_safe.py` | `asrtool transcribe` |
| **Batch processing** | ✅ `process_batch.ps1` | ❌ Manual |
| **Estructuración local** | ✅ `structure_local.py` | ❌ No disponible |
| **Archivo .narrative.txt** | ✅ Automático | ❌ No genera |
| **Organización transcripts/** | ✅ Automático | ❌ Usa `outputs/` |
| **Diarización** | Opcional (flag) | Opcional (flag) |
| **Procesamiento paralelo** | ✅ PowerShell Jobs | ❌ Secuencial |
| **Control de OUTPUTS_DIR** | ✅ Variable de entorno | ✅ Opción CLI |

**Recomendación:** Usa **scripts standalone** para procesamiento masivo y producción.

---

## Comandos Útiles

### Verificar modelos Ollama instalados
```bash
ollama list
```

### Instalar modelo Ollama
```bash
ollama pull gpt-oss:20b
```

### Verificar GPU disponible
```bash
nvidia-smi
```

### Ver Jobs de PowerShell
```powershell
Get-Job
```

### Limpiar Jobs completados
```powershell
Get-Job | Where-Object {$_.State -eq "Completed"} | Remove-Job
```

### Contar archivos generados
```powershell
Get-ChildItem -Path "C:\videos" -Filter "*.json" -Recurse | Measure-Object
```

---

## Próximos Pasos

1. **Procesamiento masivo**: Usa `process_batch.ps1` para procesar tu colección completa de videos
2. **Monitoreo**: Revisa Jobs con `Get-Job` durante el procesamiento
3. **Verificación**: Valida que todos los videos generaron `.structured.md`
4. **Organización**: Todos los archivos quedan en `transcripts/` de cada video

---

**Versión:** 1.0.0
**Última actualización:** 2025-01-05
**Autor:** Documentación asrtool
