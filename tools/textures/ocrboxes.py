"""Рамки строк из распознавания (build/textures/ocr.jsonl) в пикселях текстуры: заготовка box для textures.json.

Запуск: python -I tools/textures/ocrboxes.py <имя>[__ШxВ] ...
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OCR = os.path.join(ROOT, "build", "textures", "ocr.jsonl")

rows = {}
for line in open(OCR, encoding="utf-8-sig"):
    r = json.loads(line)
    rows[r["png"][:-4]] = r.get("lines", [])
for n in sys.argv[1:]:
    for key in sorted(k for k in rows if k == n or k.startswith(n + "__")):
        print(key)
        for l in rows[key]:
            ws = l["words"]
            x0, y0 = min(w["x"] for w in ws), min(w["y"] for w in ws)
            x1, y1 = max(w["x"] + w["w"] for w in ws), max(w["y"] + w["h"] for w in ws)
            print(f"  [{x0}, {y0}, {x1}, {y1}]  {l['text']}")
