"""Honeybee ottoman (Little Treasures): a round, puffy cushion that is quietly a bee. Five soft rolls run
over it from side to side, one skin, cocoa and butter in turn; two embroidered wings are sewn to its back with
their veins stitched in, a small smile of a face looks out at the front, two felt feelers stand up behind
it. It sits in a shallow wooden ring on four round legs.

PrimaryColor: the wood. AccentColor: the butter cloth. Stripes (Cocoa) and wings (Trim) are fixed. Seat top
0.34 H, footprint 2.5 x 2.5.
"""
import math

from mathutils import Matrix, Vector

from lowpoly import treasures
from lowpoly.treasures import curve, ellipse, smooth


def build(lp, p, seed, primary="honey", accent="butter"):
    k = treasures.Kit(p, "seating", primary, accent)
    k.ceiling, k.soft = 3600, True
    seat, z0 = 1.70, 0.62
    # Legs: short, round, a little splayed.
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.turned([(0.12, 0.0, 0.42), (0.195, 0.06, 0.80), (0.20, 0.17, 0.96), (0.135, 0.30, 0.72), (0.16, 0.44, 0.86), (0.20, z0 - 0.02, 0.45)], (sx * 0.62, sy * 0.62, 0), sides=10)
            p.warp(lambda co, sx=sx, sy=sy: co + Vector((sx, sy, 0)) * 0.10 * (1 - co.z / z0))
    # Ring that holds the cushion.
    k.turned([(0.70, 0.46, 0.40), (0.98, 0.46, 0.62), (1.075, 0.52, 0.92), (1.09, 0.62, 0.98), (1.03, 0.72, 0.99), (0.92, 0.74, 0.55)], (0, 0, 0), sides=28)

    # Cushion: rings from side to side (along y), so every stripe is one roll of the same skin.
    R, zc = 1.10, 1.17
    up, down = 0.60, 0.50
    bands = [(-1.0, -0.62, "Accent"), (-0.62, -0.24, "Cocoa"), (-0.24, 0.18, "Accent"), (0.18, 0.56, "Cocoa"), (0.56, 1.0, "Accent")]
    ts, own = [], []
    for a, b, ch in bands:
        for f in ((0.0, 0.25, 0.5, 0.75) if a > -1 else (0.03, 0.12, 0.30, 0.55, 0.80)):
            ts.append((a + (b - a) * f, a, b, ch))
            own.append(ch)
    ts.append((0.985, 0.56, 1.0, "Accent"))
    n, rings = 26, []
    for t, a, b, ch in ts:
        f = (t - a) / (b - a)
        roll = 0.0 if f in (0.0,) else 0.040 * math.sin(math.pi * f) ** 0.6
        r = max(0.0, 1 - abs(t) ** 2.5) ** (1 / 2.5)
        ring = []
        for i in range(n):
            q = math.tau * i / n
            c, s = math.cos(q), math.sin(q)
            x = (R * r + roll) * math.copysign(abs(c) ** 0.80, c)
            z = zc + ((up if s > 0 else down) * r ** 0.75 + roll) * math.copysign(abs(s) ** 0.80, s)
            ring.append((x, R * t, z))
        rings.append(ring)
    k.skin([[(0, -R, zc)]] + rings + [[(0, R, zc)]])
    k._own([own[0]] + own + ["Accent"])
    # where one roll meets the next the thread pulls the cloth in
    seams = [R * b for _, b, _ in bands[:-1]]
    k._uv(p.last, "cloth", lambda f, v: (max(0.05, 0.80 + 0.13 * v.normal.z - 0.34 * max(0.0, 1 - min(abs(v.co.y - s) for s in seams) / 0.07) - 0.34 * max(0.0, 1 - (v.co.z - 0.66) / 0.42)), 0.5 + 0.4 * math.sin(v.co.x * 2.7) * math.cos(v.co.z * 2.1)))
    # A button where a sofa has one, with four short tucks.
    q, _ = k.above(0, -0.03)
    k.dome((0, -0.03, q.z - 0.01), (0, 0, 1), 0.10, 0.10, 0.045, "Cocoa", sides=10, shade=0.9)

    # Face at the front.
    for sx in (-1, 1):
        k.applique(ellipse(0.055, 0.070, sx * 0.24, 1.26, 10), k.front, 0.03, "Cocoa", shade=0.55)
    k.thread([(0.11 * math.cos(a), 1.17 - 0.075 * math.sin(a)) for a in (math.pi * i / 5 for i in range(6))], k.front, 0.024)
    # Feelers: felt cords rooted in the first seam.
    for sx in (-1, 1):
        a, _ = k.above(sx * 0.26, -0.69)
        path = curve([(a.x, a.y, a.z - 0.04), (a.x + sx * 0.03, a.y - 0.03, a.z + 0.12), (a.x + sx * 0.10, a.y - 0.13, a.z + 0.20)], 5)
        with k.on("Cocoa"):
            k.cord(path, [0.034, 0.030, 0.028, 0.026, 0.026], sides=6, shade=0.72)
            p.sphere(r=0.062, detail=1, at=path[-1], color="accent").smooth()
            k.tone(lambda co, nn: 0.82 + 0.1 * nn.z)

    # Wings: laid on the last dark roll and the cloth behind it, a stitched edge and two veins each.
    for sx in (-1, 1):
        def wing(cx, cy, a, b, turn):
            c, s = math.cos(turn), math.sin(turn)
            return [(sx * (cx + a * u * c - b * w * s), cy + a * u * s + b * w * c) for u, w in ((math.cos(math.tau * i / 16) * (1 + 0.12 * math.cos(math.tau * i / 16)), math.sin(math.tau * i / 16)) for i in range(16))]
        for cx, cy, a, b, turn in ((0.42, 0.40, 0.34, 0.19, 0.42), (0.36, 0.14, 0.24, 0.135, -0.22)):
            out = wing(cx, cy, a, b, turn)
            k.applique(out, k.above, 0.045, "Trim", shade=0.90, steps=((0.86, 0.95), (0.5, 1.0)))
            k.running(wing(cx, cy, a * 0.74, b * 0.66, turn), k.above, long=0.105, gap=0.06, r=0.011, channel="Accent", shade=0.80, closed=True)
    k.attach("SeatAnchor", (0, 0, seat))
    k.done((2.5, 2.5), [((0, 0, seat / 2), (2.16, 2.16, seat))], surfaces=[("Seat", (0, 0, seat + 0.05), (1.1, 1.1), None)])
