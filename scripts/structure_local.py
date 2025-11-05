"""
Script para estructurar transcripciones usando Ollama (LOCAL).
Genera un documento markdown organizado por temas con indice navegable.
Mantiene TODO el texto original sin perder ninguna palabra.
"""
import sys
import json
from pathlib import Path
from dotenv import load_dotenv
import os

if len(sys.argv) < 2:
    print("Uso: python structure_local.py <archivo_json>")
    print("Ejemplo: python structure_local.py transcripts/practica_03.json")
    sys.exit(1)

load_dotenv()

INPUT_JSON = sys.argv[1]
json_path = Path(INPUT_JSON)

if not json_path.exists():
    print(f"ERROR: Archivo no existe: {INPUT_JSON}")
    sys.exit(1)

print(f"[1/4] Cargando transcripcion: {json_path.name}")
sys.stdout.flush()

# Leer transcripcion
with open(json_path, 'r', encoding='utf-8') as f:
    data = json.load(f)

segments = data.get("segments", [])
if not segments:
    print("ERROR: No hay segmentos en el JSON")
    sys.exit(1)

# Construir texto completo con timestamps
full_text = ""
for seg in segments:
    start_time = seg.get("start", 0)
    text = seg.get("text", "").strip()
    minutes = int(start_time // 60)
    seconds = int(start_time % 60)
    full_text += f"[{minutes:02d}:{seconds:02d}] {text}\n"

print(f"  OK: {len(segments)} segmentos cargados")
print(f"  Total caracteres: {len(full_text)}")
sys.stdout.flush()

# Conectar con Ollama
print(f"\n[2/4] Conectando con Ollama (local)...")
sys.stdout.flush()

try:
    import requests

    # Verificar que Ollama está corriendo
    ollama_url = "http://localhost:11434"
    try:
        response = requests.get(f"{ollama_url}/api/tags")
        if response.status_code != 200:
            raise Exception("Ollama no responde")

        models = response.json().get("models", [])
        if not models:
            print("ERROR: No hay modelos instalados en Ollama")
            print("Instala un modelo con: ollama pull llama3")
            sys.exit(1)

        # Usar el primer modelo disponible (o el especificado en .env)
        # Preferir gpt-oss:20b > llama3 > otros
        model_names = [m["name"] for m in models]

        preferred_order = ["gpt-oss:20b", "llama3:latest", "llama3"]
        model = None

        for preferred in preferred_order:
            if preferred in model_names:
                model = preferred
                break

        if not model:
            # Si ninguno de los preferidos existe, usar el primero disponible
            model = model_names[0]

        print(f"  OK: Usando modelo {model}")
        print(f"  Modelos disponibles: {', '.join(model_names)}")
        sys.stdout.flush()

    except requests.exceptions.ConnectionError:
        print("ERROR: Ollama no está corriendo")
        print("Inicia Ollama con: ollama serve")
        sys.exit(1)

except ImportError:
    print("ERROR: requests no instalado")
    print("Instala con: pip install requests")
    sys.exit(1)

# Crear prompt
print(f"\n[3/4] Analizando y estructurando contenido (esto puede tardar varios minutos)...")
sys.stdout.flush()

# Usar TODO el texto (sin límite)
text_to_analyze = full_text
print(f"  Procesando {len(text_to_analyze)} caracteres completos (100% del video)")
sys.stdout.flush()

# Construir prompt (sin f-string para evitar problemas con llaves)
prompt = """Analiza esta transcripción de una clase/video educativo y estructúrala de forma organizada.

TRANSCRIPCIÓN COMPLETA (con timestamps):
""" + text_to_analyze + """


INSTRUCCIONES:
1. Identifica los temas principales tratados en la transcripción
2. Organiza el contenido en secciones temáticas coherentes
3. Agrupa frases en párrafos naturales (no dejar todo como lista de frases sueltas)
4. **MANTÉN TODO EL TEXTO ORIGINAL - No omitas, resumas ni parafrasees NADA**
5. Incluye los timestamps [MM:SS] junto al texto original
6. Al inicio, crea un índice/menú con enlaces a cada sección usando formato markdown

FORMATO DE SALIDA:
```markdown
# [Título del video/clase]

## 📑 Índice
1. [Sección 1](#seccion-1) - [timestamp inicio]
2. [Sección 2](#seccion-2) - [timestamp inicio]
...

---

## Sección 1 {#seccion-1}

**[00:00]** [Texto original completo del primer párrafo...]

**[02:15]** [Continúa el texto original...]

## Sección 2 {#seccion-2}

**[15:30]** [Texto original...]
```

IMPORTANTE:
- NO resumas ni omitas nada
- NO parafrasees - usa el texto exacto de la transcripción
- Solo organiza y agrupa el texto existente
- Mantén TODOS los timestamps
- Crea títulos de sección descriptivos basados en el contenido
"""

try:
    # Llamar a Ollama API con STREAMING
    print(f"  Generando estructura (streaming)...")
    sys.stdout.flush()

    response = requests.post(
        f"{ollama_url}/api/generate",
        json={
            "model": model,
            "prompt": prompt,
            "stream": True,  # STREAMING ACTIVADO
            "options": {
                "temperature": 0.3,  # Más determinístico
                "top_p": 0.9,
                "num_predict": 16000  # Máximo de tokens de salida
            }
        },
        timeout=28800,  # 8 horas máximo
        stream=True  # También en requests
    )

    if response.status_code != 200:
        print(f"ERROR: Ollama respondió con código {response.status_code}")
        print(response.text)
        sys.exit(1)

    # Procesar stream
    structured_text = ""
    chunks_received = 0

    for line in response.iter_lines():
        if line:
            try:
                chunk = json.loads(line)

                if "error" in chunk:
                    print(f"\n  ERROR del modelo: {chunk['error']}")
                    sys.exit(1)

                # Acumular texto generado
                if "response" in chunk:
                    structured_text += chunk["response"]
                    chunks_received += 1

                    # Mostrar progreso cada 50 chunks
                    if chunks_received % 50 == 0:
                        print(".", end="", flush=True)

                # Verificar si terminó
                if chunk.get("done", False):
                    print()  # Nueva línea después de los puntos
                    break

            except json.JSONDecodeError:
                continue

    if not structured_text:
        print("ERROR: Ollama no generó respuesta")
        sys.exit(1)

    print(f"  OK: Estructuracion completada")
    print(f"  Tokens generados: ~{len(structured_text.split())}")
    print(f"  Chunks recibidos: {chunks_received}")
    sys.stdout.flush()

except requests.exceptions.Timeout:
    print("ERROR: Ollama tardó demasiado (timeout)")
    sys.exit(1)
except Exception as e:
    print(f"ERROR durante estructuracion: {e}")
    sys.exit(1)

# Guardar resultado
print(f"\n[4/4] Guardando documento estructurado...")
sys.stdout.flush()

output_path = json_path.parent / (json_path.stem + ".structured.md")
with open(output_path, 'w', encoding='utf-8') as f:
    f.write(structured_text)

print(f"  OK: {output_path.name}")
print(f"\n{'='*60}")
print(f"COMPLETADO")
print(f"{'='*60}")
print(f"Archivo generado: {output_path.resolve()}")
print(f"\nNOTA: Procesado localmente con Ollama ({model})")
print(f"Si la calidad no es suficiente, considera usar Claude con créditos.")
sys.stdout.flush()
