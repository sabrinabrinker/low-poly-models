"""Decorative sprout turtle: a domed shell with a thick padded rim, a round head
on a short neck in front with a blunt, beak-like closed mouth, two broad front
flippers swept back, two small hind ones and a stub of a tail. A seedling with
two leaves grows out of the top of the shell. The plates of the shell, the pale
rim and the blush are painted. Static: no rig, no clips. Modelled in body
lengths.
"""
import math

from mathutils import Vector

from lowpoly import plush, pod, sewn, velvet

SHEET = "decor"
HEAD = Vector((0, -0.47, 0.375))
RIM = 0.185


def build(lp, p, seed, length=1.32, skin="mint", shell="leaf", rim="cream", sprout="leaf"):
    plush.begin(p, "plush_decor")

    def form(q):
        dome = sewn.egg(q, (0, 0.08, 0.2), (0.365, 0.4, 0.33))
        edge = sewn.egg(q, (0, 0.08, RIM), (0.44, 0.475, 0.07))
        belly = sewn.egg(q, (0, 0.06, 0.13), (0.335, 0.37, 0.16))
        return pod.rest(sewn.blend(sewn.blend(dome, edge, 0.035), belly, 0.03), q.z, k=0.05)

    b = pod.Pod(form, centre=(0, 0.08, 0.215), pole=(0, 0, 1), sides=28, rings=(0, 17, 33, 48, 61, 72, 80, 87, 94, 101, 109, 118, 129, 145, 180))
    for s in (-1, 1):
        fore = pod.pad([(s * 0.26, -0.17, 0.1), (s * 0.37, -0.25, 0.09), (s * 0.48, -0.265, 0.07), (s * 0.57, -0.215, 0.055)],
                       [(0.075, 0.05), (0.1, 0.058), (0.105, 0.054), (0.078, 0.044)], rows=4, cap=0.85, dome=(48,))
        b.grow("skin", at=(s * 0.26, -0.17, 0.09), cells=(2, 3), side=(0.5 * s, 1, 0), seat=(0.075, 0.05), collar=1.2, **fore)
        hind = pod.pad([(s * 0.23, 0.33, 0.085), (s * 0.315, 0.42, 0.07), (s * 0.375, 0.475, 0.058)],
                       [(0.062, 0.046), (0.08, 0.05), (0.072, 0.044)], rows=2, cap=0.8, dome=(48,))
        b.grow("skin", at=(s * 0.23, 0.33, 0.085), cells=(2, 2), side=(-1 * s, 1, 0), seat=(0.062, 0.046), collar=1.2, **hind)
    tail = pod.pad([(0, 0.41, 0.09), (0, 0.5, 0.085), (0, 0.565, 0.075)], [(0.055, 0.045), (0.045, 0.038), (0.03, 0.027)], rows=2, cap=0.9, dome=(48,))
    b.grow("skin", at=(0, 0.41, 0.09), cells=(2, 2), side=(1, 0, 0), seat=(0.055, 0.045), collar=1.2, **tail)
    parts = b.sew(p)

    # The head comes out from under the rim, so it is a stuffed piece of its own.
    def skull(q):
        f = sewn.blend(sewn.egg(q, HEAD, (0.225, 0.2, 0.205)), sewn.egg(q, HEAD + Vector((0, -0.15, -0.045)), (0.13, 0.085, 0.085)), 0.09)
        return sewn.blend(f, sewn.tube(q, [HEAD + Vector((0, 0.05, -0.06)), (0, -0.25, 0.17)], [0.13, 0.125]), 0.06)

    h = pod.Pod(skull, centre=HEAD + Vector((0, 0.02, -0.01)), pole=(0, -1, 0), sides=22, rings=(0, 17, 33, 48, 63, 78, 93, 108, 124, 145, 180))
    parts["head"] = h.sew(p)["body"]

    # Seedling: a thick stem and two padded leaves.
    def grown(name, path, radii, side, sides, tip):
        rings = [[tuple(path[0])]]
        for i, c in enumerate(path):
            c = Vector(c)
            t = (Vector(path[min(i + 1, len(path) - 1)]) - Vector(path[max(i - 1, 0)])).normalized()
            u = (Vector(side) - t * t.dot(Vector(side))).normalized()
            v = t.cross(u)
            rings.append([tuple(c + u * radii[i][0] * math.cos(a) + v * radii[i][1] * math.sin(a)) for a in (math.tau * k / sides for k in range(sides))])
        rings.append([tuple(c + t * tip)])
        p.loft(rings, color="cottage_cream").smooth()
        parts.setdefault(name, []).extend(p.last)

    top = Vector((0, 0.08, 0.5))
    grown("sprout", [top, top + Vector((0, 0, 0.07)), top + Vector((0.004, -0.004, 0.125))], [(0.034, 0.034), (0.026, 0.026), (0.026, 0.026)], (1, 0, 0), 8, 0.012)
    for s, k in ((-1, 0.88), (1, 1.0)):
        o = top + Vector((0, -0.002, 0.112))
        path = [o + Vector((s * x, y - s * 0.5 * x, z)) * k for x, y, z in ((0.0, 0, 0), (0.05, -0.004, 0.035), (0.115, -0.012, 0.066), (0.18, -0.022, 0.07), (0.222, -0.03, 0.056))]
        grown("sprout", path, [(0.02 * k, 0.018), (0.055 * k, 0.026), (0.078 * k, 0.03), (0.058 * k, 0.026), (0.026 * k, 0.016)], (0.5 * s, 1, 0.35), 10, 0.014)

    face = pod.Face(p, HEAD)
    for s in (-1, 1):
        face.eye(s * 0.118, 0.025, 0.031)
    # a closed beak: the upper lip comes to a blunt point in the middle
    face.line([(-0.085, -0.052), (-0.05, -0.064), (-0.02, -0.068), (0, -0.078), (0.02, -0.068), (0.05, -0.064), (0.085, -0.052)], 0.0075, sides=4, steps=1)

    np = velvet.np
    look = velvet.Look(p, parts)
    look.cloth(["body", "skin", "head"], skin, low=0.36, span=0.42)

    def plates(q):  # one plate on top, six round it: distance inside the nearest plate's edge
        x, y = q.x / 0.365, (q.y - 0.08) / 0.4
        r, a = np.arctan2(np.hypot(x, y), np.maximum((q.z - 0.2) / 0.33, 0.0)), np.arctan2(x, -y)
        k = math.pi / 3
        d = (a + k / 2) % k - k / 2
        inner = 0.52 - r * np.cos(d)
        ring = np.minimum(np.minimum(r * np.cos(d) - 0.52, 1.3 - r), (k / 2 - np.abs(d)) * np.sin(r))
        return np.maximum(inner, ring) * 0.36

    above = lambda q: q.z - RIM - 0.045
    look.cloth("body", shell, low=0.1, span=0.36, where=lambda q: q.z - RIM + 0.05)
    look.cloth("body", shell, low=0.32, span=0.4, edge=0.012, where=lambda q: np.minimum(plates(q) - 0.014, above(q)))
    look.cloth("body", rim, low=0.32, span=0.42, where=lambda q: np.minimum(RIM + 0.05 - q.z, q.z - RIM + 0.052) - 1.0 * (np.hypot(q.x / 0.36, (q.y - 0.08) / 0.395) < 1))
    look.cloth("sprout", sprout, low=0.38, span=0.44)
    look.glow(HEAD + Vector((0, 0, 0.2)), (0.2, 0.2, 0.12), 0.07).glow((0, 0.05, 0.54), (0.26, 0.28, 0.12), 0.06)
    for s in (-1, 1):
        look.blush((s * 0.165, HEAD.y - 0.13, HEAD.z - 0.045), 0.068, "#F0A596", 0.62)
    p.scale(length, piece="all")
    plush.stand(p)
