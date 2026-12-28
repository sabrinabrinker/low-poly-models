"""Strawberry armchair: the whole seat is one stuffed strawberry, broad at the shoulders and narrow at
the foot, opened at the front for the seat; its rolled rim runs from the low front over the arms to
the crown, where five leaves and a stem lie over the back. Inside the back is quilted in soft
channels, with seeds for buttons, and a full cushion fills it.

PrimaryColor: the turned feet. AccentColor: the cushion. The strawberry's red, its seeds and
leaves are fixed, so it stays a strawberry in every colour. Footprint 3.5 x 3, seat top 0.34 H.
"""
import math

from lowpoly import sweets
from lowpoly.sweets import smooth


def build(lp, p, seed, primary="whitewash", accent="dustyPink"):
    k = sweets.Kit(p, "seating", primary, accent)
    R, sy, z0, deck, T = 1.72, 0.835, 0.36, 1.18, 0.33
    wide = [(z0, 0.60), (0.75, 0.76), (1.35, 0.90), (2.05, 0.985), (2.65, 1.0), (3.2, 0.96), (3.7, 0.87), (4.3, 0.74)]
    high = [(0, 1.30), (34, 1.36), (58, 1.98), (80, 2.36), (104, 2.62), (128, 3.38), (152, 3.98), (180, 4.16)]
    h = lambda d: smooth(high, d if d <= 180 else 360 - d)
    N = 32

    def at(d, z, inset=0.0):
        r, a = R * smooth(wide, z), math.radians(d)
        return ((r - inset) * math.sin(a), -(r * sy - inset) * math.cos(a), z)

    D = [360 * i / N for i in range(N)]
    out = [[at(d, z0 + (h(d) - z0) * t, i) for d in D] for t, i in ((0, 0.14), (0.05, 0.02), (0.22, 0), (0.45, 0), (0.68, 0), (0.87, 0), (0.97, 0.015))]
    rim = [[(*at(d, h(d), T * i)[:2], h(d) + u) for d in D] for i, u in ((0.22, 0.09), (0.55, 0.13), (0.90, 0.06))]

    def lining(d, s):
        back = max(0.0, -math.cos(math.radians(d)))
        x, y, _ = at(d, h(d), T + 0.03 + 0.15 * back * math.sin(math.pi * min(1, s * 1.1)) - 0.045 * (D.index(d) % 2) * (0.2 + back))
        return (x, y, deck + (h(d) - deck) * s)

    with k.on("Berry"):
        k.skin(out + rim + [[lining(d, s) for d in D] for s in (0.80, 0.45, 0.15, 0.0)] + [[(0, 0, deck)]])
    g = p.grid

    def cloth(co, n):
        return 0.80 + 0.12 * n.z - 0.32 * max(0.0, 1 - (co.z - z0) / 0.45) ** 1.5

    k.tone(cloth, relief=0.18)
    layer = p.tu
    for f in p.last:
        for loop in f.loops:
            _, _, j, i = g[loop.vert]
            if j >= 10:  # inside: deep where the cushion sits, a soft valley between the channels
                loop[layer] = max(0.05, 0.80 - (0.0, 0.05, 0.30, 0.50, 0.55)[min(4, j - 10)] - 0.12 * (i % 2))

    # Seeds in staggered rows outside, and as buttons in the padding of the back.
    for z, m, first in ((0.86, 9, 0), (1.55, 10, 18), (2.25, 11, 0), (2.95, 9, 20), (3.55, 9, 0)):
        for i in range(m):
            d = (first + 360 * i / m) % 360
            if z < h(d) - 0.30:
                q, u, v = at(d, z), at(d + 1, z), at(d, z + 0.02)
                a, b = [u[i] - q[i] for i in range(3)], [v[i] - q[i] for i in range(3)]
                n = (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
                k.kernel(q, n, 0.27, rim=6)
    for x, z in ((-0.62, 3.05), (0.62, 3.05), (0.0, 2.72), (0.0, 3.42), (-0.60, 2.36), (0.60, 2.36)):
        d = 180 - math.degrees(math.asin(x / 1.22))
        s = (z - deck) / (h(d) - deck)
        back = max(0.0, -math.cos(math.radians(d)))
        q = at(d, h(d), T + 0.03 + 0.15 * back * math.sin(math.pi * min(1, s * 1.1)))
        k.kernel((x, q[1] - 0.005, z), (-x * 0.7, -1, 0.05), 0.25, rim=6)

    # Leaves and stem over the crown.
    cx, cy, cz = 0, at(180, 4.16, T * 0.55)[1], 4.16 + 0.15
    with k.on("Leaf"):
        for wx, wy, wz, L in ((1, -0.12, -0.10, 1.06), (-1, -0.12, -0.10, 1.06), (0.50, -0.80, -0.62, 0.86), (-0.50, -0.80, -0.62, 0.86), (0.62, 0.62, -0.52, 0.84), (-0.62, 0.62, -0.52, 0.84)):
            k.leaf((cx, cy, cz - 0.02), (wx, wy, wz), L, 0.52, droop=0.26, shade=0.74)
        k.cord(sweets.curve([(0, cy, cz - 0.10), (0.02, cy, cz + 0.16), (0.13, cy + 0.03, cz + 0.36)], 4), [0.125, 0.10, 0.09, 0.105], sides=7, shade=0.68)

    k.cushion(1.17, 0.99, 0.46, (0, -0.10, deck - 0.02), n=24, e=2.7, dome=0.10, paint=lambda co, n: 0.74 + 0.18 * n.z - 0.25 * max(0.0, 1 - (co.z - deck) / 0.2))
    for sx in (-1, 1):
        for sq in (-1, 1):
            k.turned([(0.14, 0.0, 0.40), (0.23, 0.07, 0.75), (0.24, 0.18, 0.94), (0.17, 0.29, 0.60), (0.21, z0 + 0.06, 0.45)], (sx * 0.68, sq * 0.56, 0), sides=8)
    k.attach("SeatAnchor", (0, -0.2, 1.7))
    k.done((3.5, 3), [((0, -0.30, 0.85), (2.5, 2.2, 1.7)), ((0, 1.02, 2.05), (2.7, 0.75, 4.1)), ((-1.42, 0.05, 1.2), (0.56, 1.9, 2.4)), ((1.42, 0.05, 1.2), (0.56, 1.9, 2.4))],
           surfaces=[("Seat", (0, -0.25, 1.70), (1.6, 1.2), None)])
