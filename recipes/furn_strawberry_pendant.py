"""Strawberry pendant lamp: an enamelled strawberry hangs from a turned ceiling rose; its tip is a
frosted glass that glows and so do its seeds, a scalloped collar holds the glass and a cap of
leaves the cord.

PrimaryColor: ceiling rose and cord. AccentColor: the collar. The red, leaves and light are
fixed. For ceilings: footprint 2 x 2, 3.1 high.
"""
import math

from lowpoly import sweets


def build(lp, p, seed, primary="whitewash", accent="dustyPink"):
    k = sweets.Kit(p, "lighting", primary, accent)
    r, z1, L = 0.84, 1.86, 1.80  # largest radius, height of the cap, length down to the tip
    prof = [(0.10, 0.06, 0.45), (0.50, -0.02, 0.62), (0.82, 0.05, 0.80), (0.98, 0.18, 0.92), (1.0, 0.32, 0.95), (0.93, 0.50, 0.92), (0.76, 0.68, 0.88), (0.62, 0.79, 0.80), (0.52, 0.79, 0.30), (0.50, 0.66, 0.15), (0.0, 0.64, 0.10)]
    n = 18
    ring = lambda q, t: [(q * r * math.cos(math.tau * i / n), q * r * math.sin(math.tau * i / n), z1 - t * L) for i in range(n)]
    with k.on("Berry"):
        k.skin([[(0, 0, z1 - 0.07 * L)]] + [ring(q, t) for q, t, _ in prof[1:-1]] + [[(0, 0, z1 - 0.64 * L)]])
    g = p.grid
    k._uv(p.last, "cloth", lambda f, v: (prof[g[v][2]][2], 0.5))
    k.icing([(0.635 * r * math.cos(math.tau * i / 40), 0.635 * r * math.sin(math.tau * i / 40)) for i in range(40)], z1 - 0.795 * L, z1 - 0.735 * L, 10, drop=0.15, out=0.05, low=1.0, colour="Accent")
    with k.on("Lamp"):
        k.spin([(0.0, 0.0, 1.0), (0.20, 0.035, 1.0), (0.37, 0.14, 0.98), (0.46, 0.30, 0.95), (0.47, 0.43, 0.85), (0.0, 0.47, 0.7)], sides=14)
    m = 0
    for t, count in ((0.27, 7), (0.42, 8), (0.57, 8), (0.70, 7)):
        q = sweets.smooth([(a, b) for b, a, _ in prof[1:8]], t)
        dq = (sweets.smooth([(a, b) for b, a, _ in prof[1:8]], t + 0.02) - q) * r / (0.02 * L)
        for i in range(count):
            a = math.tau * (i + 0.5 * (m % 2)) / count
            c, s = math.cos(a), math.sin(a)
            k.kernel((q * r * c * 0.99, q * r * s * 0.99, z1 - t * L), (c, s, dq), 0.17, "Lamp", rim=6, shade=1.0)
        m += 1
    with k.on("Leaf"):
        for i in range(7):
            a = math.tau * i / 7
            k.leaf((0, 0, z1 + 0.05), (math.cos(a), math.sin(a), -0.02), 0.84 if i % 2 else 0.73, 0.50, droop=0.34, shade=0.74 + 0.07 * (i % 2))
        k.cord([(0, 0, z1 - 0.02), (0, 0, z1 + 0.20), (0, 0, z1 + 0.30)], [0.13, 0.085, 0.10], sides=7, shade=0.66)
    with k.on("Primary"):
        k.cord([(0, 0, z1 + 0.26), (0.0, 0, z1 + 0.7), (0, 0, z1 + 1.06)], 0.045, sides=6, shade=0.66)
    with k.on("Primary"):
        k.spin([(0.09, z1 + 0.92, 0.55), (0.15, z1 + 0.97, 0.90), (0.20, z1 + 1.03, 0.80), (0.36, z1 + 1.08, 0.95), (0.40, z1 + 1.16, 0.90), (0.38, z1 + 1.20, 0.60)], (0, 0, 0), sides=14)
    k.attach("Light", (0, 0, 0.3))
    k.attach("CeilingHook", (0, 0, z1 + 1.20))
    k.done((2, 2), [((0, 0, 0.98), (1.6, 1.6, 1.9)), ((0, 0, z1 + 1.1), (0.7, 0.7, 0.2))])
