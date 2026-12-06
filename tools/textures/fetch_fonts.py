"""Скачивает шрифты из tools/textures/fonts.json в build/texfonts и проверяет SHA-256.

При первой загрузке шрифта его SHA-256 записывается в fonts.json; дальше несовпадение — ошибка.
Запуск: python -I tools/textures/fetch_fonts.py
"""
import hashlib
import json
import os
import sys
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
LIST = os.path.join(HERE, "fonts.json")
OUT = os.path.join(ROOT, "build", "texfonts")


def font_path(key):
    return os.path.join(OUT, key + ".ttf")


def main():
    spec = json.load(open(LIST, encoding="utf-8"))
    os.makedirs(OUT, exist_ok=True)
    changed = False
    for key, font in spec["fonts"].items():
        dst = font_path(key)
        if not os.path.exists(dst):
            url = spec["base"] + urllib.parse.quote(font["path"])
            with urllib.request.urlopen(url, timeout=60) as r:
                data = r.read()
            with open(dst, "wb") as f:
                f.write(data)
            print("скачан", key)
        digest = hashlib.sha256(open(dst, "rb").read()).hexdigest()
        if "sha256" not in font:
            font["sha256"] = digest
            changed = True
        elif font["sha256"] != digest:
            os.remove(dst)
            sys.exit(f"{key}: SHA-256 не совпадает ({digest}), файл удалён")
    if changed:
        with open(LIST, "w", encoding="utf-8", newline="\n") as f:
            json.dump(spec, f, ensure_ascii=False, indent=2)
            f.write("\n")
    print("шрифтов:", len(spec["fonts"]))


if __name__ == "__main__":
    main()
