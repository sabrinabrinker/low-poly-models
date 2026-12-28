"""Decorative piglet: a barrel of a body resting on its tummy, a big round head
with full cheeks and a padded snout, soft ears that fold forward, four stubby
trotters and a little curled tail. Trotters, snout tone, nostrils and blush
are painted. Static: no rig, no clips. Modelled in units of about its length.
"""
import math

from mathutils import Vector

from lowpoly import plush, pod, sewn, velvet

SHEET = "decor"


def build(lp, p, seed, length=1.44, skin="blossom", hoof="rose", icing=None):
    """icing: a cloth for a wavy layer of cream over back and crown, with strawberries on it."""
    plush.begin(p, "plush_decor")
    head = Vector((0, -0.19, 0.38))

    def form(q):
        s = 1 if q.x > 0 else -1
        skull = sewn.blend(sewn.egg(q, head, (0.31, 0.25, 0.265)), sewn.egg(q, head + Vector((s * 0.15, -0.09, -0.085)), (0.15, 0.14, 0.125)), 0.08)
        f = sewn.blend(sewn.egg(q, (0, 0.17, 0.265), (0.325, 0.345, 0.285)), skull, 0.075)
        f = sewn.blend(f, sewn.egg(q, (0, -0.09, 0.17), (0.27, 0.25, 0.17)), 0.05)  # chest, so the front trotters have something to grow from
        return pod.rest(f, q.z, k=0.06)

    b = pod.Pod(form, centre=(0, -0.03, 0.31), pole=(0, -0.45, 1), sides=28, rings=(0, 12, 24, 36, 48, 59, 70, 81, 92, 103, 115, 128, 145, 180))
    snout = pod.pad([(0, -0.425, 0.335), (0, -0.465, 0.335), (0, -0.495, 0.337)], [(0.1, 0.074), (0.103, 0.077), (0.1, 0.074)], rows=2, cap=0.3, dome=(30, 60))
    b.grow("snout", at=(0, -0.43, 0.335), cells=(3, 2), side=(1, 0, 0), seat=(0.1, 0.076), collar=1.3, **snout)
    for s in (-1, 1):
        ear = pod.pad([(s * 0.17, -0.2, 0.59), (s * 0.21, -0.21, 0.67), (s * 0.26, -0.28, 0.705), (s * 0.295, -0.355, 0.66)],
                      [(0.095, 0.05), (0.115, 0.046), (0.09, 0.042), (0.042, 0.03)], rows=4, cap=0.8, dome=(48,))
        b.grow("ear", at=(s * 0.17, -0.2, 0.6), cells=(3, 3), side=(1, 0.2 * s, -0.4 * s), seat=(0.09, 0.052), collar=1.25, **ear)
        for part, x, y, dx, dy in (("toes", 0.17, -0.31, 0.02, -0.085), ("toes", 0.27, 0.16, 0.075, -0.045)):
            d = Vector((s * dx, dy, -0.012))
            root = Vector((s * x, y, 0.085))
            foot = pod.pad([root, root + d * 0.6, root + d], [(0.072, 0.062), (0.078, 0.066), (0.074, 0.062)], rows=2, cap=0.6, dome=(42,))
            b.grow(part, at=root, cells=(3, 3), side=(-dy, dx * s, 0), seat=(0.074, 0.062), collar=1.2, **foot)
    curl = [(0, 0.5, 0.36), (0, 0.555, 0.375)] + [(0.052 * math.sin(a), 0.57 + 0.012 * a, 0.425 - 0.05 * math.cos(a)) for a in (0.7, 1.7, 2.7, 3.7, 4.7, 5.7, 6.7)]
    tail = pod.pad(curl, [0.045, 0.038, 0.034, 0.033, 0.032, 0.031, 0.03, 0.028, 0.024], rows=10, cap=0.9, dome=(48,))
    b.grow("tail", at=(0, 0.5, 0.36), cells=(2, 2), side=(1, 0.3, 0.2), seat=(0.045, 0.045), collar=1.4, **tail)

    parts = b.sew(p)
    face = pod.Face(p, head)
    for s in (-1, 1):
        face.eye(s * 0.155, 0.045, 0.03)

    np = velvet.np
    look = velvet.Look(p, parts)
    look.cloth(["body", "ear"], skin, low=0.28, span=0.44)
    look.cloth("tail", skin, low=0.42, span=0.36)
    if icing:
        look.cloth("body", icing, low=0.32, span=0.44, where=lambda q: np.minimum(q.y - 0.02, q.z - 0.33 - 0.04 * np.cos(8 * np.arctan2(q.x, q.y - 0.17)) - 1.8 * np.maximum(0.11 - q.y, 0)))
        look.cloth("body", icing, low=0.32, span=0.44, where=lambda q: np.minimum(0.04 - q.y, q.z - 0.525 - 0.022 * np.cos(7 * np.arctan2(q.x, -0.14 - q.y))))
        look.berry("body", (0, -0.31, 0.6), 0.055, up=(0, 0.3, 1))
        for i, (x, y, z, r) in enumerate(((0.0, 0.2, 0.57, 0.072), (0.21, 0.14, 0.5, 0.06), (-0.22, 0.2, 0.49, 0.062), (0.17, 0.36, 0.46, 0.058), (-0.13, 0.42, 0.42, 0.055))):
            look.berry("body", (x, y, z), r, up=(-x, -0.6, 0.3), turn=(-0.3, 0.35, -0.2, 0.25, 0.3)[i])
    look.cloth("snout", skin, low=0.14, span=0.4)
    look.cloth("toes", hoof, low=0.3, span=0.4)
    look.cloth("snout", hoof, low=0.02, span=0.2, where=lambda q: np.where(q.y < -0.48, 0.02 * (1 - np.hypot((np.abs(q.x) - 0.036) / 0.0145, (q.z - 0.338) / 0.024)), -1.0))
    look.glow(head + Vector((0, 0, 0.25)), (0.26, 0.24, 0.14), 0.07).glow((0, 0.2, 0.56), (0.24, 0.26, 0.12), 0.06)
    for s in (-1, 1):
        look.blush((s * 0.235, -0.36, 0.315), 0.085, "#EC8A98", 0.6)
    p.scale(length, piece="all")
    plush.stand(p)
