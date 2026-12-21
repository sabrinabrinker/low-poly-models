"""Palette: named sRGB colors laid out as square swatches in one small PNG.

Every prop in a game UV-maps its faces onto swatch centers of the same image,
so the game needs one texture upload and props batch well when rendered.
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

    def idx(self, name):
        if name not in self.index:
            raise KeyError(f"Color '{name}' is not in the {self.game} palette. Colors: {', '.join(self.names)}")
        return self.index[name]

    def uv(self, idx):
        """UV (Blender convention, v up) of a swatch's center."""
        col, row = idx % COLUMNS, idx // COLUMNS
        return ((col + 0.5) / COLUMNS, 1.0 - (row + 0.5) / self.rows)

    def rgb(self, name):
        h = self.hex[name].lstrip("#")
        return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))

    def content_hash(self):
        return hashlib.sha1(json.dumps(self.hex, sort_keys=True).encode()).hexdigest()[:12]

    def write_png(self):
        """Write palette.png next to the palette file and return its path."""
        size = COLUMNS * SWATCH_PX
        unused = (255, 0, 255)  # magenta makes an unpainted face obvious
        rows = []
        for py in range(size):
            row = bytearray([0])  # filter type: none
            r = py // SWATCH_PX
            for px in range(size):
                i = r * COLUMNS + px // SWATCH_PX
                row += bytes(self.rgb(self.names[i]) if i < len(self.names) else unused)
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
