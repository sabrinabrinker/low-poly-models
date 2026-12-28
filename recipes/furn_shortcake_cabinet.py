"""Layered shortcake display cabinet: a two-tier cake as a dresser. The lower tier is sponge, cream,
sponge with two painted drawers and strawberry pulls; pillars like those of a wedding cake carry
the upper tier, whose icing runs down over the edge; a large strawberry sits in piped cream on top.
Two plushies for sale stand on scalloped mats between the tiers before a painted, boarded back.

PrimaryColor: sponge and pillars (wood finish). AccentColor: back, drawers, mats. Cream, strawberry
and leaves are fixed. Room for two at 2.46 x 2.58 x 2.4 each. Footprint 5.5 x 3.
"""
import math

from lowpoly import sweets
from lowpoly.sweets import plan

SLOTS = [(-1.23, 0.0), (1.23, 0.0)]
COUNTER, MAT = 1.56, 0.05


def build(lp, p, seed, primary="birch", accent="dustyPink"):
    k = sweets.Kit(p, "display", primary, accent)
    a, b, y0 = 2.63, 1.27, 0.08
    lid = COUNTER + MAT + 2.58 + 0.06
    k.cake(plan(2.65, b, 26, 7.0, (0, y0)), [("Primary", 0.0, 0.98, 0.05), ("Trim", 0.98, 1.20, 0.07), ("Primary", 1.20, COUNTER, 0.05)], waves=10)
    # Drawers let into the lower layer, with a strawberry each to pull them.
    f = y0 - b - 0.05
    for sx in (-1, 1):
        with k.on("Accent"):
            k.slab(sweets.rounded(1.02, 0.31, 12, 5.0), 0.16, bevel=0.05)
            k.coat(0.82, 0.99, 0.10)
        p.rotate((90, 0, 0)).move((sx * 1.14, f + 0.075, 0.51))
        k.strawberry((sx * 1.14, f - 0.105, 0.66), (0, -0.05, -1), 0.13, 0.29, sides=7, seeds=3, leaves=4, stem=False)
    # Pillars, back.
    for sx in (-1, 1):
        k.turned([(0.13, COUNTER - 0.10, 0.42), (0.135, COUNTER + 0.09, 0.90), (0.095, COUNTER + 0.17, 0.58), (0.115, COUNTER + 0.45, 0.86), (0.135, COUNTER + 1.2, 0.96), (0.105, lid - 0.34, 0.86), (0.09, lid - 0.22, 0.56), (0.13, lid - 0.12, 0.90), (0.135, lid + 0.08, 0.42)],
                 (sx * 2.60, -0.97, 0), sides=8)
    L, ya, yb, c = 2.42, 1.21, 1.34, 0.04
    p.loft([[(-L + c, ya, z), (L - c, ya, z), (L, ya + c, z), (L, yb - c, z), (L - c, yb, z), (-L + c, yb, z), (-L, yb - c, z), (-L, ya + c, z)] for z in (COUNTER - 0.12, lid + 0.10)], color="accent").smooth()
    k._uv(p.last, "beadboard", lambda f, v: (0.5 + v.co.x / (2 * L) * 0.98, min(1.0, max(0.0, (v.co.z - COUNTER) / (lid - COUNTER)))))
    # Upper tier.
    k.cake(plan(a, b, 26, 7.0, (0, y0)), [("Primary", lid, lid + 0.44, 0.05)], foot=False)
    k.icing(plan(a - 0.01, b - 0.01, 60, 7.0, (0, y0)), lid + 0.42, lid + 0.62, 20, drop=0.34, out=0.10, seed=3)
    top = lid + 0.62
    k.strawberry((0.16, 0.86, top + 0.86), (-0.22, -0.42, -0.86), 0.44, 0.96, sides=10, seeds=9)
    for x, y, r in ((-0.50, 0.90, 0.34), (0.52, 0.62, 0.30), (-0.16, 0.30, 0.27)):
        k.dollop((x, y, top - 0.03), r, r * 1.35, turn=x)
    # Mats: scalloped cloth.
    for sx, sy in SLOTS:
        with k.on("Accent"):
            k.slab(sweets.lobes(0.90, 6, 0.20, 4, 0.7), MAT, (sx, sy, COUNTER - 0.005), bevel=0.02)
            k.tone(lambda co, n: 0.86)
    k.attach("WallBack", (0, 1.5, 0))
    for i, (sx, sy) in enumerate(SLOTS):
        k.attach(f"Slot{i + 1}", (sx, sy, COUNTER + MAT))
    k.done((5.5, 3), [((0, y0, COUNTER / 2), (5.36, 2.70, COUNTER)), ((0, 1.33, (COUNTER + lid) / 2), (5.1, 0.22, lid - COUNTER)), ((0, y0, lid + 0.31), (5.4, 2.74, 0.62))]
           + [((sx * 2.60, -0.97, (COUNTER + lid) / 2), (0.27, 0.27, lid - COUNTER)) for sx in (-1, 1)], wall=True,
           surfaces=[("Top left", (-1.70, y0, top), (1.5, 2.2), None), ("Top right", (1.70, y0, top), (1.5, 2.2), None)])
