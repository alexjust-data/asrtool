# asrtool/core/translate.py
from __future__ import annotations
from pathlib import Path
from typing import List, Dict, Tuple
import os
import json

from dotenv import load_dotenv
load_dotenv()

# Backends
from .claude_backend import translate_batch as claude_translate_batch, edit_batch as claude_edit_batch
from .ollama_backend import translate_batch as ollama_translate_batch, edit_batch as ollama_edit_batch

def _read_list_file(path: str | Path | None) -> List[str]:
    if not path:
        return []
    p = Path(path)
    if not p.exists():
        return []
    items = []
    for line in p.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if s and not s.startswith("#"):
            items.append(s)
    # Ordena de mayor a menor longitud para proteger primero tokens largos
    items.sort(key=len, reverse=True)
    return items

def load_glossaries() -> Tuple[List[str], List[str]]:
    glossary = _read_list_file(os.getenv("GLOSSARY_FILE"))
    dnt = _read_list_file(os.getenv("DO_NOT_TRANSLATE_FILE"))
    # Une y deduplica manteniendo orden
    merged = []
    seen = set()
    for x in glossary + dnt:
        if x not in seen:
            merged.append(x); seen.add(x)
    return glossary, merged

def protect_tokens(text: str, protected: List[str]) -> Tuple[str, Dict[str, str]]:
    mapping = {}
    out = text
    for token in protected:
        placeholder = f"«PROTECT_{len(mapping)}»"
        mapping[placeholder] = token
        # Reemplazo sensible a mayúsculas exactas; si quieres tolerant casings, añade variantes aquí
        out = out.replace(token, placeholder)
    return out, mapping

def restore_tokens(text: str, placeholder_map: Dict[str, str]) -> str:
    out = text
    for ph, tok in placeholder_map.items():
        out = out.replace(ph, tok)
    return out

def protect_segments(segments: List[Dict], protected: List[str]) -> Tuple[List[Dict], List[Dict[str,str]]]:
    protected_segments = []
    maps = []
    for seg in segments:
        t = seg["text"]
        t2, mp = protect_tokens(t, protected)
        seg2 = dict(seg); seg2["text"] = t2
        protected_segments.append(seg2); maps.append(mp)
    return protected_segments, maps

def restore_segments(segments: List[Dict], maps: List[Dict[str,str]], field: str) -> List[Dict]:
    out = []
    for seg, mp in zip(segments, maps):
        seg2 = dict(seg)
        seg2[field] = restore_tokens(seg2[field], mp)
        out.append(seg2)
    return out

def translate_segments(
    segments: List[Dict],
    backend: str | None = None,
    source_lang: str | None = None,
    target_lang: str | None = None,
    edit_final: bool = False
) -> List[Dict]:
    """
    Recibe segments con campos: start, end, text
    Devuelve segmentos con campo extra: text_translated
    """
    if not segments:
        return []

    backend = backend or os.getenv("MT_BACKEND", "claude")
    source_lang = source_lang or os.getenv("MT_SOURCE_LANG", "es")
    target_lang = target_lang or os.getenv("MT_TARGET_LANG", "en")

    glossary, dnt_all = load_glossaries()

    # 1) Proteger tokens (glosario + DNT)
    seg_prot, maps = protect_segments(segments, dnt_all)

    # 2) Traducir por backend
    if backend == "claude":
        translated = claude_translate_batch(seg_prot, source_lang, target_lang, glossary, dnt_all)
    elif backend == "ollama":
        translated = ollama_translate_batch(seg_prot, source_lang, target_lang, glossary, dnt_all)
    else:
        raise ValueError(f"MT_BACKEND no soportado: {backend}")

    # 3) Restaurar tokens protegidos
    translated = restore_segments(translated, maps, field="text_translated")

    # 4) Edición final (opcional), manteniendo tokens
    if edit_final:
        # Vuelve a proteger ANTES de editar para garantizar que no se alteren
        tr_prot, maps2 = protect_segments(
            [{"text": s["text_translated"], "start": s["start"], "end": s["end"]} for s in translated],
            dnt_all
        )
        if backend == "claude":
            edited = claude_edit_batch(tr_prot, source_lang, target_lang, glossary, dnt_all)
        else:
            edited = ollama_edit_batch(tr_prot, source_lang, target_lang, glossary, dnt_all)
        # Restaura y pega
        edited = restore_segments(edited, maps2, field="text_edited")
        for i, e in enumerate(edited):
            translated[i]["text_translated"] = e["text_edited"]

    return translated
