"""Furniture construction kit: two recolourable channels, one shared neutral sheet.

Every piece of furniture is a Model of at most two meshes:

  Primary   wood or wicker, tinted by the model's PrimaryColor
  Accent    upholstery, lining, panels, tinted by its AccentColor

No hue is painted anywhere. Both meshes read the same RGBA image
(games/<game>/palette_furniture.png; _rough.png beside it is the matte
RoughnessMap on the same UVs), made by this file: RGB is a neutral grey value (grain, folds, weave, soft contact shade) or the fixed cream of a textile,
alpha says how much of the tint applies. Roblox (SurfaceAppearance, AlphaMode
TintMask) and the Blender preview use the same formula, on sRGB numbers:

    colour = texel.rgb * (1 - alpha + alpha * tint)

    from lowpoly import furnish
    k = furnish.Kit(p, "chair", primary="honey", accent="sage")
    k.board((2, 0.3, 0.3), at=(0, 0, 1))          # bevelled, grain along its length
    k.turned([(r, z, shade), ...], at)            # a leg; shade is painted per ring
    k.cushion(1.0, 0.9, 0.4, at, tile="gingham")  # stuffed, pattern runs over the edge
    k.done(footprint=(2.5, 2.5), collision=[...])

Painting: board faces take a painted plank with lighter edges; bevels take its
highlight line; housed rails take a plank that darkens at both ends; lathe work
and plain cloth take a shade strip (u = how light, v = grain or soft mottling),
so contact shade sits exactly where parts meet and never faces one direction.
"""

import hashlib
import inspect
import json
import math
import os
import struct
import zlib

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

from . import checks, config
from .palette import Palette

SHEET = "furniture"
PX = 1024
CHANNELS = ("Primary", "Accent")
WOOD, CLOTH = "primary", "accent"  # piece colours: they pick the channel
CREAM = (0.965, 0.925, 0.845)
TINTS = {
    # woods
    "birch": "#F0D6AA", "honey": "#D9A76C", "oak": "#C08A54", "cherry": "#A9623F", "walnut": "#6E4631", "ivory": "#F6ECDA",
    # fabrics and paint
    "sage": "#93BC97", "rose": "#EBA0A8", "periwinkle": "#8E9FD6", "butter": "#EBC46C", "berry": "#A8475C", "cocoa": "#7A5444",
    "teal": "#4F8C8B", "lilac": "#B59AD0",
}
BOARD_STUDS = 5.0  # length one painted plank covers
WIDE = 1.3  # studs: broader faces take the glued-up panel
SMALL = 0.7  # studs: narrower faces never take the plank with the knot

# name: x, y (from the top), width, height in pixels
REGIONS = {
    "board0": (0, 0, 1024, 72), "board1": (0, 72, 1024, 72), "board2": (0, 144, 1024, 72),
    "rail": (0, 216, 1024, 64), "wide": (0, 280, 1024, 136),
    "wood": (0, 416, 256, 128), "endgrain": (256, 416, 128, 128), "cloth": (384, 416, 384, 128), "rope": (768, 416, 256, 128),
    "gingham": (0, 544, 320, 320), "stripes": (320, 544, 320, 320), "wicker": (640, 544, 256, 256), "spare": (896, 544, 128, 256),
    "gingham_band": (0, 864, 640, 160), "beadboard": (640, 800, 384, 224),
}
GUTTER = 8  # untinted cream must not bleed into tinted neighbours when the image shrinks
KNOT = 4  # seed of the plank that has a knot (board2)
CELLS = 12  # checks or stripes across a cushion tile
CHECK = 0.2  # studs: one check, the same on every asset


# ---- the painted sheet ------------------------------------------------


def _h(i, j, seed):
    i, j = np.asarray(i).astype(np.int64), np.asarray(j).astype(np.int64)
    n = (i * 374761393 + j * 668265263 + seed * 982451653) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFFFF) / 0x1000000


def _noise(x, y, seed=0):
    """Smooth value noise, 0..1."""
    i, j = np.floor(x), np.floor(y)
    fx, fy = x - i, y - j
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a = _h(i, j, seed) * (1 - fx) + _h(i + 1, j, seed) * fx
    b = _h(i, j + 1, seed) * (1 - fx) + _h(i + 1, j + 1, seed) * fx
    return a * (1 - fy) + b * fy


def _step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _out(value, alpha=1.0, base=None):
    """value: neutral shade; base: rgb that isn't neutral (cream), else grey."""
    value = np.asarray(value, float)
    rgb = np.repeat(value[..., None], 3, -1) if base is None else base * value[..., None]
    return np.concatenate([np.clip(rgb, 0, 1), np.broadcast_to(np.asarray(alpha, float)[..., None], value.shape + (1,))], -1)


