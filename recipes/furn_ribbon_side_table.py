"""Ribbon-wrapped side table (Little Treasures): a small painted table dressed like a present. A thick
top with ten round scallops and a raised, beaded rim; a full column with a satin ribbon wound round it
from the foot up and tied in a big bow under the top; a scalloped foot on little gilded balls. Gold
only where a joiner would put it: two collars, the drops under the scallops, the feet.

PrimaryColor: top, column, foot. AccentColor: ribbon, bow and the inlaid band in the top. Gold (Honey) is
fixed. Top 0.54 H, footprint 2.5 x 2.5.
"""
import math

from mathutils import Vector

from lowpoly import treasures
from lowpoly.treasures import lobes, smooth

N = 10


def build(lp, p, seed, primary="cream", accent="dustyPink"):
    k = treasures.Kit(p, "table", primary, accent)
    k.ceiling = 4000
    top, t = 2.70, 0.24
    edge = lobes(1.10, N, 0.135, 5, 0.75)
    at = lambda s, z, e=0.0: [(x * s * (1 - e) + 1.17 * s * e * math.cos(math.atan2(y, x)), y * s * (1 - e) + 1.17 * s * e * math.sin(math.atan2(y, x)), z) for x, y in edge]

    # Top: one turned and carved board, its rim standing a little above the surface.
    rings = [at(0.30, top - t - 0.02, 1.0), at(0.86, top - t, 0.6), at(0.955, top - t + 0.03), at(1.0, top - t + 0.10), at(1.0, top - 0.055), at(0.965, top + 0.0), at(0.90, top + 0.005, 0.15), at(0.865, top - 0.035, 0.3), at(0.80, top - 0.04, 1.0)]
    k.skin(rings + [[(0, 0, top - 0.04)]], colour="primary")
    val = [0.34, 0.42, 0.62, 0.86, 0.93, 1.0, 0.98, 0.70, 0.86, 0.90]
    g = p.grid
    k._uv(p.last, "cloth", lambda f, v: (val[g[v][2]], 0.5 + 0.4 * math.sin(v.co.x * 2.1) * math.cos(v.co.y * 1.8)))
    # The inlaid band and a carved heart in the middle.
    m = 32
    ring = lambda r, z: [(r * math.cos(math.tau * i / m), r * math.sin(math.tau * i / m), z) for i in range(m)]
    with k.on("Accent"):
        k.skin([ring(0.70, top - 0.05), ring(0.695, top - 0.028), ring(0.625, top - 0.028), ring(0.62, top - 0.05)], closed=True)
        k.tone(0.86)
    k.applique(treasures.heart(0.44, 0, 0, 20), k.above, 0.022, "Accent", shade=0.88, steps=((0.84, 1.0),), middle=1.0)

    # Column: full below, slim under the top.
    prof = [(0.30, 0.44), (0.36, 0.56), (0.40, 0.82), (0.385, 1.10), (0.33, 1.42), (0.275, 1.74), (0.27, 1.98), (0.32, 2.16)]
    k.spin([(0.42, 0.20, 0.5)] + [(r, z, 0.62 if i in (0, 7) else 0.90) for i, (r, z) in enumerate(prof)] + [(0.62, top - t + 0.01, 0.40)], sides=16, colour="primary")
    R = lambda z: smooth([(z, r) for r, z in prof], z)
    # Foot: scalloped like the top, on balls.
    foot = lobes(0.78, 8, 0.10, 5, 0.75)
    f = lambda s, z, e=0.0: [(x * s * (1 - e) + 0.84 * s * e * math.cos(math.atan2(y, x)), y * s * (1 - e) + 0.84 * s * e * math.sin(math.atan2(y, x)), z) for x, y in foot]
    k.skin([f(0.93, 0.09), f(1.0, 0.14), f(1.0, 0.21), f(0.95, 0.255), f(0.72, 0.29, 0.5), f(0.55, 0.34, 1.0), f(0.40, 0.42, 1.0)], colour="primary")
    v2 = [0.4, 0.80, 0.93, 1.0, 0.84, 0.76, 0.6]
    g2 = p.grid
    k._uv(p.last, "cloth", lambda fc, v: (v2[g2[v][2]], 0.5 + 0.3 * math.sin(v.co.x * 3)))
    with k.on("Honey"):
        for i in range(4):
            a = math.tau * (i + 0.5) / 4
            k.spin([(0.05, 0.0, 0.6), (0.115, 0.05, 0.85), (0.10, 0.13, 0.95), (0.03, 0.17, 0.7)], (0.62 * math.cos(a), 0.62 * math.sin(a), 0), sides=8)
        for r, z in ((0.355, 0.445), (0.335, 2.13)):  # collars
            k.spin([(r - 0.09, z - 0.05, 0.5), (r + 0.015, z - 0.04, 0.80), (r + 0.045, z, 1.0), (r + 0.015, z + 0.04, 0.95), (r - 0.09, z + 0.05, 0.6)], sides=16)
        for i in range(N):  # a drop in every valley of the top
            a = math.tau * i / N
            c, s = 1.06 * math.cos(a), 1.06 * math.sin(a)
            k.spin([(0.0, -0.125, 0.90), (0.045, -0.108, 0.95), (0.062, -0.07, 1.0), (0.045, -0.03, 0.9), (0.022, 0.03, 0.6)], (c, s, top - t + 0.005), sides=7)

    # Ribbon: a flat band wound round the column, thicker in the middle so that it reads as satin.
    turns, z0, z1, w = 2.5, 0.46, 1.80, 0.105
    n, secs = 40, []
    for i in range(n + 1):
        u = i / n
        a, z = -math.pi / 2 - math.tau * turns * (1 - u), z0 + (z1 - z0) * u
        c, s = math.cos(a), math.sin(a)
        sec = []
        for dz, o in ((-w, 0.012), (-w * 0.55, 0.042), (w * 0.55, 0.042), (w, 0.012), (0.0, -0.05)):
            r = R(z + dz) + o
            sec.append((r * c, r * s, z + dz))
        secs.append(sec)
    k.skin(secs)
    g3 = p.grid
    k._uv(p.last, "cloth", lambda fc, v: ((0.62, 0.92, 0.97, 0.78, 0.3)[g3[v][3]], 0.5))
    k.ribbon((0, -R(1.80) - 0.03, 1.79), 0.60, droop=0.16)
    # Its two ends hang over the column, cut to a swallowtail.
    for q, L in ((-1, 0.72), (1, 0.62)):
        rows = []
        for j in range(5):
            u = j / 4
            x, z = q * (0.05 + 0.24 * u + 0.05 * math.sin(3 * u)), 1.74 - L * u
            y = -(R(max(0.6, z)) + 0.05 + 0.05 * math.sin(math.pi * u))
            hw = 0.075 + 0.055 * u
            cut = 0.09 if j == 4 else 0.0
            rows.append([(x - hw, y + 0.015, z - cut * 0.6), (x, y - 0.04, z + cut), (x + hw, y + 0.015, z - cut * 0.6), (x, y + 0.045, z + cut)])
        k.skin(rows)
        g4 = p.grid
        k._uv(p.last, "cloth", lambda fc, v: (0.70 + 0.07 * g4[v][2] - (0.3 if g4[v][3] == 3 else 0.0), 0.5))

    k.attach("TableTop", (0, 0, top - 0.02))
    k.done((2.5, 2.5), [((0, 0, top - t / 2), (2.4, 2.4, t)), ((0, 0, 1.2), (0.9, 0.9, 2.4)), ((0, 0, 0.17), (1.6, 1.6, 0.34))],
           surfaces=[("Top", (0, 0, top - 0.02), (1.45, 1.45), None)])
