# Pipeline de Transcripcion Automatica - asrtool

Documentacion completa del pipeline de transcripcion para videos de SersanSistemas.

---

## Tabla de Contenidos

1. [Configuracion Inicial](#configuracion-inicial)
2. [Organizacion por Proyectos](#organizacion-por-proyectos)
3. [Transcripcion Individual](#transcripcion-individual)
4. [Transcripcion Masiva](#transcripcion-masiva)
5. [Archivos Generados](#archivos-generados)
6. [Solucion de Problemas](#solucion-de-problemas)

---

## Configuracion Inicial

### Requisitos del Sistema

- **GPU**: NVIDIA con CUDA 11.8+ (recomendado RTX 3060 o superior)
- **RAM**: Minimo 16GB, recomendado 32GB
- **Espacio**: ~20GB para modelos + espacio temporal para audio
- **Python**: 3.11+

### Entorno Verificado

```powershell
cd C:\Users\AlexJ\Desktop\01_tools\asrtool
.\asrtool_env\Scripts\activate
python -c "import torch; print(f'PyTorch: {torch.__version__}'); print(f'CUDA: {torch.cuda.is_available()}')"
```

**Salida esperada:**
```
PyTorch: 2.5.1+cu121
CUDA: True
GPU: NVIDIA GeForce RTX 4060
```

### Variables de Entorno (.env)

Archivo: `C:\Users\AlexJ\Desktop\01_tools\asrtool\.env`

```env
# Modelo y Hardware
ASR_MODEL=medium           # Opciones: tiny, base, small, medium, large-v2, large-v3
ASR_DEVICE=cuda            # Opciones: cuda (GPU) o cpu
ASR_COMPUTE=float16        # Opciones: float16 (GPU), int8 (CPU/ahorro RAM)

# Directorios
MEDIA_DIR=media
OUTPUTS_DIR=outputs        # Se sobrescribe en ejecucion

# API Keys
ANTHROPIC_API_KEY=sk-ant-api03-xxxxx
HUGGING_FACE_TOKEN=hf_xxxxx

# Idiomas
MT_SOURCE_LANG=es
MT_TARGET_LANG=en
MT_BACKEND=claude

# Glosarios
GLOSSARY_FILE=glossary/trading_terms.txt
DO_NOT_TRANSLATE_FILE=glossary/dont_translate.txt
```

---

## Organizacion por Proyectos

### Estructura de Directorios

El sistema permite organizar archivos temporales y backups por proyecto:

```
asrtool/
├── 00_projects/
│   ├── SersanSystems/
│   │   ├── media/                    ← WAV temporales de este proyecto
│   │   │   └── practica_03_16k.wav
│   │   ├── outputs/                  ← Backup centralizado de outputs
│   │   │   ├── 13-practice-03/
│   │   │   │   ├── practica_03.json
│   │   │   │   ├── practica_03.srt
│   │   │   │   └── ...
│   │   │   ├── 14-practice-04/
│   │   │   └── ...
│   │   └── pipeline.md
│   ├── OtroProyecto/
│   │   ├── media/
│   │   └── outputs/
│   └── ...
└── media/                            ← Media global (si no se usa proyecto)
```

### Ventajas

- **Media organizada**: WAV temporales separados por proyecto
- **Backup centralizado**: Copia de todos los outputs en `00_projects/{proyecto}/outputs/`
- **Outputs principales**: Siguen en la carpeta del video original
- **Limpieza facil**: Eliminar `00_projects/{proyecto}/media/` libera espacio

### Uso con Proyectos

**Opcion 1: Variable de entorno**
```powershell
$env:PROJECT_NAME="SersanSystems"
.\asrtool_env\Scripts\python.exe transcribe.py "<VIDEO>" es
```

**Opcion 2: Parametro directo (recomendado)**
```powershell
.\asrtool_env\Scripts\python.exe transcribe.py "<VIDEO>" es SersanSystems
```

**Sin proyecto (modo clasico)**
```powershell
.\asrtool_env\Scripts\python.exe transcribe.py "<VIDEO>" es
```

---

## Transcripcion Individual

### Comando Base (CON proyecto)

```powershell
cd C:\Users\AlexJ\Desktop\01_tools\asrtool
$env:OUTPUTS_DIR="<DIRECTORIO_DEL_VIDEO>"
.\asrtool_env\Scripts\python.exe scripts\transcribe.py "<RUTA_VIDEO>" es <PROYECTO>
```

### Comando Base (SIN proyecto)

```powershell
cd C:\Users\AlexJ\Desktop\01_tools\asrtool
$env:OUTPUTS_DIR="<DIRECTORIO_DEL_VIDEO>"
.\asrtool_env\Scripts\python.exe scripts\transcribe.py "<RUTA_VIDEO>" es
```

### Ejemplo Practico (CON proyecto SersanSystems)

```powershell
cd C:\Users\AlexJ\Desktop\01_tools\asrtool

$env:OUTPUTS_DIR="C:\Users\AlexJ\Desktop\00_projects\03_cursos\03_SersansSistemas_algoritmico\02_practice\02_workshops\13-practice-03"

.\asrtool_env\Scripts\python.exe scripts\transcribe.py "C:\Users\AlexJ\Desktop\00_projects\03_cursos\03_SersansSistemas_algoritmico\02_practice\02_workshops\13-practice-03\practica_03.mkv" es SersanSystems
```

**Resultado:**
- Outputs en: `13-practice-03/` (carpeta del video)
- Backup en: `00_projects/SersanSystems/outputs/13-practice-03/`
- Media temporal en: `00_projects/SersanSystems/media/`

### Pipeline de Procesamiento

El script ejecuta automaticamente estos pasos:

1. **Conversion de Audio** (FFmpeg)
   - Extrae audio del video
   - Convierte a WAV 16kHz mono
   - Duracion: ~6 segundos para video de 2h

2. **Transcripcion** (faster-whisper)
   - Modelo: Configurable en .env (actual: medium)
   - Utiliza GPU (CUDA) con float16
   - Deteccion automatica de idioma
   - Voice Activity Detection (VAD) activado
   - Duracion modelo medium: ~20-30 minutos para video de 2h
   - Duracion modelo large-v3: ~15-25 minutos para video de 2h

3. **Alineacion de Palabras** (WhisperX) - OPCIONAL
   - Timestamps precisos palabra por palabra
   - Modelos especificos por idioma
   - Duracion: ~10-15 minutos

4. **Diarizacion** (pyannote.audio) - OPCIONAL
   - Identificacion de hablantes (requiere --with-diarization)
   - Etiquetado SPK_00, SPK_01, etc.
   - Usa GPU automaticamente (si disponible)
   - Duracion: ~5-10 minutos (CPU: ~45-90 min)

5. **Exportacion Multi-formato**
   - Genera 9 archivos base diferentes
   - Incluye .narrative.txt (texto puro sin timestamps)
   - Duracion: <1 minuto

6. **Estructuracion con Ollama** (PASO SEPARADO - OPCIONAL)
   - Analiza contenido y organiza por temas
   - Crea indice navegable con enlaces
   - Genera .structured.md
   - Usa gpt-oss:20b (local, gratis)

**Tiempo Total Estimado (RTX 4060 con modelo medium):**
- Video 2h: ~35-50 minutos (Transcripcion: 20-30min + Align: 10min + Diarize: 5-10min)
- Video 1h: ~20-30 minutos (Transcripcion: 10-15min + Align: 5min + Diarize: 3-5min)

**Comparacion de modelos:**
| Modelo    | VRAM  | Calidad | Tiempo (2h video) |
|-----------|-------|---------|-------------------|
| base      | 1GB   | 85%     | ~40-50 min        |
| small     | 2GB   | 90%     | ~30-40 min        |
| medium    | 5GB   | 95%     | ~20-30 min        |
| large-v3  | 10GB  | 100%    | ~15-25 min        |

---

## Transcripcion Masiva

### Script de Batch con Estructuracion Automatica (NUEVO)

Archivo: `C:\Users\AlexJ\Desktop\01_tools\asrtool\scripts\process_batch.ps1`

**Ventajas sobre transcribe_batch.ps1:**
- ✅ Transcribe videos secuencialmente
- ✅ Lanza estructuracion con Ollama en paralelo (Jobs en segundo plano)
- ✅ No bloquea la siguiente transcripcion mientras estructura
- ✅ Puede omitir estructuracion con -SkipStructure

### Comando Base (CON proyecto + estructuracion)

```powershell
cd C:\Users\AlexJ\Desktop\01_tools\asrtool
.\scripts\process_batch.ps1 -BaseDir "<DIRECTORIO_BASE>" -ProjectName "<PROYECTO>"
```

### Comando Base (SIN estructuracion)

```powershell
cd C:\Users\AlexJ\Desktop\01_tools\asrtool
.\scripts\process_batch.ps1 -BaseDir "<DIRECTORIO_BASE>" -ProjectName "<PROYECTO>" -SkipStructure
```

### Ejemplo: Procesar todos los workshops CON proyecto

```powershell
cd C:\Users\AlexJ\Desktop\01_tools\asrtool

.\scripts\transcribe_batch.ps1 -BaseDir "C:\Users\AlexJ\Desktop\00_projects\03_cursos\03_SersansSistemas_algoritmico\02_practice\02_workshops" -ProjectName "SersanSystems"
```

**Resultado:**
- Outputs en: Cada carpeta de video
- Backup en: `00_projects/SersanSystems/outputs/`
- Media temporal en: `00_projects/SersanSystems/media/`

### Caracteristicas del Script

- **Busqueda Recursiva**: Encuentra todos los videos en subcarpetas
- **Deteccion Inteligente**: Omite videos ya procesados (si existe .srt)
- **Progress Tracking**: Muestra contador [X/Total] en tiempo real
- **Manejo de Errores**: Continua con el siguiente video si uno falla
- **Resumen Final**: Estadisticas de exitos/fallos/omitidos

### Opciones Avanzadas

```powershell
# Solo MP4
.\scripts\transcribe_batch.ps1 -BaseDir "<DIR>" -FilePattern "*.mp4"

# Cambiar idioma
.\scripts\transcribe_batch.ps1 -BaseDir "<DIR>" -Language "en"

# Multiples formatos
.\scripts\transcribe_batch.ps1 -BaseDir "<DIR>" -FilePattern "*.mkv,*.mp4,*.avi"

# Con proyecto
.\scripts\transcribe_batch.ps1 -BaseDir "<DIR>" -ProjectName "SersanSystems"

# Combinando parametros
.\scripts\transcribe_batch.ps1 -BaseDir "<DIR>" -Language "en" -ProjectName "SersanSystems" -FilePattern "*.mp4,*.mkv"
```

### Salida del Script

```
=====================================
PROCESAMIENTO MASIVO DE VIDEOS
=====================================
Directorio base: C:\...\02_workshops
Idioma: es
Videos encontrados: 15

[1/15] Procesando: practica_01.mkv
  Directorio: C:\...\11-practice-01
  Iniciando transcripcion...
  OK: WAV creado
  OK: Transcripcion completada: 234 segmentos
  OK: Alineacion completada
  OK: Diarizacion completada
  COMPLETADO en 00:18:45

[2/15] Procesando: practica_02.mkv
  OMITIDO: Ya existe transcripcion

...

=====================================
RESUMEN DEL PROCESAMIENTO
=====================================
Total de videos: 15
Exitosos: 12
Fallidos: 1
Omitidos: 2
```

---

## Archivos Generados

Para cada video procesado, se generan hasta 11 archivos (dependiendo de opciones):

### Estructura de Salida

```
13-practice-03/
├── transcripts/                     # Subcarpeta organizada
│   ├── practica_03.json            # Transcripcion completa (metadata + segmentos)
│   ├── practica_03.srt             # Subtitulos estandar (compatible con reproductores)
│   ├── practica_03.md              # Transcripcion legible con timestamps
│   ├── practica_03.narrative.txt   # 🆕 Texto puro sin timestamps (narrativo corrido)
│   ├── practica_03.aligned.json    # Palabras con timestamps precisos
│   ├── practica_03.structured.md   # 🆕 Documento organizado por temas (con Ollama)
│   ├── practica_03.diarization.json  # Timeline de hablantes (si --with-diarization)
│   ├── practica_03.spk.json        # Segmentos con speakers asignados (si --with-diarization)
│   ├── practica_03.spk.srt         # Subtitulos con etiquetas [SPK_XX] (si --with-diarization)
│   ├── practica_03.words.vtt       # WebVTT palabra por palabra (si --with-diarization)
│   └── practica_03_16k.wav         # Audio extraido (temporal)
└── practica_03.mkv                  # Video original
```

### Descripcion de Archivos

#### 🆕 `.narrative.txt` - Texto Narrativo Puro (NUEVO)
```
Muy buenas tardes a todos. Aquí empezamos la tercera sesión del curso de trading algorítmico...
```
**Uso:** Lectura continua, análisis de texto, procesamiento NLP
**Características:**
- Sin timestamps
- Sin formato markdown
- Texto corrido natural
- Ideal para análisis semántico

#### 🆕 `.structured.md` - Documento Organizado (NUEVO - Requiere Ollama)
```markdown
# Práctica 03 - Trading Algorítmico: Canales de Donchian

## 📑 Índice
1. [Introducción](#intro) - [00:01]
2. [Bases de Datos](#bases-datos) - [02:38]
3. [Canales de Donchian](#donchian) - [18:26]

---

## Introducción {#intro}
**[00:01]** Muy buenas tardes a todos...
```
**Uso:** Estudio organizado, navegación temática, referencia rápida
**Características:**
- Índice con enlaces navegables
- Secciones identificadas por contenido
- Timestamps preservados
- TODO el texto original agrupado por temas

#### 1. `.json` - Transcripcion Base
```json
{
  "language": "es",
  "segments": [
    {
      "id": 0,
      "start": 0.0,
      "end": 5.2,
      "text": "Bienvenidos a la practica numero tres."
    }
  ]
}
```
**Uso:** Integracion con otras herramientas, analisis programatico

#### 2. `.srt` - Subtitulos Estandar
```srt
1
00:00:00,000 --> 00:00:05,200
Bienvenidos a la practica numero tres.

2
00:00:05,200 --> 00:00:10,500
Hoy vamos a trabajar con indicadores Donchian.
```
**Uso:** Reproductores de video (VLC, YouTube, etc.)

#### 3. `.md` - Transcripcion Markdown
```markdown
# practica_03

## 00:00:00 - 00:00:05
Bienvenidos a la practica numero tres.

## 00:00:05 - 00:00:10
Hoy vamos a trabajar con indicadores Donchian.
```
**Uso:** Documentacion, lectura humana

#### 4. `.aligned.json` - Timestamps Palabra por Palabra
```json
{
  "segments": [
    {
      "start": 0.0,
      "end": 5.2,
      "text": "Bienvenidos a la practica numero tres.",
      "words": [
        {"word": "Bienvenidos", "start": 0.0, "end": 0.8},
        {"word": "a", "start": 0.82, "end": 0.9},
        {"word": "la", "start": 0.92, "end": 1.1}
      ]
    }
  ]
}
```
**Uso:** Analisis detallado, busqueda de palabras especificas

#### 5. `.words.vtt` - WebVTT Palabra por Palabra
```vtt
WEBVTT

00:00:00.000 --> 00:00:00.800
Bienvenidos

00:00:00.820 --> 00:00:00.900
a

00:00:00.920 --> 00:00:01.100
la
```
**Uso:** Subtitulos estilo karaoke, busqueda sincronizada

#### 6. `.diarization.json` - Timeline de Hablantes
```json
{
  "diarization": [
    {"start": 0.0, "end": 45.3, "speaker": "SPK_00"},
    {"start": 45.5, "end": 120.2, "speaker": "SPK_01"}
  ]
}
```
**Uso:** Analisis de participacion, separacion de hablantes

#### 7. `.spk.json` - Segmentos con Speakers
```json
{
  "segments": [
    {
      "start": 0.0,
      "end": 5.2,
      "text": "Bienvenidos a la practica.",
      "speaker": "SPK_00"
    }
  ]
}
```
**Uso:** Transcripcion con atribucion de hablantes

#### 8. `.spk.srt` - Subtitulos con Speakers
```srt
1
00:00:00,000 --> 00:00:05,200
[SPK_00] Bienvenidos a la practica numero tres.

2
00:00:05,200 --> 00:00:10,500
[SPK_01] Hola, gracias por la introduccion.
```
**Uso:** Subtitulos identificando quien habla

---

## Solucion de Problemas

### Error: "No module named 'whisperx'"

**Problema:** Dependencia no instalada

**Solucion:**
```powershell
cd C:\Users\AlexJ\Desktop\01_tools\asrtool
.\asrtool_env\Scripts\activate
pip install -r requirements.txt
```

### Error: "CUDA out of memory" o proceso se cuelga al cargar modelo

**Problema:** GPU sin suficiente VRAM o RAM insuficiente

**Solucion:** Cambiar a modelo mas pequeno en `.env`:
```env
ASR_MODEL=medium  # Requiere ~5GB VRAM (recomendado)
# ASR_MODEL=small   # Requiere ~2GB VRAM
# ASR_MODEL=base    # Requiere ~1GB VRAM
```

**Nota:** El modelo `medium` ofrece excelente balance calidad/recursos (95% calidad vs 100% de large-v3)

### Video ya procesado pero quiero reprocesar

**Solucion:** Eliminar el archivo `.srt` del directorio del video:
```powershell
del "C:\ruta\al\video\video.srt"
```

### Proceso se detiene/cuelga durante transcripcion

**Sintomas:**
- GPU al 90-100% pero no progresa
- Proceso termina sin error despues de cargar modelo
- Se queda en fase [3/7] sin avanzar

**Diagnostico:**
```powershell
# Verificar que GPU está trabajando
nvidia-smi

# Ejecutar test de diagnostico
cd C:\Users\AlexJ\Desktop\01_tools\asrtool
.\asrtool_env\Scripts\python.exe test_detailed.py
```

**Causas comunes:**
1. **Modelo no descargado**: Primera vez toma tiempo descargar (1.5GB para medium)
2. **VAD colgado**: Problema con Voice Activity Detection
3. **Memoria insuficiente**: Usar modelo más pequeño
4. **Múltiples procesos Python**: Cerrar otros scripts corriendo

**Soluciones:**
```powershell
# 1. Matar procesos python colgados
taskkill /F /IM python.exe

# 2. Limpiar cache temporal
cd C:\Users\AlexJ\Desktop\01_tools\asrtool
Remove-Item -Recurse -Force .\media\*

# 3. Si VAD falla, deshabilitar en transcribe.py (linea 26):
#    vad_filter=False  # Cambiar True a False
```

### Transcripcion incorrecta

**Causas comunes:**
- Audio de baja calidad
- Multiples idiomas mezclados
- Ruido de fondo alto

**Solucion:** Probar con modelo mas grande o pre-procesar audio

---

## Tiempo de Procesamiento Estimado

### Por Video (RTX 4060)

| Duracion Video | Tiempo Procesamiento | VRAM Usada |
|----------------|---------------------|------------|
| 30 minutos     | ~8-12 min           | 4-5 GB     |
| 1 hora         | ~15-25 min          | 5-6 GB     |
| 2 horas        | ~30-50 min          | 5-6 GB     |

### Procesamiento Masivo (15 videos de 2h cada uno)

- **Tiempo total**: ~7-12 horas
- **Recomendacion**: Ejecutar durante la noche
- **Archivos generados**: 120 archivos (8 por video)
- **Espacio en disco**: ~500MB por video (2h)

---

## Funcionalidades Avanzadas

### 1. Traduccion con Glosario (Claude/Ollama)

**Implementado:** Sistema completo de traduccion con proteccion de terminos tecnicos.

```powershell
# Traducir ES -> EN con Claude
.\asrtool_env\Scripts\python.exe transcribe.py "<VIDEO>" es --translate --to en --mt-backend claude

# Traducir con edicion final
.\asrtool_env\Scripts\python.exe transcribe.py "<VIDEO>" es --translate --to en --edit-final

# Traducir offline con Ollama
.\asrtool_env\Scripts\python.exe transcribe.py "<VIDEO>" es --translate --to en --mt-backend ollama
```

**Caracteristicas:**
- Glosarios en `glossary/trading_terms.txt` y `dont_translate.txt`
- Proteccion de terminos: POC, VWAP, Kelly, R:R, TP1, etc.
- Mantiene capitalizacion exacta
- Edicion final con Claude sin alterar terminos
- QA automatico (reporte `.qa.md`)

### 2. Soporte Multilingue (99 idiomas)

**Whisper soporta 99 idiomas:** es, en, zh, ja, ko, ar, tr, ru, fr, de, pt, it, nl, etc.

**Ejemplos:**
```powershell
# Turco -> Espanol
.\asrtool_env\Scripts\python.exe transcribe.py "<VIDEO>" tr --translate --to es

# Chino -> Ingles
.\asrtool_env\Scripts\python.exe transcribe.py "<VIDEO>" zh --translate --to en

# Auto-detectar idioma
.\asrtool_env\Scripts\python.exe transcribe.py "<VIDEO>" --translate --to es
```

**Codigos comunes:** es (Espanol), en (Ingles), zh (Chino), ja (Japones), ko (Coreano), ar (Arabe), tr (Turco), ru (Ruso), fr (Frances), de (Aleman), pt (Portugues), it (Italiano)

### 3. Control de Calidad (QA)

**Generacion automatica de reportes:**
- Verifica terminos protegidos no traducidos
- Detecta violaciones de capitalizacion
- Cuenta apariciones de terminos del glosario
- Archivo: `<video>.en.qa.md`

Activado por defecto. Desactivar con `--no-qa`.

### 4. Archivos Adicionales con Traduccion

Con `--translate` se generan archivos extra:
- `<video>.en.json` - Transcripcion traducida
- `<video>.en.srt` - Subtitulos traducidos
- `<video>.en.md` - Transcripcion traducida en Markdown
- `<video>.en.qa.md` - Reporte de calidad

---

## Estructuracion de Contenido con Ollama (LOCAL)

### Que es la Estructuracion

Despues de la transcripcion, opcionalmente puedes **organizar el contenido por temas** usando Ollama (100% local y gratis).

**Proceso:**
1. Lee la transcripcion completa con timestamps
2. Identifica temas/secciones basandose en el contenido
3. Crea titulos descriptivos para cada seccion
4. Genera un indice navegable con enlaces
5. Agrupa TODO el texto original por temas (sin perder nada)

**Resultado:** Archivo `.structured.md` con navegacion tematica

### Script de Estructuracion

Archivo: `C:\Users\AlexJ\Desktop\01_tools\asrtool\scripts\structure_local.py`

### Comando Individual

```powershell
cd C:\Users\AlexJ\Desktop\01_tools\asrtool

.\asrtool_env\Scripts\python.exe scripts\structure_local.py "transcripts\practica_03.json"
```

**Requisitos:**
- Ollama instalado y corriendo (`ollama serve`)
- Modelo instalado (preferiblemente `gpt-oss:20b` o `llama3`)

### Procesamiento Masivo (Automatico)

El script `process_batch.ps1` ejecuta estructuracion **automaticamente en segundo plano**:

```powershell
# Transcribe + Estructura en paralelo
.\scripts\process_batch.ps1 -BaseDir "<DIR>" -ProjectName "SersanSystems"

# Solo transcribir (sin estructurar)
.\scripts\process_batch.ps1 -BaseDir "<DIR>" -ProjectName "SersanSystems" -SkipStructure
```

**Ventajas del procesamiento paralelo:**
- La transcripcion continua con el siguiente video
- La estructuracion corre en segundo plano (PowerShell Jobs)
- No bloquea el pipeline principal
- Puedes procesar 10 videos mientras estructura los primeros

### Modelo Preferido: gpt-oss:20b

Configurado en `.env`:
```env
OLLAMA_MODEL=gpt-oss:20b
```

**Caracteristicas:**
- 20 billones de parametros
- Mejor comprension de contexto que llama3
- Estructuracion mas coherente
- 100% local, sin APIs

### Duracion Estimada

| Video | Estructuracion (gpt-oss:20b) |
|-------|------------------------------|
| 30min | ~5-8 minutos                 |
| 1h    | ~10-15 minutos               |
| 2h    | ~20-30 minutos               |

**Nota:** Puede variar segun CPU/RAM disponible

### Ejemplo de Salida

**Input:** `practica_03.json` (transcripcion con timestamps)

**Output:** `practica_03.structured.md`
```markdown
# Práctica 03 - Trading Algorítmico: Canales de Donchian

## 📑 Índice
1. [Introducción y Configuración Técnica](#intro) - [00:01]
2. [Bases de Datos y Velas](#bases-datos) - [02:38]
3. [Caso Real: Publicación de Resultados](#caso-real) - [04:30]
4. [Importancia de la Base Intradiaria](#importancia) - [09:18]
5. [Canales de Donchian: Introducción](#donchian) - [18:26]

---

## Introducción y Configuración Técnica {#intro}

**[00:01]** Muy buenas tardes a todos. Aquí empezamos...
**[00:19]** tanto monitor no sé dónde tengo yo la transmisión...

## Bases de Datos y Velas {#bases-datos}

**[02:38]** introdujimos el bueno los canales de don chan...
**[03:44]** que alguien me preguntó al respecto de por qué...
```

---

## Comandos de Referencia Rapida

### Verificar entorno
```powershell
cd C:\Users\AlexJ\Desktop\01_tools\asrtool
.\asrtool_env\Scripts\python.exe -c "import torch; print(torch.cuda.is_available())"
```

### Un video (CON proyecto)
```powershell
$env:OUTPUTS_DIR="<DIR_VIDEO>"
.\asrtool_env\Scripts\python.exe scripts\transcribe.py "<VIDEO>" es SersanSystems
```

### Un video (SIN proyecto)
```powershell
$env:OUTPUTS_DIR="<DIR_VIDEO>"
.\asrtool_env\Scripts\python.exe scripts\transcribe.py "<VIDEO>" es
```

### Todos los videos (CON estructuracion automatica)
```powershell
.\scripts\process_batch.ps1 -BaseDir "<DIR_BASE>" -ProjectName "SersanSystems"
```

### Todos los videos (SIN estructuracion)
```powershell
.\scripts\process_batch.ps1 -BaseDir "<DIR_BASE>" -ProjectName "SersanSystems" -SkipStructure
```

### Estructurar video ya transcrito
```powershell
.\asrtool_env\Scripts\python.exe scripts\structure_local.py "transcripts\practica_03.json"
```

### Limpiar cache global
```powershell
Remove-Item -Recurse -Force .\media\*
```

### Limpiar cache de proyecto
```powershell
Remove-Item -Recurse -Force .\00_projects\SersanSystems\media\*
```

---

**Ultima actualizacion:** 2025-11-05
**Version asrtool:** 0.1.0
**Autor:** Alex Just Rodriguez