def _plank(u, v, seed, ends=False, strokes=4, ink=0.13):
    """One hand-painted board: broad tone, a few long tapering grain strokes,
    lighter worn edges. u runs along the grain."""
    L = u * 7.0
    wob = 0.10 * (_noise(L * 0.55, v * 0 + seed, seed) - 0.5) + 0.03 * (_noise(L * 1.7, v * 0 + 3, seed + 5) - 0.5)
    val = 0.885 + 0.075 * (_noise(L * 0.45, v * 1.3, seed + 1) - 0.5) * 2
    val += 0.035 * (_noise(L * 0.5, (v + wob) * 6.5, seed + 2) - 0.5) * 2  # broad brush bands
    for i in range(strokes):  # grain strokes
        c = (i + 0.5 + 0.5 * (_h(i, 1, seed) - 0.5)) / strokes
        d = np.abs(v + wob * (1.0 + 0.6 * _h(i, 7, seed)) - c)
        on = _step(0.40, 0.62, _noise(L * 0.42 + i * 9.1, v * 0 + i, seed + 11))
        w = 0.016 + 0.034 * on * _noise(L * 0.9 + i * 3, v * 0, seed + 13)
        val -= ink * on * np.exp(-((d / w) ** 2))
    if seed == KNOT:  # one quiet knot in the whole set of boards
        ku, kv = 0.30 + 0.3 * _h(1, 2, seed), 0.42 + 0.2 * _h(3, 2, seed)
        r = np.hypot((u - ku) * 7.0 / 0.36, (v - kv) / 0.26)
        val -= 0.10 * np.exp(-(((r - 0.66) / 0.2) ** 2)) + 0.12 * np.exp(-((r / 0.34) ** 2))
    edge = np.minimum(v, 1 - v)
    hi = 1 - _step(0.012, 0.075, edge)
    val = val * (1 - hi) + hi * 0.985
    if ends:
        e = np.minimum(u, 1 - u)
        val *= 1 - 0.24 * (1 - _step(0.0, 0.13, e))
        hi = hi * _step(0.0, 0.13, e)
    return _out(val, 1 - 0.13 * hi)


def _cushion_shade(u, v):
    """Soft puff: light on the crown, shade toward the seam at the tile's rim."""
    d = (np.abs(2 * u - 1) ** 5 + np.abs(2 * v - 1) ** 5) ** 0.2
    mott = 0.03 * (_noise(u * 3, v * 3, 5) - 0.5) * 2
    crown = 0.045 * np.exp(-(((d - 0.70) / 0.12) ** 2))
    return 0.93 + crown + mott - 0.05 * np.exp(-((d / 0.3) ** 2)) - 0.27 * _step(0.80, 1.0, d)


def _fabric(ink, shade):
    """ink 0 cream .. 1 accent, both under the same soft shading."""
    cream = np.array(CREAM)
    base = cream * (1 - ink[..., None]) + ink[..., None] * 0.96
    out = _out(shade, ink)
    out[..., :3] = np.clip(base * shade[..., None], 0, 1)
    return out


def _gingham(x, y):
    """x, y in checks; crossings full accent, single bands half."""
    s = 0.07  # soft woven edge

    def band(q):
        f = np.mod(q, 2.0)
        return _step(-s, s, f) * (1 - _step(1 - s, 1 + s, f)) + _step(2 - s, 2 + s, f)

    a, b = band(x), band(y)
    return np.clip(0.52 * (a + b) - 0.04 * a * b, 0, 1)


