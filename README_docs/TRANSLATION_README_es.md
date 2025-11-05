# Sistema de Traducción - asrtool

## Descripción General

Este sistema de traducción profesional integra **Claude Sonnet 4.5** y **Ollama** para traducir transcripciones automáticas manteniendo la precisión de términos técnicos de trading.

## Características Principales

### 1. **Protección de Términos Técnicos**
- Sistema de glosarios para proteger términos específicos
- Los tokens protegidos no se traducen ni modifican
- Preserva capitalización exacta y forma original

### 2. **Múltiples Backends de Traducción**
- **Claude** (recomendado): Máxima calidad, precisión contextual
- **Ollama** (offline): Traducción local sin conexión

### 3. **Edición Final Opcional**
- Mejora de estilo y gramática post-traducción
- Sin alterar significado ni términos protegidos

### 4. **Quality Assurance (QA)**
- Informe automático de violaciones de glosario
- Estadísticas de tokens protegidos
- Detección de variaciones de capitalización

## Instalación

### 1. Instalar Dependencias

```bash
pip install -r requirements.txt
```

Dependencias nuevas:
- `anthropic==0.39.0` - Cliente de API Claude
- `httpx==0.27.2` - Cliente HTTP para Ollama

### 2. Configurar Variables de Entorno

Copia `.env.example` a `.env` y configura:

```bash
cp .env.example .env
```

#### Configuración Mínima para Claude:

```env
# Backend de traducción
MT_BACKEND=claude
MT_SOURCE_LANG=es
MT_TARGET_LANG=en

# API de Claude
ANTHROPIC_API_KEY=sk-ant-tu-api-key-aqui

# Glosarios
GLOSSARY_FILE=glossary/trading_terms.txt
DO_NOT_TRANSLATE_FILE=glossary/dont_translate.txt
```

#### Configuración para Ollama (offline):

```env
MT_BACKEND=ollama
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=llama3:latest
```

### 3. Preparar Glosarios

Los archivos de glosario ya incluyen términos comunes de trading. Edítalos según tus necesidades:

- `glossary/trading_terms.txt` - Términos técnicos generales
- `glossary/dont_translate.txt` - Términos que NUNCA se traducen

**Formato:**
```text
# Comentarios con #
POC
VWAP
Kelly
S&P 500
```

## Uso

### Comando Básico

```bash
asrtool transcribe --input video.mp4 --lang es --translate --to en
```

### Opciones de Traducción

| Opción | Descripción | Ejemplo |
|--------|-------------|---------|
| `--translate` | Activa la traducción | `--translate` |
| `--to` | Idioma destino | `--to en` |
| `--mt-backend` | Backend a usar | `--mt-backend claude` |
| `--edit-final` | Edición de estilo | `--edit-final` |
| `--qa / --no-qa` | Informe QA (defecto: activado) | `--no-qa` |

### Ejemplos Completos

#### 1. Traducción de Alta Calidad (Claude)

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

**Salidas generadas:**
- `Leccion_01.es.srt` - Subtítulos en español (original)
- `Leccion_01.es.md` - Markdown en español
- `Leccion_01.es.json` - JSON con metadatos
- `Leccion_01.en.srt` - Subtítulos traducidos al inglés
- `Leccion_01.en.md` - Markdown traducido
- `Leccion_01.en.json` - JSON traducido
- `Leccion_01.en.qa.md` - Informe de calidad

#### 2. Traducción Offline (Ollama)

```bash
asrtool transcribe \
  --input "Leccion_02.mp4" \
  --lang es \
  --translate \
  --to en \
  --mt-backend ollama
```

#### 3. Solo Transcripción (Sin Traducción)

```bash
asrtool transcribe \
  --input "video.mp4" \
  --lang es \
  --outputs srt,md
```

#### 4. Desde YouTube con Traducción

```bash
asrtool transcribe \
  --input "https://youtube.com/watch?v=..." \
  --translate \
  --to en \
  --mt-backend claude
```

## Arquitectura del Sistema

### Flujo de Trabajo

```
1. Transcripción ASR (Whisper)
   ↓
2. Protección de términos (placeholders)
   ↓
3. Traducción (Claude o Ollama)
   ↓
4. Restauración de términos
   ↓
5. Edición final (opcional)
   ↓
6. Quality Assurance
   ↓
7. Export (SRT, MD, JSON)
```

### Módulos

| Archivo | Responsabilidad |
|---------|----------------|
| `translate.py` | Orquestador principal, protección/restauración de tokens |
| `claude_backend.py` | Traducción y edición con Claude API |
| `ollama_backend.py` | Traducción y edición con Ollama |
| `qa.py` | Control de calidad, informe de violaciones |
| `cli.py` | Interfaz de línea de comandos |

