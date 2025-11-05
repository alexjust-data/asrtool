# asrtool/core/qa.py
from __future__ import annotations
from typing import List, Dict
from pathlib import Path
import re

def check_protected_tokens(segments: List[Dict], protected: List[str], field: str = "text_translated") -> Dict:
    violations = []
    total = 0
    present = {t:0 for t in protected}
    for i, s in enumerate(segments):
        txt = s.get(field, "")
        total += len(txt)
        for t in protected:
            # Si el token aparece con la forma exacta, lo contamos
            count_exact = txt.count(t)
            present[t] += count_exact
            # Si aparecen variantes (ej: minúsculas), podemos señalarlas
            if count_exact == 0 and re.search(re.escape(t), txt, flags=re.IGNORECASE):
                violations.append({"segment": i, "token": t, "excerpt": txt[:120]})
    return {"total_chars": total, "present_counts": present, "case_violations": violations}

def write_report(report: Dict, out_path: Path):
    lines = ["# QA Report", ""]
    lines.append(f"- Total chars: {report.get('total_chars',0)}")
    lines.append("")
    lines.append("## Protected tokens presence")
    for k, v in report.get("present_counts", {}).items():
        lines.append(f"- {k}: {v}")
    if report.get("case_violations"):
        lines.append("")
        lines.append("## Case/variant warnings")
        for v in report["case_violations"]:
            lines.append(f"- seg {v['segment']} token {v['token']}: {v['excerpt']}")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines), encoding="utf-8")
