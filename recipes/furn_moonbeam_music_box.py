"""Moonbeam music box (Little Treasures): a crescent moon turning over a small wooden box. The box is
round, turned, with a painted cloud band and a wooden crank; on its lid a scalloped cloud, from which a
brass stem carries the moon: a stuffed-looking crescent, asleep, with a hanging star on a thread in its
curve; three more stars stand round it on wires.

PrimaryColor: the wood. AccentColor: moon and the band of the box. Stars and brass (Honey) and cloud (Trim)
are fixed. Everything but the wood (Accent, Honey, Trim) is made round the pivot's
upright axis, so the game may turn those three meshes together, slowly, and the box stands still. Footprint 1.5 x 1.5, for table tops.
"""
import math

from mathutils import Matrix

from lowpoly import treasures
from lowpoly.treasures import curve, lobes, star


def build(lp, p, seed, primary="honey", accent="lavender"):
    k = treasures.Kit(p, "small", primary, accent)
    k.ceiling = 3800
    # Box: foot, waist, lid, turned in one.
    for i in range(3):
        a = math.tau * (i + 0.5) / 3 + math.pi / 2
        k.turned([(0.05, 0.0, 0.5), (0.095, 0.04, 0.9), (0.08, 0.10, 0.7)], (0.42 * math.cos(a), 0.42 * math.sin(a), 0), sides=7)
    k.turned([(0.48, 0.055, 0.42), (0.60, 0.08, 0.80), (0.615, 0.14, 0.97), (0.55, 0.19, 0.66), (0.525, 0.24, 0.60), (0.525, 0.42, 0.66), (0.575, 0.455, 0.82), (0.60, 0.50, 0.98), (0.575, 0.55, 0.99), (0.40, 0.585, 0.90), (0.0, 0.59, 0.86)], (0, 0, 0), sides=22)
    # Painted band with a scalloped upper edge, thick enough to be a layer of its own.
    n, per = 11, 4
    lo, hi = [], []
    for i in range(n * per):
        a = math.tau * i / n / per
        lo.append((a, 0.225))
        hi.append((a, 0.315 + 0.075 * abs(math.sin(math.pi * i / per)) ** 0.7))
    pt = lambda r, q: [(r * math.cos(a), r * math.sin(a), z) for a, z in q]
    k.skin([pt(0.515, lo), pt(0.555, lo), pt(0.555, hi), pt(0.515, hi)], closed=True)
    k.tone(lambda co, nn: 0.80 + 0.12 * nn.z)
    for i in range(n):  # a small gilded nail under every scallop
        a = math.tau * (i + 0.5) / n
        c, s = math.cos(a), math.sin(a)
        k.dome((0.553 * c, 0.553 * s, 0.295), (c, s, 0), 0.026, 0.026, 0.02, "Honey", sides=6, shade=0.9, sink=0.01)
    # Crank at the right side.
    with k.on("Primary"):
        k.spin([(0.075, 0.0, 0.6), (0.08, 0.025, 0.95), (0.04, 0.045, 0.7), (0.03, 0.12, 0.8)], (0.52, 0, 0.33), sides=8, rot=(0, 90, 0))
        k.cord(curve([(0.63, 0, 0.33), (0.645, -0.05, 0.36), (0.645, -0.13, 0.42)], 4), 0.024, sides=5, shade=0.84)
    k.knob((0.625, -0.135, 0.425), 0.048, way=(1, 0, 0), sides=8)

    # Night-coloured felt let into the lid, a cloud on it, low and thick.
    k.spin([(0.47, 0.575, 0.5), (0.465, 0.60, 0.80), (0.43, 0.607, 0.88), (0.0, 0.607, 0.84)], sides=22)
    k.puff([(0, 0, 0.20, 0.20), (-0.24, -0.04, 0.15, 0.13), (0.24, 0.03, 0.16, 0.14), (-0.10, 0.14, 0.15, 0.13), (0.11, -0.14, 0.15, 0.13), (-0.10, -0.13, 0.14, 0.12), (0.12, 0.14, 0.14, 0.12)], 0.14, 0.01, Matrix.Translation((0, 0, 0.606)), n=36, k=9.0, steps=(0.45, 0.74, 0.93), behind=(0.9,), colour="Trim")
    with k.on("Honey"):
        k.cord([(0, 0, 0.66), (0, 0, 0.80), (0, 0, 0.92)], 0.026, sides=6, ref=(0, 1, 0), shade=0.80)
        k.spin([(0.05, 0.0, 0.6), (0.062, 0.02, 0.98), (0.045, 0.05, 0.7)], (0, 0, 0.71), sides=8)

    # Moon: a fat crescent, its section round, thin at the horns. Built in x, z.
    m, zc, Ro = 19, 1.32, 0.46
    rings = []
    for i in range(m):
        t = i / (m - 1)
        a = math.radians(62 + (360 - 118) * t)  # from the upper horn round the left and the bottom to the lower one
        w = math.sin(math.pi * min(1.0, max(0.0, t))) ** 0.72
        half = 0.018 + 0.150 * w
        d = 0.018 + 0.135 * w
        r = Ro - half
        rings.append([(r * math.cos(a) + half * math.cos(b) * math.cos(a), d * math.sin(b), zc + (r + half * math.cos(b)) * math.sin(a)) for b in (math.tau * j / 12 for j in range(12))])
    k.skin(rings)
    k.tone(lambda co, nn: 0.82 + 0.12 * nn.z + 0.04 * abs(nn.y), relief=0.10)
    # Its face, front and back, so that it is asleep from both sides while it turns.
    for on, s in ((k.front, 1), (k.rear, -1)):
        cx = -0.285 * s
        k.thread([(cx + 0.055 * math.cos(b), zc + 0.035 - 0.040 * math.sin(b)) for b in (math.pi * j / 4 for j in range(5))], on, 0.015, "Honey", shade=0.42)
        k.thread([(cx + 0.045 * s + 0.028 * math.cos(b), zc - 0.088 - 0.022 * math.sin(b)) for b in (math.pi * j / 3 for j in range(4))], on, 0.012, "Honey", shade=0.42)
        k.applique(treasures.ellipse(0.036, 0.026, cx - 0.045 * s, zc - 0.055, 8), on, 0.010, "Trim", shade=0.92)
    # The star that hangs in the moon's curve.
    hx = 0.10
    with k.on("Honey"):
        top, _ = k.cast((hx, 0, zc), (0, 0, 1))
        k.cord([(hx, 0, top.z + 0.02), (hx, 0, zc + 0.12)], 0.011, sides=4, ref=(0, 1, 0), shade=0.7)
        k.plump(star(0.155, 0, 0), 0.05, 0.05, Matrix.Translation((hx, 0, zc - 0.02)) @ k.face((0, -1, 0)), "Honey", steps=((0.60, 0.90),), shade=0.90, edge=0.025)
        # Stars on wires round the cloud, each at its own height.
        for x, y, z, r in ((-0.40, -0.24, 0.86, 0.095), (0.42, -0.20, 0.96, 0.11), (0.30, 0.34, 0.90, 0.085), (-0.30, 0.34, 1.0, 0.09)):
            k.cord(curve([(x * 0.86, y * 0.86, 0.57), (x * 1.04, y * 1.04, (z + 0.57) / 2), (x, y, z - 0.03)], 4), 0.012, sides=4, shade=0.72)
            k.plump(star(r), 0.034, 0.034, Matrix.Translation((x, y, z)) @ k.face((0.35 * x, -1, 0)), "Honey", steps=((0.60, 0.90),), shade=0.90, edge=0.02)
    k.attach("Spin", (0, 0, zc))
    k.done((1.5, 1.5), [((0, 0, 0.30), (1.2, 1.2, 0.60)), ((0, 0, 1.2), (0.9, 0.5, 1.2))])
