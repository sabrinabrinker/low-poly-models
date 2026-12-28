"""Puffy round table: a smooth painted top set in a tufted, stuffed border, on a short column that
rises from a cloud: its foot is one full cushion of uneven lobes.

PrimaryColor: top and column (wood finish). AccentColor: the border. The cloud (Trim) is fixed.
Top 0.54 H, 4 studs across, footprint 4 x 4, for two or three chairs.
"""
import math

from lowpoly import sweets
from mathutils import Matrix


def build(lp, p, seed, primary="whitewash", accent="lavender"):
    k = sweets.Kit(p, "table", primary, accent)
    top = 2.70
    disc = lambda r, n: [(r * math.cos(math.tau * i / n), r * math.sin(math.tau * i / n)) for i in range(n)]
    k.slab(disc(1.70, 40), 0.24, (0, 0, top - 0.24), bevel=0.05)
    k.coat(0.90, 0.99, 0.09)
    k.roll(1.72, 0.25, 0.235, (0, 0, top - 0.225), 16, per=4, pinch=0.20, sides=7)
    with k.on("Primary"):
        k.spin([(0.34, 0.80, 0.55), (0.30, 1.05, 0.78), (0.27, 1.45, 0.90), (0.32, 1.85, 0.88), (0.62, 2.18, 0.76), (1.40, 2.38, 0.60), (1.62, top - 0.22, 0.50)], sides=18)
    # The cloud lies on the floor: uneven lobes in one skin, fullest round the column.
    around = [(math.radians(d), q, r) for d, q, r in ((8, 0.72, 0.55), (66, 0.80, 0.44), (120, 0.70, 0.56), (184, 0.78, 0.47), (240, 0.72, 0.54), (302, 0.78, 0.46))]
    k.puff([(0, 0, 0.56, 0.56)] + [(q * math.cos(d), q * math.sin(d), r, r) for d, q, r in around], 0.86, 0.17, Matrix.Translation((0, 0, 0.17)), n=52, k=10.0,
           steps=(0.34, 0.56, 0.74, 0.90, 0.98), behind=(0.90,), colour="Trim")
    for v in p.bm.verts:
        v.co.z = max(0.0, v.co.z)
    k.attach("TableTop", (0, 0, top))
    k.done((4, 4), [((0, 0, top - 0.24), (3.8, 2.0, 0.48)), ((0, 0, top - 0.24), (2.0, 3.8, 0.48)), ((0, 0, 1.1), (0.7, 0.7, 2.2)), ((0, 0, 0.45), (1.9, 1.9, 0.9))],
           surfaces=[("Top", (0, 0, top), (2.3, 2.3), None)])
