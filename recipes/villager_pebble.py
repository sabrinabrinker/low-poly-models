"""Pebble, the otter: sociable, adventurous, collects everything the river leaves
behind. A sibling of the approved walking plushies in sandy brown with a broad
cream face, whisker freckles, tiny low ears, paws a size too large and a thick
round tail. A striped powder-blue sailor shirt with a square collar, a mustard
necktie, and a pink scallop shell worn by the ear.

Own manner, for later clips: rolls a pebble between the paws, holds finds up to
the light, waves with the whole arm.
"""

import math

import numpy as np
from mathutils import Euler, Vector

from lowpoly import plush, sewn

SAND = ["#8C6848", "#A98461", "#C39F7B", "#D7BA9A", "#EBD8C0"]
CREAM = ["#CDB08A", "#E3CCA8", "#F2E2C6", "#FAF0DE", "#FFFBF2"]
BLUE = ["#7393B4", "#90AFCB", "#ACC7DD", "#C6DAEA", "#E2EEF6"]
DEEP = ["#4C6788", "#6482A3", "#7F9CBA", "#9FB7CF", "#C5D5E4"]
MUSTARD = ["#A5782A", "#C2943F", "#D9AE58", "#E8C67F", "#F6E0B0"]
WHITE = "#FFFAEE"
MUZZLE, MIDDLE = plush.toward(0, -0.94, -0.28), (0, 0.012, 0.745)
TAIL = [(0, 0.19, 0.245), (0.012, 0.245, 0.21), (0.04, 0.315, 0.17), (0.085, 0.385, 0.138), (0.165, 0.43, 0.125), (0.24, 0.455, 0.13), (0.285, 0.466, 0.137), (0.296, 0.468, 0.139)]


def skull():
    def crown(d, q):  # broad and low
        return (q.x * (1 - 0.02 * max(0.0, d.z) ** 1.3), q.y * (0.96 if d.y < 0 else 1.0), q.z * (0.94 if d.z < 0 else 0.99))

    return plush.former(MIDDLE, (0.274, 0.236, 0.236), MUZZLE, shape=crown, bumps=[
        (plush.toward(0.2, -0.93, -0.3), (15, 14), (0, -0.034, -0.002), 2.2), (plush.toward(-0.2, -0.93, -0.3), (15, 14), (0, -0.034, -0.002), 2.2),
        (plush.toward(0, -0.95, -0.14), (13, 12), (0, -0.02, 0), 2),
        (plush.toward(0.88, -0.34, -0.4), (34, 30), 0.036, 2), (plush.toward(-0.88, -0.34, -0.4), (34, 30), 0.036, 2),
        (plush.toward(0, -0.78, -0.63), (26, 13), (0, -0.028, 0.002), 2)])


def edge(a):
    """The cream face: an even broad oval that runs out below the eyes."""
    up, side = math.sin(math.radians(a)), math.cos(math.radians(a)) ** 2
    return 21 + 17 * side * plush.smoothstep(0.7, -0.1, up) + 5 * plush.smoothstep(0.0, -1.0, up)


def share(k):
    return lambda a: k * edge(a)


def beyond(k, back):
    return lambda a: edge(a) + (back - edge(a)) * k


RINGS = (0, share(0.38), share(0.72), edge, beyond(0.24, 62), beyond(0.55, 68), beyond(0.8, 72), 76, 90, 104, 120, 138, 158, 180)


def ear(net, s, hole, form):
    """A small round cup, low at the side of the head."""
    def soft(t):
        return math.sqrt(max(0.03, 1 - (max(0.0, t - 0.35) / 0.655) ** 2))

    turn = Euler([math.radians(a) for a in (-4, 52, 10)], "XYZ").to_matrix()
    place = sewn.blade((0.232, 0.012, 0.825), turn, 0.088, lambda t: 0.052 * soft(t), lambda t: 0.038 * soft(t) ** 0.7, dish=0.35, fill=(0.6, 0.9), root=0.3, inner=lambda t: 0.62 - 0.3 * plush.smoothstep(0.5, 0.95, t))
    sewn.leaf(net, s, hole, form, place, (0.12, 0.32, 0.54, 0.72, 0.87, 0.96), MIDDLE, lining=(2, 4))


