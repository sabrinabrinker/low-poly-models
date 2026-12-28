"""Flower delivery bicycle (Little Treasures): a small old-fashioned delivery bicycle, parked for good. A
rounded step-through frame of fat tubes, mudguards, a chain guard with a heart, cream tyres on spoked
wheels, a leather saddle, a swept-back handlebar with leather grips and a bell; before it, on struts that
stand on the hub, a wicker basket full of flowers with a bow. It rests on its stand.

PrimaryColor: frame, mudguards, rims, chain guard. AccentColor: flowers and bow. Tyres and spokes (Trim), wicker and
leather (Fur), leaves are fixed. The front is at the right (+x); footprint 5 x 2.
"""
import math

from mathutils import Matrix, Vector

from lowpoly import treasures
from lowpoly.treasures import curve, even, heart, rounded

RW, FW, HZ = -1.38, 1.40, 0.96  # rear and front wheel, height of the hubs


def build(lp, p, seed, primary="dustyPink", accent="butter"):
    k = treasures.Kit(p, "plant", primary, accent)
    k.ceiling = 7500

    def pipe(pts, r, n=8, sides=8, channel="Primary", shade=0.84):
        with k.on(channel):
            k.cord(curve(pts, n) if n else pts, r, sides=sides, ref=None, shade=lambda co, nn: min(1.0, shade + 0.12 * nn.z))

    # Wheels.
    for x in (RW, FW):
        ring = lambda R, m, off=0.0: [(x + R * math.cos(math.tau * i / m + off), 0, HZ + R * math.sin(math.tau * i / m + off)) for i in range(m)]
        with k.on("Trim"):
            k.cord(ring(0.845, 28), 0.105, sides=8, closed=True, ref=(0, 1, 0), shade=lambda co, nn: 0.80 + 0.14 * abs(nn.y))
        with k.on("Primary"):
            k.cord(ring(0.725, 28), 0.048, sides=5, closed=True, ref=(0, 1, 0), shade=0.90)
            k.spin([(0.0, -0.17, 0.7), (0.075, -0.165, 0.9), (0.085, -0.12, 0.95), (0.05, -0.09, 0.6), (0.05, 0.09, 0.6), (0.085, 0.12, 0.95), (0.075, 0.165, 0.9), (0.0, 0.17, 0.7)], (x, 0, HZ), sides=8, rot=(90, 0, 0))
        with k.on("Trim"):
            for i in range(10):
                a = math.tau * (i + 0.5) / 10
                c, s = math.cos(a), math.sin(a)
                k.cord([(x + 0.04 * c, 0.06 * (-1) ** i, HZ + 0.04 * s), (x + 0.71 * c, 0, HZ + 0.71 * s)], 0.021, sides=4, shade=0.84)

    # Mudguards: bent sheet with a rounded back and a rolled edge.
    def guard(x, a0, a1, m):
        secs = []
        for i in range(m + 1):
            a = math.radians(a0 + (a1 - a0) * i / m)
            c, s = math.cos(a), math.sin(a)
            e = 0.80 if i in (0, m) else 1.0
            secs.append([(x + (1.0 + h) * c, w * e, HZ + (1.0 + h) * s) for w, h in ((-0.155, -0.02), (-0.135, 0.04), (-0.07, 0.085), (0.0, 0.10), (0.07, 0.085), (0.135, 0.04), (0.155, -0.02), (0.07, 0.045), (-0.07, 0.045))])
        k.skin(secs, colour="primary")
        g = p.grid
        k._uv(p.last, "cloth", lambda f, v: ((0.95, 0.84, 0.90, 0.98, 0.90, 0.84, 0.95, 0.35, 0.35)[g[v][3]], 0.5))

    guard(RW, 200, 52, 13)
    guard(FW, 134, 14, 11)

    # Frame.
    head0, head1 = Vector((0.99, 0, 2.00)), Vector((0.80, 0, 2.62))
    seat0, seat1 = Vector((-0.16, 0, 0.88)), Vector((-0.62, 0, 2.22))
    pipe([(0.90, 0, 2.28), (0.53, 0, 1.80), (0.20, 0, 1.28), (-0.16, 0, 0.88)], 0.092, 10)
    pipe([(0.84, 0, 2.48), (0.42, 0, 2.02), (0.02, 0, 1.72), (-0.44, 0, 1.70)], 0.072, 9)
    pipe([seat0, (seat0 + seat1) / 2, seat1], 0.082, 3)
    with k.on("Trim"):
        k.cord([seat1, seat1 + (seat1 - seat0).normalized() * 0.16], 0.055, sides=7, shade=0.8)
    with k.on("Primary"):
        d = (head1 - head0).normalized()
        k.cord([head0 - d * 0.03, head0, head0 + d * 0.08, head1 - d * 0.08, head1, head1 + d * 0.03], [0.10, 0.128, 0.105, 0.105, 0.128, 0.10], sides=9, shade=0.90)
        k.spin([(0.0, -0.15, 0.8), (0.12, -0.145, 0.92), (0.125, 0.145, 0.92), (0.0, 0.15, 0.8)], (seat0.x, 0, seat0.z), sides=10, rot=(90, 0, 0))
    for s in (-1, 1):
        pipe([(seat0.x - 0.05, s * 0.09, seat0.z), (-0.62, s * 0.17, 0.90), (RW, s * 0.175, HZ)], 0.048, 4, 6)
        pipe([(-0.50, s * 0.06, 1.86), (-0.95, s * 0.175, 1.42), (RW, s * 0.175, HZ)], 0.045, 4, 6)
        # fork: bent forward to the hub
        pipe([(head0.x + 0.005, s * 0.05, 1.98), (1.06, s * 0.165, 1.80), (1.20, s * 0.175, 1.35), (FW, s * 0.175, HZ)], 0.052, 6, 6)
        with k.on("Trim"):
            k.spin([(0.0, -0.045, 0.8), (0.062, -0.03, 0.95), (0.062, 0.03, 0.95), (0.0, 0.045, 0.8)], (RW, s * 0.20, HZ), sides=7, rot=(90, 0, 0))
            k.spin([(0.0, -0.045, 0.8), (0.062, -0.03, 0.95), (0.062, 0.03, 0.95), (0.0, 0.045, 0.8)], (FW, s * 0.20, HZ), sides=7, rot=(90, 0, 0))
    # Mudguard stays.
    for x, a in ((RW, 150), (FW, 40)):
        for s in (-1, 1):
            q = math.radians(a)
            pipe([(x, s * 0.20, HZ), (x + 1.0 * math.cos(q), s * 0.15, HZ + 1.0 * math.sin(q))], 0.018, 0, 4, "Trim")

    # Chain guard with a heart, cranks and pedals.
    M = Matrix.Translation((0, -0.235, 0)) @ k.face((0, -1, 0))
    guardline = [(0.13, 0.88), (0.10, 1.05), (-0.04, 1.14), (-0.20, 1.14), (-0.80, 1.10), (-1.28, 1.07), (-1.40, 1.02), (-1.40, 0.90), (-1.28, 0.85), (-0.80, 0.77), (-0.22, 0.64), (-0.05, 0.65), (0.08, 0.74)]
    k.plump(guardline, 0.028, 0.0, M, "Primary", steps=((0.88, 0.9),), shade=0.86, edge=0.06)
    k.plump(heart(0.26, -0.10, 0.90, 16), 0.03, 0.0, M @ Matrix.Translation((0, 0, 0.055)), "Trim", steps=((0.80, 0.9),), shade=0.90, edge=0.012)
    for s in (-1, 1):
        a = math.radians(-38 if s < 0 else 142)
        x, z = seat0.x + 0.34 * math.cos(a), seat0.z + 0.34 * math.sin(a)
        with k.on("Trim"):
            k.cord([(seat0.x, s * 0.14, seat0.z), (seat0.x, s * 0.33, seat0.z), (x, s * 0.35, z), (x, s * 0.42, z)], [0.045, 0.042, 0.036, 0.03], sides=5, shade=0.84)
        with k.on("Fur"):
            k.slab(rounded(0.115, 0.115, 10, 4.0), 0.07, (x, s * 0.52, z - 0.035), bevel=0.02)
            k.tone(0.72)
    # Stand.
    pipe([(-0.34, 0.08, 0.86), (-0.42, 0.30, 0.45), (-0.50, 0.50, 0.035)], 0.042, 4, 6, "Trim")
    with k.on("Trim"):
        k.spin([(0.05, 0.0, 0.7), (0.085, 0.02, 0.95), (0.05, 0.06, 0.8)], (-0.50, 0.50, 0), sides=8)

    # Saddle: broad behind, a soft nose, its piping sewn round it.
    sx, sz = -0.66, 2.40
    with k.on("Fur"):
        half = [(-0.36, 0.0), (-0.355, 0.13), (-0.27, 0.235), (-0.11, 0.235), (0.05, 0.13), (0.20, 0.075), (0.34, 0.065), (0.40, 0.0)]
        plan = [(a, -b) for a, b in half] + [(a, b) for a, b in reversed(half[1:-1])]
        at = lambda s, z, dip=0.0: [(sx + a * s, b * s, sz + z + dip * ((a + 0.02) / 0.38) ** 2) for a, b in plan]
        k.skin([at(0.55, -0.05, 0.02), at(0.92, -0.03, 0.03), at(1.0, 0.03, 0.05), at(0.93, 0.10, 0.05), at(0.62, 0.135, 0.045), [(sx, 0, sz + 0.13)]])
        k.tone(lambda co, nn: 0.74 + 0.18 * nn.z, relief=0.2)
        k.cord(at(1.0, 0.03, 0.05), 0.022, sides=4, closed=True, ref=(0, 0, 1), shade=0.62)

    # Handlebar, stem, grips, bell.
    top = head1 + d * 0.24
    with k.on("Trim"):
        k.cord([head1, top], 0.055, sides=7, shade=0.84)
        bar = curve([(0.20, -0.70, 2.80), (0.44, -0.70, 2.90), (0.72, -0.56, 3.02), (0.80, -0.26, 2.93), (top.x, 0, top.z), (0.80, 0.26, 2.93), (0.72, 0.56, 3.02), (0.44, 0.70, 2.90), (0.20, 0.70, 2.80)], 21)
        k.cord(bar, 0.043, sides=7, shade=0.90)
        k.dome((0.71, 0.40, 3.03), (0, 0, 1), 0.085, 0.085, 0.075, "Trim", sides=10, shade=0.90, sink=0.02)
    for s in (-1, 1):
        with k.on("Fur"):
            k.cord([(0.10, s * 0.70, 2.758), (0.12, s * 0.70, 2.766), (0.24, s * 0.70, 2.817), (0.36, s * 0.70, 2.870), (0.41, s * 0.70, 2.890)], [0.045, 0.066, 0.060, 0.066, 0.055], sides=8, shade=0.74)

    # Basket, on two struts from the hub and a strap to the head tube.
    bx, z0 = 1.68, 2.13
    for s in (-1, 1):
        pipe([(FW, s * 0.215, HZ), (1.62, s * 0.24, 1.60), (1.70, s * 0.26, z0 + 0.03)], 0.030, 5, 5, "Trim")
        pipe([(head1.x + 0.02, s * 0.09, 2.50), (1.10, s * 0.20, 2.56), (1.26, s * 0.24, 2.56)], 0.030, 4, 5, "Trim")
    m = 28
    base = [Vector((x, y)) for x, y, _ in even([(x, y, 0) for x, y in rounded(1.0, 1.0, 120, 2.6)], m)]

    def ring(z, o):
        t = (z - z0) / 0.72
        a, b = 0.40 + 0.10 * t + o, 0.50 + 0.13 * t + o
        return [(bx + q.x * a, q.y * b, z) for q in base]

    with k.on("Fur"):
        rim = k.woven(ring, z0, 4, 0.18, 0.05, z0 + 0.42, bulge=0.035, dip=0.02)
        r2 = [tuple(Vector(q)) for q in ring(rim, 0.012)]
        k.cord([(x, y, z) for x, y, z in r2], 0.058, sides=6, closed=True, rope=True, ref=(0, 0, 1), turns=2)
    # Flowers: a full round bunch.
    k.greens((bx, 0, rim - 0.06), (0.44, 0.56, 0.36), 20, 0.30, low=0.05, seed=4, w=0.52)
    for i, (a, t, r, petals) in enumerate(((0.3, 0.10, 0.25, "Accent"), (1.35, 0.62, 0.22, "Accent"), (2.45, 0.60, 0.21, "Trim"), (3.45, 0.62, 0.23, "Accent"), (4.45, 0.66, 0.24, "Accent"), (5.45, 0.62, 0.21, "Trim"), (0.25, 0.68, 0.22, "Accent"), (4.95, 0.98, 0.18, "Accent"), (1.95, 0.98, 0.18, "Accent"), (4.05, 1.0, 0.16, "Trim"), (5.75, 1.02, 0.17, "Accent"))):
        el = math.pi / 2 * (1 - t * 0.86)
        way = Vector((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)))
        q = Vector((bx + way.x * 0.49, way.y * 0.62, rim - 0.04 + way.z * 0.44))
        k.blossom(tuple(q), tuple(way), r, petals, "Trim" if petals == "Accent" else "Accent", turn=i * 0.7)
    q, nn = k.cast((9, 0, z0 + 0.42), (-1, 0, 0))
    k.bow((q.x + 0.015, 0, z0 + 0.44), 0.28, way=(1, 0, 0), droop=0.12)
    k.done((5, 2), [((0, 0, 1.0), (4.8, 0.5, 2.0)), ((-0.62, 0, 2.25), (0.9, 0.5, 0.6)), ((1.55, 0, 2.60), (1.5, 1.3, 1.2)), ((0.55, 0, 2.7), (0.9, 1.5, 0.6))])
