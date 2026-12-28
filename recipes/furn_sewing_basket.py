"""Sewing basket: a small round wicker basket with a gingham lining and a twisted handle, filled
with thread on wooden spools, a ball of wool and a plump pincushion with three pins.

PrimaryColor: wicker, handle, spools. AccentColor: lining, pincushion. The threads (Rose, Honey) and
cream (Trim: linen, pin heads) are fixed. For tables and shelves, footprint 1.5 x 1.5, 1.3 high.
"""
import math

from lowpoly import cozy
from mathutils import Matrix

N = 16


def build(lp, p, seed, primary="honey", accent="sage"):
    k = cozy.Kit(p, "small", primary, accent)
    z0, coils, ch = 0.05, 2, 0.21
    rim = z0 + coils * ch

    def ring(z, out):
        r = 0.50 + 0.10 * max(0.0, min(1.0, (z - z0) / (rim - z0))) + out * 0.8
        return [(r * math.cos(math.tau * i / N), r * math.sin(math.tau * i / N), z) for i in range(N)]

    k.woven(ring, z0, coils, ch, inner=0.10, floor=z0 + 0.10, bulge=0.04, dip=0.02)
    k.cord([(0.50 * math.cos(math.tau * i / N), 0.50 * math.sin(math.tau * i / N), 0.05) for i in range(N)], 0.05, sides=4, closed=True, rope=True, ref=(0, 0, 1), colour="primary")
    k.lining(ring, rim, 0.17, 0.22, wave=0.03, waves=4)
    arch = [(0.575 * math.cos(math.pi * i / 10), 0, rim - 0.06 + 0.82 * math.sin(math.pi * i / 10) ** 0.85) for i in range(11)]
    k.cord(arch, 0.05, sides=5, rope=True, ref=(0, 1, 0), colour="primary")

    # Folded linen, on which everything lies.
    with k.on("Trim"):
        k.spin([(0.42, rim - 0.20, 0.3), (0.38, rim - 0.11, 0.62), (0.0, rim - 0.07, 0.80)], sides=12)

    def spool(x, y, z, ch, lean, turn):
        mark = k.mark()
        k.turned([(0.10, 0.0, 0.7), (0.125, 0.035, 0.95), (0.07, 0.06, 0.5), (0.07, 0.26, 0.5), (0.125, 0.285, 0.9), (0.105, 0.32, 0.98), (0.0, 0.305, 0.5)], (0, 0, 0), sides=8)
        with k.on(ch):
            k.spin([(0.095, 0.055, 0.5), (0.122, 0.10, 0.92), (0.122, 0.22, 0.92), (0.095, 0.265, 0.5)], sides=9)
        k.place(mark, Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Rotation(math.radians(lean), 4, "X"))

    spool(-0.24, -0.17, rim - 0.12, "Rose", 14, -40)
    spool(0.02, 0.26, rim - 0.10, "Honey", -12, 10)
    spool(-0.24, 0.13, rim - 0.16, "Trim", 8, 80)
    # Pincushion: eight stuffed segments drawn together in the middle.
    m, (cx, cy, cz) = 16, (0.21, -0.08, rim - 0.10)
    seg = lambda r, z, d: [(cx + r * (1 - d * (i % 2)) * math.cos(math.tau * i / m), cy + r * (1 - d * (i % 2)) * math.sin(math.tau * i / m), cz + z) for i in range(m)]
    k.skin([seg(0.12, 0.0, 0), seg(0.23, 0.07, 0.10), seg(0.25, 0.16, 0.13), seg(0.18, 0.265, 0.12), seg(0.06, 0.285, 0.1), [(cx, cy, cz + 0.255)]])
    k.tone(lambda co, n: 0.62 + 0.30 * n.z, relief=0.5)
    for i, (dx, dy) in enumerate(((0.05, -0.12), (0.12, 0.03), (-0.06, 0.05))):
        with k.on("Trim"):
            k.cord([(cx + dx, cy + dy, cz + 0.20), (cx + dx * 1.3, cy + dy * 1.3, cz + 0.36)], 0.012, sides=3)
            p.sphere(r=0.038, detail=0, at=(cx + dx * 1.3, cy + dy * 1.3, cz + 0.38), color="accent").smooth()
            k.tone(0.95)
    k.done((1.5, 1.5), [((0, 0, 0.35), (1.2, 1.2, 0.7))])
