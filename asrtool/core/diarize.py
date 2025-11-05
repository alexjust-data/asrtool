# asrtool/core/diarize.py
from __future__ import annotations
from typing import List, Dict, Any
from pathlib import Path
import os
import torch
from pyannote.audio import Pipeline

def _load_pipeline():
    model_id = os.getenv("DIARIZATION_MODEL", "pyannote/speaker-diarization-3.1")
    hf_token = os.getenv("HUGGING_FACE_TOKEN")
    if not hf_token:
        raise RuntimeError("Falta HUGGING_FACE_TOKEN para pyannote.")

    # Cargar pipeline
    pipeline = Pipeline.from_pretrained(model_id, use_auth_token=hf_token)

    # Forzar uso de GPU si está disponible
    if torch.cuda.is_available():
        device = torch.device("cuda")
        pipeline = pipeline.to(device)
        print(f"  >>> Diarizacion usando GPU (CUDA)")
    else:
        print(f"  >>> ADVERTENCIA: GPU no disponible, usando CPU")

    return pipeline

def diarize_audio(wav_path: Path):
    """
    Devuelve una anotación pyannote con segmentos y etiquetas de speaker.
    """
    pipeline = _load_pipeline()
    diarization = pipeline({"audio": str(wav_path)})
    # Convertimos a lista simple de dicts
    result = []
    for turn, _, speaker in diarization.itertracks(yield_label=True):
        result.append({
            "start": float(turn.start),
            "end": float(turn.end),
            "speaker": str(speaker)
        })
    # Normaliza etiqueta (SPK_00, SPK_01, ...)
    # Construye un mapa estable
    speakers = sorted({r["speaker"] for r in result})
    mapping = {spk: f"SPK_{i:02d}" for i, spk in enumerate(speakers)}
    for r in result:
        r["speaker"] = mapping[r["speaker"]]
    return result

def _overlap(a_start, a_end, b_start, b_end) -> float:
    return max(0.0, min(a_end, b_end) - max(a_start, b_start))

def assign_speakers_to_segments(segments: List[Dict[str, Any]], diar: List[Dict[str, Any]]):
    """
    Asigna speaker al nivel de 'segment' por solapamiento máximo.
    """
    out = []
    for seg in segments:
        best_spk, best_ov = None, 0.0
        for d in diar:
            ov = _overlap(seg["start"], seg["end"], d["start"], d["end"])
            if ov > best_ov:
                best_ov, best_spk = ov, d["speaker"]
        seg2 = dict(seg)
        seg2["speaker"] = best_spk
        out.append(seg2)
    return out

def assign_speakers_to_words(segments_with_words: List[Dict[str, Any]], diar: List[Dict[str, Any]]):
    """
    Asigna speaker a cada palabra (si hay 'words').
    """
    out = []
    for seg in segments_with_words:
        seg2 = dict(seg)
        words = []
        for w in seg.get("words", []) or []:
            best_spk, best_ov = None, 0.0
            for d in diar:
                ov = _overlap(w["start"], w["end"], d["start"], d["end"])
                if ov > best_ov:
                    best_ov, best_spk = ov, d["speaker"]
            ww = dict(w); ww["speaker"] = best_spk
            words.append(ww)
        seg2["words"] = words
        # speaker del segmento = mayoritario en palabras (fallback: best overall)
        if words:
            from collections import Counter
            cnt = Counter([w["speaker"] for w in words if w.get("speaker")])
            seg2["speaker"] = cnt.most_common(1)[0][0] if cnt else None
        out.append(seg2)
    return out
