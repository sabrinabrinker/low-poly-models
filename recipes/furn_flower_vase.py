"""Flower vase: a round-bellied ceramic jug with a handle and a glazed foot, and a loose bunch of
open flowers and leaves that lean out over its rim.

PrimaryColor: the glaze of the jug. AccentColor: the large flowers. Leaf and cream (Trim: small
flowers, rim) are fixed. For tables and shelves, footprint 1 x 1, 1.7 high.
"""
import math
import random

from lowpoly import cozy


def build(lp, p, seed, primary="cream", accent="dustyPink"):
    k = cozy.Kit(p, "small", primary, accent)
    rng = random.Random(seed + 2)
    with k.on("Primary"):
        k.spin([(0.0, 0.0, 0.3), (0.19, 0.0, 0.40), (0.21, 0.05, 0.72), (0.31, 0.18, 0.80), (0.345, 0.34, 0.90), (0.29, 0.50, 0.86), (0.185, 0.63, 0.66), (0.19, 0.72, 0.84), (0.245, 0.80, 0.98), (0.20, 0.80, 0.55), (0.15, 0.68, 0.2), (0.0, 0.66, 0.1)], sides=14, lift=0.06)
        k.cord(cozy.curve([(0.16, 0, 0.72), (0.36, 0, 0.74), (0.445, 0, 0.56), (0.30, 0, 0.34)], 7), [0.045, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05], sides=6, ref=(0, 1, 0))
    top = 0.80
    heads = [((-0.24, -0.20, 0.50), 0.23, 0), ((0.23, -0.18, 0.42), 0.21, 0), ((0.00, 0.10, 0.76), 0.23, 0), ((-0.05, -0.30, 0.24), 0.16, 1), ((0.32, 0.12, 0.60), 0.16, 1), ((-0.32, 0.14, 0.62), 0.17, 1), ((0.05, 0.29, 0.40), 0.20, 0)]
    for (x, y, z), r, small in heads:
        with k.on("Leaf"):
            k.cord([(x * 0.15, y * 0.15, top - 0.12), (x * 0.55, y * 0.55, top + z * 0.45), (x, y, top + z - 0.02)], 0.024, sides=3, shade=0.5)
        k.blossom((x, y, top + z), (x * 1.6, y * 1.6 - 0.25, 0.62), r, *(("Trim", "Accent") if small else ("Accent", "Trim")), turn=rng.random())
    with k.on("Leaf"):
        for i in range(9):
            a = math.tau * i / 9 + 0.3
            c, s = math.cos(a), math.sin(a)
            k.leaf((c * 0.10, s * 0.10, top - 0.06 + 0.10 * (i % 2)), (c, s, 0.75 + 0.6 * (i % 2)), 0.40, 0.55, droop=0.30, shade=0.60 + 0.08 * (i % 2))
    k.done((1, 1), [((0, 0, 0.75), (0.7, 0.7, 1.5))])
