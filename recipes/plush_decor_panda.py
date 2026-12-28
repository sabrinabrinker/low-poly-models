"""Decorative panda: resting on its tummy on all fours, a broad heavy head with
full cheeks, a short muzzle and round ears, thick forelegs stretched out in
front of the chest, padded hind paws at its sides and a stub of a tail. Painted
as on the real animal: dark ears, eye patches, forelegs with a band that runs
over the shoulders, and dark hind legs; rump, head and tail are pale. Static:
no rig, no clips. Modelled in body lengths.
"""
import math

from mathutils import Vector

from lowpoly import plush, pod, sewn, velvet

SHEET = "decor"
HEAD = Vector((0, -0.2, 0.44))
RAMPS = {"charcoal": ["#322C37", "#3F3944", "#4F4854", "#6F6774", "#978F9B"]}


def build(lp, p, seed, length=1.52, fur="vanilla", dark="charcoal", nose="ink"):
    plush.begin(p, "plush_decor")
    for k, c in RAMPS.items():
        p.palette.painted.setdefault(k, {"colors": c})

    def form(q):
        s = 1 if q.x > 0 else -1
        skull = sewn.blend(sewn.egg(q, HEAD, (0.325, 0.25, 0.265)), sewn.egg(q, HEAD + Vector((s * 0.18, -0.06, -0.09)), (0.165, 0.16, 0.14)), 0.08)
        skull = sewn.blend(skull, sewn.egg(q, HEAD + Vector((0, -0.215, -0.085)), (0.125, 0.09, 0.085)), 0.05)
        f = sewn.blend(sewn.egg(q, (0, 0.165, 0.295), (0.35, 0.325, 0.315)), sewn.egg(q, (0, -0.1, 0.18), (0.31, 0.25, 0.19)), 0.1)  # rump, chest
        return pod.rest(sewn.blend(f, skull, 0.05), q.z, k=0.06)

    b = pod.Pod(form, centre=(0, -0.03, 0.33), pole=(0, -1, 0.55), sides=28, rings=(0, 10, 20, 31, 43, 55, 67, 79, 91, 103, 115, 128, 142, 158, 180))
    for s in (-1, 1):
        ear = pod.pad([(s * 0.215, -0.17, 0.645), (s * 0.243, -0.17, 0.685), (s * 0.258, -0.17, 0.71)], [(0.095, 0.055), (0.112, 0.06), (0.106, 0.054)], rows=2, cap=0.75, dome=(36, 64))
        b.grow("ear", at=(s * 0.215, -0.17, 0.655), cells=(3, 3), side=(0.8, 0, -0.6 * s), seat=(0.097, 0.056), collar=1.2, **ear)
        arm = pod.pad([(s * 0.205, -0.28, 0.1), (s * 0.235, -0.38, 0.09), (s * 0.24, -0.46, 0.08)], [(0.09, 0.078), (0.1, 0.082), (0.096, 0.076)], rows=2, cap=0.7, dome=(34, 62))
        b.grow("arm", at=(s * 0.205, -0.29, 0.1), cells=(3, 3), side=(1, 0, 0), seat=(0.09, 0.078), collar=1.2, **arm)
        leg = pod.pad([(s * 0.275, 0.29, 0.1), (s * 0.375, 0.24, 0.09), (s * 0.44, 0.17, 0.078)], [(0.09, 0.078), (0.1, 0.082), (0.096, 0.074)], rows=2, cap=0.7, dome=(34, 62))
        b.grow("leg", at=(s * 0.285, 0.29, 0.1), cells=(3, 3), side=(0.6, 0.8 * s, 0), seat=(0.09, 0.078), collar=1.2, **leg)
    tail = pod.pad([(0, 0.47, 0.3), (0, 0.5, 0.308), (0, 0.522, 0.312)], [0.07, 0.076, 0.07], rows=1, cap=0.8, dome=(45,))
    b.grow("body", at=(0, 0.47, 0.3), cells=(2, 2), side=(1, 0, 0), seat=(0.07, 0.07), collar=1.2, **tail)

    parts = b.sew(p)
    face = pod.Face(p, HEAD)
    for s in (-1, 1):
        face.eye(s * 0.128, 0.0, 0.031)
    face.button(0, -0.055, (0.036, 0.025, 0.026), nose, sides=10, light=(0.1, 0.35))
    face.line([(s * 0.024 * (1 - math.cos(k * math.pi / 4)), -0.1 - 0.018 * math.sin(k * math.pi / 4)) for s, k in ((-1, 4), (-1, 3), (-1, 2), (-1, 1), (1, 0), (1, 1), (1, 2), (1, 3), (1, 4))], 0.0068, lift=0.4, sides=4, steps=1)

    np = velvet.np

    def patch(q):  # drooping ovals round the eyes
        u, v = np.abs(q.x) - 0.143, q.z - (HEAD.z - 0.016)
        a, b = 0.8 * u - 0.6 * v, 0.6 * u + 0.8 * v
        return np.where(q.y < HEAD.y, 0.07 * (1 - np.hypot(a / 0.083, b / 0.064)), -1.0)

    look = velvet.Look(p, parts)
    look.cloth("body", fur, low=0.38, span=0.44)
    # the dark band: over the shoulders behind the head, down into the forelegs
    look.cloth("body", dark, low=0.22, span=0.4, where=lambda q: np.minimum(0.15 - 0.03 * velvet.smooth(0.45, 0.1, q.z) - q.y, np.maximum(q.y, 0.215 - q.z)))
    look.cloth(["ear", "arm", "leg"], dark, low=0.22, span=0.44)
    look.cloth("body", dark, low=0.34, span=0.4, where=patch)
    look.glow(HEAD + Vector((0, 0, 0.26)), (0.26, 0.24, 0.13), 0.06)
    for s in (-1, 1):
        look.blush((s * 0.24, -0.36, 0.33), 0.075, "#F0A3A0", 0.6)
    p.scale(length, piece="all")
    plush.stand(p)
