#!/usr/bin/env python3
"""Cut supplied interface artwork into game-ready pictures: transparent, clean edged, without text.

    /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 scripts/ui_art.py [--game cozy_bakery]

Needs numpy only (Blender's Python has it; Blender itself does not start). Reads
games/<game>/ui/source/*.png, writes games/<game>/ui/*.png and prints one line per picture.
Lettering is taken out because the game draws all text live in Fredoka (references/STYLE.md).
"""
import argparse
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


SHEETS = {"hud-cash-shop.png": hud_cash_shop, "hud-icons.png": hud_icons}

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--game", default="cozy_bakery")
    folder = REPO / "games" / ap.parse_args().game / "ui"
    for name, cut in SHEETS.items():
        for out, img in cut(read_png(folder / "source" / name)).items():
            img = half(img)
            write_png(folder / f"{out}.png", img)
            print(f"{out}.png {img.shape[1]} x {img.shape[0]}")
