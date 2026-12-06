"""Русские надписи на текстурах: textures/textures.json -> src/ObenseuerRUS/Textures/textures.bin.

Для каждой текстуры со статусом "done":
1. берёт оригинал из build/textures/orig (его пишет dump.py из файлов игры);
2. в каждом блоке стирает английский текст (маска по отличию от фона, восстановление фона OpenCV,
   поверх — зерно самой поверхности) и рисует русский шрифтом из tools/textures/fonts.json;
3. сравнивает с оригиналом и сохраняет только изменённые прямоугольники каждого уровня мипов в родном
   формате текстуры (RGBA32, RGB24, DXT1, DXT5, BC7). В моде нет ни одной исходной текстуры игры:
   заплатки накладываются на текстуру, загруженную у игрока.

Варианты: блок с "brand": true (название из translations/names-brands.json) или "person": true (имя из names-people.json)
рисуется кириллицей только при включённой General -> CyrillicBrandNames / CyrillicPeopleNames; "ruLatin" — текст блока,
когда кириллица выключена (без него блок остаётся как в игре). Генератор рисует все 4 сочетания настроек, одинаковые
объединяет: у каждой области заплатки есть маска сочетаний (бит i: i & 1 — кириллица названий, i & 2 — кириллица имён).

Запуск: python -I tools/textures/render.py [--only имя,имя] [--review]   (--review — листы до/после в build/textures/review)
"""
import argparse
import io
import json
import math
import os
import struct
import sys
import zlib

import cv2
import etcpak
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dump import file_of  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SPEC = os.path.join(ROOT, "textures", "textures.json")
ORIG = os.path.join(ROOT, "build", "textures", "orig")
FONTS = os.path.join(ROOT, "build", "texfonts")
REVIEW = os.path.join(ROOT, "build", "textures", "review")
PACK = os.path.join(ROOT, "src", "ObenseuerRUS", "Textures", "textures.bin")

# Unity TextureFormat
RGB24, RGBA32, ARGB32, DXT1, DXT5, BC7 = 3, 4, 5, 10, 12, 25
BLOCK_FORMATS = {DXT1, DXT5, BC7}
SUPPORTED = {RGB24, RGBA32, ARGB32, DXT1, DXT5, BC7}
SS = 4  # надпись рисуется с запасом разрешения и уменьшается: сглаживание как у нарисованной от руки текстуры
COMBOS = 4  # сочетания настроек: бит 0 — кириллица названий, бит 1 — кириллица имён


def key_of(t):
    return f"{t['texture']}__{t['size'][0]}x{t['size'][1]}"


def hex_rgb(s):
    s = s.lstrip("#")
    return np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], np.float32)


_fonts = {}


def font(name, px, weight=None):
    k = (name, px, weight)
    if k not in _fonts:
        f = ImageFont.truetype(os.path.join(FONTS, name + ".ttf"), px)
        if weight is not None:
            try:
                axes = f.get_variation_axes()
                f.set_variation_by_axes([weight if a.get("name", b"") in (b"Weight", "Weight") or i == 0 else a["default"] for i, a in enumerate(axes)])
            except OSError:
                pass
        _fonts[k] = f
    return _fonts[k]


# ---------- маска и стирание ----------

def ring(a, x0, y0, x1, y1, w=2):
    parts = [a[y0:y0 + w, x0:x1], a[y1 - w:y1, x0:x1], a[y0:y1, x0:x0 + w], a[y0:y1, x1 - w:x1]]
    return np.concatenate([p.reshape(-1, a.shape[-1]) for p in parts])


