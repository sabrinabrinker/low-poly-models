"""Decorative axolotl: a broad, flat-cheeked head lying on the floor with three
rounded gill plumes on either side, a slimmer body behind it and a soft finned
tail that curls to one side. Four small padded paws. The rosy plumes and tail
fin and the blush are painted. Static: no rig, no clips. Modelled in units of
about its length.
"""
from mathutils import Vector

from lowpoly import plush, pod, sewn, velvet

SHEET = "decor"


def build(lp, p, seed, length=1.43, skin="blossom", frill="rose", light="cream"):
    plush.begin(p, "plush_decor")

    def form(q):
        s = 1 if q.x > 0 else -1
        f = sewn.blend(sewn.egg(q, (0, -0.2, 0.25), (0.34, 0.265, 0.245)), sewn.egg(q, (s * 0.17, -0.25, 0.19), (0.17, 0.17, 0.14)), 0.08)  # head, cheeks
        f = sewn.blend(f, sewn.egg(q, (0, 0.17, 0.185), (0.215, 0.33, 0.2)), 0.07)
        return pod.rest(f, q.z, k=0.06)

    b = pod.Pod(form, centre=(0, -0.1, 0.22), pole=(0, -1, 0.08), sides=28, rings=(0, 14, 28, 42, 55, 68, 80, 92, 104, 117, 130, 142, 152, 162))
    tail = pod.pad([(0, 0.44, 0.17), (0.02, 0.53, 0.165), (0.09, 0.62, 0.16), (0.2, 0.655, 0.165), (0.3, 0.63, 0.175)],
                   [(0.115, 0.11), (0.125, 0.085), (0.13, 0.066), (0.108, 0.055), (0.066, 0.044)], rows=5, cap=0.9, dome=(36, 64))
    b.end("tail", side=(0, 0, 1), half=True, **tail)
    for s in (-1, 1):
        for x, z, out, up, long in ((0.2, 0.425, 0.68, 0.72, 0.155), (0.305, 0.31, 1.0, 0.26, 0.17), (0.3, 0.17, 1.0, -0.12, 0.14)):
            root, d = Vector((s * x, -0.1, z)), Vector((s * out, 0.22, up)).normalized()
            plume = pod.pad([root, root + d * long * 0.45 + Vector((0, 0, 0.008)), root + d * long + Vector((0, 0.01, 0.03))], [(0.05, 0.04), (0.086, 0.046), (0.066, 0.036)], rows=3, cap=1.0, dome=(48,))
            b.grow("frill", at=root, cells=(2, 2), side=Vector((-d.z * s, 0, d.x * s)), seat=(0.05, 0.042), collar=1.25, **plume)
        fore = pod.pad([(s * 0.2, -0.33, 0.06), (s * 0.235, -0.4, 0.055), (s * 0.255, -0.44, 0.052)], [(0.056, 0.048), (0.066, 0.054), (0.066, 0.05)], rows=2, cap=0.75, dome=(45,))
        b.grow("body", at=(s * 0.2, -0.35, 0.07), cells=(2, 2), side=(1, 0, 0), seat=(0.058, 0.048), collar=1.2, **fore)
        hind = pod.pad([(s * 0.18, 0.23, 0.07), (s * 0.25, 0.225, 0.058), (s * 0.3, 0.21, 0.052)], [(0.062, 0.05), (0.07, 0.054), (0.068, 0.05)], rows=2, cap=0.75, dome=(45,))
        b.grow("body", at=(s * 0.19, 0.23, 0.08), cells=(2, 2), side=(0, 1, 0), seat=(0.06, 0.05), collar=1.2, **hind)

    parts = b.sew(p)
    face = pod.Face(p, (0, 0, 0.25))
    for s in (-1, 1):
        face.eye(s * 0.185, 0.025, 0.027)
    face.line([(-0.055, -0.02), (-0.03, -0.04), (0, -0.047), (0.03, -0.04), (0.055, -0.02)], 0.0075, sides=4, steps=2)

    np = velvet.np
    look = velvet.Look(p, parts)
    look.cloth(["body", "tail"], skin, low=0.4, span=0.42)
    look.cloth("frill", frill, low=0.36, span=0.42)
    look.cloth("tail", frill, low=0.4, span=0.4, edge=0.07, where=lambda q: q.y + 0.25 * np.maximum(q.x, 0) - 0.6)
    look.glow((0, -0.16, 0.48), (0.26, 0.24, 0.14), 0.06)
    for s in (-1, 1):
        look.blush((s * 0.262, -0.39, 0.2), 0.085, "#EE8FA0", 0.6)
    p.scale(length, piece="all")
    plush.stand(p)
