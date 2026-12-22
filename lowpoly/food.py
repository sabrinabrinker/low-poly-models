"""Shared look for baked goods, so every pastry matches the last one.

The house style (references/STYLE.md, cozy bakery): puffy rounded forms,
broad painted colour with no fine texture noise, one painted key light from
the front-left and above, warm caramel in creases, soft highlights, and fruit
that varies a little in size and tilt. Recipes take their light, crust
painting, fruit and toppings from here instead of inventing their own.

    from lowpoly import food
    p.ramp("custard", lambda co, n: food.lit(n, 0.2, 0.6))
    food.blueberry(p, at, r, rng)

Colours come from the game's palette tiles by name: crust_bake, custard, jam,
cream, chocolate, blueberry, strawberry_skin, strawberry_cut, raspberry, leaf.
"""

import math

from .palette import strawberry_width

KEY = (-0.45, -0.5, 0.74)  # painted key light: front-left, above


def begin(p, category):
    """Start a baked good: its triangle budget, and shading soft enough that
    small round toppings with few sides still read as round."""
    p.category = category
    p.style["sharp_angle"] = 82


def lit(n, low=0.2, span=0.6, power=1.2):
    """Ramp position of a surface with normal n under the key light."""
    d = max(0.0, n.x * KEY[0] + n.y * KEY[1] + n.z * KEY[2])
    return low + span * d ** power


def mirror(x):
    """0..1 back and forth as x grows, so paint wrapped round a form has no seam."""
    return abs((x % 2) - 1)


def around(cycles, center=(0, 0)):
    """An `across` function for Prop.ramp: varies smoothly round a vertical axis."""
    return lambda co: mirror(math.atan2(co.y - center[1], co.x - center[0]) / math.pi * cycles)


def tilt(rng, degrees=12):
    return (rng.uniform(-degrees, degrees), rng.uniform(-degrees, degrees), 0)


def facing(polar, azimuth):
    """Rotation that points a piece's Z axis `polar` degrees from up, toward `azimuth`."""
    return (0, polar, azimuth)


# ---- fruit and toppings ----------------------------------------------------


def blueberry(p, at, r, rng, rot=None):
    """Plump berry (56 triangles) with a dark crown dimple. Stands on `at`."""
    p.lathe([(0.0, 0.0), (r * 0.62, r * 0.12), (r * 0.98, r * 0.55), (r * 0.95, r * 1.05), (r * 0.55, r * 1.42),
             (0.0, r * 1.3)], sides=7, at=at, rot=rot or tilt(rng), phase=rng.uniform(0, 45), color="blueberry")
    p.smooth()
    p.ramp_grid("blueberry", lambda s, t, co, n: (0.04 if t > 0.95 else lit(n, 0.25, 0.65), mirror(s * 2)))
    return p


def raspberry(p, at, r, rng):
    p.lathe([(r * 0.5, 0.0), (r * 0.9, r * 0.25), (r, r * 0.6), (r * 0.82, r * 1.0), (r * 0.4, r * 1.2),
             (0.0, r * 1.25)], sides=6, at=at, rot=tilt(rng), color="berry")
    p.smooth()
    p.pattern("raspberry", cell=r * 0.42)
    return p


def strawberry_half(p, tip, azimuth, length, phase):
    """Half a berry lying with its tip outward (azimuth in radians)."""
    W = length * 0.5
    prof = [(2 * W * strawberry_width(t), t * length) for t in (0.0, 0.2, 0.45, 0.7, 0.9, 1.0)]
    prof = [(0.0 if r < 1e-4 else r, z) for r, z in prof]
    p.lathe(prof, sides=6, arc=180, phase=phase, at=tip, rot=(-90, 0, math.degrees(azimuth) + 90),
            color="berry", cut_pattern="strawberry_cut")
    p.smooth()
    skin = [f for f in p.last if f not in p.cut]
    p.ramp_grid("strawberry_skin", lambda s, t, co, n: (mirror(s * 3), t), piece=skin)
    return p


def strawberry(p, at, length, rng, lean=(0, 0), sink=0.2):
    """Whole berry, tip down in `at`, green calyx up; about 150 triangles.
    lean tips it (degrees about X and Y)."""
    W = length * 0.46
    x, y, z = at
    ts = (0.08, 0.3, 0.58, 0.82, 0.96)
    prof = [(2 * W * strawberry_width(t), (t - sink) * length) for t in ts] + [(0.0, (0.95 - sink) * length)]
    p.lathe(prof, sides=8, at=at, phase=rng.uniform(0, 45), color="berry")
    p.smooth()
    p.ramp_grid("strawberry_skin", lambda s, t, co, n: (mirror(s * 4), min(1.0, (co.z - z) / length + sink)))
    body = list(p.last)
    # Calyx: a five-leaf star that hugs the shoulders and flicks up at the tips.
    top = (0.955 - sink) * length
    ro = W * 0.95
    star = []
    for i in range(5):  # broad rounded leaves: valley, shoulder, tip, shoulder
        for r, da in ((0.3, -36), (0.66, -17), (1.0, 0), (0.66, 17)):
            a = math.radians(72 * i + da)
            star.append((ro * r * math.cos(a), ro * r * math.sin(a)))
    p.prism(star, depth=length * 0.05, at=(x, y, z + top), rot=(90, 0, rng.uniform(0, 72)), color="leaf")
    p.warp(lambda co: (co.x, co.y, co.z + length * 0.13 * (math.hypot(co.x - x, co.y - y) / ro) ** 2))
    p.smooth()
    p.ramp("leaf", lambda co, n: 0.25 + 0.6 * min(1.0, math.hypot(co.x - x, co.y - y) / ro) * (1 if n.z > 0 else 0.3))
    leaf = list(p.last)
    if any(lean):
        p.rotate((lean[0], lean[1], 0), piece=body + leaf, center=at)
    return p


def bead(p, at, r, rng, ramp="berry_glaze"):
    """Small round berry or sugar pearl (36 triangles)."""
    p.lathe([(0.0, -r), (r * 0.86, -r * 0.45), (r * 0.9, r * 0.35), (0.0, r)], sides=6, at=at, phase=rng.uniform(0, 60), color="berry")
    p.smooth()
    p.ramp(ramp, lambda co, n: lit(n, 0.15, 0.7))
    return p


def chip(p, at, r, rng, rot=(0, 0, 0)):
    """Chocolate chip: a squat teardrop (46 triangles) sunk a little into the dough."""
    p.lathe([(r, -r * 0.1), (r * 0.92, r * 0.36), (r * 0.48, r * 0.76), (0.0, r * 1.02)], sides=8, at=at, rot=rot,
            phase=rng.uniform(0, 50), color="chocolate")
    p.smooth()
    p.ramp("chocolate", lambda co, n: lit(n, 0.12, 0.62, 1.6))
    return p