def _paint(name, u, v):
    if name.startswith("board"):
        return _plank(u, v, 2 + int(name[-1]))
    if name.startswith("rail"):
        return _plank(u, v, 12, ends=True)
    if name == "wide":  # three boards glued up, for faces broader than one plank
        q = np.minimum(np.floor(v * 3), 2)
        out = sum(_plank(u, 0.09 + 0.82 * (v * 3 - i), 21 + 2 * i, strokes=2, ink=0.10) * (q == i)[..., None] for i in range(3))
        f = np.minimum(np.mod(v * 3, 1.0), 1 - np.mod(v * 3, 1.0))
        rim = np.minimum(v, 1 - v)
        out[..., :3] += (np.array([-0.022, 0.018, 0.0])[q.astype(int)] - 0.13 * np.exp(-((f / 0.03) ** 2)) * (rim > 0.05))[..., None]
        out[..., :3] = np.clip(out[..., :3] + 0.08 * (1 - _step(0.005, 0.03, rim))[..., None], 0, 1)
        return out
    if name == "wood":  # u how light, v across the grain (repeats)
        t = 0.52 + 0.48 * u
        val = t + 0.030 * (_noise(u * 1.2 + 4, v * 5, 21) - 0.5) * 2
        for i, c in enumerate((0.13, 0.36, 0.61, 0.86)):
            val -= (0.10 + 0.05 * (i % 2)) * np.exp(-(((v - c - 0.02 * np.sin(u * 4 + i)) / 0.022) ** 2))
        hi = _step(0.86, 1.0, u)
        return _out(val * (1 - hi) + hi, 1 - 0.13 * hi)
    if name == "endgrain":
        r = np.hypot((u - 0.42) * 1.0, (v - 0.35) * 1.15)
        ring = 0.5 + 0.5 * np.sin(r * 34 + 1.6 * _noise(u * 3, v * 3, 8))
        return _out(0.86 - 0.06 * ring ** 3 + 0.04 * (_noise(u * 2, v * 2, 9) - 0.5))
    if name == "cloth":  # u how light, v soft uneven nap
        m = _noise(u * 2.5 + 3, v * 4, 31) * 0.7 + _noise(u * 5, v * 8, 32) * 0.3
        val = 0.56 + 0.44 * u + 0.07 * (m - 0.5) * 2
        hi = _step(0.80, 1.0, u)
        return _out(val, 1 - 0.12 * hi)
    if name == "rope":  # 4 twists along u, one turn round along v
        w = np.mod(u * 4 + v * 1.0, 1.0)
        crown = np.sin(math.pi * w) ** 0.55
        reeds = 0.05 * np.cos(w * math.tau * 3)
        return _out(np.clip(0.52 + 0.46 * crown + reeds, 0, 1), 1 - 0.10 * _step(0.9, 1, crown))
    if name in ("gingham", "stripes"):
        sh = _cushion_shade(u, v)
        if name == "gingham":
            return _fabric(_gingham(u * CELLS + 0.5, v * CELLS + 0.5), sh)
        # ticking: a broad band with a fine line on each side
        f = np.abs(np.mod(u * CELLS / 3 + 0.5, 1.0) - 0.5) * 3  # checks from the band's middle, 0..1.5
        ink = 1 - _step(0.50, 0.57, f)
        ink = np.maximum(ink, _step(0.80, 0.85, f) * (1 - _step(0.96, 1.01, f)))
        return _fabric(ink, sh)
    if name == "gingham_band":  # 32 x 8 checks; v 0 hem, 0.34 the fold, 1 deep inside
        ink = _gingham(u * 32, v * 8)
        ink = np.maximum(ink, 1 - _step(0.055, 0.075, v))  # hem band
        sh = 0.89 + 0.11 * np.exp(-(((v - 0.33) / 0.10) ** 2)) - 0.08 * np.exp(-(((v - 0.15) / 0.06) ** 2)) - 0.24 * _step(0.45, 0.95, v)
        return _fabric(ink, sh)
    if name == "wicker":  # 4 x 4 strands, over and under in turn
        x, y = u * 4, v * 4
        cx, cy = np.floor(x), np.floor(y)
        fx, fy = x - cx, y - cy
        odd = np.mod(cx + cy, 2) >= 1
        along, over = np.where(odd, fx, fy), np.where(odd, fy, fx)
        crown = np.sin(math.pi * np.clip(over, 0, 1)) ** 0.5
        dive = np.sin(math.pi * np.clip(along, 0, 1)) ** 0.45
        reed = 0.055 * np.cos(over * math.tau * 3)
        t = crown * (0.35 + 0.65 * dive)
        tone = 0.05 * (_h(cx, cy, 3) - 0.5)
        val = np.where(odd, 0.50, 0.46) + np.where(odd, 0.49, 0.44) * t + reed * dive + tone
        return _out(np.clip(val, 0, 1), 1 - 0.12 * _step(0.86, 1.0, t))
    if name == "beadboard":  # 6 boards across u, one panel high in v
        f = np.mod(u * 6, 1.0)
        e = np.minimum(f, 1 - f)
        val = 0.90 + 0.05 * (_h(np.floor(u * 6), 4, 7) - 0.5) + 0.03 * (_noise(u * 9, v * 2.2, 14) - 0.5) * 2
        val -= 0.27 * np.exp(-((e / 0.035) ** 2))
        hi = np.exp(-(((e - 0.105) / 0.028) ** 2))
        val += 0.07 * hi
        val *= 1 - 0.16 * (1 - _step(0, 0.20, 1 - v)) - 0.10 * (1 - _step(0, 0.12, v))  # under the board above
        return _out(np.clip(val, 0, 1), 1 - 0.08 * hi)
    return _out(np.full(u.shape, 0.85))


def _rough(name, u, v, rgba):
    """Matte everywhere, never one flat value: nap for cloth, wear for wood."""
    soft = 0.5 * _noise(u * 5, v * 5, 41) + 0.5 * _noise(u * 11, v * 9, 42)
    if name in ("cloth", "gingham", "stripes", "gingham_band"):
        return 0.955 + 0.045 * soft
    base = 0.90 if name in ("wicker", "rope") else 0.86 if name == "beadboard" else 0.83
    return base + 0.05 * soft + 0.10 * (0.9 - rgba[..., 0])


