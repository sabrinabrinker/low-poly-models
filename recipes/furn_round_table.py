"""Round picnic table: a thick top of five boards on one full, turned column with four curved feet,
so knees and chairs go anywhere. A gingham cloth lies cornerwise over it: its four corners fall
over the rim in soft folds, the wood shows between them.

PrimaryColor: all timber. AccentColor: the cloth; the cream in the checks is fixed.
Top 0.54 H, 4.9 studs across, footprint 5 x 5: a chair on each side, a corner of the cloth between
each two.
"""
import math

from lowpoly import cozy


def build(lp, p, seed, primary="honey", accent="sage"):
    k = cozy.Kit(p, "table", primary, accent)
    H = p.palette.cfg.get("avatar_height", 5)
    top, t, R = 0.54 * H, 0.30, 2.45
    under = top - t

    k.round_top(R, t, (0, 0, under), n=5, sides=32)
    # The ring under the top, then the column.
    k.turned([(1.55, under - 0.20, 0.45), (1.70, under - 0.15, 0.80), (1.74, under + 0.02, 0.50)], (0, 0, 0), sides=20)
    k.turned([(0.30, 0.26, 0.35), (0.40, 0.32, 0.70), (0.42, 0.44, 0.90), (0.30, 0.54, 0.50), (0.36, 0.72, 0.80), (0.50, 1.02, 0.94), (0.46, 1.32, 0.88), (0.30, 1.62, 0.62),
              (0.27, 1.74, 0.50), (0.40, 1.82, 0.92), (0.40, 1.92, 0.80), (0.62, under - 0.17, 0.42)], (0, 0, 0), sides=14)
    # Feet: curved timbers that grow out of the column and end in a rounded toe.
    for i in range(4):
        a = math.radians(45 + 90 * i)
        c, s = math.cos(a), math.sin(a)
        st = [(0.20, 0.72, 0.17, 0.22), (0.55, 0.66, 0.165, 0.20), (0.90, 0.46, 0.155, 0.17), (1.22, 0.255, 0.15, 0.145), (1.46, 0.17, 0.165, 0.155), (1.68, 0.165, 0.17, 0.165), (1.84, 0.17, 0.115, 0.115)]
        k.beam([((c * r, s * r, z), w, h) for r, z, w, h in st], (-s, c, 0), (0, 0, 1), bevel=0.055, row=i)

    # The cloth: one skin from the middle outwards; where it passes the rim it falls.
    N, reach, edge = 40, 3.22, R - 0.03
    lie = top + 0.012

    def over(q, turn):
        """Unrolled distance q from the middle along `turn` -> where that thread lies."""
        c, s = math.cos(turn), math.sin(turn)
        if q <= edge:
            return c * q, s * q, lie
        d = q - edge
        fold = 0.05 * (1 + math.cos(12 * turn)) * min(1.0, d / 0.35)
        r = edge + 0.10 * (1 - math.exp(-d / 0.05)) + 0.06 * d + fold * d / 0.4
        return c * r, s * r, lie - max(0.0, d - 0.045 * (1 - math.exp(-d / 0.05)))

    spokes = []
    for i in range(N):
        turn = math.tau * i / N
        c, s = abs(math.cos(turn - math.pi / 4)), abs(math.sin(turn - math.pi / 4))
        L = reach / ((c ** 1.06 + s ** 1.06) ** (1 / 1.06))  # a square whose corners are rounded, one between each two chairs
        far = [0.17 * L, 0.55 * L, 0.88 * L, 0.95 * L, L] if L < edge + 0.02 else [0.17 * edge, 0.55 * edge, edge, edge + 0.5 * min(0.2, L - edge), L]
        spokes.append((turn, far))
    up = [[(*over(far[j], turn)[:2], over(far[j], turn)[2] + 0.028) for turn, far in spokes] for j in range(5)]
    thin = lambda x, y, z, q: (x * (1 - q), y * (1 - q), z)
    down = [[thin(*over(far[j], turn), 0.012 if far[j] > edge else 0.0) for turn, far in spokes] for j in range(4, 1, -1)]
    k.skin([[(0, 0, lie + 0.028)]] + up + down + [[(0, 0, lie)]])
    g = p.grid
    thread = {}
    for v, (_, _, j, i) in g.items():
        turn, far = spokes[i]
        q = 0.0 if j in (0, 9) else far[j - 1 if j <= 5 else 10 - j]
        thread[v] = (math.cos(turn - math.pi / 4) * q, math.sin(turn - math.pi / 4) * q)
    where = {tuple(v.co): thread[v] for v in g}
    k.lay(lambda co: where[tuple(co)], "gingham", 0.30)

    k.attach("TableTop", (0, 0, lie + 0.028))
    for i in range(4):
        a = math.radians(90 * i)
        k.attach(f"Setting{i + 1}", (math.sin(a) * 1.6, -math.cos(a) * 1.6, lie + 0.028))
    slab = lambda w, d: ((0, 0, top - t / 2), (w, d, t))
    k.done((5, 5), [slab(4.8, 2.2), slab(2.2, 4.8), slab(3.7, 3.7), ((0, 0, under / 2), (0.95, 0.95, under)), ((0, 0, 0.25), (2.4, 2.4, 0.5))],
           surfaces=[("Top", (0, 0, lie + 0.028), (3.4, 3.4), None)])
