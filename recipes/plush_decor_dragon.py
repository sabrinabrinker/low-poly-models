"""Decorative cloud dragon: a round-bellied dragon lying on its tummy, head up,
with a short rounded snout, two small horns, padded wings with scalloped edges like a
cloud, three rounded crest pads from neck to back and a tail that curls
 round its side and ends in a puff. Clouds, belly and pastel accents are
painted. Static: no rig, no clips. Modelled in units of about its length.
"""
import math

from mathutils import Vector

from lowpoly import plush, pod, sewn, velvet
from recipes._padded_wing import along, cloths, outward, scallops, wing

SHEET = "decor"


def build(lp, p, seed, length=1.42, skin="cloudwhite", sky="sky", light="peach", horn="butter"):
    plush.begin(p, "plush_decor")
    cloths(p, cloudwhite=["#B9AFC0", "#D8CFD6", "#F0E8E4", "#FBF6EE", "#FFFDF8"], sky=["#7F9DC6", "#9DB9DC", "#BCD4EC", "#D6E7F5", "#ECF6FB"], peach=["#D3A3A0", "#E8C0B8", "#F8DACF", "#FDEAE0", "#FFF6EF"])
    head = Vector((0, -0.22, 0.51))

    def form(q):
        f = sewn.egg(q, (0, 0.15, 0.24), (0.27, 0.35, 0.26))
        f = sewn.blend(f, sewn.egg(q, (0, -0.1, 0.24), (0.225, 0.24, 0.22)), 0.06)
        skull = sewn.blend(sewn.egg(q, head, (0.245, 0.215, 0.205)), sewn.egg(q, head + Vector((0, -0.165, -0.06)), (0.165, 0.125, 0.105)), 0.05)
        f = sewn.blend(f, skull, 0.06)
        return pod.rest(f, q.z, k=0.06)

    b = pod.Pod(form, centre=(0, 0.0, 0.35), pole=(0, -0.55, 1), sides=28, rings=(0, 14, 27, 37, 45, 53, 61, 70, 81, 93, 105, 116, 127, 138, 152, 180))
    for s in (-1, 1):
        def at(x, z):  # swept back a little
            return Vector((s * x, 0.13 + 0.35 * (x - 0.2), z))
        low = scallops([at(0.2, 0.42), at(0.36, 0.43), at(0.49, 0.52), at(0.57, 0.66)], 0.42, 3, at(0.3, 0.65), (0, 1, 0))
        top = along([at(0.2, 0.53), at(0.28, 0.69), at(0.4, 0.81), at(0.52, 0.81), at(0.59, 0.73)], len(low))
        wing(b, "wing", at=(s * 0.185, 0.15, 0.42), cells=(2, 2), seat=(0.06, 0.05), upper=top, lower=low, normal=(-0.35 * s, 1, 0), tip=at(0.598, 0.69),
             thick=lambda t: (0.032 + 0.022 * abs(math.sin(3 * math.pi * t))) * (1 - 0.3 * t))
        bone = pod.pad([(s * 0.135, -0.15, 0.675), (s * 0.165, -0.13, 0.735), (s * 0.175, -0.075, 0.785)], [0.048, 0.043, 0.03], rows=2, cap=0.9, dome=(45,))
        b.grow("horn", at=(s * 0.135, -0.15, 0.68), cells=(2, 2), side=(1, 0, 0), seat=(0.048, 0.048), collar=1.2, **bone)
        for x, y, dx, dy, wide in ((0.14, -0.27, 0.02, -0.1, 2), (0.215, 0.2, 0.1, -0.04, 3)):
            d, root = Vector((s * dx, dy, -0.014)), Vector((s * x, y, 0.09))
            foot = pod.pad([root, root + d * 0.6, root + d], [(0.066, 0.058), (0.074, 0.062), (0.07, 0.058)], rows=2, cap=0.65, dome=(45,))
            b.grow("feet", at=root, cells=(2, wide), side=(-dy, dx * s, 0), seat=(0.066, 0.056), collar=1.2, **foot)
    for y, z, h, lean in ((-0.03, 0.605, 0.055, 0.045), (0.07, 0.475, 0.07, 0.035), (0.25, 0.49, 0.065, 0.045)):  # crest: three rounded pads
        pad = pod.pad([(0, y, z), (0, y + lean * 0.5, z + h * 0.6), (0, y + lean, z + h)], [(0.058, 0.044), (0.057, 0.044), (0.04, 0.036)], rows=2, cap=0.9, dome=(45,))
        b.grow("crest", at=(0, y, z), cells=(2, 2), side=(0, 1, 0), seat=(0.058, 0.044), collar=1.2, **pad)
    tail = pod.pad([(0.05, 0.46, 0.14), (0.13, 0.565, 0.115), (0.27, 0.59, 0.1), (0.4, 0.5, 0.1), (0.46, 0.37, 0.115), (0.47, 0.29, 0.13)],
                   [0.105, 0.09, 0.072, 0.06, 0.09, 0.08], rows=7, cap=0.95, dome=(48,))
    b.grow("tail", at=(0.05, 0.46, 0.15), cells=(2, 3), side=(0, 0, 1), seat=(0.1, 0.1), collar=1.2, **tail)

    parts = b.sew(p)
    face = pod.Face(p, head)
    for s in (-1, 1):
        face.eye(s * 0.135, 0.02, 0.029)
    face.line([(-0.06, -0.095), (-0.032, -0.114), (0, -0.121), (0.032, -0.114), (0.06, -0.095)], 0.0068, sides=4, steps=2, lift=0.4)

    np = velvet.np
    look = outward(velvet.Look(p, parts))
    look.cloth(["body", "tail", "feet"], skin, low=0.22, span=0.48)
    look.cloth("body", light, low=0.36, span=0.4, where=lambda q: np.where(q.y < -0.1, 0.14 * (1 - np.hypot(q.x / 0.145, (q.z - 0.14) / 0.2)), -1.0))
    look.cloth("crest", sky, low=0.3, span=0.44)
    look.cloth("wing", sky, low=0.3, span=0.44)
    look.cloth("tail", sky, low=0.3, span=0.44, edge=0.01, where=lambda q: np.where(q.x > 0.35, 0.44 - q.y, -1.0))
    look.cloth("horn", horn, low=0.34, span=0.42)

    def cloud(at, size, ramp, turn=0.0):  # a printed cloud
        flat = look._patch(at, turn=turn)

        def where(q):
            u, v, off = flat(q)
            r = np.max([k * size - np.hypot(u - x * size, v - y * size) for x, y, k in ((-0.52, -0.08, 0.34), (-0.12, 0.2, 0.46), (0.36, 0.06, 0.38), (0.68, -0.12, 0.26), (0.05, -0.12, 0.36))], axis=0)
            return np.where(off < size, np.minimum(r, v + 0.36 * size), -1.0)

        look.cloth("body", ramp, where, low=0.36, span=0.42)

    cloud((0, -0.33, 0.2), 0.085, "milk")
    for s in (-1, 1):
        cloud((s * 0.3, 0.12, 0.27), 0.105, sky, 0.05 * s)
        cloud((s * 0.2, 0.36, 0.36), 0.082, "blossom", -0.1 * s)
        look.blush((s * 0.2, -0.37, 0.45), 0.078, "#F19FAE", 0.65)
        look.cloth("body", "rose", low=0.2, span=0.3, where=lambda q, s=s: np.where(q.y < -0.42, 0.011 * (1 - np.hypot((q.x - s * 0.042) / 0.011, (q.z - 0.49) / 0.009)), -1.0), edge=0.003)
    look.glow(head + Vector((0, 0, 0.2)), (0.22, 0.2, 0.1), 0.05)
    p.scale(length, piece="all")
    plush.stand(p)
