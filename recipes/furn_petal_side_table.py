"""Petal side table (Botanical Bloom, FH-B08): a warm wooden top with four broad, soft lobes, like a clover
leaf without thin tips; under it a painted apron of the same shape, set back; one turned stem that swells
into three curved feet.

PrimaryColor: top, stem, feet. AccentColor: the painted apron and one ring on the stem. No fixed colour.
Top 0.54 H, footprint 2.5 x 2.5.
"""
import math

from lowpoly import treasures


def clover(r, n=64, deep=0.115):
    """Four lobes along the diagonals; the dips between them stay shallow and round."""
    out = []
    for i in range(n):
        a = math.tau * i / n
        q = r * (1 - deep * (0.5 + 0.5 * math.cos(4 * a)) ** 1.6)
        out.append((q * math.cos(a), q * math.sin(a)))
    return out


def build(lp, p, seed, primary="honey", accent="dustyPink"):
    k = treasures.Kit(p, "table", primary, accent)
    k.ceiling = 4000
    top, t = 2.70, 0.25
    k.slab(clover(1.24), t, (0, 0, top - t), bevel=0.075)
    # Apron: painted, one skin that leans in towards the stem.
    ring = lambda r, z: [(x, y, z) for x, y in clover(r, 48)]
    k.skin([ring(1.10, top - t + 0.03), ring(1.10, top - t - 0.03), ring(1.08, top - t - 0.17), ring(1.03, top - t - 0.215), ring(0.95, top - t - 0.215), ring(0.60, top - t - 0.17), ring(0.30, top - t - 0.17)])
    g = p.grid
    val = (0.45, 0.66, 0.88, 0.99, 0.80, 0.50, 0.40)
    k._uv(p.last, "cloth", lambda f, v: (val[g[v][2]], 0.5 + 0.4 * math.sin(v.co.x * 2.3) * math.cos(v.co.y * 2.0)))

    # Stem: slim under the top, full below, where the feet leave it.
    under = top - t - 0.17
    k.turned([(0.12, 0.30, 0.35), (0.26, 0.33, 0.62), (0.345, 0.44, 0.86), (0.36, 0.62, 0.94), (0.33, 0.84, 0.90), (0.25, 1.08, 0.80), (0.195, 1.36, 0.84), (0.18, 1.64, 0.88), (0.20, 1.86, 0.80),
              (0.27, 1.96, 0.92), (0.27, 2.03, 0.92), (0.22, 2.09, 0.62), (0.32, 2.19, 0.78), (0.50, under + 0.03, 0.42)], (0, 0, 0), sides=16)
    k.spin([(0.22, 1.02, 0.55), (0.30, 1.03, 0.84), (0.325, 1.085, 0.99), (0.29, 1.14, 0.88), (0.19, 1.15, 0.55)], sides=16)
    # Three feet: curved timbers with a rounded toe.
    for i in range(3):
        a = math.radians(-90 + 120 * i)
        c, s = math.cos(a), math.sin(a)
        st = [(0.12, 0.62, 0.15, 0.19), (0.40, 0.58, 0.145, 0.175), (0.62, 0.42, 0.135, 0.15), (0.80, 0.235, 0.13, 0.125), (0.95, 0.145, 0.145, 0.13), (1.08, 0.135, 0.15, 0.135), (1.15, 0.137, 0.13, 0.12), (1.19, 0.14, 0.08, 0.08), (1.205, 0.14, 0.02, 0.02)]
        k.beam([((c * r, s * r, z), w, h) for r, z, w, h in st], (-s, c, 0), (0, 0, 1), bevel=0.05, row=i)
    k.attach("TableTop", (0, 0, top))
    k.done((2.5, 2.5), [((0, 0, top - t / 2 - 0.1), (2.1, 2.1, t + 0.2)), ((0, 0, 1.2), (0.7, 0.7, 2.3)), ((0, 0, 0.2), (1.7, 1.7, 0.4))],
           surfaces=[("Top", (0, 0, top), (1.6, 1.6), None)])