def tail(net, hole):
    """Thick, tapering, round at the end, resting to one side."""
    sewn.brush(net, hole, TAIL, [0.076, 0.092, 0.092, 0.082, 0.066, 0.046, 0.024], wide=2)


LIPS = [(0.058, 0.6865), (0.051, 0.674), (0.038, 0.6655), (0.023, 0.6625), (0.009, 0.665), (0.0, 0.671)]


def build(V):
    def face(p):
        V.felt_nose(p, 0.724, (0.047, 0.026, 0.028), wide=0.2)
        V.smile(p, LIPS, top=0.701)
        V.button_eyes(p, 0.13, 0.764)
        shell(p)
    v = V.Villager("Pebble", height=2.6, ao=0.2, joints={"Ear": (0.225, 0.012, 0.83), "Tail": (0, 0.17, 0.25)}, gait={"tail": 9.0, "arm": 14, "ear": 2.0})
    v.plush(skull(), RINGS, ear, tail, face, tris=4000, middle=MIDDLE, long=1.08, build={"chest": 0.97, "hips": 0.92, "belly": 0.95, "arm": 1.04, "leg": 0.97, "foot": 1.08})
    form, cuts = V.top(v, ease=0.02, sleeve=0.017, blouse=0.004, hem=0.198, back=0.212, neck=0.545, cuff=0.255, rib=(0.016, 0.003), cuffs=(0.03, 0.003), k=0.03, body=V.grow(v.parts["leg"], 0.024))
    v.wear("shirt", V.cloth(form, cuts, thick=0.012), striped, tris=2300, legs=0.6)
    over = V.join(0.0, form.torso)
    v.wear("collar", lambda P: V.smax(V.smax(over(P) - 0.021, square(P), 0.008), P[:, 2] - 0.558, 0.008), trim, tris=760, arms=0.3, step=0.0048)

    # the necktie: a knot where the collar meets, two soft ends
    y = v.spot((0, 0.405), form=over)[0][1]
    knot = V.egg((0, y - 0.03, 0.412), (0.033, 0.026, 0.029))

    def end(s, long, lean, wide):
        def f(P):
            t = np.clip((0.405 - P[:, 2]) / long, 0, 1)
            x = np.abs(P[:, 0] - s * (0.012 + lean * t)) - wide * (0.45 + 0.55 * t)
            d = V.smax(x * 0.95, (0.405 - long - 0.35 * np.abs(P[:, 0] - s * (0.012 + lean * t)) - P[:, 2]), 0.012)
            return V.smax(V.smax(V.smax(over(P) - 0.028, -(over(P) - 0.008), 0.006), d, 0.01), V.smax(P[:, 2] - 0.415, P[:, 1], 0.01), 0.01)
        return f
    v.wear("tie", V.join(0.008, knot, end(1, 0.125, 0.045, 0.033), end(-1, 0.105, 0.045, 0.031)), lambda c: c.felt(MUSTARD, low=0.28), tris=640, legs=0.3, arms=0, step=0.0048)
    v.fine((0, 0.45), 0.14, 1.35)
    v.close.append(((0, 0.7), 0.16, 1.2, True))
    v.paint(fur)
    v.build()
    return v


