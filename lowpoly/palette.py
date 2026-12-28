"""Palette: named sRGB colors laid out as square swatches in one small PNG.

Every prop in a game UV-maps its faces onto swatches of the same image, so the
game needs one texture upload and props batch well when rendered.

With a game style "gradient" above 0, each swatch runs from a lighter shade
at its top to a darker one at its bottom (the gradient look of most stylised
Roblox packs, see references/STYLE.md), and faces take their UV height from
how high they sit in their piece. At 0 swatches are flat and every face sits
on its swatch center. A 4 px band at each end of a swatch stays one flat
color so mipmaps and compression never pull in the neighbouring swatch.

Painted tiles (optional, "ramps" and "patterns" in palette.json) put hand-
painted detail in the same image, which then grows to 512 px: the swatch grid
keeps the top-left quarter, up to 16 ramps fill the top-right quarter and up
to 8 pattern tiles the bottom half (10 while the game has 32 colors or fewer:
two tiles then use the empty lower half of the swatch grid).

  ramp     a strip of colour stops, left to right, with optional speckle
           (toasty flecks and flour dust) and brush streaks. A face maps its
           corners onto it with Prop.ramp(name, fn), so colour flows smoothly
           across a piece: pale dough to golden to toasted crust.
  pattern  a 128 px tile: gingham, planks, stripes, dots (drupelets, sprinkles),
           strawberry (a cut berry's cross-section), berry_skin (its seeded
           outside), swirl (a filling seen from above), bake (a 2D crust
           ramp), leaf (a veined leaf), weave (basket strands), hearts
           (embroidered cloth), fade (one ramp dyed softly into another).
           Prop.pattern projects a piece onto it; prism and lathe can map a
           cut face or outline onto it in their own coordinates.

This module has no bpy dependency, so it also runs outside Blender.
"""

import hashlib
import json
import math
import os
import struct
import zlib

from . import config

COLUMNS = 8
SWATCH_PX = 32  # big swatches keep mipmapped colors from bleeding up close
MAX_COLORS = COLUMNS * COLUMNS
GUTTER_PX = 4  # flat rows at each end of a gradient swatch


RAMP_W, RAMP_H = 256, 16  # ramp strips in the top-right quarter
TILE_PX = 128  # pattern tiles in the bottom half
TILE_GUTTER = 4
MAX_RAMPS = 16
MAX_PATTERNS = 10  # 8 in the bottom half, 2 more under a swatch grid of 32 colors or fewer


def _hash(*n):
    """Deterministic 0..1 noise from integers."""
    h = 2166136261
    for x in n:
        h = ((h ^ (int(x) & 0xFFFFFFFF)) * 16777619) & 0xFFFFFFFF
    h ^= h >> 13
    h = (h * 1274126177) & 0xFFFFFFFF
    return (h & 0xFFFFFF) / 0x1000000


def _noise1(x, seed=0):
    """Smooth 1D value noise, 0..1."""
    i = math.floor(x)
    f = x - i
    f = f * f * (3 - 2 * f)
    return _hash(i, seed) * (1 - f) + _hash(i + 1, seed) * f


def _noise2(x, y, seed=0):
    """Smooth 2D value noise, 0..1, for broad painted patches."""
    i, j = math.floor(x), math.floor(y)
    fx, fy = x - i, y - j
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a = _hash(i, j, seed) * (1 - fx) + _hash(i + 1, j, seed) * fx
    b = _hash(i, j + 1, seed) * (1 - fx) + _hash(i + 1, j + 1, seed) * fx
    return a * (1 - fy) + b * fy


def _hex(h):
    h = h.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


