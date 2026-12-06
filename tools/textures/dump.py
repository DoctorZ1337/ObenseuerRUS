"""Выгрузка оригинальных текстур из файлов игры (только чтение) для render.py.

Для каждой текстуры из textures/textures.json пишет build/textures/orig/<имя>__<Ш>x<В>.png (полный размер)
и build/textures/orig/index.json: формат, число мипов, потоковая ли загрузка и хеш картинки каждого экземпляра.
Экземпляры с одинаковым именем и размером, но разным содержимым, отмечаются: мод отличает текстуры только
по имени и размеру. Запуск: python -I tools/textures/dump.py [--game <папка игры>]
"""
import argparse
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools", "extract"))
from unity_read import game_dir  # noqa: E402

SPEC = os.path.join(ROOT, "textures", "textures.json")
OUT = os.path.join(ROOT, "build", "textures", "orig")


def key_of(name, w, h):
    return f"{name}__{w}x{h}"


def file_of(key):
    """Имя файла для ключа текстуры: в именах текстур бывают символы, запрещённые в Windows (атлас «...DXT5|BC3...»)."""
    return re.sub(r"[^\w.+-]", "_", key)


def asset_files(data):
    aa = os.path.join(data, "StreamingAssets", "aa", "StandaloneWindows64")
    files = [os.path.join(data, f) for f in sorted(os.listdir(data)) if f.endswith(".assets")]
    files += [os.path.join(aa, f) for f in sorted(os.listdir(aa)) if f.endswith(".bundle") and "string-tables" not in f]
    return files


def main():
    import UnityPy

    ap = argparse.ArgumentParser()
    ap.add_argument("--game")
    args = ap.parse_args()
    data = os.path.join(game_dir(args.game), "Obenseuer_Data")
    spec = json.load(open(SPEC, encoding="utf-8"))
    wanted = {key_of(t["texture"], *t["size"]) for t in spec["textures"]}
    names = {t["texture"] for t in spec["textures"]}
    os.makedirs(OUT, exist_ok=True)
    index = {}
    for path in asset_files(data):
        env = UnityPy.load(path)
        for obj in env.objects:
            if obj.type.name != "Texture2D":
                continue
            tex = obj.read()
            if tex.m_Name not in names:
                continue
            key = key_of(tex.m_Name, tex.m_Width, tex.m_Height)
            if key not in wanted:
                continue
            img = tex.image.convert("RGBA")
            digest = hashlib.sha1(img.tobytes()).hexdigest()
            tree = obj.read_typetree()
            inst = {
                "file": os.path.basename(path),
                "format": int(tex.m_TextureFormat),
                "mips": int(tree.get("m_MipCount", 1)),
                "streaming": bool(tree.get("m_StreamingMipmaps", False)),
                "sha1": digest,
            }
            entry = index.setdefault(key, {"instances": []})
            entry["instances"].append(inst)
            png = os.path.join(OUT, file_of(key) + ".png")
            if len(entry["instances"]) == 1:
                img.save(png)
                entry["sha1"] = digest
    problems = []
    for key in sorted(wanted - set(index)):
        problems.append(f"{key}: нет в файлах игры")
    for key, entry in index.items():
        kinds = {(i["format"], i["mips"]) for i in entry["instances"]}
        if len({i["sha1"] for i in entry["instances"]}) > 1:
            problems.append(f"{key}: экземпляры различаются содержимым")
        if len(kinds) > 1:
            problems.append(f"{key}: экземпляры различаются форматом или числом мипов {sorted(kinds)}")
        first = entry["instances"][0]
        entry.update(format=first["format"], mips=first["mips"], streaming=any(i["streaming"] for i in entry["instances"]))
    with open(os.path.join(OUT, "index.json"), "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=1, sort_keys=True)
    for p in problems:
        print("!", p)
    print("выгружено текстур:", len(index), "из", len(wanted))


if __name__ == "__main__":
    main()
