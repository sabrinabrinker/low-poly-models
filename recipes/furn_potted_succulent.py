"""Potted succulent: three fat rosettes of thick, pointed leaves in a round glazed pot with a
painted scalloped collar, on its saucer.

PrimaryColor: pot and saucer. AccentColor: the collar. Leaf, the rose heart of the rosettes and the soil
are fixed. For tables, shelves and window sills, footprint 1 x 1, 0.95 high.
"""
import math

from lowpoly import cozy
from mathutils import Matrix


def build(lp, p, seed, primary="terracotta", accent="cream"):
    k = cozy.Kit(p, "small", primary, accent)
    with k.on("Primary"):
        k.spin([(0.0, 0.0, 0.3), (0.30, 0.0, 0.45), (0.38, 0.045, 0.86), (0.40, 0.085, 0.98), (0.35, 0.08, 0.6), (0.30, 0.06, 0.4)], sides=14)
        k.spin([(0.22, 0.04, 0.35), (0.27, 0.09, 0.66), (0.35, 0.26, 0.82), (0.385, 0.42, 0.86), (0.40, 0.50, 0.96), (0.36, 0.535, 1.0), (0.325, 0.51, 0.5), (0.31, 0.48, 0.2), (0.0, 0.54, 0.12)], sides=14)
    # Collar: glaze that has run down in round tongues.
    m = 24
    rnd = lambda r, z, d=0.0: [(r * math.cos(math.tau * i / m), r * math.sin(math.tau * i / m), z - d * abs(math.sin(math.pi * i / 4))) for i in range(m)]
    k.skin([rnd(0.355, 0.36, 0.09), rnd(0.392, 0.365, 0.09), rnd(0.418, 0.44), rnd(0.418, 0.50), rnd(0.385, 0.545), rnd(0.345, 0.47)], closed=True)
    k.tone(lambda co, n: 0.86 + 0.10 * n.z - 0.10 * (co.z < 0.40))

    def rosette(at, way, r, rows):
        """Rows of fat leaves from the outside in: (how many, elevation, length, half width)."""
        mark = k.mark()
        for j, (n, up, L, w) in enumerate(rows):
            e = math.radians(up)
            for i in range(n):
                a = math.tau * (i + 0.5 * (j % 2)) / n + 0.2 * j
                c, s = math.cos(a), math.sin(a)

                def sec(t, half, thick):
                    # out along the leaf, bending up a little towards the tip
                    q, h = L * t * math.cos(e), L * t * math.sin(e) + 0.10 * L * t * t
                    o = (c * q, s * q, 0.02 * j + h)
                    n_ = (-c * math.sin(e), -s * math.sin(e), math.cos(e))
                    return [(o[0] - s * half, o[1] + c * half, o[2] + 0.03), tuple(o[t_] + n_[t_] * thick * 0.35 for t_ in range(3)),
                            (o[0] + s * half, o[1] - c * half, o[2] + 0.03), tuple(o[t_] - n_[t_] * thick for t_ in range(3))]

                with k.on("Rose" if j == len(rows) - 1 else "Leaf"):
                    k.skin([sec(0.05, w * 0.35, 0.05), sec(0.45, w * 0.92, 0.12), sec(0.78, w * 0.82, 0.10), [sec(1.0, 0, 0)[1]]])
                    k.tone(lambda co, nn, j=j, L=L: 0.36 + 0.09 * j + 0.46 * min(1.0, co.length / L) + 0.08 * nn.z)
        k.place(mark, Matrix.Translation(at) @ cozy.frame(way) @ Matrix.Scale(r, 4))

    big = [(7, 12, 1.0, 0.30), (6, 36, 0.86, 0.29), (4, 64, 0.72, 0.26)]
    small = [(5, 32, 1.0, 0.40), (4, 58, 0.80, 0.30)]
    rosette((-0.05, 0.09, 0.53), (-0.10, -0.22, 1), 0.37, big)
    rosette((0.19, -0.16, 0.55), (0.25, -0.30, 1), 0.23, small)
    rosette((-0.16, -0.21, 0.55), (-0.20, -0.32, 1), 0.19, small)
    k.done((1, 1), [((0, 0, 0.35), (0.78, 0.78, 0.7))])