def _mix(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def _stops(colors, t):
    """Sample evenly spaced colour stops at t in 0..1."""
    t = min(1.0, max(0.0, t)) * (len(colors) - 1)
    i = min(int(t), len(colors) - 2)
    return _mix(colors[i], colors[i + 1], t - i)


def strawberry_width(t):
    """Half-width (0..0.5) of a strawberry at height t (0 tip, 1 shoulder top).
    Shared by the strawberry pattern and recipes that model the berry, so a
    cut face's painted cross-section matches its outline."""
    t = min(1.0, max(0.0, t))
    return 0.5 * math.sin(math.pi / 2 * t ** 0.75) * (1 - t ** 7) ** 0.35


def leaf_width(t):
    """Half-width (0..0.5) of a leaf at t (0 stem end, 1 tip)."""
    t = min(1.0, max(0.0, t))
    return 0.5 * math.sin(math.pi * t ** 0.85) ** 0.9


def _pattern_px(kind, cols, u, v, spec):
    """Colour of pattern `kind` at (u, v) in 0..1 (v up)."""
    if kind == "gingham":
        n = spec.get("cells", 12)
        a, b = int(u * n) % 2, int(v * n) % 2
        c = cols[2] if a and b else cols[1] if a or b else cols[0]
        k = (_hash(int(u * 120), int(v * 120), 7) - 0.5) * 0.06  # woven texture
        return tuple(min(255, max(0, round(x * (1 + k)))) for x in c)
    if kind == "bake":
        # A 2D colour ramp (u = how baked, pale to toasted) with round flecks
        # spread evenly in both directions, for crusts mapped with
        # Prop.ramp(..., across=...) so the flecks stay round, not streaked.
        # soft toasted patches: broad blotches that push the colour a little
        # further along the ramp, painted rather than photographic
        patch = float(spec.get("patches", 0.0))
        pn = _noise2(u * 2.2, v * 3.0, 9)
        lift = patch * max(0.0, (pn - 0.45) / 0.55) ** 1.5
        c = _stops(cols, u + lift + 0.04 * (_noise1(v * 5, 3) - 0.5))
        n = spec.get("cells", 40)
        cx, cy = int(u * n), int(v * n)
        fx, fy = u * n - cx - 0.5, v * n - cy - 0.5
        hsh = _hash(cx, cy, 17)
        sp = float(spec.get("speckle", 0.6))
        if hsh < 0.22 * sp * (0.4 + u) and fx * fx + fy * fy < 0.16:
            return _shade(c, -float(spec.get("fleck", 0.22)))  # toasty fleck
        if hsh > 1 - 0.12 * sp * (1.3 - u) and fx * fx + fy * fy < 0.12:
            return _shade(c, float(spec.get("dust", 0.25)))  # flour dust
        return c
    if kind == "fade":
        # One cloth dyed into another: u is the shade, as on a ramp, v runs from
        # the first half of the stops to the second. The ends stay pure, so a
        # face on them matches the plain ramps next to it.
        n = len(cols) // 2
        t = min(1.0, max(0.0, (v - 0.08) / 0.84))
        return _mix(_stops(cols[:n], u), _stops(cols[n:], u), t * t * (3 - 2 * t))
    if kind == "stripes":
        n = spec.get("cells", 8)
        return cols[int(u * n) % len(cols)]
    if kind == "weave":
        # Broad basket strands, over and under in turn: each is lighter along
        # its crown and sinks into shadow where it dives under its neighbour.
        n = spec.get("cells", 6)
        cx, cy = int(u * n), int(v * n)
        fx, fy = u * n - cx, v * n - cy
        along, over = (fx, fy) if (cx + cy) % 2 else (fy, fx)
        crown = math.sin(math.pi * over) ** 0.6
        dive = math.sin(math.pi * along) ** 0.35
        return _stops(cols, 0.08 + 0.92 * crown * dive)
    if kind == "hearts":
        # Embroidered hearts on plain cloth, offset row by row.
        n = spec.get("cells", 4)
        y = v * n
        row = math.floor(y)
        x = u * n + (0.5 if row % 2 else 0.0)
        a, b = (x - math.floor(x) - 0.5) / 0.23, (y - row - 0.5) / 0.23
        f = (a * a + b * b - 1) ** 3 - a * a * b ** 3
        return cols[0] if f > 0.12 else cols[1] if f > -0.05 else cols[2]
    if kind == "planks":
        n = spec.get("boards", 4)
        bi = int(v * n)
        f = v * n - bi
        if f < 0.035 or f > 0.965:
            return cols[2]
        tint = (_hash(bi, 3) - 0.5) * 0.5
        grain = 0.5 + 0.5 * math.sin(math.tau * (f * 2.2 + 0.35 * _noise1(u * 3 + bi * 7, 5) + 0.15 * math.sin(u * 9 + bi)))
        g = max(0.0, min(1.0, 0.25 + 0.5 * grain ** 3 + tint))
        c = _mix(cols[0], cols[1], g)
        if (u * 1.7 + bi * 0.37) % 1 < 0.012:  # board ends
            c = cols[2]
        return c
    if kind == "dots":
        n = spec.get("cells", 6)
        y = v * n
        row = math.floor(y)
        x = u * n + (0.5 if row % 2 else 0.0)
        dx, dy = x - math.floor(x) - 0.5, y - row - 0.5
        d = math.hypot(dx, dy) * 2  # 0 centre, 1 edge of a cell
        if d > 0.92:
            return cols[0]
        # each drupelet: darker rim, lighter body, a small highlight
        hl = math.hypot(dx + 0.14, dy - 0.16) * 2
        if hl < 0.22:
            return cols[3] if len(cols) > 3 else cols[2]
        return _mix(cols[2], cols[1], min(1.0, d ** 1.6))
    if kind == "strawberry":
        skin, flesh, core, seed = cols[:4]
        w = strawberry_width(v)
        x = abs(u - 0.5)
        if w <= 1e-6 or x >= w:
            return skin
        d = 1 - x / w  # 0 at the skin, 1 on the centre line
        if d < 0.14:
            c = _mix(skin, flesh, d / 0.14)
            if 0.04 < d < 0.11 and (v * 14) % 1 < 0.22:
                c = seed
            return c
        c = _mix(flesh, core, max(0.0, (d - 0.55) / 0.45) * (1 if 0.12 < v < 0.9 else 0.4))
        if (u * 60 + v * 9) % 1 < spec.get("streaks", 0.07) and d < 0.7:  # faint radial streaks
            c = _mix(c, skin, 0.25)
        return c
    if kind == "swirl":
        # A round filling from above: broad stirred arms, a warm shadow where
        # it meets the crust and one soft highlight toward the key light.
        x, y = u * 2 - 1, v * 2 - 1
        d = math.hypot(x, y)
        arms = spec.get("arms", 2)
        wave = math.sin(math.atan2(y, x) * arms + d * spec.get("turns", 1.1) * math.tau)
        fade = min(1.0, d / 0.3) * min(1.0, max(0.0, (1 - d) / 0.25))
        t = 0.55 - 0.42 * max(0.0, (d - 0.72) / 0.28) ** 1.4
        t += spec.get("strength", 0.12) * wave * fade
        t += 0.2 * math.exp(-((x + 0.32) ** 2 + (y + 0.36) ** 2) / 0.16)
        return _stops(cols, t)
    if kind == "berry_skin":
        # A quarter turn of a strawberry, tip (v=0) to shoulders. Mirrored
        # copies join at the sides, so seeds on an edge are drawn as halves.
        c = _stops(cols[:-1], 0.12 + 0.75 * v)
        rows = spec.get("rows", 5)
        row = int(v * rows)
        fy = v * rows - row - 0.5
        off = 0.0 if row % 2 else 0.25
        dx = min(abs(u - k) for k in (off, off + 0.5, off + 1.0, off - 0.5))
        e = (dx / 0.055) ** 2 + (fy / 0.27) ** 2
        if e < 1 and v > 0.08:
            return cols[-1]
        if e < 2.6 and v > 0.08:
            return _shade(c, -0.12)  # soft dimple round the seed
        return c
    if kind == "leaf":
        dark, mid, light = cols[:3]
        w = leaf_width(v)
        x = abs(u - 0.5)
        if w <= 1e-6 or x >= w:
            return dark
        d = x / w
        if d < 0.07 or abs(((v - x * 0.9) * 6) % 1 - 0.5) < 0.05 and d < 0.85:
            return light  # midrib and side veins
        return _mix(mid, dark, d ** 2 * 0.8)
    raise ValueError(f"Unknown pattern kind '{kind}'")


def _shade(rgb, k):
    """Lighten (k > 0) toward white or darken (k < 0) toward black by |k|."""
    if k >= 0:
        return tuple(round(c + (255 - c) * k) for c in rgb)
    return tuple(round(c * (1 + k)) for c in rgb)


class Palette:
    def __init__(self, game="default", sheet=None):
        """sheet names an extra palette of the game (game.json "sheets"): its
        own image, so a new family of props never changes the main one."""
        self.cfg = config.load_game(game)
        self.game = game
        self.sheet = sheet
        self.key = f"{game}_{sheet}" if sheet else game
        self.path = os.path.join(self.cfg["_dir"], self.cfg["sheets"][sheet]["palette"] if sheet else self.cfg["palette"])
        with open(self.path, encoding="utf-8") as f:
            data = json.load(f)
        self.names = list(data["colors"].keys())
        if len(self.names) > MAX_COLORS:
            raise ValueError(f"Palette has {len(self.names)} colors; the limit is {MAX_COLORS}.")
        self.hex = data["colors"]
        self.index = {n: i for i, n in enumerate(self.names)}
        self.rows = COLUMNS  # fixed square image so swatch UVs never move when colors are added
        self.image_path = os.path.join(self.cfg["_dir"], f"palette_{sheet}.png" if sheet else "palette.png")
        style = self.cfg.get("style", {})
        self.gradient = float(style.get("gradient", 0.0))  # 0 = flat swatches
        self.ramps = data.get("ramps", {})
        self.painted = data.get("painted", {})  # more cloths for velvet.py, which needs no room on the sheet
        self.patterns = data.get("patterns", {})
        if len(self.ramps) > MAX_RAMPS or len(self.patterns) > MAX_PATTERNS:
            raise ValueError(f"At most {MAX_RAMPS} ramps and {MAX_PATTERNS} patterns fit in one palette image.")
        if len(self.patterns) > 8 and len(self.names) > MAX_COLORS // 2:
            raise ValueError("Patterns 9 and 10 use the lower half of the swatch grid: keep to 32 colors or 8 patterns.")
        self.tiles = [("ramp", n) for n in self.ramps] + [("pattern", n) for n in self.patterns]
        self.tile_index = {n: i for i, (_, n) in enumerate(self.tiles)}
        self.size = 512 if self.tiles else COLUMNS * SWATCH_PX
        self._grid = COLUMNS * SWATCH_PX / self.size  # share of the image the swatch grid spans

    def tile(self, name):
        if name not in self.tile_index:
            raise KeyError(f"'{name}' is not a ramp or pattern of the {self.game} palette. Tiles: {', '.join(self.tile_index)}")
        return self.tile_index[name]

    def _tile_rect(self, i):
        """Pixel rect (x0, y0 from the top, w, h, gutter_x, gutter_y) of tile i."""
        kind, name = self.tiles[i]
        if kind == "ramp":
            j = list(self.ramps).index(name)
            return (256, j * RAMP_H, RAMP_W, RAMP_H, 4, 6)  # wide gutters: strips are thin and shrink with distance
        j = list(self.patterns).index(name)
        if j >= 8:
            return ((j - 8) * TILE_PX, 128, TILE_PX, TILE_PX, TILE_GUTTER, TILE_GUTTER)
        return ((j % 4) * TILE_PX, 256 + (j // 4) * TILE_PX, TILE_PX, TILE_PX, TILE_GUTTER, TILE_GUTTER)

    def tile_uv(self, i, u, v):
        """UV of (u, v) in 0..1 inside tile i (v up), kept off its gutters."""
        x0, y0, w, h, gx, gy = self._tile_rect(i)
        u, v = min(1.0, max(0.0, u)), min(1.0, max(0.0, v))
        px = x0 + gx + u * (w - 2 * gx)
        py = y0 + h - gy - v * (h - 2 * gy)  # pixel rows count down from the top
        return (px / self.size, 1.0 - py / self.size)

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
        u, v = (col + 0.5) / COLUMNS, v_bottom + (m + t * (1 - 2 * m)) / self.rows
        g = self._grid
        return (u * g, 1.0 - (1.0 - v) * g)

    def swatch_rgb(self, idx, t=0.5):
        """The color a face at height t in swatch idx shows (for checks and previews)."""
        base = self.rgb(self.names[idx])
        return _shade(base, self.gradient * (2 * t - 1)) if self.gradient > 0 else base

    def rgb(self, name):
        h = self.hex[name].lstrip("#")
        return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))

    def content_hash(self):
        key = {"colors": self.hex, "gradient": self.gradient, "ramps": self.ramps, "patterns": self.patterns}
        if self.tiles:
            key["layout"] = 2  # bump when tiles move or are drawn differently, so a new image is uploaded
        return hashlib.sha1(json.dumps(key, sort_keys=True).encode()).hexdigest()[:12]

    def write_png(self):
        """Write palette.png next to the palette file and return its path."""
        size = self.size
        grid = COLUMNS * SWATCH_PX
        unused = (255, 0, 255)  # magenta makes an unpainted face obvious
        img = [[unused] * size for _ in range(size)]
        band = SWATCH_PX - 2 * GUTTER_PX
        for py in range(grid):
            r = py // SWATCH_PX
            # t of this pixel row: 1 at the swatch top, 0 at its bottom, flat in the gutters
            t = 1.0 - min(1.0, max(0.0, (py % SWATCH_PX - GUTTER_PX + 0.5) / band))
            line = img[py]
            for px in range(grid):
                i = r * COLUMNS + px // SWATCH_PX
                if i < len(self.names):
                    line[px] = self.swatch_rgb(i, t)
        for i, (kind, name) in enumerate(self.tiles):
            x0, y0, w, h, gx, gy = self._tile_rect(i)
            if kind == "ramp":
                spec = self.ramps[name]
                spec = spec if isinstance(spec, dict) else {"colors": spec}
                cols = [_hex(c) for c in spec["colors"]]
                speckle, streak = float(spec.get("speckle", 0)), float(spec.get("streak", 0.04))
                for y in range(h):
                    v = min(1.0, max(0.0, (h - gy - 0.5 - y) / (h - 2 * gy)))
                    for x in range(w):
                        u = min(1.0, max(0.0, (x - gx + 0.5) / (w - 2 * gx)))
                        # brush streaks: the stops wobble a little along v
                        uu = u + streak * (_noise1(v * 7 + u * 2, 11) - 0.5) * 2
                        c = _stops(cols, uu)
                        if speckle:
                            n = _hash(x, y, 31)
                            if n < 0.07 * speckle * (0.3 + u):  # toasty flecks, more where darker
                                c = _shade(c, -0.28)
                            elif n > 1 - 0.05 * speckle * (1.2 - u):  # flour dust, more where paler
                                c = _shade(c, 0.3)
                        img[y0 + y][x0 + x] = c
            else:
                spec = self.patterns[name]
                cols = [_hex(c) for c in spec["colors"]]
                for y in range(h):
                    v = (h - gy - 0.5 - y) / (h - 2 * gy)
                    for x in range(w):
                        u = (x - gx + 0.5) / (w - 2 * gx)
                        # gutters continue the pattern (clamped) so mipmaps stay in-tile
                        img[y0 + y][x0 + x] = _pattern_px(spec["kind"], cols, min(1, max(0, u)), min(1, max(0, v)), spec)
        # Unused space beside a tile repeats its edge, so the magenta can't bleed
        # into the paint when the image is shrunk for distance.
        for i in range(len(self.tiles)):
            x0, y0, w, h, _, _ = self._tile_rect(i)
            for step, edge in ((-1, y0), (1, y0 + h - 1)):
                for k in range(1, 25):
                    y = edge + step * k
                    if not 0 <= y < size:
                        break
                    for x in range(x0, x0 + w):
                        if img[y][x] == unused:
                            img[y][x] = img[edge][x]
        raw = b"".join(b"\x00" + b"".join(bytes(c) for c in line) for line in img)

        def chunk(tag, data):
            return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

        png = b"\x89PNG\r\n\x1a\n"
        png += chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0))
        png += chunk(b"IDAT", zlib.compress(raw, 9))
        png += chunk(b"IEND", b"")
        with open(self.image_path, "wb") as f:
            f.write(png)
        return self.image_path
