"""Small round tea table: a thick honey plank top with a rounded edge over a
scalloped ivory skirt, on a plump turned pedestal with four curled feet, and
a round gingham cloth with a scalloped hem laid on top.

Top 2.2 studs up: just above an armchair's rests. TableTop marks its middle;
Slot1 to Slot3 hold three pastries round it, each up to 1.4 across.
"""
import math

SHEET = "plush"


def build(lp, p, seed, H=None, width=3.2, top="honey", base="ivory", accent="honey_dark", cloth="gingham_rose"):
    p.category = "tea_table"
    H = H or p.palette.cfg.get("avatar_height", 5)
    surface, r, t = 0.44 * H, width / 2, 0.28
    under = surface - t
    # Top: a turned disc, planks on the flat.
    p.lathe([(r - 0.12, 0), (r, 0.09), (r, t - 0.1), (r - 0.11, t)], sides=24, at=(0, 0, under), color=top)
    p.smooth().shade(0.6)
    flat = [f for f in p.last if f.normal.z > 0.95 and f.calc_center_median().z > surface - 0.02]
    p.pattern("planks_honey", axis="z", cell=(2 * r - 0.2) / 5 * 1.03, piece=flat)
    # Skirt: one shallow bowl whose lip hangs in nine soft scallops.
    n, sub, rs, drop = 9, 4, r - 0.17, 0.34
    lip = [drop * (0.58 + 0.42 * math.sin(math.pi * (i % sub) / sub)) for i in range(n * sub)]
    ring = [(math.cos(math.tau * i / (n * sub)), math.sin(math.tau * i / (n * sub))) for i in range(n * sub)]
    p.loft([[(0, 0, under - 0.05)], [(c * (rs - 0.03), s * (rs - 0.03), under - d) for (c, s), d in zip(ring, lip)],
            [(c * rs, s * rs, under + 0.03) for c, s in ring]], color=base)
    p.smooth().shade(0.35)
    # Pedestal: a plump turned vase with a honey collar.
    col = [(0.34, 0.2), (0.47, 0.34), (0.48, 0.5), (0.33, 0.7), (0.32, 0.86), (0.45, 1.1), (0.47, 1.26), (0.3, 1.46), (0.5, under - 0.06)]
    p.lathe(col, sides=12, color=base)
    p.smooth().shade(0.4)
    p.lathe([(0.33, 0), (0.45, 0.045), (0.45, 0.125), (0.33, 0.17)], sides=12, at=(0, 0, 0.69), color=accent)
    p.smooth().shade(0.3)
    # Four stout feet that curl out and settle flat on the floor.
    curl = [(0.2, 0.46, 0.24, 0.2), (0.52, 0.45, 0.23, 0.21), (0.78, 0.29, 0.19, 0.19), (0.98, 0.17, 0.2, 0.2), (1.14, 0.15, 0.17, 0.17)]
    for k in range(4):
        rings = [[(d, wide * math.cos(math.tau * i / 8), max(0.0, z + high * math.sin(math.tau * i / 8))) for i in range(8)] for d, z, high, wide in curl]
        p.loft(rings + [[(1.24, 0.0, 0.12)]], rot=(0, 0, 45 + 90 * k), color=base).smooth().shade(0.4)
    if cloth:
        # Round cloth: a thin disc with a scalloped hem, flat on the wood.
        m, ct, rc = 9, 0.03, r - 0.34
        hem = []
        for i in range(m * 4):
            a = math.tau * i / (m * 4)
            rr = rc * (0.91 + 0.09 * math.sin(math.pi * (i % 4) / 4))
            hem.append((rr * math.cos(a), rr * math.sin(a)))
        p.prism(hem, depth=ct, at=(0, 0, surface + ct / 2), rot=(90, 0, 0), color="rose_textile")
        p.pattern(cloth, axis="z", cell=0.2, angle=45)
        surface += ct
    p.attach("TableTop", (0, 0, surface))
    reach = 0.525 * r  # neighbours 0.91 r apart
    for k in range(3):
        a = math.radians(-90 + 120 * k)
        p.attach(f"Slot{k + 1}", (reach * math.cos(a), reach * math.sin(a), surface))
