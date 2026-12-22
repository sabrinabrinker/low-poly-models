"""Strawberry cake slice: a puffy wedge of biscuit, vanilla cream and pink
mousse under a strawberry glaze that runs over the edge in soft drips, a
golden crust wall at the back, and a cluster of whole strawberries on a
dollop of cream.

The layers are one solid (a loft of wedge outlines, pinched in between
layers), so no hidden faces are spent between them. Tip toward the front.
"""
import math
import random

from lowpoly import food


def wedge(L, half, edge=9, arc=5):
    """Rounded wedge outline seen from above, tip at the origin, back at +y."""
    b = math.radians(half)
    side = [0.1 + (0.95 - 0.1) * i / (edge - 1) for i in range(edge)]
    pts = [(math.sin(b) * L * r, math.cos(b) * L * r) for r in side]
    for i in range(arc):
        a = b * 0.86 * (1 - 2 * i / (arc - 1))
        pts.append((math.sin(a) * L, math.cos(a) * L))
    pts += [(-x, y) for x, y in reversed(pts[:edge])]
    pts.append((0.0, L * 0.055))
    return pts


def offset(pts, d):
    """Move an outline outward by d (inward if negative) along its normals."""
    out, n = [], len(pts)
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i - 1], pts[(i + 1) % n]
        nx, ny = y1 - y0, -(x1 - x0)
        k = math.hypot(nx, ny) or 1
        out.append((pts[i][0] + nx / k * d, pts[i][1] + ny / k * d))
    return out


def build(lp, p, seed, length=1.5, height=0.72, half_angle=25):
    rng = random.Random(seed)
    food.begin(p, "cake")
    L, H = length, height
    base = wedge(L, half_angle)
    y0 = -L * 0.55  # centre the slice

    def ring(d, z):
        return [(x, y + y0, z) for x, y in offset(base, d)]

    # ---- layers, bottom to top; negative offsets are the pinched creases
    rows = [(-0.045, 0.0), (0.0, 0.05), (0.0, 0.17), (-0.03, 0.21),      # biscuit 0-3
            (0.0, 0.25), (0.0, 0.40), (-0.03, 0.44),                      # cream 3-6
            (0.0, 0.49), (0.0, 0.94), (-0.05, 1.0)]                       # mousse 6-9
    # offsets run outward for this winding's sign: checked by the outline's area
    area = sum(base[i - 1][0] * base[i][1] - base[i][0] * base[i - 1][1] for i in range(len(base)))
    sgn = 1 if area > 0 else -1
    p.loft([ring(d * sgn, z * H) for d, z in rows], color="dough")
    p.smooth()
    crease = {3: 0.0, 6: 0.0}

    def layer(first, last, tile, low, span):
        def fn(s, t, co, n):
            i = round(t * (len(rows) - 1))
            if i in crease:
                return (low * 0.35, food.mirror(s * 6))  # warm shadow tucked between layers
            return (food.lit(n, low, span), food.mirror(s * 6))
        p.ramp_grid(tile, fn, piece=p.band(first, last))

    layer(3, 6, "cream", 0.45, 0.45)
    layer(6, 9, "mousse", 0.3, 0.5)
    p.ramp_grid("crust_bake", lambda s, t, co, n: (0.62 if co.z > 0.19 * H else 0.42 + 0.2 * (co.z < 0.03 * H), food.mirror(s * 4)),
                piece=p.band(0, 3))

    # ---- glaze: a soft cap whose lower edge runs down in broad drips
    drops = [0.5, 0.95, 0.6, 0.3, 0.75, 1.0, 0.55, 0.35, 0.6]
    wob = [d * rng.uniform(0.88, 1.1) for d in drops]
    wob2 = [d * rng.uniform(0.88, 1.1) for d in drops[2:] + drops[:2]]
    fall = wob + [0.4] * 5 + list(reversed(wob2)) + [0.7]
    top = H
    n = len(base)
    out = lambda d: [(x, y + y0) for x, y in offset(base, d * sgn)]
    lo, belly, edge, inner = out(0.012), out(0.05), out(0.035), out(-0.05)
    cx, cy = 0.0, y0 + L * 0.66
    core = [(cx + (x - cx) * 0.45, cy + (y - cy) * 0.45) for x, y in inner]
    p.loft([
        [(lo[i][0], lo[i][1], top - 0.26 * H * fall[i]) for i in range(n)],
        [(belly[i][0], belly[i][1], top - 0.26 * H * fall[i] + 0.05 * H) for i in range(n)],
        [(edge[i][0], edge[i][1], top + 0.02 * H) for i in range(n)],
        [(inner[i][0], inner[i][1], top + 0.085 * H) for i in range(n)],
        [(core[i][0], core[i][1], top + 0.1 * H) for i in range(n)],
    ], color="berry")
    p.smooth()
    p.ramp_grid("berry_glaze", lambda s, t, co, nn: (food.lit(nn, 0.14, 0.52, 1.5), food.mirror(s * 5)))

    # ---- crust wall at the back, scalloped like the tart's lip
    b = math.radians(half_angle)
    cuts = 9
    wall = []
    for i in range(cuts):
        f = 2 * i / (cuts - 1) - 1
        a = b * 1.0 * f
        end = 0.7 if i in (0, cuts - 1) else 1.0
        bump = 1 + 0.045 * (1 if i % 2 else -0.6)
        prof = [(-0.06, 0.0), (0.08, 0.0), (0.13, 0.25), (0.14, 0.85), (0.1, 1.15 * bump), (0.02, 1.2 * bump), (-0.07, 1.1)]
        mid = 0.05
        wall.append([(math.sin(a) * (L + mid + (r - mid) * end), math.cos(a) * (L + mid + (r - mid) * end) + y0,
                      z * H * (0.95 if end < 1 and z > 0 else 1)) for r, z in prof])
    p.loft(wall, color="dough")
    p.smooth()
    p.ramp_grid("crust_bake", lambda s, t, co, nn: (
        0.34 + 0.24 * min(1.0, co.z / H) + (0.16 if round(t * (cuts - 1)) % 2 == 0 and co.z > H * 0.95 else 0), food.mirror(t * 2)))

    # ---- topping: a cream dollop, whole strawberries leaning on it, beads
    zt = top + 0.08 * H
    yb = y0 + L * 0.72
    p.lathe([(0.27, -0.03), (0.29, 0.04), (0.2, 0.12), (0.0, 0.17)], sides=10, at=(0, yb, zt), color="cream")
    p.smooth()
    p.ramp("cream", lambda co, nn: food.lit(nn, 0.3, 0.62))
    for x, y, ln, lean in ((0.02, 0.05, 0.44, (-8, 4)), (-0.24, -0.1, 0.37, (14, -16)), (0.22, -0.13, 0.35, (16, 15))):
        food.strawberry(p, (x, yb + y, zt + (0.12 if y > 0 else 0.0)), ln * rng.uniform(0.96, 1.05), rng, lean=lean, sink=0.12)
    for x, y, r in ((-0.03, -0.3, 0.062), (0.08, -0.37, 0.05), (-0.13, -0.39, 0.054)):
        food.bead(p, (x, yb + y, zt + r * 0.7), r, rng)
