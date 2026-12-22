"""Croissant: a plump crescent of seven overlapping rolls, biggest in the
middle, each lip sitting proud of the next. Buttery pale seams, golden bellies
and caramel-toasted crowns.

One loft along a bent axis: every roll is a tucked start, a belly and a lip,
and the step down to the next roll is the seam.
"""
import math
import random

from lowpoly import food


def build(lp, p, seed, length=2.0, sides=12):
    rng = random.Random(seed)
    food.begin(p, "croissant")
    S = length / 2.0
    # one side from the middle out: (x, radius, baked 0 seam .. 1 belly)
    half = [(0.0, 0.43, 1.0), (0.17, 0.42, 0.9), (0.29, 0.375, 0.42),
            (0.295, 0.315, 0.0), (0.42, 0.335, 0.85), (0.57, 0.27, 0.42),
            (0.575, 0.215, 0.0), (0.68, 0.225, 0.85), (0.80, 0.17, 0.42),
            (0.805, 0.125, 0.0), (0.88, 0.135, 0.85), (0.97, 0.085, 0.6)]
    wob = [rng.uniform(0.97, 1.03) for _ in range(8)]
    stations = [(-x, r * wob[i // 3], b) for i, (x, r, b) in reversed(list(enumerate(half))) if i] + \
               [(x, r * wob[4 + min(3, i // 3)] if i > 2 else r, b) for i, (x, r, b) in enumerate(half)]
    rings, baked = [], []
    for x, r, b in stations:
        side = -1 if x < 0 else 1
        ax = abs(x)
        bend = 0.42 * ax ** 2.0          # ends curl toward the front
        turn = side * math.atan(0.84 * ax) * 0.8
        slant = 0.42 * min(1.0, ax / 0.29)  # wraps run diagonally across the back
        ring = []
        for i in range(sides):
            a = math.tau * i / sides
            y, z = r * 1.04 * math.cos(a), r * 0.95 * math.sin(a)
            z = max(z, -r * 0.62)       # flat, settled underside
            dx = side * slant * (-y) * 0.55 - side * slant * max(0.0, z) * 0.25
            wx = x + dx * math.cos(turn) + y * math.sin(turn)
            wy = -bend + y * math.cos(turn) - dx * math.sin(turn)
            ring.append((wx * S, (wy + 0.12) * S, (z + r * 0.62) * S))
        rings.append(ring)
        baked.append(b)
    # rounded nubs at both ends
    for idx, at0 in ((0, 0), (-1, len(rings))):
        c = [sum(v[k] for v in rings[idx]) / sides for k in range(3)]
        nxt = [sum(v[k] for v in rings[1 if idx == 0 else -2]) / sides for k in range(3)]
        tip = tuple(c[k] + (c[k] - nxt[k]) * 0.45 for k in range(3))
        if idx == 0:
            rings.insert(0, [tip]); baked.insert(0, 0.75)
        else:
            rings.append([tip]); baked.append(0.75)
    p.loft(rings, color="dough")
    p.smooth()
    k = len(rings) - 1

    def paint(s, t, co, n):
        b = baked[round(t * k)]
        if n.z < -0.7:
            return (0.62, food.mirror(s * 4))
        crown = max(0.0, n.z) ** 1.3
        u = 0.1 + 0.36 * b + 0.4 * b * crown - 0.08 * food.lit(n, 0, 1, 4)
        return (u, food.mirror(s * 4 + t * 3))

    p.ramp_grid("croissant", paint)
