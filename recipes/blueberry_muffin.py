"""Blueberry muffin: a big soft dome that mushrooms over a pleated paper case,
broadly painted from pale gold to toasted, with plump blueberries pushed into
the top.
"""
import math
import random

from lowpoly import food


def build(lp, p, seed, diameter=1.35, berries=9, pleats=18):
    rng = random.Random(seed)
    food.begin(p, "muffin")
    R = diameter / 2
    case_h = R * 0.92

    # ---- paper case: one zigzag ring of pleats, wider at the top
    p.lathe([(R * 0.62, 0.0), (R * 0.84, case_h)], sides=pleats * 2, color="dough")

    def pleat(co):
        i = round((math.atan2(co.y, co.x) % math.tau) / math.tau * pleats * 2)
        k = 1.035 if i % 2 else 0.95
        return (co.x * k, co.y * k, co.z)

    p.warp(pleat)
    p.smooth()
    p.ramp_grid("wrapper", lambda s, t, co, n: ((0.62 if round(s * pleats * 2) % 2 else 0.16) + 0.2 * t, food.mirror(s * 6)))

    # ---- dome with a rolled overhang and a few broad lumps
    z0 = case_h * 0.9
    dome_h = R * 0.98
    prof = [(0.76, 0.0), (0.98, 0.1), (1.04, 0.26), (0.93, 0.55), (0.62, 0.86), (0.26, 0.99), (0.0, 1.0)]
    p.lathe([(r * R, z0 + z * dome_h) for r, z in prof], sides=20, color="dough")
    f1, f2 = rng.uniform(0, math.tau), rng.uniform(0, math.tau)

    def lump(co):
        a = math.atan2(co.y, co.x)
        h = (co.z - z0) / dome_h
        k = 1 + (0.03 * math.sin(3 * a + f1) + 0.022 * math.sin(5 * a + f2)) * (1 - 0.5 * h)
        return (co.x * k, co.y * k, co.z + dome_h * 0.035 * math.sin(2 * a + f2) * min(1.0, h * 3) * min(1.0, math.hypot(co.x, co.y) / (R * 0.5)))

    p.warp(lump)
    p.smooth()

    def bake(co, n):
        h = (co.z - z0) / dome_h
        if h < 0.06:
            return 0.85  # warm shadow where the top rolls over the case
        rim = max(0.0, 1 - abs(h - 0.22) / 0.3)
        a = math.atan2(co.y, co.x)
        patch = max(0.0, math.sin(3 * a + f1) * math.sin(7 * h + f2 + a))  # broad toasted blushes
        return 0.24 + 0.36 * rim + 0.2 * h ** 3 + 0.2 * patch + 0.12 * (1 - food.lit(n, 0, 1))

    p.ramp("crust_bake", bake, across=food.around(3))

    # ---- blueberries, half sunk and facing out from the dome
    spots = [(8, 40)]
    spots += [(36, 360 * i / 3 + 15) for i in range(3)]
    spots += [(63, 360 * i / 5 - 52) for i in range(max(0, berries - 4))]
    for polar, az in spots:
        polar += rng.uniform(-4, 4)
        az += rng.uniform(-9, 9)
        r = R * 0.15 * rng.uniform(0.88, 1.12)
        a, q = math.radians(az), math.radians(polar)
        rad, up = R * 0.97 * math.sin(q), z0 + dome_h * (0.14 + 0.86 * math.cos(q))
        sink = r * 0.4
        at = (math.cos(a) * (rad - math.sin(q) * sink), math.sin(a) * (rad - math.sin(q) * sink), up - math.cos(q) * sink)
        food.blueberry(p, at, r, rng, rot=food.facing(polar, az))
