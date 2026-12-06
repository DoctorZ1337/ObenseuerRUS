"""Увеличенные оригиналы с координатной сеткой и рамками распознанных слов — чтобы задать box блоков в textures.json.

Запуск: python -I tools/textures/inspect.py <имя>[__ШxВ] ... [--out лист.png] [--cell 384]
Рамки — из build/textures/ocr.jsonl (распознавание Windows OCR по выгруженным текстурам), если оно есть.
"""
import argparse
import json
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ORIG = os.path.join(ROOT, "build", "textures", "orig")
PNG = os.path.join(ROOT, "build", "textures", "png")  # все кандидаты (если оригинала ещё нет в orig)
OCR = os.path.join(ROOT, "build", "textures", "ocr.jsonl")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("names", nargs="+")
    ap.add_argument("--out", default=os.path.join(ROOT, "build", "textures", "inspect.png"))
    ap.add_argument("--cell", type=int, default=384)
    args = ap.parse_args()
    ocr = {}
    if os.path.exists(OCR):
        for line in open(OCR, encoding="utf-8-sig"):
            r = json.loads(line)
            ocr[r["png"][:-4]] = r.get("lines", [])
    found = {}
    for d in (PNG, ORIG):
        if os.path.isdir(d):
            for f in os.listdir(d):
                if f.endswith(".png"):
                    found[f[:-4]] = os.path.join(d, f)
    keys = []
    for n in args.names:
        keys += sorted(k for k in found if k == n or k.startswith(n + "__"))
    font = ImageFont.truetype("arial.ttf", 11)
    cells = []
    for key in keys:
        im = Image.open(found[key]).convert("RGBA")
        s = args.cell / max(im.size)
        big = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.NEAREST)
        bg = Image.new("RGBA", big.size, (128, 128, 128, 255))
        bg.alpha_composite(big)
        d = ImageDraw.Draw(bg)
        step = 8 if max(im.size) <= 128 else 16 if max(im.size) <= 256 else 32 if max(im.size) <= 512 else 64
        for v in range(0, max(im.size) + 1, step):
            col = (255, 0, 255, 110) if v % (step * 4) else (255, 0, 255, 220)
            d.line([(v * s, 0), (v * s, bg.height)], fill=col)
            d.line([(0, v * s), (bg.width, v * s)], fill=col)
            if v % (step * 4) == 0:
                d.text((v * s + 1, 1), str(v), fill=(255, 255, 0, 255), font=font)
                d.text((1, v * s + 1), str(v), fill=(255, 255, 0, 255), font=font)
        for line in ocr.get(key, []):
            for w in line["words"]:
                d.rectangle([w["x"] * s, w["y"] * s, (w["x"] + w["w"]) * s, (w["y"] + w["h"]) * s], outline=(0, 255, 0, 255))
        cell = Image.new("RGBA", (bg.width, bg.height + 14), (30, 30, 30, 255))
        cell.paste(bg, (0, 14))
        ImageDraw.Draw(cell).text((2, 1), key, fill=(255, 255, 255, 255), font=font)
        cells.append(cell)
    cols = max(1, 1800 // (args.cell + 6))
    rows = (len(cells) + cols - 1) // cols
    W = cols * (args.cell + 6)
    H = sum(max(c.height for c in cells[r * cols:(r + 1) * cols]) + 6 for r in range(rows))
    sheet = Image.new("RGB", (W, H), (20, 20, 20))
    y = 0
    for r in range(rows):
        row = cells[r * cols:(r + 1) * cols]
        for i, c in enumerate(row):
            sheet.paste(c.convert("RGB"), (i * (args.cell + 6), y))
        y += max(c.height for c in row) + 6
    sheet.save(args.out)
    print(args.out, len(cells))


if __name__ == "__main__":
    main()