def otsu(values):
    v = np.clip(values, 0, 255).astype(np.uint8)
    t, _ = cv2.threshold(v.reshape(-1, 1), 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    return t


def text_mask(img, b, box):
    """Пиксели надписи внутри box: заметно отличаются от фона (медиана рамки). Возвращает (маска, фон, цвет текста)."""
    x0, y0, x1, y1 = box
    rgb = img[..., :3]
    bg = hex_rgb(b["bg"]) if "bg" in b else np.median(ring(rgb, x0, y0, x1, y1), axis=0)
    region = rgb[y0:y1, x0:x1]
    dist = np.linalg.norm(region - bg, axis=-1)
    if img.shape[-1] == 4:
        a = img[y0:y1, x0:x1, 3]
        a_bg = np.median(ring(img[..., 3:4], x0, y0, x1, y1))
        dist = np.maximum(dist, np.abs(a - a_bg))
    t = b.get("thresh") or max(otsu(dist), 24)
    m = dist > t
    if "fg" in b and b["fg"] != "auto":
        fg = hex_rgb(b["fg"])
    elif m.any():
        core = dist >= np.percentile(dist[m], 50)
        fg = np.median(region[m & core], axis=0)
    else:
        fg = np.array([0, 0, 0], np.float32)
    full = np.zeros(img.shape[:2], bool)
    full[y0:y1, x0:x1] = m
    return full, bg, fg


def erase(img, mask, box, b, rng):
    """Стирает надпись: восстановление фона (Telea) + зерно поверхности, взятое из чистых пикселей того же блока."""
    x0, y0, x1, y1 = box
    out = img.copy()
    grain = img[..., :3] - cv2.GaussianBlur(img[..., :3], (0, 0), 1.2)
    if b.get("erase") == "box":
        mask = np.zeros(mask.shape, bool)
        mask[y0:y1, x0:x1] = True
    if not mask.any():
        return out, mask, grain
    d = b.get("dilate")
    if d is None:
        d = max(1, round(min(x1 - x0, y1 - y0) * 0.03))
    m8 = mask.astype(np.uint8) * 255
    if d > 0:
        m8 = cv2.dilate(m8, np.ones((2 * d + 1, 2 * d + 1), np.uint8))
    clip = np.zeros_like(m8)
    clip[y0:y1, x0:x1] = 255
    m8 &= clip
    mask = m8 > 0
    u8 = np.clip(img, 0, 255).astype(np.uint8)
    if b.get("erase") == "box" and "bg" in b:
        fill = np.empty_like(img[..., :3])
        fill[:] = hex_rgb(b["bg"])
        out[..., :3] = np.where(mask[..., None], fill, out[..., :3])
    else:
        radius = b.get("radius", max(2, d + 1))
        out[..., :3] = cv2.inpaint(np.ascontiguousarray(u8[..., :3]), m8, radius, cv2.INPAINT_TELEA).astype(np.float32)
        if img.shape[-1] == 4:
            out[..., 3] = cv2.inpaint(np.ascontiguousarray(u8[..., 3]), m8, radius, cv2.INPAINT_TELEA).astype(np.float32)
    # Зерно: высокие частоты оригинала, под надписью — случайные пиксели чистой части блока.
    clean = ~mask[y0:y1, x0:x1]
    g = grain[y0:y1, x0:x1].reshape(-1, 3)
    src = g[clean.reshape(-1)]
    if len(src) > 16:
        idx = rng.integers(0, len(src), size=mask.sum())
        k = b.get("grain", 1.0)
        out[..., :3][mask] += src[idx] * k
    grain_filled = grain.copy()
    if len(src) > 16:
        grain_filled[mask] = src[rng.integers(0, len(src), size=mask.sum())]
    return out, mask, grain_filled


# ---------- надпись ----------

def line_image(text, fname, px, weight, spacing, bold):
    f = font(fname, px, weight)
    if spacing:
        widths = [f.getlength(c) for c in text]
        total = int(sum(widths) + spacing * px * max(0, len(text) - 1)) + px
        asc, desc = f.getmetrics()
        im = Image.new("L", (total + 2 * px, asc + desc + 2 * px))
        d = ImageDraw.Draw(im)
        x = px
        for c, w in zip(text, widths):
            d.text((x, px), c, font=f, fill=255, stroke_width=bold, stroke_fill=255)
            x += w + spacing * px
    else:
        l, t, r, bt = f.getbbox(text, stroke_width=bold)
        im = Image.new("L", (r - l + 2 * px, bt - t + 2 * px))
        ImageDraw.Draw(im).text((px - l, px - t), text, font=f, fill=255, stroke_width=bold, stroke_fill=255)
    bb = im.getbbox()
    return im.crop(bb) if bb else im


def layout(b, text, tw, th):
    """Слой надписи размером tw x th (в пикселях текстуры), значения 0..1."""
    lines = text.split("\n")
    n = len(lines)
    gap = b.get("lineGap", 0.18)
    slot = th / (n + gap * (n - 1)) if n > 1 else th
    fname, weight = b.get("font", "oswald"), b.get("weight")
    spacing = b.get("spacing", 0)
    squeeze, stretch = b.get("squeeze", 0.72), b.get("stretch", 1.0)
    fill = b.get("fill", 1.0)
    bold = b.get("bold", 0)

    def measure(px):
        ims = [line_image(l, fname, px, weight, spacing, bold * SS) if l else None for l in lines]
        return ims

    # Размер: высота самой высокой строки = доля слота; ширина — с допустимым сжатием.
    lo, hi = 2, 4000
    best = None
    target_h = slot * fill * SS
    while lo <= hi:
        mid = (lo + hi) // 2
        ims = measure(mid)
        hmax = max((im.height for im in ims if im), default=0)
        wmax = max((im.width for im in ims if im), default=0)
        if hmax <= target_h and wmax * squeeze <= tw * SS:
            best, lo = (mid, ims), mid + 1
        else:
            hi = mid - 1
    if best is None:
        best = (2, measure(2))
    px, ims = best
    if b.get("size"):  # явная высота букв (px текстуры) — для строк, которые должны совпасть по кеглю с соседними
        px = max(2, int(px * b["size"] * SS / max(im.height for im in ims if im)))
        ims = measure(px)
    wmax = max(im.width for im in ims if im)
    sx = min(stretch, tw * SS / wmax) if b.get("fillWidth") else min(1.0, tw * SS / wmax)
    sx = max(sx, 0.05)
    canvas = Image.new("L", (int(tw * SS), int(th * SS)))
    for i, im in enumerate(ims):
        if im is None:
            continue
        w = max(1, round(im.width * sx))
        im = im.resize((w, im.height), Image.LANCZOS)
        if b.get("italic"):
            sh = b["italic"]
            im = im.transform((im.width + int(abs(sh) * im.height), im.height), Image.AFFINE, (1, sh, -sh * im.height if sh > 0 else 0, 0, 1, 0), Image.BICUBIC)
        cy = (i * (slot + gap * slot) + slot / 2) * SS
        align = b.get("align", "center")
        if align == "left":
            x = 0
        elif align == "right":
            x = canvas.width - im.width
        else:
            x = (canvas.width - im.width) // 2
        valign = b.get("valign", "center")
        y = int(cy - im.height / 2)
        if n == 1 and valign == "bottom":
            y = canvas.height - im.height
        elif n == 1 and valign == "top":
            y = 0
        canvas.paste(255, (int(x), y), im)
    out = canvas.resize((max(1, round(tw)), max(1, round(th))), Image.LANCZOS)
    return np.asarray(out, np.float32) / 255.0


def place_text(shape, b, text, box):
    """Слой 0..1 размером всей текстуры: надпись в box с поворотом b['rotate'] (градусы против часовой)."""
    H, W = shape
    x0, y0, x1, y1 = box
    rot = b.get("rotate", 0) % 360
    bw, bh = x1 - x0, y1 - y0
    if rot in (90, 270):
        layer = layout(b, text, bh, bw)
        layer = np.rot90(layer, 1 if rot == 90 else 3)
    elif rot:
        r = math.radians(rot)
        tw = abs(bw * math.cos(r)) + abs(bh * math.sin(r))
        # Для наклонной надписи box задаёт её прямоугольник до поворота: ширина — вдоль строки.
        tw, th = b.get("textSize", (bw, bh))
        layer = layout(b, text, tw, th)
        im = Image.fromarray((layer * 255).astype(np.uint8)).rotate(rot, Image.BICUBIC, expand=True)
        layer = np.asarray(im, np.float32) / 255.0
    else:
        layer = layout(b, text, bw, bh)
    full = np.zeros((H, W), np.float32)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    lh, lw = layer.shape
    px, py = int(round(cx - lw / 2)), int(round(cy - lh / 2))
    sx0, sy0 = max(0, -px), max(0, -py)
    dx0, dy0 = max(0, px), max(0, py)
    w, h = min(lw - sx0, W - dx0), min(lh - sy0, H - dy0)
    full[dy0:dy0 + h, dx0:dx0 + w] = layer[sy0:sy0 + h, sx0:sx0 + w]
    if b.get("blur"):
        full = cv2.GaussianBlur(full, (0, 0), b["blur"])
    return full


def wear_field(shape, amount, scale, rng):
    if not amount:
        return np.ones(shape, np.float32)
    n = rng.random((max(2, shape[0] // scale), max(2, shape[1] // scale))).astype(np.float32)
    n = cv2.resize(n, (shape[1], shape[0]), interpolation=cv2.INTER_CUBIC)
    n = cv2.GaussianBlur(n, (0, 0), 0.6)
    return np.clip(1 - amount * np.clip((n - 0.35) * 2.2, 0, 1), 0, 1)


def block_text(b, combo):
    cyrillic = combo & 2 if b.get("person") else combo & 1 if b.get("brand") else True
    if cyrillic:
        return b["ru"]
    return b.get("ruLatin")  # None — блок остаётся как в игре


def tight_box(mask, box):
    ys, xs = np.nonzero(mask[box[1]:box[3], box[0]:box[2]])
    if len(xs) == 0:
        return box
    return [box[0] + xs.min(), box[1] + ys.min(), box[0] + xs.max() + 1, box[1] + ys.max() + 1]


def render(t, orig, combo):
    img = orig.astype(np.float32)
    rng = np.random.default_rng(zlib.crc32(t["texture"].encode("utf-8")))  # одинаковый результат при каждой сборке
    for b in t["blocks"]:
        text = block_text(b, combo)
        if text is None:
            continue
        box = b["box"]
        mask, bg, fg = text_mask(img, b, box)
        tbox = b.get("textBox") or (tight_box(mask, box) if b.get("erase") != "box" else box)
        if b.get("erase") == "none":
            grain = img[..., :3] - cv2.GaussianBlur(img[..., :3], (0, 0), 1.2)
            base = img
        else:
            base, _, grain = erase(img, mask, box, b, rng)
        if not text:
            img = base
            continue
        a = place_text(img.shape[:2], b, text, tbox)
        a *= b.get("opacity", 1.0) * wear_field(a.shape, b.get("wear", 0), b.get("wearScale", 3), rng)
        color = hex_rgb(b["fg"]) if b.get("fg", "auto") != "auto" else fg
        out = base.copy()
        if b.get("stroke"):
            k = b["stroke"]
            sa = cv2.dilate(a, np.ones((2 * k + 1, 2 * k + 1), np.uint8))
            sc = hex_rgb(b.get("strokeColor", "#000000"))
            out[..., :3] = out[..., :3] * (1 - sa[..., None]) + sc * sa[..., None]
            if out.shape[-1] == 4:
                out[..., 3] = np.maximum(out[..., 3], sa * 255)
        if b.get("shadow"):
            dx, dy, sc = b["shadow"]
            sa = np.roll(np.roll(a, dy, 0), dx, 1)
            sc = hex_rgb(sc)
            out[..., :3] = out[..., :3] * (1 - sa[..., None]) + sc * sa[..., None]
        out[..., :3] = out[..., :3] * (1 - a[..., None]) + color * a[..., None]
        out[..., :3] += grain * a[..., None] * b.get("grain", 1.0)
        if out.shape[-1] == 4:
            out[..., 3] = np.maximum(out[..., 3], a * b.get("alpha", 255))
        img = out
    return np.clip(np.rint(img), 0, 255).astype(np.uint8)


# ---------- заплатки ----------

def mip_chain(img, count):
    """Мипы как у импортёра Unity с фильтром Box: среднее 2x2."""
    out = [img]
    cur = img.astype(np.float32)
    for _ in range(1, count):
        h, w = cur.shape[:2]
        nh, nw = max(1, h // 2), max(1, w // 2)
        if h > 1 and w > 1:
            cur = (cur[0:nh * 2:2, 0:nw * 2:2] + cur[1:nh * 2:2, 0:nw * 2:2] + cur[0:nh * 2:2, 1:nw * 2:2] + cur[1:nh * 2:2, 1:nw * 2:2]) / 4
        elif h > 1:
            cur = (cur[0:nh * 2:2] + cur[1:nh * 2:2]) / 2
        else:
            cur = (cur[:, 0:nw * 2:2] + cur[:, 1:nw * 2:2]) / 2
        out.append(np.clip(np.rint(cur), 0, 255).astype(np.uint8))
    return out


def changed_boxes(a, b, pad):
    """Прямоугольники изменённых пикселей (соседние объединяются)."""
    diff = np.any(a != b, axis=-1).astype(np.uint8)
    if not diff.any():
        return []
    k = max(1, pad)
    grown = cv2.dilate(diff, np.ones((2 * k + 1, 2 * k + 1), np.uint8))
    n, _, stats, _ = cv2.connectedComponentsWithStats(grown, connectivity=8)
    boxes = [[s[0], s[1], s[0] + s[2], s[1] + s[3]] for s in stats[1:]]
    merged = True
    while merged:
        merged = False
        for i in range(len(boxes)):
            for j in range(i + 1, len(boxes)):
                p, q = boxes[i], boxes[j]
                if p[0] <= q[2] and q[0] <= p[2] and p[1] <= q[3] and q[1] <= p[3]:
                    boxes[i] = [min(p[0], q[0]), min(p[1], q[1]), max(p[2], q[2]), max(p[3], q[3])]
                    del boxes[j]
                    merged = True
                    break
            if merged:
                break
    return boxes


def encode(region, fmt):
    """Пиксели (сверху вниз, RGBA) -> байты в формате Unity (строки снизу вверх)."""
    im = Image.fromarray(region, "RGBA").transpose(Image.FLIP_TOP_BOTTOM)
    w, h = im.size
    if fmt == RGBA32:
        return im.tobytes("raw", "RGBA")
    if fmt == ARGB32:
        return im.tobytes("raw", "ARGB")
    if fmt == RGB24:
        return im.convert("RGB").tobytes("raw", "RGB")
    raw = im.tobytes("raw", "RGBA")
    if fmt == DXT1:
        return etcpak.compress_bc1(raw, w, h)
    if fmt == DXT5:
        return etcpak.compress_bc3(raw, w, h)
    if fmt == BC7:
        return etcpak.compress_bc7(raw, w, h, None)
    raise ValueError(fmt)


def regions(orig, ru, fmt, mips, mask):
    """Изменённые прямоугольники всех уровней мипов: (маска сочетаний, мип, x, y снизу, w, h, байты)."""
    out = []
    H, W = orig.shape[:2]
    mo, mr = mip_chain(orig, mips), mip_chain(ru, mips)
    align = 4 if fmt in BLOCK_FORMATS else 1
    for m, (a, b) in enumerate(zip(mo, mr)):
        h, w = a.shape[:2]
        if fmt in BLOCK_FORMATS and (w < 4 or h < 4):
            break
        for x0, y0, x1, y1 in changed_boxes(a, b, 1 if m == 0 else 0):
            x0, y0 = x0 // align * align, y0 // align * align
            x1, y1 = min(w, -(-x1 // align) * align), min(h, -(-y1 // align) * align)
            data = encode(np.ascontiguousarray(b[y0:y1, x0:x1]), fmt)
            out.append((mask, m, x0, h - y1, x1 - x0, y1 - y0, data))
    return out


def write_pack(entries):
    buf = io.BytesIO()
    buf.write(b"ORTX")
    buf.write(struct.pack("<HI", 1, len(entries)))
    for name, w, h, fmt, mips, regs in entries:
        nb = name.encode("utf-8")
        buf.write(struct.pack("<H", len(nb)) + nb)
        buf.write(struct.pack("<HHiBH", w, h, fmt, mips, len(regs)))
        for mask, m, x, y, rw, rh, data in regs:
            buf.write(struct.pack("<BBHHHHI", mask, m, x, y, rw, rh, len(data)))
            buf.write(data)
    raw = buf.getvalue()
    os.makedirs(os.path.dirname(PACK), exist_ok=True)
    comp = zlib.compressobj(9, zlib.DEFLATED, -15)  # «сырой» deflate: его читает DeflateStream в .NET
    with open(PACK, "wb") as f:
        f.write(comp.compress(raw) + comp.flush())
    return len(raw)


def review_sheet(items, path):
    cells = []
    for name, imgs in items:
        ims = [Image.fromarray(i, "RGBA") for i in imgs]
        scale = max(1, min(4, 300 // max(ims[0].size)))
        ims = [i.resize((i.width * scale, i.height * scale), Image.NEAREST) for i in ims]
        if max(ims[0].size) > 600:
            ims = [i.resize((600 * i.width // max(i.size), 600 * i.height // max(i.size)), Image.LANCZOS) for i in ims]
        w = sum(i.width for i in ims) + 8 * (len(ims) - 1)
        h = max(i.height for i in ims) + 16
        cell = Image.new("RGBA", (w, h), (70, 70, 70, 255))
        x = 0
        for i in ims:
            bg = Image.new("RGBA", i.size, (128, 128, 128, 255))
            bg.alpha_composite(i)
            cell.paste(bg, (x, 16))
            x += i.width + 8
        ImageDraw.Draw(cell).text((2, 2), name, fill=(255, 255, 150, 255))
        cells.append(cell)
    if not cells:
        return
    width = 1800
    rows, row, rw = [], [], 0
    for c in cells:
        if rw + c.width > width and row:
            rows.append(row)
            row, rw = [], 0
        row.append(c)
        rw += c.width + 10
    rows.append(row)
    H = sum(max(c.height for c in r) + 10 for r in rows)
    sheet = Image.new("RGB", (width, H), (40, 40, 40))
    y = 0
    for r in rows:
        x = 0
        for c in r:
            sheet.paste(c.convert("RGB"), (x, y))
            x += c.width + 10
        y += max(c.height for c in r) + 10
    sheet.save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only")
    ap.add_argument("--review", action="store_true")
    args = ap.parse_args()
    spec = json.load(open(SPEC, encoding="utf-8"))
    index = json.load(open(os.path.join(ORIG, "index.json"), encoding="utf-8"))
    only = set(args.only.split(",")) if args.only else None
    entries, review, problems = [], [], []
    for t in spec["textures"]:
        if t.get("status") != "done":
            continue
        key = key_of(t)
        info = index.get(key)
        if info is None:
            problems.append(f"{key}: нет оригинала (запустите dump.py)")
            continue
        if info["format"] not in SUPPORTED:
            problems.append(f"{key}: формат {info['format']} не поддерживается")
            continue
        if only and t["texture"] not in only and key not in only:
            continue
        orig = np.asarray(Image.open(os.path.join(ORIG, file_of(key) + ".png")).convert("RGBA"))
        fmt, mips = info["format"], info["mips"]
        # Одинаковые сочетания рисуются один раз: обычно все 4 совпадают или различаются только по одной настройке.
        relevant = (1 if any(b.get("brand") for b in t["blocks"]) else 0) | (2 if any(b.get("person") for b in t["blocks"]) else 0)
        rendered, images = {}, []
        for combo in range(COMBOS):
            eff = combo & relevant  # настройка, от которой текстура не зависит, не меняет картинку
            if eff not in rendered:
                rendered[eff] = render(t, orig, eff)
            img = rendered[eff]
            for entry in images:
                if np.array_equal(entry[0], img):
                    entry[1].append(combo)
                    break
            else:
                images.append((img, [combo]))
        regs = []
        for img, combos in images:
            regs += regions(orig, img, fmt, mips, sum(1 << c for c in combos))
        if not regs:
            problems.append(f"{key}: перевод не изменил ни одного пикселя")
            continue
        entries.append((t["texture"], t["size"][0], t["size"][1], fmt, mips, regs))
        review.append((key, [orig] + [img for img, _ in images if not np.array_equal(img, orig)]))
    for p in problems:
        print("!", p)
    if only:
        os.makedirs(REVIEW, exist_ok=True)
        review_sheet(review, os.path.join(REVIEW, "only.png"))
        print("лист:", os.path.join(REVIEW, "only.png"))
        return
    size = write_pack(entries)
    print(f"текстур: {len(entries)}, областей: {sum(len(e[5]) for e in entries)}, пакет: {size} байт -> {os.path.getsize(PACK)} сжато")
    if args.review:
        os.makedirs(REVIEW, exist_ok=True)
        for i in range(0, len(review), 12):
            review_sheet(review[i:i + 12], os.path.join(REVIEW, f"review_{i // 12:02d}.png"))
    if problems:
        sys.exit(1)


if __name__ == "__main__":
    main()
