"""Love letter wall shelf (Little Treasures): a letter has been delivered and stays. Its back is a thick
wooden envelope with round corners, the folds carved as real overlapping boards, its open flap closed with
a stuffed heart; the sheet inside looks out over the upper edge. The ledge in front of it, with a low lip so
that nothing rolls off, carries small plushies on two scrolled brackets over a scalloped trim.

PrimaryColor: envelope, ledge, brackets. AccentColor: heart, trim, piping of the flap. The letter (Trim) is
fixed. For walls: 3 x 1, 2 high, back flush.
"""
import math

from lowpoly import treasures
from lowpoly.treasures import curve, heart, rounded


def build(lp, p, seed, primary="cream", accent="dustyPink"):
    k = treasures.Kit(p, "storage", primary, accent)
    k.ceiling = 3000
    rear, z = 0.49, 0.50  # the ledge's top
    a, b, zc = 1.34, 0.74, 1.12  # half sizes of the envelope and its middle

    def board(outline, y, thick, bevel=0.03, tone=0.86, edge=0.99):
        """A sawn, painted board standing at the wall, its face at y."""
        k.cutout([(x, q) for x, q in outline], thick, at=(0, y + thick / 2, 0), bevel=bevel, upright=False)
        k.coat(tone, edge, 0.10)

    # The sheet inside, with a scalloped edge, behind the envelope's face.
    with k.on("Trim"):
        w, n = 1.10, 9
        crown = []
        for i in range(n * 4 + 1):
            x = w - 2 * w * i / (n * 4)
            crown.append((x, 1.86 + 0.075 * abs(math.sin(math.pi * i / 4)) ** 0.7))
        board([(-w, 1.2), (w, 1.2)] + crown, rear - 0.11, 0.09, bevel=0.018, tone=0.96, edge=1.0)
    # Envelope: the back board, the two side folds, the lower fold over them, the flap over all.
    board([(x, zc + q) for x, q in rounded(a, b, 28, 7.0)], rear - 0.24, 0.14, bevel=0.045, tone=0.76)
    y = rear - 0.24
    top, low = zc + b - 0.05, zc - b + 0.03

    def soft(points, n):
        return [(q.x, q.y) for q in curve([(x, w, 0) for x, w in points], n)]

    for s in (-1, 1):
        side = soft([(s * 1.29, low + 0.10), (s * 0.72, 0.86), (s * 0.20, zc + 0.02), (s * 0.20, zc + 0.14), (s * 0.72, 1.44), (s * 1.29, top - 0.10)], 12)
        board(side, y - 0.045, 0.06, bevel=0.022, tone=0.84)
    lower = soft([(-1.24, low + 0.02), (-0.78, 0.74), (-0.22, 1.10), (0.0, 1.17), (0.22, 1.10), (0.78, 0.74), (1.24, low + 0.02)], 19)
    board(lower, y - 0.085, 0.06, bevel=0.022, tone=0.90)
    flap = soft([(1.27, top - 0.02), (1.02, top - 0.24), (0.52, 1.24), (0.16, 1.02), (0.0, 0.985), (-0.16, 1.02), (-0.52, 1.24), (-1.02, top - 0.24), (-1.27, top - 0.02)], 25)
    board([(-1.20, top + 0.02), (1.20, top + 0.02)][::-1] + flap[::-1], y - 0.135, 0.075, bevel=0.028, tone=0.93)
    # Piping along the flap's edge.
    with k.on("Accent"):
        k.cord([(x * 0.955, y - 0.135, w + 0.055) for x, w in flap[1:-1]], 0.032, sides=5, ref=(0, 1, 0), shade=0.86)
    # The heart that closes it: stuffed, with a running stitch along its edge.
    k.applique(heart(0.62, 0, 1.10, 24), k.front, 0.13, "Accent", shade=0.86, steps=((0.93, 0.80), (0.76, 0.98), (0.40, 1.08)), sink=0.03)
    k.running(heart(0.47, 0, 1.105, 24), k.front, long=0.075, gap=0.055, r=0.017, closed=True)

    # Ledge with its lip.
    k.slab(rounded(1.46, 0.46, 24, 7.0), 0.13, (0, rear - 0.475, z - 0.13), bevel=0.045)
    k.coat(0.90, 1.0, 0.10)
    lip = treasures.plan(1.42, 0.42, 30, 7.0, (0, rear - 0.475))
    k.cord([(x, q, z + 0.012) for x, q in lip], 0.042, sides=6, closed=True, ref=(0, 0, 1), colour="primary", shade=0.96)
    k.scallops(2.70, 0.24, 9, (0, rear - 0.89, z - 0.105), thick=0.06, band=0.28, k=6)
    for s in (-1, 1):
        k.scallops(0.66, 0.24, 2, (s * 1.405, rear - 0.545, z - 0.105), thick=0.06, band=0.28, k=6, yaw=90)
        # scrolled brackets: own x is depth
        k.cutout([(0.47, 0.0), (0.47, z - 0.10), (-0.30, z - 0.10), (-0.33, z - 0.19), (-0.22, z - 0.25), (-0.02, z - 0.27), (0.12, z - 0.35), (0.22, 0.05), (0.34, 0.0)], 0.17, bevel=0.04, rot=(0, 0, 90), at=(s * 0.95, 0, 0))
        k.coat(0.84, 0.99, 0.09)
    k.attach("WallBack", (0, 0.5, z))
    k.done((3, 1), [((0, 0.02, z - 0.10), (2.92, 0.94, 0.22)), ((0, rear - 0.19, 1.18), (2.7, 0.38, 1.4))], wall=True,
           surfaces=[("Ledge", (0, rear - 0.60, z), (2.5, 0.5), None)])
