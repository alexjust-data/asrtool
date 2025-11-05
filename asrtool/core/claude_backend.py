# asrtool/core/claude_backend.py
from __future__ import annotations
from typing import List, Dict
import os
import anthropic
import json

CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-4-5-20250929")

def _system_prompt(src: str, tgt: str, glossary: List[str], dnt: List[str]) -> str:
    return (
        "Eres un traductor profesional especializado en trading algorítmico.\n"
        f"Traduce de {src} a {tgt}.\n"
        "Reglas:\n"
        "- No traduzcas ni modifiques los siguientes términos (mantén mayúsculas y forma exacta):\n"
        f"  {dnt}\n"
        "- Conserva números, timestamps, tickers, nombres de variables/código y fórmulas.\n"
        "- Mantén los límites de segmento; NO fusiones ni dividas.\n"
        "- Devuelve SIEMPRE un JSON con la forma: [{\"start\":..., \"end\":..., \"text_translated\":\"...\"}, ...]\n"
        "- No agregues comentarios fuera del JSON.\n"
    )

def _format_user(segments: List[Dict]) -> str:
    # Enviamos texto simple para evitar ambigüedades
    payload = [{"start": s["start"], "end": s["end"], "text": s["text"]} for s in segments]
    return json.dumps(payload, ensure_ascii=False)

def translate_batch(
    segments: List[Dict],
    src_lang: str,
    tgt_lang: str,
    glossary: List[str],
    dnt: List[str],
) -> List[Dict]:
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError("Falta ANTHROPIC_API_KEY en el entorno")

    client = anthropic.Anthropic(api_key=api_key)

    sys_prompt = _system_prompt(src_lang, tgt_lang, glossary, dnt)
    user = _format_user(segments)

    msg = client.messages.create(
        model=CLAUDE_MODEL,
        max_tokens=4096,
        temperature=0,
        system=sys_prompt,
        messages=[{"role": "user", "content": user}]
    )

    # Claude devuelve una lista de "content" blocks, tomamos el texto
    text = "".join([c.text for c in msg.content if hasattr(c, "text")])
    try:
        data = json.loads(text)
        # Re-unimos con start/end originales por seguridad (pero ya vienen)
        out = []
        for i, s in enumerate(data):
            out.append({
                "start": s.get("start", segments[i]["start"]),
                "end": s.get("end", segments[i]["end"]),
                "text_translated": s.get("text_translated", "")
            })
        return out
    except Exception as e:
        raise RuntimeError(f"Claude JSON inválido: {e}\nRespuesta:\n{text[:1000]}")

def _editor_system(src: str, tgt: str, glossary: List[str], dnt: List[str]) -> str:
    return (
        "Eres un editor profesional. Mejora estilo y gramática en el texto destino SIN cambiar significado.\n"
        "Reglas:\n"
        f"- NO alteres estos términos (ni su capitalización): {dnt}\n"
        "- Conserva números y símbolos tal cual.\n"
        "- Devuelve JSON: [{\"start\":..., \"end\":..., \"text_edited\":\"...\"}, ...]\n"
    )

def edit_batch(
    translated_segments: List[Dict],
    src_lang: str,
    tgt_lang: str,
    glossary: List[str],
    dnt: List[str],
) -> List[Dict]:
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError("Falta ANTHROPIC_API_KEY en el entorno")

    client = anthropic.Anthropic(api_key=api_key)

    sys_prompt = _editor_system(src_lang, tgt_lang, glossary, dnt)
    # Input para edición: usamos "text" como campo
    payload = [{"start": s["start"], "end": s["end"], "text": s.get("text", s.get("text_translated",""))} for s in translated_segments]
    user = json.dumps(payload, ensure_ascii=False)

    msg = client.messages.create(
        model=CLAUDE_MODEL,
        max_tokens=4096,
        temperature=0,
        system=sys_prompt,
        messages=[{"role": "user", "content": user}]
    )
    text = "".join([c.text for c in msg.content if hasattr(c, "text")])
    try:
        data = json.loads(text)
        out = []
        for i, s in enumerate(data):
            out.append({
                "start": s.get("start", translated_segments[i]["start"]),
                "end": s.get("end", translated_segments[i]["end"]),
                "text_edited": s.get("text_edited", "")
            })
        return out
    except Exception as e:
        raise RuntimeError(f"Claude JSON inválido (edit): {e}\nRespuesta:\n{text[:1000]}")
