"""Cloud nine rug (Little Treasures): a thick, tufted cloud to walk on. Seven lobes melt into one outline; a
rolled border, drawn in where it is stitched, runs round it; inside, the pile steps down and swells again
and sinks softly between the lobes. Two curls of the cloud and a line along the border are sewn as running
stitches, and small stars are embroidered over it, no two of one size next to each other.

PrimaryColor: the cloud. AccentColor: border and stitches. Stars (Honey) are fixed. Footprint 6 x 5; flat: people
walk over it.
"""
import math
import random

from lowpoly import treasures
from lowpoly.treasures import even, grow, star

# two humps of different height, a round cheek at each side, a nearly level foot of three shallow scallops
LOBES = [(-0.52, 0.72, 1.42, 1.46), (1.22, 0.48, 1.06, 1.10), (-1.98, -0.20, 0.92, 0.96), (2.10, -0.45, 0.82, 0.86), (-1.62, -1.38, 0.92, 0.78), (0.0, -1.46, 0.98, 0.84), (1.62, -1.42, 0.92, 0.76)]
CX, CY = 0.0, -0.25


def outline(n):
    """The outer edge of all lobes together, seen from the middle."""
    def reach(a):
        dx, dy, far = math.cos(a), math.sin(a), 0.0
        for x, y, rx, ry in LOBES:
            A = (dx / rx) ** 2 + (dy / ry) ** 2
            B = (CX - x) * dx / rx ** 2 + (CY - y) * dy / ry ** 2
            C = ((CX - x) / rx) ** 2 + ((CY - y) / ry) ** 2 - 1
            D = B * B - A * C
            if D > 0:
                far = max(far, (-B + math.sqrt(D)) / A)
        return far

    r = [reach(math.tau * i / 720) for i in range(720)]
    for _ in range(2):  # soft valleys: the border has to bend through them
        r = [sum(r[(i + j) % 720] for j in range(-4, 5)) / 9 for i in range(720)]
    return [(x, y) for x, y, _ in even([(CX + q * math.cos(math.tau * i / 720), CY + q * math.sin(math.tau * i / 720), 0) for i, q in enumerate(r)], n)]


def build(lp, p, seed, primary="cream", accent="lavender"):
    k = treasures.Kit(p, "textile", primary, accent)
    k.ceiling, k.soft = 4600, True
    rng = random.Random(7)
    n = 84
    out = outline(n)
    pull = [i % 2 == 0 for i in range(n)]
    big = max(q[2] for q in LOBES)

    def full(x, y):
        """1 on a lobe, less in the hollows between them."""
        s = sum(max(0.0, 1 - ((x - u) / rx) ** 2 - ((y - v) / ry) ** 2) ** 2 for u, v, rx, ry in LOBES)
        return min(1.0, s ** 0.25)

    wave = lambda x, y: 0.030 * (full(x, y) - 0.7) + 0.006 * math.sin(x * 1.9 + 0.4) * math.cos(y * 1.7)
    inner = grow(out, -0.40)
    toward = lambda s: [(CX + (x - CX) * s, CY + (y - CY) * s) for x, y in inner]
    lay = [
        (grow(out, -0.10), [0.0] * n, 0.35, "Accent"),
        (grow(out, [-0.025 if s else 0.0 for s in pull]), [0.055] * n, (0.52, 0.74), "Accent"),
        (grow(out, [-0.10 if s else -0.07 for s in pull]), [0.112 if s else 0.135 for s in pull], (0.68, 0.92), "Accent"),
        (grow(out, -0.21), [0.140 if s else 0.164 for s in pull], (0.80, 1.0), "Accent"),
        (grow(out, [-0.32 if s else -0.345 for s in pull]), [0.103 if s else 0.128 for s in pull], (0.60, 0.84), "Accent"),
        (inner, [0.060] * n, 0.40, "Primary"),
        (toward(0.955), [0.112] * n, 0.78, "Primary"),
        (toward(0.84), [0.128] * n, 0.92, "Primary"),
        (toward(0.62), [0.130] * n, 0.94, "Primary"),
        (toward(0.34), [0.124] * n, 0.92, "Primary"),
    ]
    k.skin([[(x, y, z if j == 0 else z + wave(x, y) * (0.0 if j < 6 else 1)) for (x, y), z in zip(pts, zs)] for j, (pts, zs, _, _) in enumerate(lay)] + [[(CX, CY, 0.12)]])
    k._own([c for _, _, _, c in lay])
    g, val, soft = p.grid, [v for _, _, v, _ in lay] + [0.92], {}

    def u(f, v):
        q = val[g[v][2]]
        q = q if isinstance(q, float) else q[0 if pull[g[v][3]] else 1]
        soft.setdefault(v, rng.uniform(-0.025, 0.025))
        hollow = 0.30 * (0.7 - full(v.co.x, v.co.y)) if g[v][2] >= 6 else 0.0
        return min(1.0, max(0.05, q + soft[v] - hollow)), 0.5 + 0.4 * math.sin(v.co.x * 1.9) * math.cos(v.co.y * 1.6)

    k._uv(p.last, "cloth", u)

    # A stitched line that follows the border, and the curls inside two lobes.
    k.running(grow(out, -0.62)[::2], k.above, long=0.15, gap=0.11, r=0.020, channel="Accent", shade=0.86, closed=True)
    for x, y, r, a0, way in ((-0.62, 1.00, 0.58, 2.9, -1), (1.50, -0.74, 0.36, -0.4, -1), (-1.55, -0.55, 0.34, 3.4, -1)):
        k.running([(x + r * (1 - 0.70 * t) * math.cos(a0 + way * 5.2 * t), y + r * (1 - 0.70 * t) * math.sin(a0 + way * 5.2 * t)) for t in (i / 18 for i in range(19))], k.above, long=0.13, gap=0.08, r=0.022, channel="Accent", shade=0.90)

    # Embroidered stars.
    for x, y, r, turn in ((-0.62, 1.00, 0.17, 0.2), (-1.25, -1.35, 0.15, 0.5), (-0.30, -0.42, 0.25, 0.1), (0.42, -1.40, 0.18, 0.35), (0.42, 0.20, 0.13, 0.6), (1.18, 0.72, 0.21, 0.15), (-1.45, 0.30, 0.14, 0.4), (2.15, -0.35, 0.13, 0.0), (0.72, -0.62, 0.13, 0.25)):
        k.applique(star(r, x, y, turn=turn), k.above, 0.032, "Honey", shade=0.88, steps=((0.78, 1.0),), sink=0.015, middle=1.15)
    k.done((6, 5), [((0, 0, 0.06), (5.4, 4.4, 0.12))])
