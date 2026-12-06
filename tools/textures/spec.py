"""Реестр текстур textures/textures.json: запись в компактном виде и слияние партий правок.

  python -I tools/textures/spec.py format             — переписать реестр в едином виде (блок — одна строка)
  python -I tools/textures/spec.py merge <партия.json> — внести правки: {"<имя текстуры>": {"status": ..., "blocks": [...], ...}}
                                                         (поля из партии заменяют поля записи; "size" выбирает запись, если имён несколько)
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SPEC = os.path.join(ROOT, "textures", "textures.json")
ORDER = ["texture", "size", "status", "note", "ocr", "blocks"]


def load():
    return json.load(open(SPEC, encoding="utf-8"))


def dumps(v):
    return json.dumps(v, ensure_ascii=False)


def save(spec):
    lines = ["{", f' "_comment": {dumps(spec["_comment"])},', ' "textures": [']
    items = sorted(spec["textures"], key=lambda e: (e["texture"].lower(), e["size"]))
    for i, e in enumerate(items):
        keys = [k for k in ORDER if k in e and k != "blocks"] + sorted(k for k in e if k not in ORDER)
        head = ", ".join(f"{dumps(k)}: {dumps(e[k])}" for k in keys)
        blocks = e.get("blocks", [])
        tail = "," if i < len(items) - 1 else ""
        if not blocks:
            lines.append(f'  {{{head}, "blocks": []}}{tail}')
            continue
        lines.append(f'  {{{head}, "blocks": [')
        for j, b in enumerate(blocks):
            lines.append("   " + dumps(b) + ("," if j < len(blocks) - 1 else ""))
        lines.append(f"  ]}}{tail}")
    lines += [" ]", "}", ""]
    with open(SPEC, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))


def merge(path):
    spec = load()
    batch = json.load(open(path, encoding="utf-8"))
    for name, patch in batch.items():
        found = [e for e in spec["textures"] if e["texture"] == name and ("size" not in patch or e["size"] == patch["size"])]
        if len(found) != 1:
            sys.exit(f"{name}: найдено записей {len(found)}")
        e = found[0]
        e.update(patch)
        if e.get("status") == "done":
            e.pop("ocr", None)
    save(spec)
    print("внесено:", len(batch))


if __name__ == "__main__":
    if sys.argv[1:2] == ["format"]:
        save(load())
    elif sys.argv[1:2] == ["merge"] and len(sys.argv) == 3:
        merge(sys.argv[2])
    else:
        sys.exit(__doc__)
