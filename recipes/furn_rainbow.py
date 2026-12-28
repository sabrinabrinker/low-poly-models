"""Hanging rainbow: three stuffed arches of cloth sewn side by side, their ends resting in two small
clouds, hung from a cord.

PrimaryColor: the outer arch. AccentColor: the middle arch. The butter-gold inner arch (Honey) and the
clouds and cord (Trim) are fixed. For walls: 2.5 x 0.5, 1.9 high.
"""
import math

from lowpoly import sweets
from mathutils import Matrix


def build(lp, p, seed, primary="dustyPink", accent="sky"):
    k = sweets.Kit(p, "small", primary, accent)
    y, z0 = -0.03, 0.34
    for ch, r, w in (("Primary", 0.86, 0.150), ("Accent", 0.60, 0.145), ("Honey", 0.345, 0.140)):
        n = 15 if r > 0.8 else 13 if r > 0.5 else 11
        path = [(r * math.cos(math.pi * i / (n - 1)), y, z0 + r * 1.02 * math.sin(math.pi * i / (n - 1))) for i in range(n)]
        with k.on(ch):
            k.cord([(path[0][0], y, z0 - 0.08)] + path + [(path[-1][0], y, z0 - 0.08)], w, sides=8, ref=(0, 1, 0), shade=lambda co, nn: 0.78 + 0.10 * nn.z - 0.10 * nn.y)
    for sx, s in ((-1, 1.0), (1, 0.94)):
        k.puff([(0, 0.0, 0.47 * s, 0.25 * s), (-0.29 * s, 0.0, 0.25 * s, 0.24 * s), (0.29 * s, 0.0, 0.24 * s, 0.23 * s), (0.03, 0.14 * s, 0.25 * s, 0.22 * s)], 0.205, 0.27,
               Matrix.Translation((sx * 0.66, y, 0.25)) @ Matrix.Rotation(math.radians(90), 4, "X"), n=26, steps=(0.45, 0.78, 0.95), behind=(0.6, 0.93), colour="Trim")
    with k.on("Trim"):
        top = z0 + 0.86 * 1.02 + 0.13
        k.cord(sweets.curve([(-0.42, y, z0 + 0.86), (-0.27, y + 0.02, top + 0.10), (0.0, y + 0.03, top + 0.27), (0.27, y + 0.02, top + 0.10), (0.42, y, z0 + 0.86)], 9), 0.038, sides=5, shade=0.72)
    k.attach("WallBack", (0, 0.25, top + 0.27))
    k.done((2.5, 0.5), [((0, y, 0.8), (2.2, 0.40, 1.5))], wall=True)
