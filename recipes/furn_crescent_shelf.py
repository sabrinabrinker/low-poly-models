"""Crescent-shaped display shelf: a carved banana stands on its two tips as an arch, thickest at the
crown; in it sit a counter with a round front and a low shelf, held in front by two turned legs. A
low back of broad boards, coloured and cream in turn, stands behind the goods.

PrimaryColor: the wood of counter, shelf and legs. AccentColor: crescent and stripes.
The cream mat and the brown tips are fixed. One plushie for sale (2.46 x 2.58 x 2.4). Footprint 5 x 3.
"""
import math

from lowpoly import sweets

COUNTER, MAT = 1.56, 0.05


def build(lp, p, seed, primary="birch", accent="butter"):
    k = sweets.Kit(p, "display", primary, accent)
    yb = 0.955
    # The arch: its middle line, half an oval that comes in again at the floor.
    a, b, zc = 2.15, 3.95, 1.55
    pts, rad = [], []
    for i in range(-10, 11):
        t = i / 10
        d = math.radians(118 * t)
        x, z = a * math.sin(d), zc + (b if abs(d) < math.pi / 2 else 3.05) * math.cos(d)
        pts.append((x, yb, z))
        rad.append(0.11 + 0.46 * math.cos(math.radians(86 * t)) ** 1.15)
    low = pts[0][2]
    pts = [(x, y, 0.0 + (z - low) * (1 if z > zc else 1)) for x, y, z in pts]
    pts = [(pts[0][0] + 0.02, yb, 0.0), (pts[0][0], yb, 0.10)] + pts[1:-1] + [(pts[-1][0], yb, 0.10), (pts[-1][0] - 0.02, yb, 0.0)]
    rad = [0.12, 0.13] + rad[1:-1] + [0.13, 0.12]
    k.banana(pts, rad, tall=0.86, n=15, up=(0, 1, 0), ridge=0.10, tips=(2, 2), colour="Accent")
    # Back: broad boards, butter and cream in turn, a low fence so that the crescent stays open above it.
    half = pts[len(pts) // 2:]
    n, w = 9, 0.44
    for i in range(n):
        x = (i - (n - 1) / 2) * w
        q = max(1, next(j for j, c in enumerate(half) if c[0] >= abs(x) - 1e-6))
        t = (abs(x) - half[q - 1][0]) / (half[q][0] - half[q - 1][0])
        z = min(half[q - 1][2] + (half[q][2] - half[q - 1][2]) * t, 2.62 + 0.42 * math.cos(x * 0.72))
        with k.on("Trim" if i % 2 else "Accent"):
            k.board((w - 0.004, 0.11, z - 0.46 - 0.06), (x, yb + 0.02, 0.46), bevel=0.028)
            k.coat(0.86, 0.97, 0.06)
    # Counter and shelf with a round front, their back corners inside the crescent.
    def board(w, front, back, n=14, e=2.6):
        pts = [(w * math.copysign(abs(math.cos(t)) ** (2 / e), math.cos(t)), -(front * abs(math.sin(t)) ** (2 / e))) for t in (math.pi * (1 + i / n) for i in range(n + 1))]
        return [(x, back * 0 + 0.45 + y) for x, y in pts] + [(w, back), (-w, back)]

    k.slab(board(2.12, 1.93, yb), 0.24, (0, 0, COUNTER - 0.24), bevel=0.07, row=2)
    k.slab(board(1.98, 1.60, yb), 0.18, (0, 0, 0.42), bevel=0.06, row=1)
    for sx in (-1, 1):
        k.turned([(0.13, 0.0, 0.45), (0.21, 0.07, 0.80), (0.22, 0.18, 0.95), (0.15, 0.30, 0.65), (0.20, 0.42, 0.55), (0.20, 0.61, 0.80), (0.14, 0.72, 0.70), (0.20, 0.98, 0.95), (0.15, 1.20, 0.72), (0.21, 1.34, 0.45)], (sx * 1.28, -0.78, 0), sides=10)
    # The mat for the goods.
    with k.on("Trim"):
        k.slab(sweets.rounded(1.06, 0.98, 24, 2.6), MAT, (0, -0.28, COUNTER - 0.005), bevel=0.02)
        k.tone(0.92)
    k.attach("WallBack", (0, 1.5, 0))
    k.attach("Slot1", (0, -0.28, COUNTER + MAT))
    k.done((5, 3), [((0, -0.10, COUNTER / 2), (4.2, 2.3, COUNTER)), ((0, yb, 2.6), (3.6, 0.8, 5.2)), ((0, yb, 1.6), (4.9, 0.8, 3.2))], wall=True,
           surfaces=[("Shelf", (0, -0.25, 0.60), (2.0, 1.4), 0.70)])
