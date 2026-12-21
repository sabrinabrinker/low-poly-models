"""Palette: named sRGB colors laid out as square swatches in one small PNG.

Every prop in a game UV-maps its faces onto swatches of the same image, so the
game needs one texture upload and props batch well when rendered.

With a game style "gradient" above 0, each swatch runs from a lighter shade
at its top to a darker one at its bottom (the gradient look of most stylised
Roblox packs, see references/STYLE.md), and faces take their UV height from
how high they sit in their piece. At 0 swatches are flat and every face sits
on its swatch center. A 4 px band at each end of a swatch stays one flat
color so mipmaps and compression never pull in the neighbouring swatch.

This module has no bpy dependency, so it also runs outside Blender.
"""

import hashlib
import json
import os
import struct
import zlib

from . import config

COLUMNS = 8
SWATCH_PX = 32  # big swatches keep mipmapped colors from bleeding up close
MAX_COLORS = COLUMNS * COLUMNS
GUTTER_PX = 4  # flat rows at each end of a gradient swatch


def _shade(rgb, k):
    """Lighten (k > 0) toward white or darken (k < 0) toward black by |k|."""
    if k >= 0:
        return tuple(round(c + (255 - c) * k) for c in rgb)
    return tuple(round(c * (1 + k)) for c in rgb)


class Palette:
    def __init__(self, game="default"):
        self.cfg = config.load_game(game)
        self.game = game
        self.path = os.path.join(self.cfg["_dir"], self.cfg["palette"])
        with open(self.path, encoding="utf-8") as f:
            data = json.load(f)
        self.names = list(data["colors"].keys())
        if len(self.names) > MAX_COLORS:
            raise ValueError(f"Palette has {len(self.names)} colors; the limit is {MAX_COLORS}.")
        self.hex = data["colors"]
        self.index = {n: i for i, n in enumerate(self.names)}
        self.rows = COLUMNS  # fixed square image so swatch UVs never move when colors are added
        self.image_path = os.path.join(self.cfg["_dir"], "palette.png")
        style = self.cfg.get("style", {})
        self.gradient = float(style.get("gradient", 0.0))  # 0 = flat swatches

    def idx(self, name):
        if name not in self.index:
            raise KeyError(f"Color '{name}' is not in the {self.game} palette. Colors: {', '.join(self.names)}")
        return self.index[name]

    def uv(self, idx, t=0.5):
        """UV (Blender convention, v up) in a swatch: t=0 its darkest (bottom)
        row, t=1 its lightest (top), 0.5 the center. Flat palettes ignore t."""
        col, row = idx % COLUMNS, idx // COLUMNS
        if self.gradient <= 0:
            t = 0.5
        m = GUTTER_PX / SWATCH_PX
        t = min(1.0, max(0.0, t))
        v_bottom = 1.0 - (row + 1) / self.rows
        return ((col + 0.5) / COLUMNS, v_bottom + (m + t * (1 - 2 * m)) / self.rows)

    def swatch_rgb(self, idx, t=0.5):
        """The color a face at height t in swatch idx shows (for checks and previews)."""
        base = self.rgb(self.names[idx])
        return _shade(base, self.gradient * (2 * t - 1)) if self.gradient > 0 else base

    def rgb(self, name):
        h = self.hex[name].lstrip("#")
        return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))

    def content_hash(self):
        key = {"colors": self.hex, "gradient": self.gradient}
        return hashlib.sha1(json.dumps(key, sort_keys=True).encode()).hexdigest()[:12]

    def write_png(self):
        """Write palette.png next to the palette file and return its path."""
        size = COLUMNS * SWATCH_PX
        unused = (255, 0, 255)  # magenta makes an unpainted face obvious
        rows = []
        band = SWATCH_PX - 2 * GUTTER_PX
        for py in range(size):
            row = bytearray([0])  # filter type: none
            r = py // SWATCH_PX
            # t of this pixel row: 1 at the swatch top, 0 at its bottom, flat in the gutters
            t = 1.0 - min(1.0, max(0.0, (py % SWATCH_PX - GUTTER_PX + 0.5) / band))
            for px in range(size):
                i = r * COLUMNS + px // SWATCH_PX
                row += bytes(self.swatch_rgb(i, t) if i < len(self.names) else unused)
            rows.append(bytes(row))
        raw = b"".join(rows)

        def chunk(tag, data):
            return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

        png = b"\x89PNG\r\n\x1a\n"
        png += chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0))
        png += chunk(b"IDAT", zlib.compress(raw, 9))
        png += chunk(b"IEND", b"")
        with open(self.image_path, "wb") as f:
            f.write(png)
        return self.image_path