## Glosarios

### trading_terms.txt
Términos técnicos que deben preservarse:
- Order Flow, POC, VWAP
- Kelly Criterion, R:R, TP1/TP2
- Indicators: EMA, RSI, MACD
- Instrumentos: ES, NQ, S&P 500

### dont_translate.txt
Términos que NUNCA se traducen:
- Abreviaciones: POC, VWAP, RSI
- Tickers: ES, NQ, NASDAQ
- Siglas técnicas: PnL, DCA, CFD

**Nota:** Los términos más largos se protegen primero (ordenamiento automático por longitud).

## Quality Assurance (QA)

El informe QA incluye:

```markdown
# QA Report

- Total chars: 15234

## Protected tokens presence
- POC: 12
- VWAP: 8
- Kelly: 5
- ES: 23

## Case/variant warnings
- seg 42 token VWAP: texto donde aparece "vwap" en minúsculas...
```

**Interpretación:**
- `Total chars`: Caracteres totales traducidos
- `Protected tokens presence`: Cuántas veces aparece cada término
- `Case/variant warnings`: Variaciones de capitalización detectadas

## Comparación: Claude vs Ollama

| Característica | Claude | Ollama |
|----------------|--------|--------|
| **Calidad** | Excelente | Buena |
| **Contexto** | Muy largo (200k tokens) | Limitado (4-32k) |
| **Velocidad** | Rápida (API) | Variable (local) |
| **Costo** | Incluido en suscripción Max | Gratis |
| **Conexión** | Requiere internet | Offline |
| **Precisión técnica** | Superior | Aceptable |
| **Respeto de glosario** | Excelente | Variable |

### Cuándo Usar Cada Uno

**Claude (Recomendado):**
- Contenido técnico/profesional
- Traducción de calidad "final"
- Necesitas máxima precisión
- Tienes conexión estable

**Ollama:**
- Sin conexión a internet
- Borradores o pruebas rápidas
- Privacidad total (local)
- Pre-traducción para ahorro de costos

## Workflow Recomendado para 17 Videos

### Pipeline Completo

```bash
# 1. Transcribir y traducir cada video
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

# 2. Revisar informes QA
cat outputs/*.en.qa.md

# 3. Ajustar glosarios según necesidad
# Edita glossary/trading_terms.txt si encuentras términos nuevos

# 4. Re-traducir solo videos problemáticos si es necesario
```

## Estructura de Archivos de Salida

```
outputs/
├── Leccion_01.srt              # Subtítulos originales (ES)
├── Leccion_01.md               # Markdown original (ES)
├── Leccion_01.json             # Metadata original
├── Leccion_01.en.srt           # Subtítulos traducidos (EN)
├── Leccion_01.en.md            # Markdown traducido (EN)
├── Leccion_01.en.json          # Metadata traducida
└── Leccion_01.en.qa.md         # Informe de calidad
```

## Troubleshooting

### Error: "Falta ANTHROPIC_API_KEY"
**Solución:** Configura tu API key en `.env`:
```env
ANTHROPIC_API_KEY=sk-ant-...
```

### Error: Ollama no responde
**Solución:**
1. Verifica que Ollama está ejecutándose: `ollama serve`
2. Descarga el modelo: `ollama pull llama3`
3. Verifica la conexión: `curl http://localhost:11434/api/generate`

### Los términos protegidos aparecen traducidos
**Solución:**
1. Verifica que los términos están en `dont_translate.txt`
2. Asegúrate que la capitalización es exacta
3. Revisa el informe QA para variantes
4. Añade variantes al glosario si es necesario

### Traducción de baja calidad
**Solución:**
1. Usa `--mt-backend claude` en lugar de ollama
2. Añade `--edit-final` para mejorar estilo
3. Enriquece el glosario con contexto técnico
4. Para Ollama, prueba modelos más grandes: `gemma2`, `mistral`

## Mejoras Futuras (Opcional)

Si quieres expandir el sistema:

1. **WhisperX**: Alineación palabra a palabra
2. **Pyannote.audio**: Diarización (identificar quién habla)
3. **Batch processing**: Traducir múltiples videos en paralelo
4. **Resúmenes automáticos**: Generar resúmenes con Claude
5. **Capítulos automáticos**: Segmentación temática
6. **Glosario dinámico**: Detección automática de términos nuevos

## Soporte y Contribuciones

Para reportar problemas o sugerir mejoras, contacta al desarrollador o abre un issue en el repositorio del proyecto.

---

**Versión:** 0.2.0
**Última actualización:** 2025-01-04
