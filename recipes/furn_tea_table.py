"""Scalloped tea table: a cake stand grown to a table. A top with a scalloped edge on one full turned
column with a scalloped foot, a cut cloth trim under the rim and a cut lace mat on the wood.

PrimaryColor: the wood. AccentColor: the trim. The lace (Trim) is fixed. Top 0.54 H, 3.9 across,
footprint 4 x 4, for two chairs.
"""
import math

from lowpoly import sweets


def build(lp, p, seed, primary="whitewash", accent="dustyPink"):
    k = sweets.Kit(p, "table", primary, accent)
    top, t = 2.70, 0.24
    k.slab(sweets.lobes(1.82, 12, 0.13, 4), t, (0, 0, top - t), bevel=0.07)
    k.coat(0.88, 0.99, 0.12)
    ring = [((1.66 * math.cos(math.tau * i / 40), 1.66 * math.sin(math.tau * i / 40), top - t + 0.02), (math.cos(math.tau * i / 40), math.sin(math.tau * i / 40), 0)) for i in range(40)]
    k.icing([(x, y) for (x, y, _), _ in ring], top - t - 0.13, top - t + 0.04, 12, drop=0.34, out=0.05, per=5, low=1.0, colour="Accent")
    with k.on("Primary"):
        k.spin([(0.34, 0.30, 0.70), (0.25, 0.46, 0.80), (0.37, 0.60, 1.0), (0.23, 0.74, 0.76), (0.29, 1.00, 0.92), (0.41, 1.40, 1.0), (0.32, 1.76, 0.90), (0.26, 1.90, 0.74), (0.45, 2.02, 1.0), (0.43, 2.14, 0.80), (1.10, 2.36, 0.40), (1.60, top - t + 0.02, 0.32)], (0, 0, 0), sides=11)
    # Foot: scalloped like the top, rising to the column.
    foot = sweets.lobes(1.0, 8, 0.09, 4, 0.7)
    ringed = lambda s, z, e=0.0: [((x * s, y * s, z)) for x, y in ([(a * (1 - e) + 1.03 * e * math.cos(math.atan2(b, a)), b * (1 - e) + 1.03 * e * math.sin(math.atan2(b, a))) for a, b in foot])]
    k.skin([ringed(0.95, 0.0), ringed(1.0, 0.06), ringed(0.96, 0.15), ringed(0.70, 0.21, 0.6), ringed(0.40, 0.29, 1.0), ringed(0.29, 0.38, 1.0)], colour="primary")
    k.tone(lambda co, n: 0.84 + 0.13 * n.z if co.z > 0.03 else 0.5)
    # Lace: a round of cut cloth, the painted top shows through its holes.
    m = 12
    holes = []
    for i in range(m):
        c, s = math.cos(math.tau * (i + 0.5) / m), math.sin(math.tau * (i + 0.5) / m)
        holes.append([(1.10 * c + 0.10 * math.cos(math.tau * j / 5), 1.10 * s + 0.10 * math.sin(math.tau * j / 5)) for j in range(5)])
    with k.on("Trim"):
        k.cutout(sweets.lobes(1.24, m, 0.13, 3), 0.035, holes=holes, rot=(-90, 0, 0), at=(0, 0, top + 0.014), bevel=0.012)
        k.tone(lambda co, n: 0.94 if n.z > 0.5 else 0.6)
    k.attach("TableTop", (0, 0, top + 0.03))
    for i, a in enumerate((0, 90, 180, 270)):
        a = math.radians(a)
        k.attach(f"Setting{i + 1}", (math.sin(a) * 1.35, -math.cos(a) * 1.35, top))
    k.done((4, 4), [((0, 0, top - 0.25), (3.7, 2.0, 0.5)), ((0, 0, top - 0.25), (2.0, 3.7, 0.5)), ((0, 0, 1.1), (0.75, 0.75, 2.2)), ((0, 0, 0.12), (1.9, 1.9, 0.24))],
           surfaces=[("Top", (0, 0, top + 0.03), (2.5, 2.5), None)])
