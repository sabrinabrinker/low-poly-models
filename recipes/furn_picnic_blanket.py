"""Picnic blanket with cushions: one soft gingham cloth that lies in gentle waves, bound with a
broad scalloped border, and two plump floor cushions, a round one with a button and a square one
with piping, for two guests.

AccentColor: the gingham. PrimaryColor: the cushions; both take cloth paints. The scalloped border
(Trim) and the cream in checks and stripes are fixed. Footprint 6 x 5; flat: people walk over it.
"""
import math

from lowpoly import cozy
from mathutils import Matrix


def build(lp, p, seed, primary="dustyPink", accent="sage"):
    k = cozy.Kit(p, "textile", primary, accent)
    a, b = 2.96, 2.46
    wave = lambda x, y: 0.035 + 0.022 * (math.sin(x * 1.9 + 0.5) * math.cos(y * 1.6) + math.sin(x * 0.8 - y * 2.1 + 1.0))
    # Border: scalloped edge, lying under the cloth.
    n, per = 28, 4
    base = cozy.even([(x, y, 0) for x, y in cozy.rounded(a - 0.17, b - 0.17, 96, 9.0)], n * per)
    c = [(base[(i + 1) % len(base)][0] - base[i - 1][0], base[(i + 1) % len(base)][1] - base[i - 1][1]) for i in range(len(base))]
    edge = []
    for i, (x, y, _) in enumerate(base):
        t = math.hypot(*c[i])
        s = 0.17 * abs(math.sin(math.pi * i / per)) ** 0.7
        edge.append((x + c[i][1] / t * s, y - c[i][0] / t * s))
    ring = lambda q, z: [(x * q, y * q, z + (wave(x, y) if z > 0.02 else 0)) for x, y in edge]
    inner = lambda q, z: [(x * q, y * q, z + (wave(x, y) if z > 0.02 else 0)) for x, y, _ in base]
    with k.on("Trim"):
        k.skin([inner(0.94, 0.0), ring(0.995, 0.0), ring(1.0, 0.021), inner(0.985, 0.045), [(x * 0.94, y * 0.94, 0.03) for x, y, _ in base]])
        k.tone(lambda co, nn: 0.93 if nn.z > 0.3 else 0.62)
    # The cloth: rings from the middle out, its hem turned down onto the border.
    N, A, B = 32, a - 0.24, b - 0.24
    out = cozy.even([(x, y, 0) for x, y in cozy.rounded(A, B, 64, 9.0)], N)
    lie = lambda q, h: [(x * q, y * q, h + wave(x * q, y * q)) for x, y, _ in out]
    k.skin([[(0, 0, 0.004)], [(x * 0.97, y * 0.97, 0.004) for x, y, _ in out], lie(1.0, 0.045), lie(0.985, 0.085), lie(0.80, 0.06), lie(0.55, 0.06), lie(0.28, 0.06), [(0, 0, 0.06 + wave(0, 0))]])
    k.lay(lambda co: (co.x, co.y), "gingham", 0.36)

    # Cushions, each turned a little to the other guest.
    with k.on("Primary"):
        m = 24
        disc = [(0.80 * math.cos(math.tau * i / m), 0.80 * math.sin(math.tau * i / m)) for i in range(m)]
        k.pad(disc, 0.26, 0.17, Matrix.Translation((-1.42, 0.35, 0.215)) @ Matrix.Rotation(math.radians(20), 4, "Z"), tile=None, button=0.09, steps=((0.45, 0.86), (0.80, 0.80), (0.96, 0.42)))
        puff = [(x * (1 + 0.05 * abs(x * y)), y * (1 + 0.05 * abs(x * y))) for x, y in cozy.rounded(0.80, 0.76, 24, 4.5)]
        k.pad(puff, 0.27, 0.17, Matrix.Translation((1.42, 0.35, 0.215)) @ Matrix.Rotation(math.radians(-14), 4, "Z"), tile="stripes", steps=((0.50, 0.92), (0.82, 0.74), (0.96, 0.38)))
    for i, x in enumerate((-1.42, 1.42)):
        k.attach(f"SeatAnchor{i + 1}", (x, 0.35, 0.42))
    k.done((6, 5), [((0, 0, 0.06), (5.9, 4.9, 0.12))])
