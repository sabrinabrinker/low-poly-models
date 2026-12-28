"""Framed plushie picture: a small teddy in soft relief before a painted ground, in a scalloped
cream mount and a thick wooden frame with rounded corners, hung from a ribbon bow.

PrimaryColor: the frame. AccentColor: ground and bow. The teddy (Fur, Ink) and cream (Trim) are fixed.
For walls: 1.5 x 0.5, 2 high, back flush with the wall side.
"""
import math

from lowpoly import cozy
from mathutils import Matrix


def build(lp, p, seed, primary="honey", accent="sage"):
    k = cozy.Kit(p, "small", primary, accent)
    rear, zc = 0.25, 0.76
    a, b = 0.72, 0.74
    # Frame: one ring of wood, its section rounded.
    out, inn = cozy.rounded(a, b, 20, 4.0), cozy.rounded(a - 0.17, b - 0.17, 20, 3.6)
    mix = lambda t, y: [(p0 * (1 - t) + q0 * t, y, zc + p1 * (1 - t) + q1 * t) for (p0, p1), (q0, q1) in zip(out, inn)]
    f = rear - 0.21
    k.skin([mix(0.0, rear), mix(0.0, f + 0.06), mix(0.18, f), mix(0.72, f), mix(1.0, f + 0.06), mix(1.0, rear)], closed=True, colour="primary")
    k.tone(lambda co, n: 0.80 + 0.12 * max(0.0, -n.y) - 0.30 * (abs(co.x) < a - 0.15 and abs(co.z - zc) < b - 0.15) , tile="wood")
    # Mount, then the ground with a scalloped edge.
    sheet = lambda pts, y0, y1: k.skin([[(x, y, zc + z) for x, z in pts] for y in (y0, y1)])
    with k.on("Trim"):
        sheet(cozy.rounded(a - 0.10, b - 0.10, 16, 3.6), rear - 0.02, rear - 0.08)
        k.tone(0.86)
    n = 40
    wavy = [((0.44 + 0.03 * abs(math.sin(math.pi * i / 4))) * math.cos(math.tau * i / n), (0.44 + 0.03 * abs(math.sin(math.pi * i / 4))) * math.sin(math.tau * i / n)) for i in range(n)]
    with k.on("Accent"):
        sheet(wavy, rear - 0.07, rear - 0.11)
        k.tone(0.80)
    # The teddy: domes on the ground, none reaches through the back.
    y = rear - 0.10

    def dome(ch, x, z, rx, rz, deep, at=0.0, sides=12, paint=None):
        mark = k.mark()
        with k.on(ch):
            k.spin([(1.0, 0.0, 0.52), (0.96, 0.30, 0.72), (0.74, 0.70, 0.84), (0.38, 0.94, 0.90), (0.0, 1.0, 0.92)] if sides > 9 else [(1.0, 0.0, 0.5), (0.72, 0.70, 0.84), (0.0, 1.0, 0.95)], sides=sides)
        k.place(mark, Matrix.Translation((x, y - at, zc + z)) @ Matrix.Rotation(math.radians(90), 4, "X") @ Matrix.Diagonal((rx, rz, deep, 1)))

    dome("Fur", 0, -0.33, 0.27, 0.15, 0.09, sides=14)
    for sx in (-1, 1):
        dome("Fur", sx * 0.215, 0.275, 0.12, 0.12, 0.07)
        dome("Trim", sx * 0.215, 0.27, 0.068, 0.068, 0.03, 0.060, sides=8)
    dome("Fur", 0, 0.05, 0.315, 0.285, 0.15, sides=16)
    for sx in (-1, 1):
        dome("Ink", sx * 0.125, 0.085, 0.030, 0.036, 0.03, 0.125, sides=8)
    dome("Trim", 0, -0.045, 0.135, 0.10, 0.075, 0.125)
    dome("Ink", 0, -0.005, 0.046, 0.033, 0.03, 0.185, sides=8)
    k.bow((0, y - 0.075, zc - 0.25), 0.17, tails=False)
    # Ribbon it hangs from.
    top = zc + b
    k.cord([(-0.30, rear - 0.09, top - 0.06), (-0.12, rear - 0.07, top + 0.20), (0.0, rear - 0.06, top + 0.30), (0.12, rear - 0.07, top + 0.20), (0.30, rear - 0.09, top - 0.06)], 0.032, sides=5, shade=0.74, ref=(0, 1, 0))
    k.bow((0, rear - 0.085, top + 0.29), 0.23)
    k.attach("WallBack", (0, rear, 0))
    k.done((1.5, 0.5), [((0, rear - 0.12, zc), (1.44, 0.24, 1.5))], wall=True)
