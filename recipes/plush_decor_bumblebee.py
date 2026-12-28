"""Decorative bumblebee: a plump oval abdomen in soft padded rolls, lying low,
with a round head in front and a tiny blunt tail end. Two pairs of small wings
(a longer fore pair, a shorter hind pair) grow out of the shoulders, two bent
feelers with round tips out of the brow, and six stub feet (three pairs)
peep out below. Bands, face and blush are painted. Static: no rig, no clips.
Modelled in body lengths.
"""
import math

from mathutils import Vector

from lowpoly import plush, pod, sewn, velvet

SHEET = "decor"
HEAD = Vector((0, -0.27, 0.35))
ROLL, FIRST = 0.15, 0.02  # length of one padded roll, where the first dark one starts


def build(lp, p, seed, length=1.5, coat="lemon", band="cocoa", wing="snow"):
    plush.begin(p, "plush_decor")

    def form(q):
        t = plush.smoothstep(-0.08, 0.06, q.y)
        roll = 0.052 * t * plush.smoothstep(0.5, 0.42, q.y) * (abs(math.sin(math.pi * (q.y - FIRST) / ROLL)) ** 0.7 - 0.5)
        back = sewn.blend(sewn.egg(q, (0, 0.13, 0.3), (0.335, 0.37, 0.305)), sewn.egg(q, (0, 0.42, 0.275), (0.15, 0.13, 0.14)), 0.12) - roll
        return pod.rest(sewn.blend(back, sewn.egg(q, HEAD, (0.265, 0.215, 0.245)), 0.045), q.z, k=0.06)

    b = pod.Pod(form, centre=(0, 0.0, 0.3), pole=(0, -1, 0), sides=28, rings=(0, 15, 29, 42, 54, 66, 78, 86, 93.5, 105.5, 117, 128, 138, 150, 163, 180))
    for s in (-1, 1):
        fore = pod.pad([(s * 0.13, 0.0, 0.565), (s * 0.23, 0.01, 0.68), (s * 0.33, 0.04, 0.75), (s * 0.41, 0.07, 0.785)],
                       [(0.055, 0.036), (0.112, 0.042), (0.145, 0.044), (0.125, 0.04)], rows=3, cap=0.85, dome=(48,))
        b.grow("wing", at=(s * 0.13, 0.0, 0.57), cells=(2, 2), side=(-0.45 * s, 0.6, 0.5), seat=(0.055, 0.036), collar=1.25, **fore)
        hind = pod.pad([(s * 0.25, 0.14, 0.5), (s * 0.36, 0.17, 0.565), (s * 0.45, 0.21, 0.595)],
                       [(0.05, 0.034), (0.09, 0.038), (0.082, 0.034)], rows=2, cap=0.85, dome=(48,))
        b.grow("wing", at=(s * 0.25, 0.14, 0.5), cells=(2, 2), side=(-0.3 * s, 0.6, 0.6), seat=(0.05, 0.034), collar=1.25, **hind)
        feeler = [(s * 0.085, -0.3, 0.575), (s * 0.105, -0.33, 0.64), (s * 0.135, -0.365, 0.69), (s * 0.165, -0.4, 0.71), (s * 0.182, -0.42, 0.716), (s * 0.2, -0.442, 0.72)]
        b.grow("feeler", at=(s * 0.085, -0.3, 0.575), cells=(2, 2), side=(1, 0, 0), seat=(0.026, 0.026), collar=1.5,
               path=feeler, radii=[0.025, 0.022, 0.022, 0.034, 0.045, 0.034], tip=0.5)
        for x, y, dx, dy in ((0.15, -0.31, 0.03, -0.06), (0.235, 0.02, 0.085, -0.015), (0.215, 0.24, 0.07, 0.045)):
            low = y < -0.3
            root, d = Vector((s * x, y, 0.135 if low else 0.08)), Vector((s * dx, dy, -0.07 if low else -0.025))
            foot = pod.pad([root, root + d * 0.6, root + d], [(0.054, 0.048), (0.06, 0.053), (0.056, 0.05)], rows=1, cap=0.7, dome=(42,))
            b.grow("toes", at=root, cells=(2, 2), side=(-dy, dx * s, 0), seat=(0.054, 0.048), collar=1.2, **foot)

    parts = b.sew(p)
    face = pod.Face(p, HEAD)
    for s in (-1, 1):
        face.eye(s * 0.125, 0.0, 0.032)
    face.line([(-0.042, -0.05), (-0.022, -0.066), (0, -0.071), (0.022, -0.066), (0.042, -0.05)], 0.0075, sides=4, steps=1)

    np = velvet.np
    look = velvet.Look(p, parts)
    look.cloth("body", coat)
    for k in (0, 2):  # every other roll is dark
        look.cloth("body", band, low=0.12, span=0.42, where=lambda q, a=FIRST + k * ROLL: np.minimum(q.y - a, a + ROLL - q.y))
    look.cloth("wing", wing, low=0.42, span=0.42)
    look.cloth(["feeler", "toes"], band, low=0.14, span=0.42)
    look.glow(HEAD + Vector((0, 0, 0.24)), (0.24, 0.22, 0.13), 0.07).glow((0, 0.15, 0.6), (0.24, 0.3, 0.12), 0.06)
    for s in (-1, 1):
        look.blush((s * 0.185, -0.425, 0.29), 0.075, "#F0A08C", 0.62)
    p.scale(length, piece="all")
    plush.stand(p)
