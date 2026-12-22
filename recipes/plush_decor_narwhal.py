"""Decorative narwhal: a compact periwinkle body lying on its tummy, with soft
cheeks. A short thick tail curls up into two rounded flukes, a softly wound,
slightly curved horn grows out of the brow, two small padded flippers rest at
its sides. Tummy and blush are painted. Static: no rig, no clips. Modelled in
body lengths.
"""
import math

from mathutils import Vector

from lowpoly import plush, pod, sewn, velvet

SHEET = "decor"


def build(lp, p, seed, length=1.5, skin="periwinkle", light="cream", horn="butter"):
    plush.begin(p, "plush_decor")

    def form(q):
        f = sewn.blend(sewn.egg(q, (0, -0.05, 0.285), (0.41, 0.378, 0.338)), sewn.egg(q, (0, 0.22, 0.25), (0.23, 0.26, 0.2)), 0.2)
        f = sewn.blend(f, sewn.egg(q, (0.235 if q.x > 0 else -0.235, -0.21, 0.205), (0.15, 0.14, 0.125)), 0.12)  # cheeks
        return pod.rest(f, q.z, k=0.085)

    b = pod.Pod(form, centre=(0, 0, 0.27), pole=(0, -1, 0.08), rings=(0, 12, 25, 38, 51, 64, 77, 90, 103, 116, 128, 140), sides=28)
    # The body runs on into the tail; its last rows spread into a heart of two flukes.
    b.end("body", side=(1, 0, 0), 
          path=[(0, 0.38, 0.23), (0.004, 0.462, 0.267), (0.012, 0.518, 0.335), (0.02, 0.545, 0.405), (0.026, 0.558, 0.46), (0.03, 0.566, 0.5), (0.032, 0.57, 0.52)],
          radii=[0.12, (0.119, 0.102), (0.093, 0.078), (0.115, 0.07), (0.183, 0.07), (0.196, 0.052), (0.168, 0.018)],
          bend=lambda t, x, y: 0.075 * math.sin(math.pi * min(1.0, abs(x) * 1.02)) ** 1.2 * plush.smoothstep(0.4, 0.85, t), tip=None)

    # Horn: four soft rolls that get smaller along a gentle backward curve.
    root, rolls, rows = Vector((0, -0.2, 0.6)), 4, 15
    lean = lambda t: root + Vector((0.014 * t * t, -0.16 * t + 0.115 * t * t, 0.262 * t))
    path, radii = [root], [0.07]
    for i in range(1, rows + 1):
        t = i / rows
        path.append(lean(t))
        radii.append((0.078 - 0.047 * t) * (0.93 + 0.085 * math.cos(math.tau * (rolls * t - 0.42))))
    top = (path[-1] - path[-2]).normalized()
    path, radii = path + [path[-1] + top * 0.016], radii + [radii[-1] * 0.72]
    b.grow("horn", at=root, cells=(3, 3), path=path, radii=radii, side=(1, 0, 0), seat=(0.078, 0.078),
           bend=lambda t, x, y: 0.016 * (1 - t) * x if t > 0.05 else 0.0, tip=0.45, collar=1.3)
    for s in (-1, 1):
        flipper = pod.pad([(s * 0.375, -0.06, 0.168), (s * 0.432, -0.052, 0.145), (s * 0.48, -0.015, 0.115), (s * 0.505, 0.04, 0.09)],
                          [(0.09, 0.066), (0.103, 0.072), (0.108, 0.07), (0.088, 0.058)], rows=4, cap=0.8)
        b.grow("body", at=(s * 0.38, -0.05, 0.16), cells=(3, 3), side=(0, 1, -0.1), seat=(0.094, 0.066), collar=1.3, **flipper)

    parts = b.sew(p)
    face = pod.Face(p, (0, 0, 0.32))
    for s in (-1, 1):
        face.eye(s * 0.18, 0.01, 0.028)
    face.line([(-0.036, -0.036), (-0.019, -0.051), (0, -0.056), (0.019, -0.051), (0.036, -0.036)], 0.0075, sides=4, steps=2)

    look = velvet.Look(p, parts)
    look.cloth("body", skin)
    # a smile-shaped edge: high at the chin, low along the sides
    look.cloth("body", light, low=0.36, span=0.4, where=lambda q: 0.305 - 1.5 * velvet.np.minimum(q.x**2, 0.03 + 0.2 * abs(q.x)) - 0.42 * velvet.smooth(-0.36, 0.3, q.y) - q.z)
    look.cloth("horn", horn, low=0.32, span=0.4)
    # each roll of the horn sinks into a soft shade before the next one starts
    look.cloth("horn", horn, low=0.12, span=0.4, edge=0.012, where=lambda q: 0.004 - abs((((q.z - root.z) / 0.262 * rolls - 0.42 + 0.06 * q.x / 0.07 - 0.5) + 0.5) % 1 - 0.5) * 0.065)
    look.glow((0, -0.16, 0.62), (0.3, 0.26, 0.2), 0.08).glow((0, 0.5, 0.5), 0.22, -0.05)
    for s in (-1, 1):
        look.blush((s * 0.292, -0.305, 0.262), 0.1, "#F0A3B4", 0.7)
        look.glow((s * 0.49, -0.04, 0.17), 0.09, 0.07).glow((s * 0.12, 0.57, 0.55), 0.1, 0.08)
    p.scale(length, piece="all")
    plush.stand(p)
