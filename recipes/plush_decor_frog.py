"""Decorative frog: a wide, squat body with padded haunches, crouched on its
tummy. Two round eye bumps stand on the broad head and carry the button eyes;
four short padded feet rest on the floor. The cream throat, a few soft round
spots on the back and the blush are painted. Static: no rig, no clips.
Modelled in units of about its width.
"""
from mathutils import Vector

from lowpoly import plush, pod, sewn, velvet

SHEET = "decor"
EYE = (0.205, -0.13)


def build(lp, p, seed, width=1.45, skin="mint", light="cream", flowers=None):
    """flowers: petal cloths for a floral frog; its back gets flowers instead of spots."""
    plush.begin(p, "plush_decor")

    def form(q):
        s = 1 if q.x > 0 else -1
        f = sewn.blend(sewn.egg(q, (0, 0.08, 0.255), (0.4, 0.365, 0.29)), sewn.egg(q, (0, -0.1, 0.375), (0.375, 0.3, 0.225)), 0.1)  # back, broad head
        f = sewn.blend(f, sewn.egg(q, (s * 0.28, 0.11, 0.165), (0.165, 0.235, 0.18)), 0.06)  # haunches
        return pod.rest(f, q.z, k=0.06)

    b = pod.Pod(form, centre=(0, 0, 0.3), pole=(0, -1, 0.1), sides=28, rings=(0, 13, 25, 37, 48, 59, 70, 80, 90, 100, 111, 123, 137, 156, 180))
    for s in (-1, 1):
        x, y = EYE
        bump = pod.pad([(s * x, y, 0.525), (s * x * 1.02, y, 0.56), (s * x * 1.03, y, 0.59)], [0.118, 0.122, 0.116], rows=2, cap=0.92, dome=(30, 60))
        b.grow("body", at=(s * x, y, 0.55), cells=(3, 3), side=(1, 0, 0), seat=(0.12, 0.12), collar=1.2, **bump)
        fore = pod.pad([(s * 0.18, -0.27, 0.085), (s * 0.2, -0.33, 0.07), (s * 0.215, -0.375, 0.06)], [(0.08, 0.062), (0.094, 0.066), (0.1, 0.06)], rows=2, cap=0.7, dome=(34, 62))
        b.grow("feet", at=(s * 0.18, -0.29, 0.09), cells=(3, 3), side=(1, 0, 0), seat=(0.082, 0.062), collar=1.2, **fore)
        hind = pod.pad([(s * 0.375, -0.03, 0.085), (s * 0.42, -0.11, 0.07), (s * 0.455, -0.175, 0.06)], [(0.08, 0.062), (0.092, 0.066), (0.098, 0.06)], rows=2, cap=0.7, dome=(34, 62))
        b.grow("feet", at=(s * 0.38, -0.03, 0.09), cells=(3, 3), side=(1, 0.5 * s, 0), seat=(0.082, 0.062), collar=1.2, **hind)

    parts = b.sew(p)
    face = pod.Face(p, (0, 0, 0.42))
    for s in (-1, 1):
        face.eye(s * 0.215, 0.175, 0.036)
    face.line([(-0.13, 0.012), (-0.085, -0.024), (0, -0.044), (0.085, -0.024), (0.13, 0.012)], 0.0085, sides=4, steps=2)

    np = velvet.np
    look = velvet.Look(p, parts)
    look.cloth(["body", "feet"], skin)
    look.cloth("body", light, low=0.5 if flowers else 0.38, span=0.4, where=lambda q: np.where((q.y < 0) & (q.z > 0.0), 0.16 * (1 - np.hypot(q.x / 0.25, (q.z - 0.12) / 0.225)), -1.0))
    if flowers:
        for i, (x, y, z, r) in enumerate(((0.02, 0.2, 0.52, 0.07), (-0.19, 0.27, 0.43, 0.062), (0.2, 0.3, 0.42, 0.058), (-0.14, 0.06, 0.57, 0.05), (0.02, 0.4, 0.36, 0.055),
                                          (0.4, 0.1, 0.26, 0.055), (-0.42, 0.13, 0.25, 0.058), (0.14, 0.05, 0.57, 0.042), (-0.17, 0.42, 0.2, 0.05), (0.2, 0.42, 0.2, 0.052), (0.36, -0.12, 0.36, 0.04), (-0.35, -0.1, 0.39, 0.042))):
            look.flower("body", (x, y, z), r, flowers[i % len(flowers)], "butter" if flowers[i % len(flowers)] != "butter" else "apricot", turn=i * 0.9)
        for i, (x, z, r) in enumerate(((0.0, 0.275, 0.03), (-0.115, 0.215, 0.028), (0.115, 0.215, 0.028), (0.0, 0.15, 0.03), (-0.06, 0.06, 0.026), (0.06, 0.06, 0.026))):
            look.flower("body", (x, -0.4, z), r, "milk", "butter", turn=i * 0.7)
    for x, y, z, r in () if flowers else ((0.02, 0.2, 0.52, 0.062), (-0.15, 0.3, 0.4, 0.05), (0.18, 0.31, 0.4, 0.042), (-0.13, 0.08, 0.56, 0.036)):  # spots on the back
        look.cloth("body", skin, low=0.12, span=0.36, edge=0.007, where=lambda q, c=(x, y, z), r=r: r - np.sqrt((q.x - c[0]) ** 2 + (q.y - c[1]) ** 2 + 0.25 * (q.z - c[2]) ** 2))
    look.glow((0, -0.1, 0.62), (0.3, 0.26, 0.16), 0.07)
    for s in (-1, 1):
        look.blush((s * 0.262, -0.29, 0.385), 0.09, "#F0A79C", 0.62)
        look.glow((s * 0.21, -0.14, 0.73), 0.1, 0.07).glow((s * 0.34, 0.1, 0.32), (0.12, 0.16, 0.1), 0.06)
    p.scale(width, piece="all")
    plush.stand(p)
