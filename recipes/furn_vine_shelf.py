"""Strawberry vine wall shelf: a thick board on two scrolled brackets with a low waved back, and a
strawberry plant that has grown along it: the vine lies on the crest and hangs down at both ends,
with ripe berries and open flowers.

PrimaryColor: the wood. AccentColor: the scalloped trim under the board and the flowers' hearts.
Leaves, berries and petals are fixed. For walls: 4 x 1, the board carries small decorations.
"""
import math

from lowpoly import sweets


def build(lp, p, seed, primary="whitewash", accent="dustyPink"):
    k = sweets.Kit(p, "storage", primary, accent)
    rear, z = 0.49, 1.02
    k.slab(sweets.rounded(1.86, 0.44, 20, 7.0), 0.17, (0, rear - 0.45, z - 0.17), bevel=0.05, row=0)
    crest = lambda x: z + 0.46 + 0.17 * math.cos(x * math.pi / 1.72) + 0.03 * math.cos(x * math.pi / 0.57)
    m = 16
    k.cutout([(-1.74, z - 0.03), (1.74, z - 0.03)] + [(x, crest(x)) for x in (1.74 - 3.48 * i / m for i in range(m + 1))], 0.13, bevel=0.04, row=1, upright=False, at=(0, rear - 0.07, 0))
    for sx in (-1, 1):  # brackets: own x is depth
        k.cutout([(0.47, 0.14), (0.47, z - 0.15), (-0.26, z - 0.15), (-0.28, z - 0.27), (-0.12, z - 0.33), (0.06, z - 0.44), (0.12, z - 0.62), (0.20, z - 0.80), (0.34, z - 0.90)], 0.18, bevel=0.045, row=1 + sx, rot=(0, 0, 90), at=(sx * 1.18, 0, 0))
    k.scallops(3.50, 0.30, 11, (0, rear - 0.76, z - 0.14), thick=0.07, band=0.30, k=5)

    # The vine: down at the left, over the crest, down at the right.
    y = rear - 0.20
    path = sweets.curve([(-1.62, -0.16, 0.12), (-1.74, -0.16, 0.52), (-1.74, 0.0, z + 0.14), (-1.52, y, crest(1.5) + 0.02), (-0.80, y, crest(0.8) + 0.03), (0, y, crest(0) + 0.05), (0.80, y, crest(0.8) + 0.03), (1.52, y, crest(1.5) + 0.02), (1.74, 0.0, z + 0.14), (1.74, -0.16, 0.62), (1.64, -0.16, 0.36)], 25)
    with k.on("Leaf"):
        k.cord(path, [0.055] * 24 + [0.03], sides=5, shade=0.56)
        for i in range(1, 24):
            q = path[i]
            side = 1 if i % 2 else -1
            hang = abs(q.x) > 1.55
            way = (side * 0.75 * (0.5 if side * q.x > 0 else 1) + 0.1 * math.sin(i * 2.1), -0.75, 0.10 + 0.3 * math.cos(i * 1.7)) if hang else (0.7 * math.sin(i * 2.4), -0.72, 0.55 * side + 0.15)
            k.leaf(tuple(q), way, (0.31 if hang else 0.37) + 0.05 * math.sin(i * 1.3), 0.72, up=(0, -0.6, 0.8), droop=0.30, shade=0.70 + 0.09 * math.sin(i * 2.9))
    for i, dx, r in ((1, -0.02, 0.15), (3, -0.02, 0.13), (8, 0.0, 0.14), (12, 0.05, 0.16), (17, 0.0, 0.14), (23, 0.02, 0.15)):
        q = path[i]
        a = (q.x + dx, q.y - 0.10, q.z - 0.08)
        with k.on("Leaf"):
            k.cord([tuple(q), (q.x + dx, q.y - 0.07, q.z + 0.03), a], 0.024, sides=3, shade=0.58)
        k.strawberry(a, (0.10 * math.sin(i), -0.30, -1), r, 2.0 * r, sides=7, seeds=5, leaves=4, stem=False, turn=i)
    for i, dz, r in ((5, 0.04, 0.19), (10, 0.05, 0.17), (14, 0.05, 0.20), (19, 0.04, 0.18)):
        q = path[i]
        k.blossom((q.x, q.y - 0.06, q.z + dz), (0.2 * math.sin(i), -1, 0.45), r, "Trim", "Accent", turn=0.7 * i)
    k.attach("WallBack", (0, 0.5, z))
    k.done((4, 1), [((0, 0.04, z - 0.08), (3.72, 0.9, 0.18)), ((0, 0.42, z + 0.25), (3.5, 0.14, 0.5))] + [((sx * 1.18, 0.2, 0.5), (0.2, 0.56, 0.7)) for sx in (-1, 1)], wall=True,
           surfaces=[("Top", (0, -0.12, z), (3.0, 0.55), None)])
