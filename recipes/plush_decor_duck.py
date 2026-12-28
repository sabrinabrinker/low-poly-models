"""Decorative duck: a plump boat-shaped body that sits on its tummy, a round
head on a soft neck, folded wings swept back along its sides, a turned-up tail
and a padded bill. Two flat feet peep out in front. Blush is painted. Static:
no rig, no clips. Modelled in units of about its height.
"""
import math

from mathutils import Vector

from lowpoly import plush, pod, sewn, velvet

SHEET = "decor"


def build(lp, p, seed, height=1.5, down="lemon", bill="apricot", kerchief=None):
    """kerchief = (colour, ground): a painted gingham neckerchief."""
    plush.begin(p, "plush_decor")
    head = Vector((0, -0.16, 0.61))

    def form(q):
        f = sewn.blend(sewn.egg(q, (0, 0.08, 0.235), (0.34, 0.385, 0.26)), sewn.egg(q, (0, -0.14, 0.27), (0.27, 0.22, 0.24)), 0.12)  # body, breast
        skull = sewn.blend(sewn.egg(q, head, (0.245, 0.23, 0.22)), sewn.egg(q, head + Vector((0.11 if q.x > 0 else -0.11, -0.08, -0.06)), (0.125, 0.13, 0.11)), 0.07)
        return pod.rest(sewn.blend(f, skull, 0.09), q.z, k=0.06)

    b = pod.Pod(form, centre=(0, -0.06, 0.37), pole=(0, -0.25, 1), sides=28, rings=(0, 9, 19, 30, 42, 54, 66, 78, 88, 98, 109, 121, 134, 150, 180))
    for s in (-1, 1):
        wing = pod.pad([(s * 0.3, -0.05, 0.29), (s * 0.328, 0.02, 0.275), (s * 0.34, 0.12, 0.262), (s * 0.33, 0.22, 0.268), (s * 0.3, 0.32, 0.29)],
                       [(0.07, 0.05), (0.095, 0.058), (0.112, 0.062), (0.098, 0.056), (0.058, 0.044)], rows=5, cap=0.85)
        b.grow("body", at=(s * 0.31, -0.03, 0.3), cells=(3, 3), side=(0, 0, 1), seat=(0.074, 0.06), collar=1.25, **wing)
        foot = pod.pad([(s * 0.125, -0.29, 0.06), (s * 0.14, -0.36, 0.052), (s * 0.155, -0.42, 0.045)], [(0.07, 0.048), (0.098, 0.052), (0.112, 0.046)], rows=2, cap=0.6, dome=(34, 62))
        b.grow("toes", at=(s * 0.125, -0.3, 0.065), cells=(3, 3), side=(1, 0, 0), seat=(0.072, 0.048), collar=1.2, **foot)
    tail = pod.pad([(0, 0.4, 0.33), (0, 0.475, 0.385), (0, 0.52, 0.46)], [(0.105, 0.07), (0.085, 0.056), (0.055, 0.04)], rows=3, cap=0.85, dome=(48,))
    b.grow("body", at=(0, 0.4, 0.33), cells=(2, 4), side=(1, 0, 0), seat=(0.105, 0.075), collar=1.25, **tail)
    beak = pod.pad([(0, -0.37, 0.575), (0, -0.44, 0.568), (0, -0.495, 0.575)], [(0.078, 0.045), (0.09, 0.04), (0.082, 0.032)], rows=2, cap=0.62, dome=(34, 62))
    b.grow("bill", at=(0, -0.37, 0.575), cells=(2, 4), side=(1, 0, 0), seat=(0.08, 0.054), collar=1.4, **beak)

    parts = b.sew(p)
    face = pod.Face(p, head)
    for s in (-1, 1):
        face.eye(s * 0.125, 0.028, 0.029)

    look = velvet.Look(p, parts)
    look.cloth("body", down, low=0.36, span=0.44)
    look.cloth(["bill", "toes"], bill, low=0.33, span=0.4)
    if kerchief:
        np = velvet.np

        def scarf(q, more=0.0):
            s = q.z - 0.425 - 0.1 * (q.y + 0.14)
            tip = 0.17 * np.clip(1 - np.abs(q.x) / 0.2, 0, 1) * velvet.smooth(-0.12, -0.25, q.y)
            return np.where(q.y < 0.3, np.minimum(0.034 + more - s, s + 0.034 + more + tip), -1.0)

        look.cloth("body", kerchief[0], scarf, low=0.24, span=0.4)
        # the weave runs round the neck and, where the cloth lies on the back, outwards
        look.gingham("body", *kerchief, lambda q: scarf(q, -0.011), size=0.036, along=lambda q: (0.036 * 18 / math.pi * np.arctan2(q.x, -0.12 - q.y), q.z - 0.8 * np.maximum(q.y, 0)))
    look.glow(head + Vector((0, 0, 0.21)), (0.24, 0.24, 0.13), 0.07).glow((0, -0.34, 0.27), (0.2, 0.14, 0.16), 0.06)
    for s in (-1, 1):
        look.blush((s * 0.19, -0.33, 0.555), 0.078, "#F09A84", 0.6)
        look.glow((s * 0.38, 0.1, 0.36), (0.08, 0.16, 0.08), 0.08)
    p.scale(height, piece="all")
    plush.stand(p)
