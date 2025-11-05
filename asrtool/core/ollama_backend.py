# asrtool/core/ollama_backend.py
from __future__ import annotations
from typing import List, Dict
import os
import httpx
import json
import textwrap

OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3:latest")

def _translate_prompt(src: str, tgt: str, glossary: List[str], dnt: List[str], segments: List[Dict]) -> str:
    return textwrap.dedent(f"""
    Eres un traductor técnico. Traduce del {src} al {tgt}.
    Reglas:
    - NO traduzcas ni modifiques estos términos: {dnt}
    - Conserva números, timestamps y tickers.
    - Mantén límites de segmento.
    Devuelve SOLO JSON: [{{"start":..., "end":..., "text_translated":"..."}}, ...]
    Texto:
    {json.dumps([{"start":s["start"],"end":s["end"],"text":s["text"]} for s in segments], ensure_ascii=False)}
    """).strip()

def _edit_prompt(glossary: List[str], dnt: List[str], segments: List[Dict]) -> str:
    return textwrap.dedent(f"""
    Eres un editor. Mejora estilo y gramática SIN cambiar significado.
    NO alteres estos términos ni su capitalización: {dnt}
    Devuelve SOLO JSON: [{{"start":..., "end":..., "text_edited":"..."}}, ...]
    Texto:
    {json.dumps([{"start":s["start"],"end":s["end"],"text":s.get("text", s.get("text_translated",""))} for s in segments], ensure_ascii=False)}
    """).strip()

def _generate(prompt: str) -> str:
    with httpx.Client(timeout=120) as client:
        r = client.post(f"{OLLAMA_HOST}/api/generate", json={
            "model": OLLAMA_MODEL,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": 0.0}
        })
        r.raise_for_status()
        data = r.json()
        return data.get("response","")

def translate_batch(segments: List[Dict], src_lang: str, tgt_lang: str, glossary: List[str], dnt: List[str]) -> List[Dict]:
    prompt = _translate_prompt(src_lang, tgt_lang, glossary, dnt, segments)
    resp = _generate(prompt)
    try:
        arr = json.loads(resp)
        out = []
        for i, s in enumerate(arr):
            out.append({
                "start": s.get("start", segments[i]["start"]),
                "end": s.get("end", segments[i]["end"]),
                "text_translated": s.get("text_translated","")
            })
        return out
    except Exception as e:
        # Fallback muy simple si el modelo devolvió texto libre
        return [{"start": seg["start"], "end": seg["end"], "text_translated": seg["text"]} for seg in segments]

def edit_batch(segments: List[Dict], src_lang: str, tgt_lang: str, glossary: List[str], dnt: List[str]) -> List[Dict]:
    prompt = _edit_prompt(glossary, dnt, segments)
    resp = _generate(prompt)
    try:
        arr = json.loads(resp)
        out = []
        for i, s in enumerate(arr):
            out.append({
                "start": s.get("start", segments[i]["start"]),
                "end": s.get("end", segments[i]["end"]),
                "text_edited": s.get("text_edited", s.get("text",""))
            })
        return out
    except Exception as e:
        return [{"start": seg["start"], "end": seg["end"], "text_edited": seg.get("text","")} for seg in segments]
