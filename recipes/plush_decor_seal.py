"""Decorative seal pup: lying on its tummy with chest and round head lifted, a
long padded back that slims down to two hind flippers, and two front flippers
resting at its sides. A soft muzzle with a dark button nose; whisker dots and
blush are painted. Static: no rig, no clips. Modelled in body lengths.
"""
import math

from mathutils import Vector

from lowpoly import plush, pod, sewn, velvet

SHEET = "decor"


def build(lp, p, seed, length=1.44, coat="snow", nose="ink"):
    plush.begin(p, "plush_decor")
    head = Vector((0, -0.2, 0.52))

    def form(q):
        f = sewn.blend(sewn.egg(q, (0, 0.1, 0.215), (0.325, 0.36, 0.245)), sewn.egg(q, (0, -0.13, 0.27), (0.275, 0.25, 0.28)), 0.14)  # back, chest
        skull = sewn.blend(sewn.egg(q, head, (0.275, 0.25, 0.235)), sewn.egg(q, head + Vector((0, -0.2, -0.065)), (0.125, 0.09, 0.08)), 0.06)
        return pod.rest(sewn.blend(f, skull, 0.06), q.z, k=0.07)

    b = pod.Pod(form, centre=(0, -0.09, 0.36), pole=(0, -1, 0.32), sides=28, rings=(0, 10, 20, 31, 43, 56, 69, 82, 95, 107, 118, 128, 137))
    b.end("body", side=(1, 0, 0),
          path=[(0, 0.4, 0.17), (0, 0.46, 0.135), (0, 0.51, 0.12), (0, 0.555, 0.125), (0, 0.595, 0.14), (0, 0.618, 0.15)],
          radii=[0.15, (0.115, 0.085), (0.1, 0.066), (0.15, 0.06), (0.185, 0.048), (0.165, 0.018)],
          bend=lambda t, x, y: 0.08 * math.sin(math.pi * min(1.0, abs(x) * 1.02)) ** 1.2 * plush.smoothstep(0.4, 0.85, t), tip=None)
    for s in (-1, 1):
        flipper = pod.pad([(s * 0.24, -0.13, 0.15), (s * 0.32, -0.16, 0.1), (s * 0.395, -0.17, 0.068), (s * 0.455, -0.155, 0.055)],
                          [(0.085, 0.06), (0.1, 0.062), (0.102, 0.056), (0.082, 0.046)], rows=4, cap=0.8)
        b.grow("body", at=(s * 0.25, -0.13, 0.15), cells=(3, 3), side=(0, 1, 0), seat=(0.088, 0.062), collar=1.25, **flipper)

    parts = b.sew(p)
    face = pod.Face(p, head)
    for s in (-1, 1):
        face.eye(s * 0.125, 0.012, 0.034)
    face.button(0, -0.03, (0.034, 0.024, 0.026), nose, sides=10, light=(0.1, 0.35))
    face.line([(s * 0.024 * (1 - math.cos(k * math.pi / 4)), -0.078 - 0.02 * math.sin(k * math.pi / 4)) for s, k in ((-1, 4), (-1, 3), (-1, 2), (-1, 1), (1, 0), (1, 1), (1, 2), (1, 3), (1, 4))], 0.0068, lift=0.4, sides=4, steps=1)

    np = velvet.np
    look = velvet.Look(p, parts)
    look.cloth("body", coat, low=0.16, span=0.48)
    for s in (-1, 1):
        for x, z in ((0.085, 0.452), (0.115, 0.468), (0.105, 0.432)):  # whisker dots
            look.cloth("body", "cocoa", low=0.45, span=0.2, edge=0.004, where=lambda q, x=s * x, z=z: np.where(q.y < head.y, 0.0065 - np.hypot(q.x - x, q.z - z), -1.0))
        look.blush((s * 0.195, -0.385, 0.47), 0.085, "#F0A9A6", 0.6)
    look.glow(head + Vector((0, 0, 0.23)), (0.24, 0.24, 0.12), 0.05)
    p.scale(length, piece="all")
    plush.stand(p)
