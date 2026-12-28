"""Decorative calf: a barrel of a body on four short padded legs, a big head with
a broad muzzle, ears straight out to the sides, two tiny horn buds and a tail
with a tuft. Brown patches, rosy muzzle, nostrils and hooves are painted.
Static: no rig, no clips. Modelled in units of about its length.
"""
from mathutils import Vector

from lowpoly import plush, pod, sewn, velvet
from recipes._padded_wing import cloths

SHEET = "decor"


def build(lp, p, seed, length=1.42, skin="calfskin", patch="toffee", nose="blossom", horn="butter"):
    plush.begin(p, "plush_decor")
    cloths(p, calfskin=["#C3AFA6", "#DDCDC2", "#F2E8DC", "#FCF6EB", "#FFFDF7"], toffee=["#80574A", "#9E7260", "#BC9079", "#D3AE97", "#E8CDB9"])
    head = Vector((0, -0.25, 0.6))

    def form(q):
        f = sewn.egg(q, (0, 0.13, 0.36), (0.255, 0.36, 0.235))
        skull = sewn.blend(sewn.egg(q, head, (0.225, 0.2, 0.215)), sewn.egg(q, head + Vector((0, -0.15, -0.09)), (0.17, 0.12, 0.112)), 0.045)
        return sewn.blend(f, skull, 0.07)

    b = pod.Pod(form, centre=(0, -0.02, 0.44), pole=(0, -0.2, 1), sides=28, rings=(0, 14, 27, 38, 48, 56, 63, 70, 77, 85, 94, 103, 112, 123, 136, 150, 165, 180))
    for s in (-1, 1):
        for x, y, z in ((0.135, -0.09, 0.2), (0.14, 0.31, 0.2)):
            leg = pod.pad([(s * x, y, z), (s * (x + 0.012), y - 0.004, 0.11), (s * (x + 0.015), y - 0.008, 0.045)], [(0.088, 0.088), (0.084, 0.088), (0.088, 0.094)], rows=3, cap=0.5, dome=(48,))
            b.grow("leg", at=(s * x, y, z), cells=(2, 3), side=(1, 0, 0), seat=(0.088, 0.09), collar=1.15, **leg)
        ear = pod.pad([(s * 0.195, -0.22, 0.66), (s * 0.285, -0.225, 0.67), (s * 0.385, -0.24, 0.63)], [(0.045, 0.034), (0.078, 0.04), (0.05, 0.032)], rows=3, cap=0.95, dome=(48,))
        b.grow("ear", at=(s * 0.195, -0.22, 0.66), cells=(2, 2), side=(0, -0.4, 1), seat=(0.052, 0.038), collar=1.2, **ear)
        bud = pod.pad([(s * 0.1, -0.23, 0.79), (s * 0.115, -0.23, 0.83), (s * 0.12, -0.232, 0.862)], [0.038, 0.037, 0.031], rows=2, cap=0.9, dome=(45,))
        b.grow("horn", at=(s * 0.1, -0.23, 0.79), cells=(2, 2), side=(1, 0, 0), seat=(0.038, 0.038), collar=1.2, **bud)
    tail = pod.pad([(0, 0.475, 0.42), (0, 0.535, 0.405), (0.015, 0.565, 0.33), (0.025, 0.565, 0.255), (0.03, 0.56, 0.2)], [0.036, 0.032, 0.029, 0.052, 0.046], rows=7, cap=1.1, dome=(48,))
    b.grow("tail", at=(0, 0.47, 0.42), cells=(2, 2), side=(1, 0, 0), seat=(0.036, 0.036), collar=1.4, **tail)

    parts = b.sew(p)
    face = pod.Face(p, head)
    for s in (-1, 1):
        face.eye(s * 0.13, 0.035, 0.029)
    face.line([(-0.05, -0.135), (-0.026, -0.152), (0, -0.158), (0.026, -0.152), (0.05, -0.135)], 0.0068, sides=4, steps=2, lift=0.4)

    np = velvet.np
    look = velvet.Look(p, parts)
    look.cloth(["body", "leg", "tail"], skin, low=0.24, span=0.46)
    look.cloth("ear", patch, low=0.3, span=0.42)

    def spot(c, r, wobble):
        def where(q):
            d = q.p - np.array(c)
            a = np.arctan2(d[:, 2], d[:, 1] + d[:, 0])
            return r * (1 + 0.13 * np.sin(2 * a + wobble) + 0.08 * np.sin(3 * a + 2 * wobble)) - np.linalg.norm(d, axis=1)
        return where

    for c, r, w in (((0.15, -0.36, 0.69), 0.135, 0.4), ((0.23, 0.2, 0.46), 0.165, 1.0), ((-0.2, 0.33, 0.47), 0.17, 2.2), ((-0.24, 0.0, 0.36), 0.115, 0.2), ((0.1, 0.45, 0.3), 0.1, 3.0)):
        look.cloth("body", patch, spot(c, r, w), low=0.3, span=0.42, edge=0.006)
    look.cloth("body", nose, low=0.42, span=0.4, edge=0.006, where=lambda q: np.where(q.y < -0.3, 0.13 * (1 - np.sqrt((q.x / 0.17) ** 2 + ((q.z - 0.5) / 0.108) ** 2)), -1.0))
    look.cloth("body", "rose", low=0.05, span=0.3, where=lambda q: np.where(q.y < -0.4, 0.018 * (1 - np.hypot((np.abs(q.x) - 0.068) / 0.018, (q.z - 0.54) / 0.014)), -1.0))
    look.cloth("leg", patch, low=0.22, span=0.4, where=lambda q: 0.075 - q.z)
    look.cloth("tail", patch, low=0.3, span=0.4, where=lambda q: 0.29 - q.z)
    look.cloth("horn", horn, low=0.36, span=0.4)
    for s in (-1, 1):
        look.cloth("ear", nose, low=0.42, span=0.32, where=lambda q, s=s: np.where(q.n[:, 1] < -0.1, 0.03 * (1 - np.hypot((q.x - s * 0.315) / 0.075, (q.z - 0.652) / 0.036)), -1.0))
        look.blush((s * 0.195, -0.35, 0.55), 0.07, "#F0A3A0", 0.6)
    look.glow(head + Vector((0, 0, 0.2)), (0.2, 0.2, 0.1), 0.05)
    p.scale(length, piece="all")
    plush.stand(p)