class Sheet(Palette):
    """The furniture sheet behind the Palette interface Prop expects."""

    def __init__(self, game):
        self.cfg = config.load_game(game)
        self.game, self.sheet, self.key = game, SHEET, f"{game}_{SHEET}"
        self.names, self.index = [WOOD, CLOTH], {WOOD: 0, CLOTH: 1}
        self.hex = {WOOD: "#FFFFFF", CLOTH: "#FFFFFF"}
        self.gradient, self.ramps, self.patterns = 0.0, {}, {}
        self.size = PX
        self.tiles = list(REGIONS)
        self.tile_index = {n: i for i, n in enumerate(self.tiles)}
        self.image_path = os.path.join(self.cfg["_dir"], f"palette_{SHEET}.png")
        self.rough_path = os.path.join(self.cfg["_dir"], f"palette_{SHEET}_rough.png")

    def uv(self, idx, t=0.5):
        return (0.0, 0.0)  # every face takes a painted region; Kit.done checks it

    def _tile_rect(self, i):
        return (*REGIONS[self.tiles[i]], GUTTER, GUTTER)

    def content_hash(self):
        src = "".join(inspect.getsource(f) for f in (_h, _noise, _step, _out, _plank, _cushion_shade, _fabric, _gingham, _paint, _rough))
        return hashlib.sha1((src + repr((REGIONS, CREAM, CELLS, GUTTER, PX, KNOT))).encode()).hexdigest()[:12]

    def write_png(self):
        tag = b"lp_hash\x00" + self.content_hash().encode()
        if os.path.exists(self.image_path):
            with open(self.image_path, "rb") as f:
                if tag in f.read(200) and os.path.exists(self.rough_path):
                    return self.image_path
        img, rough = np.ones((PX, PX, 4)), np.ones((PX, PX, 3)) * 0.9
        img[..., :3] = 0.85
        for name, (x0, y0, w, h) in REGIONS.items():
            u, v = np.meshgrid((np.arange(w) + 0.5 - GUTTER) / (w - 2 * GUTTER), (h - GUTTER - 0.5 - np.arange(h)) / (h - 2 * GUTTER))
            u, v = np.clip(u, 0, 1), np.clip(v, 0, 1)
            tile = _paint(name, u, v)
            img[y0:y0 + h, x0:x0 + w] = tile
            rough[y0:y0 + h, x0:x0 + w] = _rough(name, u, v, tile)[..., None]
        half = rough.reshape(PX // 2, 2, PX // 2, 2, 3).mean((1, 3))
        _png(self.rough_path, half, tag)
        _png(self.image_path, img, tag)
        return self.image_path


def _png(path, img, text):
    """Write a float image (0..1, three or four channels) as PNG, tagged with its hash."""
    h, w, c = img.shape
    raw = (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)
    rows = np.concatenate([np.zeros((h, 1), np.uint8), raw.reshape(h, -1)], 1).tobytes()

    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)

    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6 if c == 4 else 2, 0, 0, 0))
                + chunk(b"tEXt", text) + chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b""))


