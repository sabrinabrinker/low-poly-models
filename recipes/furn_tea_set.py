"""Teapot with cup: a fat, low teapot with a curved spout, a looped handle and a daisy on its belly,
and a filled cup on its saucer, together on a round wooden tray with a raised edge.

PrimaryColor: the tray and the lid's knob. AccentColor: the glaze. Cream (Trim: saucer, daisy)
and the tea (Honey) are fixed. For tables and counters, footprint 1.5 x 1.5, 0.95 high.
"""
import math

from lowpoly import cozy
from mathutils import Matrix


def build(lp, p, seed, primary="honey", accent="sage"):
    k = cozy.Kit(p, "small", primary, accent)
    k.turned([(0.0, 0.0, 0.4), (0.62, 0.0, 0.45), (0.70, 0.04, 0.80), (0.73, 0.12, 0.98), (0.69, 0.13, 0.96), (0.65, 0.075, 0.55), (0.0, 0.07, 0.82)], (0, 0, 0), sides=20)
    z, x, y = 0.07, -0.16, 0.12
    prof = [(0.17, 0.0, 0.40), (0.20, 0.03, 0.66), (0.34, 0.13, 0.80), (0.385, 0.27, 0.90), (0.34, 0.41, 0.92), (0.22, 0.51, 0.80)]
    k.spin(prof, (x, y, z), sides=16, lift=0.05)
    k.spin([(0.23, 0.505, 0.55), (0.235, 0.535, 0.96), (0.17, 0.595, 0.90), (0.0, 0.625, 0.94)], (x, y, z), sides=14)
    k.turned([(0.03, 0.60, 0.5), (0.075, 0.665, 0.9), (0.055, 0.73, 0.98), (0.0, 0.745, 0.98)], (x, y, z), sides=8)
    way = math.radians(-148)  # the spout, away from the cup; the handle opposite
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(way, 4, "Z")
    mark = k.mark()
    k.cord(cozy.curve([(0.28, 0, 0.17), (0.46, 0, 0.22), (0.52, 0, 0.38), (0.62, 0, 0.50)], 6), [0.105, 0.095, 0.08, 0.066, 0.056, 0.058], sides=7, ref=(0, 1, 0), shade=lambda co, n: 0.80 + 0.14 * n.z)
    k.cord(cozy.curve([(-0.28, 0, 0.44), (-0.48, 0, 0.47), (-0.55, 0, 0.29), (-0.33, 0, 0.14)], 8), 0.045, sides=6, ref=(0, 1, 0))
    k.place(mark, M)
    k.blossom((x + 0.10, y - 0.355, z + 0.27), (0.26, -1, 0.05), 0.125, "Trim", "Honey", n=6)
    # Cup on its saucer.
    cx, cy = 0.33, -0.33
    with k.on("Trim"):
        k.spin([(0.10, 0.0, 0.5), (0.20, 0.03, 0.85), (0.245, 0.06, 1.0), (0.19, 0.055, 0.75), (0.0, 0.045, 0.7)], (cx, cy, z), sides=14)
    k.spin([(0.08, 0.05, 0.4), (0.09, 0.07, 0.62), (0.145, 0.14, 0.84), (0.170, 0.262, 0.98), (0.142, 0.262, 0.92), (0.125, 0.19, 0.5), (0.0, 0.19, 0.4)], (cx, cy, z), sides=12)
    with k.on("Honey"):
        k.spin([(0.125, 0.19, 0.5), (0.138, 0.222, 0.66), (0.0, 0.226, 0.84)], (cx, cy, z), sides=12)
    k.cord(cozy.curve([(cx + 0.12, cy - 0.06, z + 0.22), (cx + 0.24, cy - 0.12, z + 0.21), (cx + 0.21, cy - 0.105, z + 0.11), (cx + 0.09, cy - 0.045, z + 0.09)], 6), 0.026, sides=5, ref=(0.45, 1, 0))
    k.done((1.5, 1.5), [((0, 0, 0.35), (1.3, 1.3, 0.7))])
