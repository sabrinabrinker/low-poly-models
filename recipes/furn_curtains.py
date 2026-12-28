"""Scalloped curtains: two gingham panels gathered on a wooden rod and drawn aside with bows, a
scalloped, frilled valance over them. Each panel is one skin with deep folds from the rod to the hem.

PrimaryColor: rod, its turned ends, brackets. AccentColor: all cloth; the cream in the checks is
fixed. For a window up to 4 studs wide; 5.5 x 0.5, 4.9 high, back at the wall side.
"""
import math

from lowpoly import cozy


def build(lp, p, seed, primary="honey", accent="sage"):
    k = cozy.Kit(p, "textile", primary, accent)
    top, rear, yc = 4.62, 0.25, -0.02
    k.turned([(0.0, -2.72, 0.9), (0.07, -2.69, 0.95), (0.115, -2.60, 0.95), (0.085, -2.51, 0.6), (0.07, -2.46, 0.8), (0.07, 2.46, 0.8), (0.085, 2.51, 0.6), (0.115, 2.60, 0.95), (0.07, 2.69, 0.95), (0.0, 2.72, 0.9)],
             (0, yc, top), sides=10, rot=(0, 90, 0))
    for sx in (-1, 1):
        k.board((0.16, rear - yc, 0.16), (sx * 2.44, (rear + yc) / 2, top - 0.08), bevel=0.04, row=1)
        k.board((0.22, 0.08, 0.50), (sx * 2.44, rear - 0.04, top - 0.25), bevel=0.035, row=0)
    folds, per = 5, 4
    m = folds * per
    # z, inner edge, outer edge (studs from the middle), how deep the folds are
    rows = [(top + 0.06, 0.10, 2.36, 0.045), (top - 0.35, 0.14, 2.38, 0.065), (3.45, 0.42, 2.40, 0.085), (2.25, 1.60, 2.40, 0.065),
            (2.02, 1.76, 2.38, 0.050), (1.72, 1.64, 2.42, 0.07), (0.95, 1.40, 2.48, 0.10), (0.06, 1.33, 2.51, 0.10)]
    for sx in (-1, 1):
        rings, thread = [], []
        for z, a, b, deep in rows:
            f, g, u = [], [], []
            for i in range(m + 1):
                t = i / m
                x, y = sx * (a + (b - a) * t), yc - 0.02 + deep * math.cos(math.tau * i / per)
                zz = z - (0.10 * math.sin(math.pi * t) if z == 2.25 else 0.0)
                for lst, off in ((f, -0.022), (g, 0.022)):
                    q = (x, y + off, zz)
                    lst.append(q)
                u.append((t * 3.4, z))
            rings.append(f + g[::-1])
            thread.append(u + u[::-1])
        k.skin(rings)
        where = {tuple(v.co): thread[j][i] for v, (_, _, j, i) in p.grid.items()}
        k.lay(lambda co: where[tuple(co)], "gingham", 0.283)
        k.bow((sx * 2.05, yc - 0.13, 2.04), 0.34)
        k.cord([(sx * x, y, 2.03) for x, y in ((1.72, yc - 0.10), (2.05, yc - 0.13), (2.42, yc - 0.08), (2.46, yc + 0.10), (2.10, yc + 0.13), (1.73, yc + 0.08))], 0.06, sides=5, closed=True, shade=0.8, ref=(0, 0, 1))
    # Valance: gathered over the rod, a round tongue for every fold.
    k.frill([((-2.42, yc - 0.10, top + 0.10), (0, -1, 0)), ((2.42, yc - 0.10, top + 0.10), (0, -1, 0))], 0.86, wave=0.03, per=6, folds=9, lean=0.02, scallop=0.32, size=0.24)
    k.cord([(-2.42, yc - 0.10, top + 0.10), (0, yc - 0.10, top + 0.10), (2.42, yc - 0.10, top + 0.10)], 0.055, sides=6, shade=0.84, ref=(0, 0, 1))
    k.attach("WallBack", (0, rear, 0))
    k.done((5.5, 0.5), [((0, 0.05, 2.35), (5.0, 0.36, 4.7))], wall=True)