def tint(c):
    """A preset name or #RRGGBB as three sRGB numbers 0..1."""
    h = TINTS.get(c, c).lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def material(sheet, channel, colour):
    """TintMask as Roblox computes it: multiply on sRGB numbers, then decode."""
    rgb = tint(colour)
    name = f"LP_Palette_{sheet.key}_{channel}_" + "".join(f"{round(c * 255):02X}" for c in rgb)
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    path = sheet.write_png()
    img = bpy.data.images.get("furniture_raw") or bpy.data.images.load(path)
    img.name = "furniture_raw"
    img.colorspace_settings.name = "Non-Color"
    img.alpha_mode = "CHANNEL_PACKED"
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.use_backface_culling = True
    N, L = mat.node_tree.nodes, mat.node_tree.links
    bsdf = next(n for n in N if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Specular IOR Level"].default_value = 0.25
    tex = N.new("ShaderNodeTexImage")
    tex.image = img
    r = bpy.data.images.get("furniture_rough") or bpy.data.images.load(sheet.rough_path)
    r.name = "furniture_rough"
    r.colorspace_settings.name = "Non-Color"
    rt = N.new("ShaderNodeTexImage")
    rt.image = r
    L.new(rt.outputs["Color"], bsdf.inputs["Roughness"])
    mix = N.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    sock = {s.identifier: s for s in mix.inputs}
    sock["A_Color"].default_value = (1, 1, 1, 1)
    sock["B_Color"].default_value = (*rgb, 1)
    L.new(tex.outputs["Alpha"], sock["Factor_Float"])
    mul = N.new("ShaderNodeVectorMath")
    mul.operation = "MULTIPLY"
    L.new(tex.outputs["Color"], mul.inputs[0])
    L.new(next(o for o in mix.outputs if o.identifier == "Result_Color"), mul.inputs[1])
    sep, com = N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeCombineXYZ")
    L.new(mul.outputs[0], sep.inputs[0])
    for i in range(3):  # the exact sRGB curve above 0.04; the sheet has nothing darker after tinting that matters
        a = N.new("ShaderNodeMath")
        a.operation, a.inputs[1].default_value, a.inputs[2].default_value = "MULTIPLY_ADD", 1 / 1.055, 0.055 / 1.055
        b = N.new("ShaderNodeMath")
        b.operation, b.inputs[1].default_value = "POWER", 2.4
        L.new(sep.outputs[i], a.inputs[0])
        L.new(a.outputs[0], b.inputs[0])
        L.new(b.outputs[0], com.inputs[i])
    L.new(com.outputs[0], bsdf.inputs["Base Color"])
    return mat


# ---- outlines -----------------------------------------------------------


def rounded(a, b, n=20, e=5.0):
    """n points round a rounded rectangle of half-sizes a, b."""
    out = []
    for i in range(n):
        t = math.tau * (i + 0.5) / n
        c, s = math.cos(t), math.sin(t)
        out.append((a * math.copysign(abs(c) ** (2 / e), c), b * math.copysign(abs(s) ** (2 / e), s)))
    return out


def heart(w, cx, cz, n=12):
    """Heart outline of width w centred on (cx, cz), point down."""
    pts = []
    for i in range(n):
        t = math.tau * i / n
        x = 16 * math.sin(t) ** 3
        z = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((cx + x / 32 * w, cz + (z + 2) / 32 * w))
    return pts


# ---- the kit --------------------------------------------------------------


class Kit:
    def __init__(self, p, category, primary="honey", accent="sage"):
        self.p, self.tints = p, {"Primary": primary, "Accent": accent}
        p.category = category
        p.palette = Sheet(p.game)
        p.style["sharp_angle"] = 62  # 45-degree bevels shade round, real corners stay crisp
        p.keep_origin = True
        self.sheet = p.palette
        self.n = 0
        self.meta = {}
        self._finish = p.finish
        p.finish = self._done

    # ---- paint

    def _uv(self, faces, tile, fn):
        p = self.p
        t = self.sheet.tile(tile) + 1
        for f in faces:
            f[p.tile_layer] = t
            for loop in f.loops:
                u, v = fn(f, loop.vert)
                loop[p.tu], loop[p.tv] = u, v

    def shade(self, faces, tile, fn, across=None, relief=0.0):
        """Paint faces from a shade strip: fn(co, normal) -> 0 dark .. 1 light.
        relief lifts rounded edges and sinks creases by the form's own curve,
        so highlights follow the shape and not a light direction."""
        self.p.bm.normal_update()
        across = across or (lambda co: 0.5)
        bend = {}
        if relief:
            for v in {v for f in faces for v in f.verts}:
                e = [(w.other_vert(v).co - v.co) for w in v.link_edges]
                c = -sum(d.normalized().dot(v.normal) for d in e) / len(e)  # above 0 where convex
                bend[v] = max(-1.0, min(1.0, 2.2 * (c - 0.12)))
        self._uv(faces, tile, lambda f, v: (min(1.0, max(0.0, fn(v.co, v.normal) + relief * bend.get(v, 0.0))), across(v.co)))

    def grain(self, faces, along, across, width, row=0, start=0.0):
        """Lay a painted plank flat on faces: along(co) in studs, across(co) in studs from its middle."""
        self._uv(faces, "wide" if width > WIDE else f"board{row % 2}", lambda f, v: ((start + along(v.co)) / BOARD_STUDS % 1.0001, 0.5 + across(v.co) / width))

    # ---- wood

    def beam(self, stations, side, up, bevel=0.05, housed=False, row=None, square=False, end=0.8):
        """A timber along a path. stations: (centre, half width, half height)
        from one end to the other; side and up are the section's directions
        (vectors, or fn(i)). Bevelled all round, ends included; curved rails,
        raked posts, shaped seats and arched crests are all beams. housed
        paints soft shade at both ends, where it meets other parts."""
        p = self.p
        row = self.n if row is None else row
        self.n += 1
        side_of = side if callable(side) else lambda i: side
        up_of = up if callable(up) else lambda i: up
        c0, c1 = Vector(stations[0][0]), Vector(stations[-1][0])
        st = [(Vector(c), a, b) for c, a, b in stations]
        if bevel:
            d0, d1 = (st[1][0] - c0).normalized(), (st[-2][0] - c1).normalized()
            k0, k1 = min(bevel, (st[1][0] - c0).length * 0.45), min(bevel, (st[-2][0] - c1).length * 0.45)

            def at(s0, s1, k):
                f = k / (s1[0] - s0[0]).length
                return tuple(q0 + (q1 - q0) * f for q0, q1 in zip(s0, s1))

            head, tail = at(st[0], st[1], k0), at(st[-1], st[-2], k1)
            st = [(c0, st[0][1] - k0, st[0][2] - k0), head] + st[1:-1] + [tail, (c1, st[-1][1] - k1, st[-1][2] - k1)]
        idx = [0] + [0] + list(range(1, len(stations) - 1)) + [len(stations) - 1] * 2 if bevel else list(range(len(stations)))
        rings, s, dist = [], 0.0, []
        for j, (c, a, b) in enumerate(st):
            sv, uv = Vector(side_of(idx[j])).normalized(), Vector(up_of(idx[j])).normalized()
            if square or not bevel:
                q = [(-a, -b), (a, -b), (a, b), (-a, b)]
            else:
                k = min(bevel, a * 0.6, b * 0.6)
                q = [(-a + k, -b), (a - k, -b), (a, -b + k), (a, b - k), (a - k, b), (-a + k, b), (-a, b - k), (-a, -b + k)]
            rings.append([tuple(c + sv * x + uv * y) for x, y in q])
            s += (c - st[j - 1][0]).length if j else 0.0
            dist.append(s)
        p.loft(rings, color=WOOD).smooth()
        n = len(rings[0])
        L = dist[-1]
        wide = [max((Vector(r[(i + 1) % n]) - Vector(r[i])).length for r in rings) for i in range(n)]
        start = (row * 1.37) % max(0.01, BOARD_STUDS - L) if L < BOARD_STUDS else 0.0
        g = p.grid
        sides, caps = [], []
        for f in p.last:
            (caps if len({g[v][2] for v in f.verts}) == 1 else sides).append(f)

        def strip(f, v):
            js = [g[w][2] for w in f.verts]
            is_ = sorted({g[w][3] for w in f.verts})
            i = is_[0] if is_ != [0, n - 1] else n - 1
            top = 0.0 if g[v][3] == i else 1.0
            u = dist[g[v][2]] / L if housed and wide[i] <= WIDE else (start + dist[g[v][2]]) / BOARD_STUDS
            bevelled = n == 8 and i % 2 == 1
            tip = bevel and (max(js) <= 1 or min(js) >= len(rings) - 2)
            if bevelled or tip:
                return u, 0.985 + 0.012 * top
            win = min(1.0, wide[i] / 0.55)
            mid = 0.5 if win >= 1 else 0.32 + 0.36 * ((row * 0.37 + i * 0.13) % 1.0)
            return u, mid + ((top if row % 2 else 1 - top) - 0.5) * win * 0.94

        for f in sides:
            i = sorted({g[w][3] for w in f.verts})
            i = i[0] if i != [0, n - 1] else n - 1
            if housed and wide[i] > 0.5 and f.calc_center_median().z < c0.z and abs(f.normal.z) > 0.9:
                self.shade([f], "wood", lambda co, nn: 0.40, lambda co: 0.5 + 0.2 * co.y)  # the underside of a shelf
                continue
            plank = row % 3 if wide[i] >= SMALL else row % 2
            self._uv([f], "wide" if wide[i] > WIDE else "rail" if housed else f"board{plank}", strip)
        if caps:
            for f in caps:
                sv, uv = Vector(side_of(0)).normalized(), Vector(up_of(0)).normalized()
                c = f.calc_center_median()
                self._uv([f], "endgrain", lambda f, v: (0.74 + (v.co - c).dot(sv) / 1.6, 0.70 + (v.co - c).dot(uv) / 1.6))
        return p

    def board(self, size, at=(0, 0, 0), bevel=0.05, housed=False, row=None, yaw=0.0):
        """A straight timber standing on `at` like Prop.box; grain runs along its longest side."""
        x, y, z = size
        c = Vector(at) + Vector((0, 0, z / 2))
        k = max(range(3), key=lambda i: size[i])
        ax = [Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))]
        side, up = {0: (ax[1], ax[2]), 1: (ax[0], ax[2]), 2: (ax[0], ax[1])}[k]
        half = {0: (y / 2, z / 2), 1: (x / 2, z / 2), 2: (x / 2, y / 2)}[k]
        self.beam([(c - ax[k] * size[k] / 2, *half), (c + ax[k] * size[k] / 2, *half)], side, up, bevel, housed, row)
        if yaw:
            self.p.rotate((0, 0, yaw), center=at)
        return self.p

    def turned(self, profile, at, sides=9, rot=(0, 0, 0), phase=0.0):
        """Lathe-turned wood. profile: (radius, z, shade 0..1), bottom to top."""
        p = self.p
        p.lathe([(r, z) for r, z, _ in profile], sides=sides, at=at, rot=rot, phase=phase, color=WOOD).smooth()
        t = self.sheet.tile("wood") + 1
        for f in p.last:
            f[p.tile_layer] = t
            i = {p.grid[v][3] for v in f.verts}
            wrap = max(i) - min(i) > 1 and len(f.verts) <= 4
            for loop in f.loops:
                _, _, j, k = p.grid[loop.vert]
                loop[p.tu] = profile[j][2]
                loop[p.tv] = ((sides if wrap and k == 0 else k) * 2 / sides) % 1.0001
            vs = [l[p.tv] for l in f.loops]
            if max(vs) - min(vs) > 0.5 and len(f.verts) <= 4:
                for loop in f.loops:
                    if loop[p.tv] < 0.5:
                        loop[p.tv] = 1.0
        return p

    def cutout(self, outline, depth, holes=(), at=(0, 0, 0), rot=(0, 0, 0), bevel=0.035, row=0, upright=True, flip=0.0):
        """A sawn board (splat, side panel): outline and holes in the XZ plane,
        extruded along Y. The outline is bevelled front and back; the cut of a
        hole stays crisp and is painted dark, which is what makes it read."""
        p = self.p
        bm = p.bm
        area = sum(x0 * z1 - x1 * z0 for (x0, z0), (x1, z1) in zip(outline, outline[1:] + outline[:1]))
        pts = list(outline) if area > 0 else list(reversed(outline))
        m = len(pts)
        inner = []
        for i in range(m):  # mitred inset
            a, b, c = Vector((*pts[i - 1], 0)), Vector((*pts[i], 0)), Vector((*pts[(i + 1) % m], 0))
            n0, n1 = (Vector((-(q - r).y, (q - r).x, 0)).normalized() for q, r in ((b, a), (c, b)))
            v = (n0 + n1).normalized()
            k = b + v * bevel / max(0.45, v.dot(n0))
            inner.append((k.x, k.y))
        h = depth / 2
        ring = lambda q, y: [bm.verts.new((x, y, z)) for x, z in q]
        R = [ring(inner, -h), ring(pts, -h + bevel), ring(pts, h - bevel), ring(inner, h)]
        edge, hole, flat, verts = [], [], [], [v for r in R for v in r]
        for lo, hi in zip(R, R[1:]):
            for i in range(m):
                edge.append(bm.faces.new((lo[i], lo[(i + 1) % m], hi[(i + 1) % m], hi[i])))
        rims = [[R[0]], [R[3]]]
        for hp in holes:
            F, B = ring(hp, -h), ring(hp, h)
            verts += F + B
            for i in range(len(hp)):
                hole.append(bm.faces.new((F[i], F[(i + 1) % len(hp)], B[(i + 1) % len(hp)], B[i])))
            rims[0].append(F)
            rims[1].append(B)
        for loops in rims:
            es = [bm.edges.get((q[i], q[(i + 1) % len(q)])) for q in loops for i in range(len(q))]
            res = bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=es)
            flat += [g for g in res["geom"] if isinstance(g, bmesh.types.BMFace)]
        bmesh.ops.recalc_face_normals(bm, faces=edge + hole + flat)
        bm.normal_update()
        p._piece(verts, WOOD)
        p.smooth()
        xs, zs = [x for x, _ in pts], [z for _, z in pts]
        cx, cz, w, hh = (min(xs) + max(xs)) / 2, (min(zs) + max(zs)) / 2, max(xs) - min(xs), max(zs) - min(zs)
        if upright:
            self.grain(flat, lambda co: flip + co.z - min(zs), lambda co: co.x - cx, w * 1.1, row)
        else:
            self.grain(flat, lambda co: flip + co.x - min(xs), lambda co: co.z - cz, hh * 1.1, row)
        self.shade(edge, "wood", lambda co, n: 0.88 if abs(abs(co.y) - h) < 1e-4 else 0.94, lambda co: 0.24)
        self.shade(hole, "wood", lambda co, n: 0.12, lambda co: 0.24)
        if any(rot):
            p.rotate(rot)
        return p.move(at)

    # ---- cloth

    def stuffed(self, rings, tile=None, paint=None, span=None, relief=0.22):
        """A stuffed volume: closed rings from the back (or bottom) seam to the
        crown. tile lays a patterned cushion tile over it: flat across the top,
        then straight down over the edge, so stripes and checks don't bend.
        Otherwise plain cloth, paint(co, normal) -> shade 0..1."""
        p = self.p
        p.loft(rings, color=CLOTH).smooth()
        if tile is None:
            self.shade(p.last, "cloth", paint or (lambda co, n: 0.72 + 0.12 * n.z),
                       lambda co: 0.5 + 0.48 * math.sin(co.x * 1.7 + 0.6) * math.cos(co.z * 1.5 + co.y * 1.1), relief)
            return p
        R = [[Vector(q) for q in r] for r in rings]
        n = max(len(r) for r in R)
        size = [max((q - r[0]).length for q in r) if len(r) > 1 else 0 for r in R]
        big = size.index(max(size))
        ring = R[big]
        mid = sum(ring, Vector()) / n
        lo, hi = min(ring, key=lambda q: q.x), max(ring, key=lambda q: q.x)
        ex = Vector((hi.x - lo.x, 0, 0)).normalized()
        up = (ring[0] - mid).cross(ring[n // 4] - mid).normalized()
        ey = up.cross(ex).normalized()
        out = []  # outward direction of each rib: square to the nearest side
        for i in range(n):
            t = (ring[(i + 1) % n] - ring[i - 1]).normalized()
            d = t.cross(up)
            d = d if d.dot(ring[i] - mid) > 0 else -d
            out.append((d.dot(ex), d.dot(ey)))
        S = span or CELLS * CHECK
        g = p.grid
        flat = [((q - mid).dot(ex), (q - mid).dot(ey)) for q in ring]
        down = {}
        for i in range(n):
            s = 0.0
            for j in range(big, -1, -1):
                s += (R[j][i if len(R[j]) > 1 else 0] - R[j + 1][i]).length if j < big else 0.0
                down[(j, i)] = s

        def lay(f, v):
            _, _, j, i = g[v]
            if j > big:
                q = R[j][i if len(R[j]) > 1 else 0] - mid
                grow = 1.0 + 0.06 * (len(R) - 1 - j) / (len(R) - 1 - big)
                x, y = q.dot(ex) * grow, q.dot(ey) * grow
            else:
                x, y = flat[i][0] * 1.06 + out[i][0] * down[(j, i)], flat[i][1] * 1.06 + out[i][1] * down[(j, i)]
            return 0.5 + x / S, 0.5 + y / S

        self._uv(p.last, tile, lay)
        return p

    def cushion(self, a, b, h, at, tile=None, n=20, e=5.0, dome=0.14, tuft=0.0, paint=None, span=None, sag=0.0):
        """A seat cushion of half-sizes a, b and height h on `at`: flattened
        where it rests, fullest below the middle, softly domed."""
        x, y, z = at
        prof = [(0.90, 0.0), (0.985, 0.16), (1.0, 0.42), (0.965, 0.72), (0.86, 0.93), (0.55, 1.0 + dome * 0.75)]
        rings = [[(x + px, y + py, z + h * t) for px, py in rounded(a * s, b * s, n, e - 1.6 * (1 - s) * 2)] for s, t in prof]
        rings.append([(x, y, z + h * (1.0 + dome) - tuft)])
        return self.stuffed(rings, tile, paint, span)

    # ---- finish

    def attach(self, name, at):
        self.p.attach(name, at)

    def done(self, footprint, collision, wall=False, surfaces=()):
        """footprint: (x, y) studs on the building grid. collision: boxes
        (centre, size) in the asset's own coordinates. surfaces: where a player may
        put things, (name, centre, (width, depth), free height or None if open)."""
        self.meta = {"footprint": list(footprint), "wall": wall, "collision": [[list(c), list(s)] for c, s in collision],
                     "surfaces": [[n, list(c), list(s), h] for n, c, s, h in surfaces]}

    def _done(self, recipe=None, seed=None, params=None):
        p = self.p
        bare = sum(1 for f in p.bm.faces if f[p.tile_layer] == 0)
        report = self._finish(recipe=recipe, seed=seed, params=params)
        obj = bpy.data.objects[report["name"]]
        soften(obj)
        used = [0] * len(obj.data.polygons)
        obj.data.attributes["lp_color"].data.foreach_get("value", used)
        have = [i for i in range(len(CHANNELS)) if i in used]
        obj.data.materials.clear()
        for i in have:
            obj.data.materials.append(material(self.sheet, CHANNELS[i], self.tints[CHANNELS[i]]))
        obj.data.polygons.foreach_set("material_index", [have.index(i) for i in used])
        obj["lp_furniture"] = json.dumps(self.meta)
        obj["lp_channels"] = [CHANNELS[i] for i in have]
        obj["lp_tints"] = {CHANNELS[i]: self.tints[CHANNELS[i]] for i in have}
        report["channels"] = [CHANNELS[i] for i in have]
        report["footprint"] = self.meta.get("footprint")
        if bare:
            report["problems"].append(f"{bare} faces without paint")
        fx, fy = self.meta.get("footprint", (99, 99))
        box = [Vector(c) for c in obj.bound_box]
        over = max(max(abs(c.x) for c in box) - fx / 2, max(abs(c.y) for c in box) - fy / 2)
        if over > 0.005:
            report["problems"].append(f"reaches {over:.2f} studs past its {fx} x {fy} footprint: x {min(c.x for c in box):.2f}..{max(c.x for c in box):.2f}, y {min(c.y for c in box):.2f}..{max(c.y for c in box):.2f}")
        report["ok"] = not report["problems"]
        return report


def soften(obj):
    """Face-area weighted normals: big faces stay flat, their bevels shade round."""
    m = obj.modifiers.new("Weighted", "WEIGHTED_NORMAL")
    m.keep_sharp, m.weight = True, 50
    bpy.context.view_layer.update()
    new = bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    old, name = obj.data, obj.data.name
    obj.modifiers.clear()
    obj.data = new
    bpy.data.meshes.remove(old)
    new.name = name


def split(obj):
    """The channel meshes of a finished asset as separate objects, same origin."""
    out = []
    for i, ch in enumerate(obj["lp_channels"]):
        o = obj.copy()
        o.data = obj.data.copy()
        bpy.context.scene.collection.objects.link(o)
        keep = [n.vector.copy() for n in o.data.corner_normals]
        bm = bmesh.new()
        bm.from_mesh(o.data)
        nl = bm.loops.layers.float_vector.new("keep_normal")
        bm.faces.ensure_lookup_table()
        k = 0
        for f in bm.faces:
            for loop in f.loops:
                loop[nl] = keep[k]
                k += 1
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index != i], context="FACES")
        bm.to_mesh(o.data)
        bm.free()
        normals = [Vector(d.vector) for d in o.data.attributes["keep_normal"].data]
        o.data.attributes.remove(o.data.attributes["keep_normal"])
        o.data.normals_split_custom_set(normals)
        mat = obj.data.materials[i]
        o.data.materials.clear()
        o.data.materials.append(mat)
        o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))
        o.name = o.data.name = f"{ch}__{obj.name}"
        out.append((ch, o))
    return out
