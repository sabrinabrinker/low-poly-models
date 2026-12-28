#!/usr/bin/env python3
"""Cut supplied interface artwork into game-ready pictures: transparent, clean edged, without text.

    /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 scripts/ui_art.py [--game cozy_bakery]

Needs numpy only (Blender's Python has it; Blender itself does not start). Reads
games/<game>/ui/source/*.png, writes games/<game>/ui/*.png and prints one line per picture.
Lettering is taken out because the game draws all text live in Fredoka (references/STYLE.md).

The two kit sheets (blank buttons, tiles, pills, the stitching meter) go to ui/kit/ in full size,
one picture each (half if wider than Roblox's 1024), with ui/kit/kit.json: size and the lines for nine-slice scaling.
"""
import argparse
import json
import struct
import zlib
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent


def read_png(path: Path) -> np.ndarray:
    data = path.read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", path
    at, idat = 8, b""
    while at < len(data):
        n, kind = struct.unpack(">I4s", data[at:at + 8])
        body = data[at + 8:at + 8 + n]
        if kind == b"IHDR":
            w, h, depth, color, _, _, interlace = struct.unpack(">IIBBBBB", body)
            assert (depth, color, interlace) == (8, 6, 0), "needs 8-bit RGBA, not interlaced"
        elif kind == b"IDAT":
            idat += body
        at += 12 + n
    raw = zlib.decompress(idat)
    stride, out, prev = w * 4, np.zeros((h, w * 4), np.uint8), bytearray(w * 4)
    for y in range(h):
        kind = raw[y * (stride + 1)]
        line = bytearray(raw[y * (stride + 1) + 1:(y + 1) * (stride + 1)])
        for i in range(stride if kind else 0):
            a = line[i - 4] if i >= 4 else 0
            b = prev[i]
            c = prev[i - 4] if i >= 4 else 0
            if kind == 1:
                p = a
            elif kind == 2:
                p = b
            elif kind == 3:
                p = (a + b) // 2
            else:
                q = a + b - c
                da, db, dc = abs(q - a), abs(q - b), abs(q - c)
                p = a if da <= db and da <= dc else b if db <= dc else c
            line[i] = (line[i] + p) & 255
        out[y] = np.frombuffer(bytes(line), np.uint8)
        prev = line
    return out.reshape(h, w, 4).astype(np.float64) / 255


def write_png(path: Path, img: np.ndarray):
    px = np.clip(np.rint(img * 255), 0, 255).astype(np.uint8)
    h, w = px.shape[:2]
    raw = b"".join(b"\0" + px[y].tobytes() for y in range(h))

    def chunk(kind, body):
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
                     + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def clean(img: np.ndarray) -> np.ndarray:
    """Drop the generator's faint specks round the shape and make its inside fully opaque."""
    a = np.clip((img[..., 3] - 0.3) / 0.5, 0, 1)
    solid = a > 0.5
    # one filled run per row: every supplied shape is a plain capsule or a rounded box
    for y in range(a.shape[0]):
        xs = np.flatnonzero(solid[y])
        if len(xs):
            a[y, xs[0] + 1:xs[-1]] = 1
            a[y, :max(xs[0] - 2, 0)] = 0
            a[y, xs[-1] + 3:] = 0
        else:
            a[y] = 0
    return np.dstack([bleed(img[..., :3], a > 0.98), a])


def bleed(rgb: np.ndarray, known: np.ndarray) -> np.ndarray:
    """Carry the rim's colour outwards, or Roblox blends the edge with what the empty pixels hold."""
    rgb, known = rgb * known[..., None], known.copy()
    for _ in range(24):
        total, count = np.zeros_like(rgb), np.zeros(known.shape)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            k = np.roll(known, (dy, dx), (0, 1))
            total += np.roll(rgb, (dy, dx), (0, 1)) * k[..., None]
            count += k
        new = ~known & (count > 0)
        rgb[new] = total[new] / count[new][:, None]
        known |= new
    if not known.all():
        rgb[~known] = rgb[known].mean(0)
    return rgb


