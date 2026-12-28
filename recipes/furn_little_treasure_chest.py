"""Little treasure chest (Little Treasures): a small round-cornered blanket chest for the things one keeps. Three
courses of boards, each with its own soft edge, on bun feet; a quilted lining swells out of the gap
under the lid, which carries a buttoned cushion with piping, so that the chest is also a table for small
things. A ribbon runs over the front with a bow on the lid's edge, and below it hangs a gilded heart: the
clasp. Rope handles at the sides.

PrimaryColor: the wood. AccentColor: cushion, ribbon, bow. Lining, piping, ropes (Trim) and the clasp (Honey) are fixed.
Footprint 3.5 x 2.
"""
import math

from mathutils import Matrix, Vector

from lowpoly import treasures
from lowpoly.treasures import curve, heart, plan


def build(lp, p, seed, primary="honey", accent="dustyPink"):
    k = treasures.Kit(p, "storage", primary, accent)
    k.ceiling = 4600
    foot, W, D = 0.24, 1.60, 0.82

    def course(a, b, z, h, row, bevel=0.05):
        """One course of boards round the box, grain along the walls."""
        out = plan(a, b, 28, 7.0)
        k.slab(out, h, (0, 0, z), bevel=bevel, row=row)
        way = [0.0]
        for q, r in zip(out, out[1:] + out[:1]):
            way.append(way[-1] + math.dist(q, r))
        spot = lambda v: min(range(len(out)), key=lambda i: math.dist(out[i], v.co.xy))
        along = lambda v: abs((way[spot(v)] / way[-1] * 4 + 1 + 0.37 * row) % 2 - 1)  # there and back: no joint
        k._uv([f for f in p.last if abs(f.normal.z) < 0.35], f"board{row % 2}", lambda f, v: (along(v), min(1.0, max(0.0, (v.co.z - z) / h))))

    for sx in (-1, 1):
        for sy in (-1, 1):
            k.turned([(0.13, 0.0, 0.42), (0.21, 0.06, 0.78), (0.225, 0.15, 0.97), (0.15, 0.22, 0.58), (0.19, foot + 0.05, 0.45)], (sx * 1.28, sy * 0.56, 0), sides=9)
    course(W + 0.03, D + 0.03, foot, 0.20, 0, 0.06)  # plinth
    for i in range(3):
        course(W - 0.04 + 0.015 * i, D - 0.04 + 0.015 * i, foot + 0.18 + 0.33 * i, 0.345, i + 1, 0.035)
    top = foot + 0.18 + 0.33 * 3 + 0.015

    # Lining: one quilted roll that swells between box and lid.
    n = 60
    dense = treasures.plan(W - 0.12, D - 0.12, n, 6.0)
    pull = [math.sin(math.pi * i / 3) ** 2 for i in range(n)]
    ring = lambda d, z: [(x, y, z) for x, y in treasures.grow(dense, [d + 0.055 * q for q in pull] if d > 0 else d)]
    with k.on("Trim"):
        k.skin([ring(-0.05, top - 0.02), ring(0.055, top + 0.015), ring(0.075, top + 0.065), ring(0.055, top + 0.115), ring(-0.05, top + 0.15)])
        g = p.grid
        k._uv(p.last, "cloth", lambda f, v: (((0.4, 0.80, 0.95, 0.88, 0.4)[g[v][2]] - 0.26 * (1 - pull[g[v][3]]) * (0 < g[v][2] < 4)), 0.5))
    lid = top + 0.13
    course(W + 0.05, D + 0.05, lid, 0.22, 2, 0.07)
    # Cushion on the lid: grid with nine buttons, piping round the seam.
    us = (-1, -0.90, -0.60, -0.30, 0, 0.30, 0.60, 0.90, 1)
    vs = (-1, -0.84, -0.40, 0, 0.40, 0.84, 1)
    k.tufted(W - 0.06, D - 0.05, 0.20, 0.10, Matrix.Translation((0, 0, lid + 0.32)), us, vs, [(2, 2), (4, 2), (6, 2), (2, 4), (4, 4), (6, 4)], sag=0.0, dip=0.07, base=0.82, pipe=0.045, corner=0.20)

    # Ribbon down the front, over the lid's edge; the bow; the clasp under it.
    front = lambda z: k.front(0.0, z)[0].y
    pts = [(front(z) if z < lid - 0.02 or z > lid + 0.02 else front(lid + 0.1), z) for z in (foot + 0.03, foot + 0.12, foot + 0.24, foot + 0.60, foot + 0.95, top - 0.04, top + 0.065, lid + 0.03, lid + 0.11, lid + 0.19)]
    w = 0.13
    for sx in (0,):
        rows = []
        for y, z in pts:
            rows.append([(sx - w, y - 0.012, z), (sx - w * 0.7, y - 0.040, z), (sx + w * 0.7, y - 0.040, z), (sx + w, y - 0.012, z), (sx, y + 0.02, z)])
        k.skin(rows)
        g2 = p.grid
        k._uv(p.last, "cloth", lambda f, v: ((0.62, 0.90, 0.90, 0.62, 0.3)[g2[v][3]] - 0.22 * (g2[v][2] in (2, 6)), 0.5))
    y = front(lid + 0.11)
    k.ribbon((0, y - 0.005, lid + 0.12), 0.62, droop=0.18)
    M = Matrix.Translation((0, front(top - 0.24) - 0.01, top - 0.25)) @ k.face((0, -1, 0))
    k.plump(heart(0.42, 0, 0, 22), 0.050, 0.0, M, "Honey", steps=((0.60, 0.95), (0.88, 0.62)), shade=0.88, edge=0.07)
    with k.on("Honey"):
        k.cord([(-0.075, front(top - 0.06) - 0.03, top - 0.12), (-0.07, front(top - 0.06) - 0.055, top + 0.0), (0.0, front(top - 0.06) - 0.06, top + 0.05), (0.07, front(top - 0.06) - 0.055, top + 0.0), (0.075, front(top - 0.06) - 0.03, top - 0.12)], 0.024, sides=5, ref=(0, 1, 0), shade=0.86)
    k.plump(treasures.ellipse(0.034, 0.034, 0, 0.03, 8), 0.014, 0.0, M @ Matrix.Translation((0, 0, 0.082)), "Primary", steps=((0.8, 1.0),), shade=0.40)

    # Rope handles on turned blocks.
    for s in (-1, 1):
        z, x = foot + 0.80, k.cast((s * 9, 0, foot + 0.80), (-s, 0, 0))[0].x
        for yy in (-0.30, 0.30):
            k.knob((x - s * 0.01, yy, z), 0.075, way=(s, 0, 0), sides=8)
        with k.on("Trim"):
            k.cord(curve([(x + s * 0.045, -0.30, z), (x + s * 0.085, -0.25, z - 0.15), (x + s * 0.095, 0, z - 0.24), (x + s * 0.085, 0.25, z - 0.15), (x + s * 0.045, 0.30, z)], 11), 0.042, sides=6, rope=True, ref=(1, 0, 0), turns=2)
    for v in p.bm.verts:  # the bow stands out in front: the box moves back into the footprint
        v.co.y += 0.075
    high = lid + 0.32 + 0.17
    k.done((3.5, 2), [((0, 0.075, high / 2), (3.3, 1.74, high))], surfaces=[("Lid", (0, 0.10, high), (2.3, 1.0), None)])
