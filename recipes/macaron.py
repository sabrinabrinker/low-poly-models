"""Macaron: two smooth domed shells with ruffled feet around a plump band of
cream. Each shell and its foot are one lathe; the ruffle is a gentle in-out
warp, so it reads as a soft frill without extra rings.
"""
import math
import random

from lowpoly import food


def build(lp, p, seed, diameter=1.2, shell="macaron", filling="cream", sides=24):
    rng = random.Random(seed)
    food.begin(p, "macaron")
    R = diameter / 2
    H = R * 0.56  # height of one shell with its foot
    gap = R * 0.33

    # one shell, foot down: (radius, height, position on the shell ramp or None for the foot)
    prof = [(0.86, 0.0), (0.99, 0.05), (1.015, 0.18), (0.965, 0.27), (1.0, 0.34), (0.99, 0.52), (0.84, 0.8), (0.48, 0.97), (0.0, 1.02)]

    def make(z0, up, slope):
        phase = rng.uniform(0, math.tau)
        pts = [(r * R, z0 + up * z * H) for r, z in prof]
        if up < 0:
            pts.reverse()
        p.lathe(pts, sides=sides, color="cream")

        def ruffle(co):
            h = (co.z - z0) * up / H
            r = math.hypot(co.x, co.y)
            if not 0.03 < h < 0.24 or r < R * 0.5:
                return (co.x, co.y, co.z + slope * co.x)
            i = round((math.atan2(co.y, co.x) % math.tau) / math.tau * sides)
            k = 1 + (0.014 if i % 2 else -0.012) + 0.008 * math.sin(i * 2.4 + phase)
            return (co.x * k, co.y * k, co.z + slope * co.x + H * 0.018 * math.sin(i * 1.7 + phase))

        p.warp(ruffle)
        p.smooth()
        k = len(prof) - 1

        def paint(s, t, co, n):
            i = round((t if up > 0 else 1 - t) * k)
            if i <= 2:  # foot: paler, airy
                u = 0.58 + (0.24 if round(s * sides) % 2 else -0.16)
            elif i == 3:
                u = 0.12  # tucked shadow above the foot
            else:
                u = food.lit(n, 0.12, 0.5, 1.1)
            return (u, food.mirror(s * 4))

        p.ramp_grid(shell, paint)

    base = H * 1.02
    make(base, -1, 0.0)
    # cream: a soft bulge just inside the feet, with a slow wave
    c0 = base - H * 0.03
    wob = rng.uniform(0, math.tau)
    p.lathe([(R * 0.84, c0), (R * 0.93, c0 + gap * 0.3), (R * 0.93, c0 + gap * 0.75), (R * 0.84, c0 + gap * 1.1)], sides=20, color="cream")
    p.warp(lambda co: (co.x * (1 + 0.012 * math.sin(3 * math.atan2(co.y, co.x) + wob)), co.y * (1 + 0.012 * math.sin(3 * math.atan2(co.y, co.x) + wob)), co.z))
    p.smooth()
    p.ramp_grid(filling, lambda s, t, co, n: ([0.1, 0.42, 0.52, 0.15][round(t * 3)] + 0.12 * food.lit(n, 0, 1), food.mirror(s * 4)))
    make(base + gap, 1, 0.035)
