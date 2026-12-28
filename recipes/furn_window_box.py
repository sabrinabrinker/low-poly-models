"""Floral window box: a deep wooden trough on two curved brackets, a painted scalloped trim along
its front and sides, full of leaves, open flowers and daisies, two tendrils over the edge.

PrimaryColor: all timber. AccentColor: the trim and the flowers. Leaf and cream (Trim) are fixed.
It hangs under a window or on any wall: back flat at the wall side. 4 x 1.5 studs.
"""
import math
import random

from lowpoly import cozy


def build(lp, p, seed, primary="honey", accent="dustyPink"):
    k = cozy.Kit(p, "plant", primary, accent)
    rng = random.Random(seed + 4)
    W, rear = 3.70, 0.75
    z0, z1 = 0.62, 1.50
    yf0, yf1 = -0.30, -0.44  # the front leans out
    t = 0.14

    # Trough: front of two boards, back, floor; the ends stand proud with rounded shoulders.
    for i, (a, b) in enumerate(((z0, 1.05), (1.05, z1))):
        f = lambda z: yf0 + (yf1 - yf0) * (z - z0) / (z1 - z0)
        zm = (a + b) / 2
        k.beam([((x, f(zm) + t / 2, zm), (b - a) / 2, t / 2) for x in (-W / 2 + 0.06, 0, W / 2 - 0.06)], (0, yf1 - yf0, z1 - z0), (0, -(z1 - z0), yf1 - yf0), bevel=0.035, row=i)
    k.board((W - 0.12, t, z1 - z0), (0, rear - t / 2, z0), bevel=0.03, row=2)
    k.board((W - 0.12, rear - yf0 - 0.04, 0.13), (0, (rear + yf0) / 2 + 0.02, z0 - 0.02), bevel=0.03, row=0)
    end = [(yf0 - 0.05, z0 - 0.05), (yf1 - 0.05, z1 - 0.10), (yf1 - 0.03, z1 + 0.03), (yf1 + 0.10, z1 + 0.09), (rear - 0.12, z1 + 0.09), (rear, z1 + 0.02), (rear, z0 - 0.05)]
    for sx in (-1, 1):
        k.cutout(end, 0.17, bevel=0.045, row=1, rot=(0, 0, 90), at=(sx * (W / 2 - 0.05), 0, 0), upright=False)
    # Brackets below.
    for sx in (-1, 1):
        x = sx * 1.18
        k.beam([((x, rear - 0.08, 0.0), 0.14, 0.08), ((x, rear - 0.08, 0.35), 0.14, 0.085), ((x, rear - 0.08, z0), 0.14, 0.085)], (1, 0, 0), (0, 1, 0), bevel=0.035, row=1)
        arc = [(rear - 0.10, 0.12), (0.42, 0.18), (0.16, 0.34), (0.00, z0 - 0.02)]
        k.beam([((x, y, z), 0.12, 0.085) for y, z in arc], (1, 0, 0), lambda i: (0, (0.3, 0.45, 0.8, 1.0)[i], (1.0, 0.9, 0.5, 0.25)[i]), bevel=0.03, row=0)
    # Painted trim.
    lean = math.degrees(math.atan2(yf0 - yf1, z1 - z0))
    k.scallops(W - 0.22, 0.42, 8, (0, 0, 0), thick=0.07, band=0.45, k=4)
    p.rotate((lean, 0, 0)).move((0, yf1 - 0.012, z1 + 0.0))

    # Planting.
    zg = z1 + 0.02
    mid = (rear + yf1) / 2 - 0.02
    k.greens((0, mid, zg), (1.80, 0.56, 0.42), 46, 0.40, low=0.0, seed=seed, e=5.0, back=rear - 0.03)
    kinds = [("Accent", "Trim"), ("Trim", "Accent")]
    for i, (x, y, z, r) in enumerate([(-1.50, -0.30, 0.24, 0.25), (-1.12, -0.38, 0.38, 0.28), (-0.68, -0.34, 0.26, 0.24), (-0.28, -0.38, 0.40, 0.29), (0.16, -0.36, 0.26, 0.24), (0.58, -0.38, 0.40, 0.29),
                                       (0.98, -0.34, 0.27, 0.24), (1.42, -0.32, 0.35, 0.27), (-1.32, 0.12, 0.52, 0.25), (-0.72, 0.10, 0.60, 0.27), (0.02, 0.10, 0.62, 0.26), (0.74, 0.10, 0.62, 0.26), (1.24, 0.12, 0.52, 0.24)]):
        k.blossom((x, mid + y, zg + z - (0.17 if y > 0 else 0.03)), (0.25 * math.sin(i * 2.1), -0.85 if y < 0 else -0.45, 0.75), r, *kinds[(i + (i > 7)) % 2], turn=rng.random())
    with k.on("Leaf"):
        for x, drop, sw in ((-1.62, 0.72, 0.10), (1.58, 0.60, -0.08)):
            pts = cozy.curve([(x * 0.96, mid - 0.25, zg + 0.10), (x, yf1 - 0.12, zg + 0.10), (x + sw, yf1 - 0.17, zg - 0.30), (x + sw * 0.3, yf1 - 0.13, zg - drop)], 7)
            k.cord(pts, [0.035] * 5 + [0.028, 0.012], sides=4, shade=0.45)
            for j in range(2, 7):
                k.leaf(pts[j], ((1 if j % 2 else -1) * 0.9, -0.35, -0.55) if j < 6 else (0, -0.1, -1), 0.26, 0.66, up=(0, -1, 0.4), droop=0.1, shade=0.70)

    k.attach("WallBack", (0, rear, 0))
    k.done((4, 1.5), [((0, 0.10, 1.25), (W, 1.25, 1.4))], wall=True)