def crop(img: np.ndarray, pad: int = 4) -> np.ndarray:
    ys, xs = np.flatnonzero(img[..., 3].max(1) > 0.5), np.flatnonzero(img[..., 3].max(0) > 0.5)
    y0, y1, x0, x1 = ys[0] - pad, ys[-1] + pad + 1, xs[0] - pad, xs[-1] + pad + 1
    h, w = y1 - y0, x1 - x0
    out = np.zeros((h + h % 2, w + w % 2, 4))
    sy, sx = max(y0, 0), max(x0, 0)
    part = img[sy:y1, sx:x1]
    out[sy - y0:sy - y0 + part.shape[0], sx - x0:sx - x0 + part.shape[1]] = part
    return out


def erase(img: np.ndarray, x0: int, x1: int, y0: int, y1: int, grain: np.ndarray) -> np.ndarray:
    """Fill a box of the panel from the plain panel on its left and right, row by row, with its paper grain."""
    out = img.copy()
    left, right = img[y0:y1, x0 - 10:x0, :3].mean(1), img[y0:y1, x1:x1 + 10, :3].mean(1)
    soft = np.ones(9) / 9
    for side in (left, right):
        for c in range(3):
            side[:, c] = np.convolve(np.pad(side[:, c], 4, "edge"), soft, "valid")
    t = np.linspace(0, 1, x1 - x0)[None, :, None]
    fill = left[:, None] * (1 - t) + right[:, None] * t
    fill = np.clip(fill + grain[:y1 - y0, :x1 - x0], 0, 1)
    rows = np.arange(y1 - y0)
    edge = np.clip(np.minimum(rows + 1, rows[::-1] + 1) / 14, 0, 1)[:, None, None]  # no seam above and below
    out[y0:y1, x0:x1, :3] = out[y0:y1, x0:x1, :3] * (1 - edge) + fill * edge
    return out


