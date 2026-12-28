"""Decorative midnight moth: a plump body propped up on its rounded abdomen, a
fluffy collar of soft pads, four broad padded wings spread open, thick feathered
antennae and three pairs of tiny legs. Moons, stars, wing borders and the bands
of the abdomen are painted. Static: no rig, no clips.
"""
import math

from mathutils import Vector

from lowpoly import plush, pod, sewn, velvet
from recipes._padded_wing import along, cloths, outward, wing

SHEET = "decor"


def build(lp, p, seed, length=1.5, skin="midnight", dark="deepnight", fluff="vanilla", moon="butter"):
    plush.begin(p, "plush_decor")
    cloths(p, midnight=["#565290", "#726EAE", "#918EC6", "#B2B0DD", "#D7D6F1"], deepnight=["#38366C", "#4B4A87", "#6361A2", "#8280BC", "#AAA8D8"])
    head = Vector((0, -0.07, 0.6))
    LOBES, NECK = 7, 0.43

    def form(q):
        a = math.atan2(q.x, -q.y - 0.01)
        f = sewn.egg(q, (0, 0.03, 0.19), (0.19, 0.19, 0.26))
        d = Vector((q.x, q.y + 0.01, 0))
        ring = math.hypot(d.length - 0.13, q.z - NECK) - (0.068 + 0.045 * abs(math.cos(LOBES * a / 2)))
        f = sewn.blend(f, ring, 0.03)
        f = sewn.blend(f, sewn.egg(q, head, (0.225, 0.195, 0.185)), 0.03)
        return pod.rest(f, q.z, k=0.06)

    b = pod.Pod(form, centre=(0, 0, 0.43), pole=(0, -0.1, 1), sides=28, rings=(0, 17, 34, 50, 64, 75, 86, 98, 109, 121, 134, 147, 162, 180))
    for s in (-1, 1):
        def at(x, z):
            return Vector((s * x, 0.06, z))
        top = along([at(0.21, 0.5), at(0.3, 0.68), at(0.45, 0.84), at(0.585, 0.865), at(0.675, 0.775)], 10)
        low = along([at(0.21, 0.4), at(0.33, 0.4), at(0.47, 0.42), at(0.6, 0.49), at(0.69, 0.65)], 10)
        wing(b, "wing", at=(s * 0.18, 0.05, 0.45), cells=(2, 2), seat=(0.055, 0.05), upper=top, lower=low, normal=(0, 1, 0), tip=at(0.703, 0.715), thick=lambda t: (0.034 + 0.022 * math.sin(math.pi * t)) * (1 - 0.6 * t ** 5))
        top = along([at(0.18, 0.33), at(0.29, 0.37), at(0.41, 0.355), at(0.5, 0.265)], 7)
        low = along([at(0.18, 0.21), at(0.24, 0.12), at(0.35, 0.075), at(0.48, 0.15)], 7)
        wing(b, "hind", at=(s * 0.165, 0.05, 0.27), cells=(2, 2), seat=(0.05, 0.045), upper=top, lower=low, normal=(0, 1, 0), tip=at(0.508, 0.205), thick=lambda t: (0.034 + 0.02 * math.sin(math.pi * t)) * (1 - 0.6 * t ** 5))
        spine = along([(s * 0.085, -0.08, 0.765), (s * 0.12, -0.095, 0.87), (s * 0.21, -0.12, 0.95), (s * 0.33, -0.15, 0.96)], 9)
        outer, inner = [], []
        for i, half in enumerate((0.028, 0.034, 0.06, 0.048, 0.07, 0.054, 0.068, 0.05, 0.036)):  # soft barbs of the feather
            d = spine[min(i + 1, 8)] - spine[max(i - 1, 0)]
            n = Vector((d.z, 0, -d.x)).normalized() * s * half
            outer.append(spine[i] + n)
            inner.append(spine[i] - n)
        wing(b, "antenna", at=(s * 0.08, -0.08, 0.745), cells=(2, 2), seat=(0.034, 0.034), upper=outer, lower=inner, normal=(0, 1, 0), tip=spine[-1] + (spine[-1] - spine[-2]) * 0.7, thick=lambda t: 0.032 - 0.006 * t)
        for x, z, dx, dz in ((0.12, 0.33, 0.03, -0.012), (0.135, 0.215, 0.035, -0.012), (0.1, 0.07, 0.025, -0.008)):
            y = -0.13
            leg = pod.pad([(s * x, y, z), (s * (x + dx * 0.6), y - 0.05, z + dz), (s * (x + dx), y - 0.075, z + dz * 1.5)], [0.034, 0.036, 0.034], rows=2, cap=0.8, dome=(45,))
            b.grow("leg", at=(s * x, y, z), cells=(1, 2), side=(1, 0, 0), seat=(0.034, 0.034), collar=1.25, **leg)

    parts = b.sew(p)
    face = pod.Face(p, head)
    for s in (-1, 1):
        face.eye(s * 0.11, 0.0, 0.03)
    face.line([(-0.036, -0.05), (-0.02, -0.063), (0, -0.068), (0.02, -0.063), (0.036, -0.05)], 0.0065, sides=4, steps=2, lift=0.4)

    np = velvet.np
    look = outward(velvet.Look(p, parts))
    look.cloth(["body", "wing", "hind"], skin, low=0.28, span=0.44)
    look.cloth("body", dark, low=0.5, span=0.42, edge=0.006, where=lambda q: np.where(q.z < 0.36, 0.022 - np.abs(((q.z - 0.02 * np.cos(np.arctan2(q.x, -q.y))) % 0.1) - 0.05), -1.0))
    look.cloth("body", fluff, low=0.3, span=0.46, edge=0.006, where=lambda q: 0.066 + 0.026 * np.abs(np.cos(LOBES * np.arctan2(q.x, -q.y - 0.01) / 2)) - np.abs(q.z - NECK) - 0.35 * np.maximum(0, 0.12 - np.hypot(q.x, q.y)))
    look.cloth("leg", dark, low=0.32, span=0.42)
    look.cloth("antenna", fluff, low=0.52, span=0.4)

    def star(on, x, z, r, turn=0.2):
        def where(q):
            u, v = np.abs(q.x) - x, q.z - z
            return r * (0.7 + 0.3 * np.cos(5 * (np.arctan2(u, v) + turn))) - np.hypot(u, v)
        look.cloth(on, moon, where, low=0.42, span=0.4)

    def border(cx, cz, rx, rz, w):  # a darker hem that follows the wing's outer edge
        return lambda q: np.hypot((np.abs(q.x) - cx) / rx, (q.z - cz) / rz) * w - w
    look.cloth("wing", dark, border(0.4, 0.58, 0.25, 0.235, 0.24), low=0.34, span=0.42, edge=0.008)
    look.cloth("hind", dark, border(0.3, 0.24, 0.165, 0.115, 0.14), low=0.34, span=0.42, edge=0.008)
    look.cloth("wing", moon, lambda q: np.minimum(0.088 - np.hypot(np.abs(q.x) - 0.47, q.z - 0.63), np.hypot(np.abs(q.x) - 0.505, q.z - 0.655) - 0.07), low=0.4, span=0.42)
    star("wing", 0.515, 0.665, 0.03)
    star("wing", 0.33, 0.53, 0.026, 0.5)
    star("wing", 0.6, 0.79, 0.02)
    star("hind", 0.35, 0.24, 0.045, 0.1)
    star("hind", 0.44, 0.165, 0.02)
    for s in (-1, 1):
        look.blush((s * 0.165, -0.23, 0.555), 0.07, "#EFA0B8", 0.6)
    look.glow(head + Vector((0, 0, 0.18)), (0.2, 0.18, 0.1), 0.07)
    p.scale(length, piece="all")
    plush.stand(p)
