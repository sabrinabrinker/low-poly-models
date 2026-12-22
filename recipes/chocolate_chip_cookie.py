"""Chocolate chip cookie: a thick, soft, slightly uneven round with a golden
middle and toasted rim, and oversized chocolate chips set at easy angles.
"""
import math
import random

from lowpoly import food


def build(lp, p, seed, diameter=1.3, chips=9):
    rng = random.Random(seed)
    food.begin(p, "cookie")
    R = diameter / 2
    H = R * 0.44
    prof = [(0.88, 0.0), (1.0, 0.3), (0.99, 0.66), (0.85, 0.95), (0.45, 1.03), (0.0, 1.05)]
    p.lathe([(r * R, z * H) for r, z in prof], sides=19, color="dough")
    f = [rng.uniform(0, math.tau) for _ in range(4)]

    def soft(co):
        a, r = math.atan2(co.y, co.x), math.hypot(co.x, co.y) / R
        k = 1 + 0.03 * math.sin(3 * a + f[0]) + 0.022 * math.sin(5 * a + f[1])
        lift = H * (0.07 * math.sin(2 * a + f[2]) + 0.06 * math.sin(4 * a + f[3])) * min(1.0, r * 1.5) if co.z > H * 0.4 else 0.0
        return (co.x * k, co.y * k, co.z + lift)

    p.warp(soft)
    p.smooth()

    def bake(co, n):
        r = math.hypot(co.x, co.y) / R
        if n.z < -0.6:
            return 0.62
        a = math.atan2(co.y, co.x)
        blush = max(0.0, math.sin(2 * a + f[2]) * math.sin(5 * r + f[3]))
        return 0.3 + 0.36 * min(1.0, r) ** 3 + 0.14 * blush + 0.16 * (1 - food.lit(n, 0, 1))

    p.ramp("crust_bake", bake, across=food.around(3))

    # chips: an even sunflower scatter, loosened, with sizes and tilts varied
    turn = rng.uniform(0, 360)
    for i in range(chips):
        d = 0.8 * math.sqrt((i + 0.35) / (chips - 0.4)) + rng.uniform(-0.03, 0.03)
        az = turn + 137.5 * i + rng.uniform(-8, 8)
        a = math.radians(az)
        z = H * (1.05 - 0.12 * max(0.0, d - 0.45) / 0.3)
        food.chip(p, (math.cos(a) * d * R, math.sin(a) * d * R, z), R * 0.16 * rng.uniform(0.86, 1.14), rng,
                  rot=food.facing(26 * max(0.0, d - 0.35) / 0.4 + rng.uniform(0, 8), az))
