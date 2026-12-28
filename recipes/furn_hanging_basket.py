"""Hanging flower basket: a round wicker bowl on three ropes that meet in a wooden ring, full of
leaves and big open flowers, with four tendrils falling over its rim.

PrimaryColor: wicker, ropes, ring. AccentColor: the flowers. Leaf and the cream (Trim) of their
middles and of the small daisies are fixed. It hangs from the ceiling: the ring's top is the
highest point, 4.1 studs above the lowest leaf. Footprint 2.5 x 2.5.
"""
import math
import random

from lowpoly import cozy

N = 20


def build(lp, p, seed, primary="honey", accent="dustyPink"):
    k = cozy.Kit(p, "plant", primary, accent)
    rng = random.Random(seed)
    z0, coils, ch = 0.56, 3, 0.27
    rim = z0 + coils * ch
    R = lambda z: 0.40 + 0.50 * max(0.0, (z - z0) / (rim - z0)) ** 0.62

    def ring(z, out):
        return [((R(z) + out) * math.cos(math.tau * i / N), (R(z) + out) * math.sin(math.tau * i / N), z) for i in range(N)]

    k.woven(ring, z0, coils, ch, inner=0.10, floor=rim - 0.12)
    k.turned([(0.0, z0 - 0.15, 0.6), (0.10, z0 - 0.12, 0.8), (0.12, z0 - 0.05, 0.9), (0.24, z0 - 0.01, 0.7), (0.36, z0 + 0.03, 0.45)], (0, 0, 0), sides=10)
    k.cord([(1.0 * R(rim) * math.cos(math.tau * i / N), R(rim) * math.sin(math.tau * i / N), rim + 0.02) for i in range(N)], 0.085, sides=5, closed=True, rope=True, ref=(0, 0, 1), colour="primary")

    # Ropes: from the rim to the ring, each with a knot at the basket.
    peak = 3.82
    for i in range(3):
        a = math.radians(90 + 120 * i)
        c, s = math.cos(a), math.sin(a)
        r = R(rim) + 0.02
        k.cord([(c * (r + 0.03), s * (r + 0.03), rim - 0.16), (c * (r + 0.07), s * (r + 0.07), rim + 0.05), (c * r * 0.93, s * r * 0.93, rim + 0.55), (c * r * 0.45, s * r * 0.45, rim + 1.55), (c * 0.07, s * 0.07, peak - 0.10)],
               [0.075, 0.07, 0.045, 0.045, 0.05], sides=5, rope=True, colour="primary")
    k.turned([(0.05, peak - 0.24, 0.5), (0.13, peak - 0.17, 0.85), (0.14, peak - 0.06, 0.95), (0.08, peak + 0.02, 0.7), (0.0, peak + 0.03, 0.7)], (0, 0, 0), sides=10)
    k.cord([(0.13 * math.cos(math.tau * i / 12), 0, peak + 0.13 + 0.13 * math.sin(math.tau * i / 12)) for i in range(12)], 0.045, sides=5, closed=True, rope=False, ref=(0, 1, 0), colour="primary")
    k.tone(lambda co, n: 0.75 + 0.2 * n.z, tile="wood")

    # Planting: a mound, flowers looking outwards and up, tendrils.
    k.greens((0, 0, rim + 0.08), (0.88, 0.88, 0.50), 36, 0.46, low=-0.12, seed=seed)
    for i, (turn, up, r, kind) in enumerate([(-90, 22, 0.29, 0), (-38, 34, 0.25, 1), (15, 20, 0.28, 0), (66, 36, 0.24, 1), (112, 20, 0.28, 0), (163, 34, 0.25, 1), (215, 20, 0.28, 0),
                                            (-65, 66, 0.27, 0), (60, 74, 0.27, 0), (180, 68, 0.25, 0), (-10, 88, 0.25, 1)]):
        a, e = math.radians(turn), math.radians(up)
        d = (math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))
        at = (d[0] * 0.95, d[1] * 0.95, rim + 0.10 + d[2] * 0.54)
        k.blossom(at, (d[0], d[1], d[2] + 0.35), r, *(("Accent", "Trim") if kind == 0 else ("Trim", "Accent")), turn=rng.random())
    for i, (turn, drop) in enumerate(((-118, 0.98), (-12, 0.78), (88, 0.95), (190, 0.80))):
        a = math.radians(turn)
        c, s = math.cos(a), math.sin(a)
        way = [(c * 0.70, s * 0.70, rim + 0.20), (c * 1.00, s * 1.00, rim + 0.16), (c * 1.09, s * 1.09, rim - 0.18), (c * 1.03, s * 1.03, rim - 0.18 - drop * 0.5), (c * 1.06, s * 1.06, rim - 0.12 - drop)]
        with k.on("Leaf"):
            pts = cozy.curve(way, 7)
            k.cord(pts, [0.035] * 5 + [0.028, 0.012], sides=4, shade=0.45)
            for j in range(2, 7):
                q = 1 if j % 2 else -1
                side = (-s * q * 0.9 + c * 0.35, c * q * 0.9 + s * 0.35, -0.55)
                k.leaf(pts[j], side if j < 6 else (c * 0.1, s * 0.1, -1), 0.27, 0.66, up=(c, s, 0.4), droop=0.1, shade=0.70)

    k.attach("CeilingHook", (0, 0, peak + 0.30))
    k.done((2.5, 2.5), [((0, 0, rim * 0.62 + 0.2), (1.9, 1.9, rim * 0.9 + 0.5))])
