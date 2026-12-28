"""Wicker storage hamper: a deep basket of fat coils with soft corners, a gingham lining turned
over its rim, a domed wicker lid with a rope handle that rests on it, held shut by a cloth tab
and a wooden toggle, and a rope loop at each side.

PrimaryColor: wicker, ropes, toggle. AccentColor: lining and tab; the cream in the checks is fixed.
Footprint 2.5 x 2; closed, so nothing lies in it and the low dome carries nothing.
"""
import math

from lowpoly import cozy

N = 24


def build(lp, p, seed, primary="honey", accent="sage"):
    k = cozy.Kit(p, "storage", primary, accent)
    z0, coils, ch = 0.14, 5, 0.35
    rim = z0 + coils * ch

    def ring(z, out):
        t = max(0.0, min(1.0, (z - z0) / (rim - z0)))
        swell = 0.05 * math.sin(math.pi * t) + 0.10 * t
        return cozy.even([(x, y, z) for x, y in cozy.rounded(0.90 + swell + out, 0.66 + swell + out, 48, 3.2)], N)

    k.woven(ring, z0, coils, ch, inner=0.17, floor=z0 + 0.2)
    foot = cozy.even([(x, y, 0.105) for x, y in cozy.rounded(0.93, 0.69, 48, 3.2)], N)
    k.cord(foot, 0.105, sides=5, closed=True, rope=True, ref=(0, 0, 1), colour="primary")
    k.lining(ring, rim, 0.34, 0.5, wave=0.045, waves=6)

    # Lid: one woven skin over the lining, thick at its edge.
    base = rim + 0.055
    a, b = 1.06, 0.82
    prof = [(0.92, 0.0), (1.02, 0.03), (1.035, 0.10), (1.00, 0.17), (0.86, 0.255), (0.64, 0.325), (0.36, 0.365)]
    rings = [cozy.even([(x, y, base + z) for x, y in cozy.rounded(a * s, b * s, 48, 3.2 - 1.0 * (1 - s))], N) for s, z in prof] + [[(0, 0, base + 0.375)]]
    k.skin(rings, colour="primary")
    g = p.grid

    def weave(f, v):
        ids, js = [g[w][3] for w in f.verts], [g[w][2] for w in f.verts]
        ids = [q for q, j in zip(ids, js) if j < 7]
        if len(set(js)) == 1:
            return 0.1, 0.1
        i = N - 1 if max(ids) - min(ids) > 1 else min(ids)
        j = min(js)
        return (i % 4 + (0.5 if g[v][2] == 7 else 0.0 if g[v][3] == i else 1.0)) / 4, (j % 4 + (0 if g[v][2] == j else 1)) / 4

    k._uv(p.last, "wicker", weave)
    under = [f for f in p.last if f.normal.z < -0.9]
    k.shade(under, "wood", lambda co, n: 0.3)
    # Rope handle on the lid, ends let into it.
    top = base + 0.33
    arch = [(-0.36, 0, top - 0.06)] + [(-0.33 * math.cos(math.pi * i / 8), 0, top + 0.04 + 0.21 * math.sin(math.pi * i / 8)) for i in range(9)] + [(0.36, 0, top - 0.06)]
    k.cord(arch, 0.075, sides=6, rope=True, ref=(0, 1, 0), colour="primary")
    # Side loops, let into the coils.
    for sx in (-1, 1):
        x = sx * 1.05
        loop = [(x - sx * 0.12, -0.30, 1.30)] + [(x + sx * (0.04 + 0.09 * math.sin(math.pi * i / 7)), -0.30 * math.cos(math.pi * i / 7), 1.30 - 0.30 * math.sin(math.pi * i / 7)) for i in range(8)] + [(x - sx * 0.12, 0.30, 1.30)]
        k.cord(loop, 0.07, sides=5, rope=True, colour="primary")
    # Tab: a strip of cloth from the lid over the front, and the toggle on it.
    y = -0.87
    line = [(-0.62, base + 0.27), (-0.78, base + 0.205), (y + 0.005, base + 0.10), (y - 0.025, base - 0.02), (y - 0.035, base - 0.22), (y - 0.015, base - 0.42), (y - 0.005, base - 0.50)]
    half = [0.16, 0.17, 0.17, 0.17, 0.17, 0.15, 0.08]
    sec = [[(-w, q + 0.05, z), (-w * 0.9, q - 0.02, z + 0.015), (0, q - 0.04, z + 0.02), (w * 0.9, q - 0.02, z + 0.015), (w, q + 0.05, z)] for (q, z), w in zip(line, half)]
    k.skin(sec)
    k.tone(lambda co, n: 0.86 + 0.1 * n.z)
    k.turned([(0.03, -0.17, 0.5), (0.06, -0.13, 0.85), (0.075, 0.0, 0.96), (0.06, 0.13, 0.85), (0.03, 0.17, 0.5)], (0, y - 0.05, base - 0.27), sides=8, rot=(0, 90, 0))

    k.done((2.5, 2), [((0, 0, (base + 0.3) / 2), (2.1, 1.65, base + 0.3))])
