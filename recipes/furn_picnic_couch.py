"""Picnic for two couch (Little Treasures): a love seat for two friends. A rounded wooden frame runs round
the whole seat like the rim of a boat; in it cream upholstery with a high, two-humped back, buttoned once
for each guest; two gingham seat cushions, a gingham cloth folded over the middle of the back with a
scalloped hem, and two stuffed gingham hearts. Six turned feet.

PrimaryColor: the wood. AccentColor: the gingham and the piping. The cream cloth (Trim) is fixed. Seat top
0.34 H, 4.5 studs clear for two guests. Footprint 6 x 3.
"""
import math

from mathutils import Matrix

from lowpoly import treasures
from lowpoly.treasures import curve, heart, plan


def build(lp, p, seed, primary="honey", accent="dustyPink"):
    k = treasures.Kit(p, "seating", primary, accent)
    k.ceiling, k.soft = 6500, True
    seat, mid, clear = 1.70, 1.14, 4.52
    foot, deck = 0.36, 0.72
    for x in (-2.42, 0, 2.42):
        for y in (-1.02, 1.04):
            k.turned([(0.15, 0.0, 0.42), (0.25, 0.07, 0.78), (0.265, 0.18, 0.96), (0.17, 0.29, 0.56), (0.22, foot + 0.04, 0.45)], (x, y, 0), sides=7)
    # Base: one bent rim with a round edge.
    rim = plan(2.88, 1.36, 30, 5.0)
    ring = lambda d, z: [(x, y, z) for x, y in treasures.grow(rim, d)]
    k.skin([ring(-0.10, foot), ring(0.0, foot + 0.06), ring(0.045, foot + 0.18), ring(0.02, foot + 0.30), ring(-0.06, deck), ring(-0.30, deck + 0.01)], colour="primary")
    g = p.grid
    around = [0.0]
    for (ax, ay), (bx, by) in zip(rim, rim[1:] + rim[:1]):
        around.append(around[-1] + math.hypot(bx - ax, by - ay))
    across = [0.02, 0.18, 0.50, 0.82, 0.96, 0.99]
    n = len(rim)

    def grain(f, v):
        i = g[v][3]  # there and back along the plank, four times round: no joint
        return abs((around[i] / around[-1] * 4 + 1) % 2 - 1), across[g[v][2]]

    k._uv([f for f in p.last if len(f.verts) == 4], "board0", grain)
    k.shade([f for f in p.last if len(f.verts) != 4], "wood", lambda co, nn: 0.4)

    # Back: sections from one end to the other; two humps, a padded panel for each guest.
    zb, y0 = deck - 0.04, 0.80
    crest = lambda x: 3.70 - 0.20 * math.exp(-((x / 0.62) ** 2)) - 0.30 * max(0.0, abs(x) - 1.3) ** 1.6

    def section(x):
        e = max(0.0, abs(x) - 2.20) / 0.62
        s = math.sqrt(max(0.0, 1 - min(1.0, e) ** 2.4))
        zt = zb + (crest(x) - zb) * (0.70 + 0.30 * s)
        h = 0.36 * (0.30 + 0.70 * s)
        lean = lambda z: y0 + 0.075 * (z - deck)

        def dent(z):
            r = ((abs(abs(x) - mid) / 0.98) ** 2.6 + (max(0.0, z - 2.05) / 1.34) ** 2.6) ** (1 / 2.6)
            v = 0.15 * (1 - min(1.0, r) ** 2.4) ** 0.8 - 0.065 * math.exp(-(((r - 1.0) / 0.20) ** 2))
            b = math.hypot(abs(x) - mid, z - 2.72)
            return v * s - 0.12 * math.exp(-((b / 0.21) ** 2))

        pts = [(lean(z) + h, z) for z in (zb, zb + 0.4 * (zt - zb), zt - 0.52)]
        for deg in (20, 52, 82, 112, 146):
            t = math.radians(deg)
            pts.append((lean(zt - 0.34) + h * math.cos(t), zt - 0.34 + 0.34 * math.sin(t)))
        for q in (0.99, 0.93, 0.86, 0.78, 0.69, 0.57, 0.42, 0.26, 0.0):
            z = zb + (zt - 0.40 - zb) * q
            pts.append((lean(z) - h - dent(z), z))
        return [(x, y, z) for y, z in pts]

    right = [0.0, 0.13, 0.26, 0.44, 0.70, 0.96, mid, 1.32, 1.58, 1.82, 2.02, 2.20, 2.44, 2.62, 2.74, 2.81]
    xs = [-x for x in reversed(right[1:])] + right
    with k.on("Trim"):
        k.skin([[(-2.84, 0.96, 1.7)]] + [section(x) for x in xs] + [[(2.84, 0.96, 1.7)]])

        def paint(co, nn):
            v = 0.90 + 0.07 * nn.z - 0.30 * max(0.0, 1 - (co.z - deck) / 0.5)
            if nn.y < 0.3 and co.y < y0 + 0.2:
                r = ((abs(abs(co.x) - mid) / 0.98) ** 2.6 + (max(0.0, co.z - 2.05) / 1.34) ** 2.6) ** (1 / 2.6)
                v -= 0.17 * math.exp(-(((r - 1.0) / 0.22) ** 2)) + 0.24 * math.exp(-(((math.hypot(abs(co.x) - mid, co.z - 2.72)) / 0.2) ** 2))
                v -= 0.24 * max(0.0, 1 - abs(co.z - seat) / 0.45)
            return min(1.0, max(0.05, v))

        k.tone(paint, relief=0.12)
    for sx in (-1, 1):
        q, _ = k.front(sx * mid, 2.72)
        k.dome((q.x, q.y + 0.015, q.z), (0, -1, 0.05), 0.105, 0.105, 0.06, "Accent", sides=10)

    # Arms: rolled outwards, a wooden cap on the roll's front end, piping where it begins.
    sec = [(-0.24, deck - 0.03), (-0.26, 1.15), (-0.28, 1.55), (-0.30, 1.84), (-0.24, 2.09), (-0.06, 2.23), (0.14, 2.21), (0.29, 2.08), (0.35, 1.87), (0.30, 1.66), (0.21, 1.46), (0.20, 1.10), (0.20, deck - 0.03)]
    cx, zr = clear / 2 + 0.29, 1.88
    arm = lambda sx, y, s: [(sx * (cx + 0.03 + (a - 0.03) * s), y, max(deck - 0.03, zr + (z - zr) * s)) for a, z in sec]
    for sx in (-1, 1):
        with k.on("Trim"):
            k.skin([arm(sx, y, s) for y, s in ((-1.31, 0.74), (-1.285, 0.88), (-1.21, 0.97), (-1.02, 1.0), (-0.2, 1.0), (0.80, 0.98), (1.02, 0.86), (1.08, 0.6))])
            k.tone(lambda co, nn, sx=sx: min(1.0, max(0.05, 0.89 + 0.08 * nn.z - 0.28 * max(0.0, 1 - (co.z - deck) / 0.45) - 0.28 * max(0.0, 1 - math.hypot(co.x - sx * clear / 2, co.z - 1.6) / 0.42) - 0.2 * max(0.0, 1 - math.hypot(co.x - sx * (cx + 0.26), co.z - 1.45) / 0.22))), relief=0.12)
        k.cord([(x, y - 0.012, z) for x, y, z in arm(sx, -1.265, 0.93)[1:-1]], 0.036, sides=5, shade=0.84)
        k.turned([(0.19, 0.0, 0.40), (0.20, 0.05, 0.84), (0.165, 0.085, 0.99), (0.11, 0.068, 0.50), (0.085, 0.105, 0.92), (0.0, 0.125, 0.98)], (sx * (cx + 0.03), -1.29, zr), sides=10, rot=(90, 0, 0))

    # Under the cushions, then the cushions in gingham.
    with k.on("Trim"):
        k.layers(plan(clear / 2 + 0.10, 0.92, 24, 6.0, (0, -0.37)), [("Trim", deck - 0.03, 1.30, 0.06)], crease=0.04, uneven=0.0)
    k.running([(-2.05 + 0.32 * i, 1.02) for i in range(14)], k.front, long=0.14, gap=0.10, r=0.022, channel="Accent", shade=0.80)
    for sx in (-1, 1):
        box = plan(1.155, 0.98, 24, 7.0)
        k.pad(box, 0.26, 0.20, Matrix.Translation((sx * 1.145, -0.42, 1.46)), size=0.26, steps=((0.50, 1.0), (0.82, 0.93), (0.95, 0.62)))

    # The cloth over the middle of the back: one skin, thick, with a scalloped hem before and behind.
    m, per = 5, 4
    hw, rows = 0.60, []
    for i in range(m * per + 1):
        x = -hw + 2 * hw * i / (m * per)
        q = abs(math.sin(math.pi * i / per)) ** 0.7
        zt = crest(x)
        lean = lambda z: y0 + 0.075 * (z - deck)
        zf, zr2 = zt - 0.98 - 0.10 * q, zt - 0.80 - 0.10 * q
        path = [(zf, None, -1), (zt - 0.62, None, -1), (zt - 0.36, None, -1)]
        pts = []
        for z, _, _ in path:
            a, _ = k.front(x, z)
            pts.append((a.y, z))
        r = 0.36
        pts += [(lean(zt - 0.34) + r * math.cos(math.radians(t)), zt - 0.34 + 0.34 * math.sin(math.radians(t))) for t in (140, 110, 82, 52, 22)]
        for z in (zt - 0.56, zr2):
            a, _ = k.rear(-x, z)
            pts.append((a.y, z))
        # an even thickness outwards
        out, inn = [], []
        for j, (y, z) in enumerate(pts):
            a, b = pts[max(0, j - 1)], pts[min(len(pts) - 1, j + 1)]
            ty, tz = b[0] - a[0], b[1] - a[1]
            d = math.hypot(ty, tz)
            ny, nz = -tz / d, ty / d
            out.append((x, y + ny * 0.045, z + nz * 0.045))
            inn.append((x, y - ny * 0.03, z - nz * 0.03))
        rows.append(out + inn[::-1])
    k.skin(rows)
    g2, far = p.grid, [0.0]
    for a, b in zip(rows[0], rows[0][1:10]):
        far.append(far[-1] + math.dist(a, b))
    run = far + far[::-1]
    pos = {v: (v.co.x, run[g2[v][3]]) for v in g2}
    look = {tuple(v.co): pos[v] for v in g2}
    k.lay(lambda co: look[tuple(co)], "gingham", 0.24)

    # Two hearts to lean on.
    for sx, tilt in ((-1, 10), (1, -12)):
        M = Matrix.Translation((sx * 1.72, 0.12, 2.13)) @ Matrix.Rotation(math.radians(-sx * 24), 4, "Z") @ Matrix.Rotation(math.radians(74), 4, "X") @ Matrix.Rotation(math.radians(tilt), 4, "Z")
        k.pad(heart(1.0, 0, 0, 24), 0.21, 0.19, M, size=0.17, steps=((0.45, 0.97), (0.76, 0.78), (0.93, 0.45)))
    for i, sx in enumerate((-1, 1)):
        k.attach(f"SeatAnchor{i + 1}", (sx * 1.17, -0.42, seat))
    k.done((6, 3), [((0, -0.45, seat / 2), (clear, 1.94, seat)), ((0, 0.94, 1.8), (5.4, 0.92, 3.6))] + [((sx * 2.58, -0.04, 1.11), (0.66, 2.7, 2.22)) for sx in (-1, 1)],
           surfaces=[("Seat", (0, -0.52, seat), (4.0, 1.2), None)])
