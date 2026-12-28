"""Banana pillow: a plush banana as plump as a bolster that rocks on its belly, with a ribbon tied
round its middle.

PrimaryColor: the plush. AccentColor: the ribbon. The brown tips are fixed. For seats, tables and
shelves, footprint 2 x 1, 1.1 high.
"""
import math

from lowpoly import sweets


def build(lp, p, seed, primary="butter", accent="cream"):
    k = sweets.Kit(p, "small", primary, accent)
    pts, rad = [], []
    for i in range(13):
        t = -1 + 2 * i / 12
        d = math.radians(62 * t)
        pts.append((0.93 * math.sin(d), 0.0, 0.28 + 0.98 * (1 - math.cos(d))))
        rad.append(0.12 + 0.205 * math.cos(math.radians(78 * t)) ** 0.8)
    pts = [(-0.90, 0, 1.00), (-0.865, 0, 0.88)] + pts[1:-1] + [(0.845, 0, 0.83), (0.865, 0, 0.90)]
    rad = [0.075, 0.075] + rad[1:-1] + [0.085, 0.075]
    k.banana(pts, rad, tall=1.0, n=12, up=(0, 1, 0), ridge=0.05, tips=(1, 1), flat=0.0)
    # The ribbon: a flat band round the belly, a bow at the front.
    m = 16
    band = lambda x, r, u: [(x, (r + u) * math.cos(math.tau * i / m), max(0.0, 0.285 + (r + u) * math.sin(math.tau * i / m))) for i in range(m)]
    k.skin([band(-0.07, 0.33, -0.03), band(-0.085, 0.33, 0.012), band(0.0, 0.33, 0.028), band(0.085, 0.33, 0.012), band(0.07, 0.33, -0.03)])
    k.tone(lambda co, n: 0.80 + 0.12 * n.z)
    k.bow((0, -0.355, 0.36), 0.25)
    k.done((2, 1), [((0, 0, 0.45), (1.7, 0.6, 0.9))])
