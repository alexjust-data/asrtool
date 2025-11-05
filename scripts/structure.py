"""
Script para estructurar transcripciones usando Claude.
Genera un documento markdown organizado por temas con indice navegable.
Mantiene TODO el texto original sin perder ninguna palabra.
"""
import sys
import json
from pathlib import Path
from dotenv import load_dotenv
import os

if len(sys.argv) < 2:
    print("Uso: python structure.py <archivo_json>")
    print("Ejemplo: python structure.py transcripts/practica_03.json")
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

# Preparar para Claude
print(f"\n[2/4] Conectando con Claude API...")
sys.stdout.flush()

try:
    from anthropic import Anthropic

    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        print("ERROR: Falta ANTHROPIC_API_KEY en .env")
        sys.exit(1)

    client = Anthropic(api_key=api_key)
    model = os.getenv("CLAUDE_MODEL", "claude-sonnet-4-5-20250929")

    print(f"  OK: Usando modelo {model}")
    sys.stdout.flush()

except Exception as e:
    print(f"ERROR: No se pudo conectar con Claude: {e}")
    sys.exit(1)

# Crear prompt
print(f"\n[3/4] Analizando y estructurando contenido...")
sys.stdout.flush()

prompt = """Analiza esta transcripción de una clase/video educativo y estructúrala de forma organizada.

TRANSCRIPCIÓN COMPLETA (con timestamps):
""" + full_text + """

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
    response = client.messages.create(
        model=model,
        max_tokens=16000,
        messages=[{
            "role": "user",
            "content": prompt
        }]
    )

    structured_text = response.content[0].text

    print(f"  OK: Estructuracion completada")
    print(f"  Tokens usados: ~{response.usage.input_tokens + response.usage.output_tokens}")
    sys.stdout.flush()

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
print(f"\nPuedes abrirlo con cualquier visor de Markdown")
print(f"o directamente en VS Code para ver el indice navegable.")
sys.stdout.flush()
