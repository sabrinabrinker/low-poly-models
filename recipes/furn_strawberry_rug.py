"""Strawberry slice rug: a cut strawberry tufted in thick wool. A rolled border, drawn in where it is
stitched, runs round a heart-shouldered outline; inside it the pile steps down and up again from
the deep rim to the pale heart, whose soft rays run out between plump seeds. Five stuffed leaves with
a midrib and a short stem are sewn under the border.

PrimaryColor: the flesh. AccentColor: the border; both take cloth paints. Heart and rays (Trim), seeds
(Honey) and leaves are fixed. Footprint 6 x 6; flat: people walk over it.
"""
import math
import random

from mathutils import Matrix

from lowpoly import sweets
from lowpoly.sweets import curve, even, grow

OY, W, H = -0.44, 5.62, 5.06
CY = OY + 0.25


def build(lp, p, seed, primary="dustyPink", accent="berry"):
    k = sweets.Kit(p, "textile", primary, accent)
    k.ceiling, k.soft = 3500, True
    rng = random.Random(3)
    half = curve([(0, 0, 0), (0.10, 0.015, 0), (0.25, 0.14, 0), (0.39, 0.37, 0), (0.485, 0.64, 0), (0.475, 0.83, 0), (0.36, 0.965, 0), (0.19, 0.995, 0), (0, 0.925, 0)], 60)
    ring = [(v.x, v.y, 0) for v in half] + [(-v.x, v.y, 0) for v in reversed(half[1:-1])]
    shape = lambda n: [(x * W, (y - 0.5) * H + OY) for x, y, _ in even(ring, n)]
    wave = lambda x, y: 0.010 * (math.sin(x * 1.7 + 0.4) * math.cos(y * 1.5) + math.sin(x * 0.7 - y * 1.9))

    # Leaves and stem first: the border is sewn over their ends.
    top = OY + 0.46 * H
    seam = grow(shape(240), -0.27)
    with k.on("Leaf"):
        for x, a, L, w in ((-1.62, 156, 1.22, 0.40), (1.62, 24, 1.22, 0.40), (-0.92, 112, 1.08, 0.35), (0.92, 68, 1.08, 0.35)):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            bend = 0.16 * (1 if x < 0 else -1)
            y = max(q[1] for q in seam if abs(q[0] - x) < 0.06)
            path = [(x + L * t * c - bend * t * t * s, y + L * t * s + bend * t * t * c, 0.0) for t in (0.0, 0.18, 0.34, 0.50, 0.66, 0.82, 1.0)]
            k.felt(path, (0, 0, 1), w, 0.115, wave=0.05)
        k.cord([(0, top - 0.40, 0.070), (0.02, top + 0.10, 0.075), (0.06, top + 0.40, 0.075), (0.15, top + 0.68, 0.080), (0.19, top + 0.74, 0.075)], [0.075, 0.075, 0.075, 0.085, 0.05], sides=7, ref=(0, 0, 1), shade=0.70)

    # The rug is one skin: floor, border, the step inside it, the pile up to the heart.
    n = 72
    out = shape(n)
    pull = [i % 2 == 0 for i in range(n)]  # drawn in by a stitch
    R = [math.hypot(x, y - CY) for x, y in out]
    inner = grow(out, -0.44)
    toward = lambda s: [(x * s, CY + (y - CY) * s) for x, y in inner]
    puff = [0.9 + 0.1 * rng.random() for _ in range(n)]
    lay = [
        ([q for q in grow(out, -0.10)], [0.0] * n, 0.35, "Accent"),
        (grow(out, [-0.035 if s else 0.0 for s in pull]), [0.055] * n, (0.52, 0.72), "Accent"),
        (grow(out, [-0.10 if s else -0.07 for s in pull]), [(0.112 if s else 0.135) * u for s, u in zip(pull, puff)], (0.68, 0.90), "Accent"),
        (grow(out, -0.24), [0.142 if s else 0.166 for s in pull], (0.80, 0.98), "Accent"),
        (grow(out, [-0.36 if s else -0.385 for s in pull]), [(0.105 if s else 0.130) for s in pull], (0.62, 0.84), "Accent"),
        (inner, [0.062] * n, 0.30, "Primary"),
        (toward(0.95), [0.108] * n, 0.58, "Primary"),
        (toward(0.84), [0.122] * n, 0.70, "Primary"),
        (toward(0.70), [0.112] * n, 0.86, "Primary"),
        (toward(0.40), [0.118] * n, 0.97, "Primary"),
    ]
    k.skin([[(x, y, z if j == 0 else z + wave(x, y) * (0.3 if j < 6 else 1)) for (x, y), z in zip(pts, zs)] for j, (pts, zs, _, _) in enumerate(lay)] + [[(0, CY, 0.12)]])
    k._own([c for _, _, _, c in lay])
    g, val = p.grid, [v for _, _, v, _ in lay] + [0.97]
    soft = {}

    def u(f, v):
        q = val[g[v][2]]
        q = q if isinstance(q, float) else q[0 if pull[g[v][3]] else 1]
        soft.setdefault(v, rng.uniform(-0.025, 0.025))
        return q + soft[v], 0.5 + 0.4 * math.sin(v.co.x * 1.9) * math.cos(v.co.y * 1.6)

    k._uv(p.last, "cloth", u)

    # The pale heart, a small slice of the same shape, and soft rays that run out from under it.
    reach = smooth_reach(inner)
    rays = 14
    with k.on("Trim"):
        for i in range(rays):
            a = -math.pi / 2 + math.tau * i / rays
            c, s, r0, r1 = math.cos(a), math.sin(a), 0.33 * reach(a), reach(a) * (0.84 if i % 2 else 0.72)
            at = lambda q, w: (r * c - w * s, CY + r * s + w * c) if (r := r0 + (r1 - r0) * q) else None
            edge = [at(q, w) for q, w in ((0.0, -0.085), (0.45, -0.080), (0.86, -0.058), (1.0, 0.0), (0.86, 0.058), (0.45, 0.080), (0.0, 0.085))]
            crest = [at(q, w) for q, w in ((0.02, -0.045), (0.45, -0.036), (0.82, -0.022), (0.90, 0.0), (0.82, 0.022), (0.45, 0.036), (0.02, 0.045))]
            k.skin([[(x, y, 0.095) for x, y in edge], [(x, y, 0.128 + wave(x, y)) for x, y in edge], [(x, y, 0.150 + wave(x, y)) for x, y in crest]])
            g1 = p.grid
            k._uv(p.last, "cloth", lambda f, v: ((0.50, 0.80, 0.97)[g1[v][2]], 0.5))
        core = [(x * 0.40, CY + (y - CY) * 0.40) for x, y in grow(shape(36), -0.44)]
        big = lambda q, z: [(x * q, CY + (y - CY) * q, z + wave(x, y)) for x, y in core]
        k.skin([big(1.0, 0.095), big(1.03, 0.135), big(0.90, 0.168), big(0.45, 0.160), [(0, CY, 0.150)]])
        g2 = p.grid
        k._uv(p.last, "cloth", lambda f, v: ((0.50, 0.82, 1.0, 0.94, 0.86)[g2[v][2]], 0.5))

    # Seeds between the rays, each in the hollow of the pile.
    with k.on("Honey"):
        for i in range(rays):
            a = -math.pi / 2 + math.tau * (i + 0.5) / rays
            r = reach(a) * (0.80 if i % 2 else 0.74)
            mark = k.mark()
            drop = [(0.17, 0.0), (0.06, 0.062), (-0.06, 0.080), (-0.125, 0.0), (-0.06, -0.080), (0.06, -0.062)]
            k.skin([[(x, y, -0.03) for x, y in drop], [(x, y, 0.025) for x, y in drop], [(x * 0.55 - 0.015, y * 0.55, 0.046) for x, y in drop]])
            k.tone(lambda co, nn: 0.55 if co.z < 0 else 0.80 if co.z < 0.04 else 0.98)
            x, y = r * math.cos(a), CY + r * math.sin(a)
            k.place(mark, Matrix.Translation((x, y, 0.112 + wave(x, y))) @ Matrix.Rotation(a, 4, "Z"))
    k.done((6, 6), [((0, 0, 0.06), (5.5, 5.3, 0.12))])


def smooth_reach(outline):
    """How far the outline is from the rug's heart in a direction."""
    table = sorted((math.atan2(y - CY, x), math.hypot(x, y - CY)) for x, y in outline)
    table = [(table[-1][0] - math.tau, table[-1][1])] + table + [(table[0][0] + math.tau, table[0][1])]

    def at(a):
        a = math.atan2(math.sin(a), math.cos(a))
        j = max(i for i in range(len(table) - 1) if table[i][0] <= a)
        (a0, r0), (a1, r1) = table[j], table[j + 1]
        return r0 + (r1 - r0) * (a - a0) / (a1 - a0)

    return at
