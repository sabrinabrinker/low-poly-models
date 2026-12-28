"""Curved banana sofa: one large stuffed banana bends round two guests, it is back and arms at once,
thick behind them and tapering to its brown tips at the front. Seat and border are full and cream
coloured like pudding, two cushions in broad stripes lie on it.

PrimaryColor: the banana. AccentColor: the stripes. Cream and the brown of tips and feet are fixed.
Footprint 6 x 3, 4.5 studs clear for two guests, seat top 0.34 H.
"""
from lowpoly import sweets
from lowpoly.sweets import plan


def build(lp, p, seed, primary="butter", accent="butter"):
    k = sweets.Kit(p, "seating", primary, accent)
    with k.on("Cocoa"):
        for sx in (-1, 1):
            for y in (-0.88, 0.88):
                k.spin([(0.17, 0.0, 0.50), (0.25, 0.07, 0.80), (0.24, 0.18, 0.92), (0.18, 0.36, 0.55)], (sx * 2.05, y, 0), sides=9)
    # The pudding: a fuller belly than a box, rounder at the front.
    k.cake(plan(2.46, 1.14, 30, 3.4, (0, -0.18)), [("Trim", 0.26, 1.34, 0.10)], wave=0.0, top=0.16)
    half = [(2.70, -1.27, 2.96), (2.70, -1.22, 2.77), (2.68, -1.04, 2.46), (2.62, -0.60, 2.16), (2.42, 0.12, 2.02), (1.78, 0.62, 2.00), (0.92, 0.84, 2.02), (0, 0.90, 2.04)]
    rad = [0.10, 0.12, 0.20, 0.32, 0.44, 0.52, 0.56, 0.57]
    left = [(-x, y, z) for x, y, z in half]
    left[0] = (-2.71, -1.29, 3.10)  # the stalk is longer than the blossom end
    # the same line with twice as many points where it bends, so that it is round from above
    pts, r = left + list(reversed(half[:-1])), rad + list(reversed(rad[:-1]))
    m = 2 * len(pts) - 1
    line = [tuple(q) for q in sweets.curve(pts, m)]
    thick = [q.x for q in sweets.curve([(q, 0, 0) for q in r], m)]
    k.banana(line, thick, tall=1.62, n=15, ridge=0.10, tips=(2, 2))
    for sx in (-1, 1):
        k.cushion(1.13, 0.92, 0.44, (sx * 1.13, -0.42, 1.27), n=20, e=5.0, dome=0.10)
        k.lay(lambda co: (co.x - sx * 1.13, co.y), "stripes", 0.115)
    for i, sx in enumerate((-1, 1)):
        k.attach(f"SeatAnchor{i + 1}", (sx * 1.17, -0.42, 1.7))
    k.done((6, 3), [((0, -0.35, 0.85), (4.5, 2.1, 1.7)), ((0, 0.90, 1.5), (4.9, 1.05, 3.0))] + [((sx * 2.62, -0.35, 1.25), (0.62, 1.8, 2.5)) for sx in (-1, 1)],
           surfaces=[("Seat", (0, -0.42, 1.70), (4.0, 1.3), None)])