def grain_of(img: np.ndarray, x0: int, x1: int, y0: int, y1: int) -> np.ndarray:
    p = img[y0:y1, x0:x1, :3]
    size = 31
    k = np.ones(size) / size
    low = np.apply_along_axis(lambda v: np.convolve(np.pad(v, size // 2, "reflect"), k, "valid"), 0, p)
    low = np.apply_along_axis(lambda v: np.convolve(np.pad(v, size // 2, "reflect"), k, "valid"), 1, low)
    return p - low


def half(img: np.ndarray) -> np.ndarray:
    a = img[..., 3:]
    def box(v):
        return (v[0::2, 0::2] + v[1::2, 0::2] + v[0::2, 1::2] + v[1::2, 1::2]) / 4
    alpha = box(a)
    rgb = np.where(alpha > 0, box(img[..., :3] * a) / np.maximum(alpha, 1e-6), box(img[..., :3]))
    return np.dstack([rgb, alpha])


def hud_cash_shop(source: np.ndarray) -> dict[str, np.ndarray]:
    cash, shop = clean(source[:460]), clean(source[460:])
    grain = grain_of(cash, 500, 1500, 90, 380)
    # columns and rows of the 1774 x 887 original; rows count from 460
    shop = crop(erase(shop, 824, 1326, 570 - 460, 812 - 460, grain))
    # the right half is plain once the lettering is gone, so its mirror image gives the button without an icon
    blank = shop.copy()
    blank[:, :shop.shape[1] // 2] = shop[:, ::-1][:, :shop.shape[1] // 2]
    return {"hud-cash": crop(cash), "hud-shop": shop, "hud-blank": blank}


def cutout(img: np.ndarray, glass: bool = False) -> np.ndarray:
    """One free shape: its largest connected piece, holes kept. glass keeps the see-through inside."""
    solid = img[..., 3] > 0.4
    ys, xs = np.nonzero(solid)
    seed = np.zeros_like(solid)
    mid = len(ys) // 2
    seed[ys[mid], xs[mid]] = True
    size = 0
    while seed.sum() > size:  # grow from the middle through everything that touches
        size = seed.sum()
        for _ in range(8):
            for axis in (0, 1):
                seed |= (np.roll(seed, 1, axis) | np.roll(seed, -1, axis)) & solid
    assert size > 0.95 * solid.sum(), f"found {size} of {solid.sum()} pixels: two shapes?"
    rim = seed.copy()
    for axis in (0, 1):
        rim |= np.roll(seed, 1, axis) | np.roll(seed, -1, axis)
    # the generator's glass is blotchy: at least 78 % everywhere, so numbers on it stay readable
    a = np.where(seed, np.maximum(img[..., 3], 0.78), img[..., 3]) if glass else np.clip((img[..., 3] - 0.3) / 0.5, 0, 1)
    a = np.where(rim, a, 0)
    return np.dstack([bleed(img[..., :3], a > (0.45 if glass else 0.98)), a])


def hud_icons(source: np.ndarray) -> dict[str, np.ndarray]:
    return {
        "hud-icon-book": crop(cutout(source[:570, :690])),
        "hud-icon-build": crop(cutout(source[:570, 690:])),
        "hud-icon-bag": crop(cutout(source[600:, :690])),
        "hud-slot": crop(cutout(source[600:, 690:], glass=True)),
    }


# name: left, top, width, height on the sheet, and how it stretches: "box" in both directions,
# "pill" sideways only (its ends are round), None not at all.
KIT_BUTTONS = {
    "button-green": (32, 86, 472, 160, "box"), "button-green-pressed": (534, 86, 470, 160, "box"),
    "button-off": (1034, 86, 472, 160, "box"), "button-rose": (32, 326, 472, 158, "box"),
    "button-cream": (534, 326, 470, 158, "box"), "button-cream-pressed": (1034, 326, 472, 158, "box"),
    "pill-cream": (32, 564, 516, 136, "pill"), "pill-honey": (598, 572, 482, 124, "pill"),
    "pill-quiet": (1148, 578, 330, 114, "pill"),
    "button-close": (174, 754, 230, 232, None), "button-back": (652, 756, 232, 232, None),
    "badge-check": (1140, 764, 216, 214, None),
}
KIT_METER = {
    "pill-wide": (48, 72, 1352, 180, "pill"),
    "tile": (54, 296, 306, 304, "box"), "tile-chosen": (400, 296, 306, 306, "box"),
    "tile-off": (744, 296, 306, 304, "box"), "tile-quiet": (1090, 296, 306, 304, "box"),
    "meter": (36, 648, 1376, 194, None), "meter-good": (82, 900, 564, 144, "pill"),
    "meter-needle": (780, 878, 42, 178, None),
    "dot": (972, 906, 126, 128, None), "dot-done": (1226, 904, 128, 132, None),
}


def piece(sheet: np.ndarray, box: tuple) -> np.ndarray:
    x, y, w, h = box[:4]
    m = 16  # none of the neighbours is closer
    return clean(sheet[max(y - m, 0):y + h + m, max(x - m, 0):x + w + m])


def kit_buttons(source: np.ndarray) -> dict[str, np.ndarray]:
    return {name: crop(piece(source, box), 2) for name, box in KIT_BUTTONS.items()}


def dyed(img: np.ndarray, stops: list) -> np.ndarray:
    """The same picture in another colour: its own light and shade, read off a ramp."""
    light = img[..., :3] @ np.array((0.299, 0.587, 0.114))
    at = [s[0] for s in stops]
    ramp = np.array([[int(s[1][i:i + 2], 16) / 255 for i in (0, 2, 4)] for s in stops])
    out = img.copy()
    for c in range(3):
        out[..., c] = np.interp(light, at, ramp[:, c])
    return out


# The user's own sheet has a green bar with a honey middle. In the game green is the best there is
# (their correction of 2026-12-24), so both pictures change colours: honey is good, green is perfect.
HONEY = [(0.0, "3E2408"), (0.25, "7A4C16"), (0.45, "C98F2C"), (0.66, "FCCD64"), (0.80, "FFE59C"), (1.0, "FFF8E0")]
GREEN = [(0.0, "2E4A16"), (0.55, "5F9440"), (0.80, "7DB35C"), (0.90, "D3E9B8"), (1.0, "F1F8E2")]


def kit_meter(source: np.ndarray) -> dict[str, np.ndarray]:
    out = {}
    for name, box in KIT_METER.items():
        img = piece(source, box)
        if name == "meter-good":
            # The honey middle is a picture of its own: the game's rules set both widths.
            # Inside the dark rim, with the pale lines at its sides; the green closes behind it.
            left, right, rim = 317 - 66, 418 - 66, 9
            ys = np.flatnonzero(img[:, img.shape[1] // 2, 3] > 0.5)
            out["meter-perfect"] = img[ys[0] + rim:ys[-1] + 1 - rim, left:right].copy()
            a, b = img[:, left - 24:left - 8, :3].mean(1), img[:, right + 8:right + 24, :3].mean(1)
            t = np.linspace(0, 1, right - left + 8)[None, :, None]
            img[:, left - 4:right + 4, :3] = a[:, None] * (1 - t) + b[:, None] * t
        out[name] = crop(img, 2)
    out["meter-good"], out["meter-perfect"] = dyed(out["meter-good"], HONEY), dyed(out["meter-perfect"], GREEN)
    return out


def slice_lines(img: np.ndarray, how: str) -> list[int]:
    """Left, top, right, bottom of the part that may stretch: from where the rim runs straight."""
    h, w = img.shape[:2]
    if how == "band":  # the pale lines at its sides keep their width
        return [20, 12, w - 20, h - 12]
    solid = img[..., 3] > 0.5
    top, side = solid[:, w // 2].argmax(), solid[h // 2].argmax()
    x = next(i for i in range(w) if solid[top + 1, i]) + 14  # and the inner highlight's bend
    y = next(i for i in range(h) if solid[i, side + 1]) + 14
    return [x, h // 2 - 1, w - x, h // 2 + 1] if how == "pill" else [x, y, w - x, h - y]


# sheet: how it is cut, the folder, and whether at half its size
SHEETS = {
    "hud-cash-shop.png": (hud_cash_shop, "", True), "hud-icons.png": (hud_icons, "", True),
    "kit-buttons.png": (kit_buttons, "kit", False), "kit-meter.png": (kit_meter, "kit", False),
}

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--game", default="cozy_bakery")
    ap.add_argument("--only", default="", help="only sheets whose name contains this, such as kit")
    args = ap.parse_args()
    folder = REPO / "games" / args.game / "ui"
    kit = {}
    for name, (cut, sub, halve) in SHEETS.items():
        if args.only not in name:
            continue
        (folder / sub).mkdir(exist_ok=True)
        for out, img in cut(read_png(folder / "source" / name)).items():
            img = half(img) if halve or img.shape[1] > 1024 else img  # Roblox shrinks what is wider
            write_png(folder / sub / f"{out}.png", img)
            line = f"{out}.png {img.shape[1]} x {img.shape[0]}"
            if sub:
                how = {**KIT_BUTTONS, **KIT_METER, "meter-perfect": ("band",)}.get(out, (None,))[-1]
                kit[out] = {"size": [img.shape[1], img.shape[0]]}
                if how:
                    kit[out]["slice"] = slice_lines(img, how)
                    line += f" slice {kit[out]['slice']}"
            print(line)
    if kit:
        (folder / "kit" / "kit.json").write_text(json.dumps(kit, indent=1) + "\n")