def shell(p):
    """A little scallop: a fan of rounded ribs on a small hinge, over the right brow."""
    c, n = plush.surface(p, -0.112, 0.884)
    turn = (n + Vector((0, -0.5, 0))).normalized()
    side = Vector((0, 0, 1)).cross(-turn).normalized()
    side = side if side.x > 0 else -side
    up = turn.cross(side)
    up = up if up.z > 0 else -up
    tilt = math.radians(20)
    a, b = side * math.cos(tilt) + up * math.sin(tilt), up * math.cos(tilt) - side * math.sin(tilt)
    c, L, half, lobes = c - b * 0.045, 0.092, math.radians(50), 5

    def at(k, t, h):  # t runs -1..1 across the fan
        wave = abs(math.cos(math.pi / 2 * ((t + 1) * lobes % 2 - 1)))
        r = L * k * (0.90 + 0.10 * wave * k)
        return c + a * r * math.sin(half * t) + b * r * math.cos(half * t) + turn * (h + 0.006 * wave * k * (h > 0))
    rings, n = [], 8 * lobes
    for k, h in ((1.0, -0.02), (1.0, 0.004), (0.86, 0.013), (0.6, 0.019), (0.32, 0.018)):
        rings.append([tuple(at(k, 2 * i / n - 1, h)) for i in range(n + 1)] + [tuple(c + a * x * L * k - b * 0.012 * k + turn * h * 0.8) for x in (0.26, 0.0, -0.26)])
    rings.append([tuple(c + b * 0.012 + turn * 0.015)])
    p.loft(rings, color="rose")
    p.smooth()
    plush.felt(p, "rose", low=0.3, span=0.45)
    p.bind("Head")
    for i in range(1, lobes):  # the grooves between the ribs
        t = 2 * i / lobes - 1
        p.loft(plush._thread([at(k, t, h + 0.0015) for k, h in ((0.3, 0.018), (0.6, 0.019), (0.86, 0.013), (0.98, 0.005))], [0.0, 0.0026, 0.003, 0.002], flat=0.7), color="cottage_cream")
        p.smooth().shade(0)
        p.bind("Head")


def square(P):
    """< 0 on the sailor collar: a square flap behind, two broad ends that meet in front."""
    from lowpoly import villager as V
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
    inner = 0.0 + 0.85 * np.maximum(z - 0.425, 0)  # beside the open neck
    outer = 0.012 + 1.75 * np.maximum(z - 0.405, 0)
    ahead = np.maximum(np.maximum(inner - x, (x - np.minimum(outer, 0.142)) * 0.6), 0.402 - z)
    behind = V.smax(x - 0.142, 0.352 - z, 0.012)
    k = V.smooth(-0.02, 0.03, y)
    return ahead * (1 - k) + behind * k


def fur(c):
    from lowpoly import villager as V
    c.felt(SAND, near=[((0, 0, 0.53), 0.2, 0.2), ((0, 0, 0.15), 0.12, 0.16)])
    c.felt(CREAM, c.panel("muzzle"), low=0.38, span=0.46)
    c.felt(["#7A583E", "#92704F", "#AB8764", "#C2A383", "#DBC5AC"], c.panel("earliningL", "earliningR", edge=0.005), low=0.3, span=0.3)
    c.felt("cream", c.panel("soleL", "soleR"), low=0.5, span=0.2)
    for s in (1, -1):  # whisker freckles
        for x, z, r in ((0.088, 0.700, 0.0075), (0.112, 0.688, 0.0068), (0.09, 0.677, 0.0068)):
            q = c.stamp((s * x, z), 1.0, form=c.v.parts["skull"])
            q.lay("#A37C5A", q.disc(0, 0, r), 0.0025)


def striped(c):
    from lowpoly import villager as V
    c.felt(BLUE, low=0.33, near=[((0, 0, 0.56), 0.16, 0.12)])
    a = c.on_arm()
    _, t = c.sleeve_uv(0.07)
    band = lambda w, period, wide: V.smooth(wide, wide - 0.002, np.abs((w / period) % 1.0 - 0.5) * period)
    hem = c.z - 0.198 - 0.014 * np.clip(c.y / np.hypot(c.x, c.y), 0, 1) ** 2
    c.mix(WHITE, 0.92 * (1 - a) * band(c.z - 0.012, 0.043, 0.0068) * (hem > 0.024))
    c.mix(WHITE, 0.92 * a * band(t + 0.008, 0.043, 0.0068) * (t < 0.222))
    c.felt(["#CDBFA6", "#E3D8C3", "#F2EADA", "#FAF5EA", "#FFFCF6"], (1 - a) * V.smooth(0.0, -0.003, c.z * -0.85 + 0.425 * 0.85 + np.abs(c.x)) * (c.y < 0), low=0.35)  # plain cream in the neck
    c.felt(DEEP, np.maximum(V.smooth(0.0175, 0.0155, hem) * (1 - a), a * V.smooth(0.225, 0.227, t)), low=0.3)


def trim(c):
    from lowpoly import villager as V
    c.felt(DEEP, low=0.3)
    d = square(c.P)
    c.mix(WHITE, 0.95 * V.smooth(0.0042, 0.003, np.abs(d + 0.0155)))
