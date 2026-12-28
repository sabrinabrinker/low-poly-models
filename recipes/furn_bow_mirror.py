"""Bow-framed mirror: an oval glass in a scalloped frame, with a large ribbon bow tied on top whose
long ends fall down both sides of the frame.

PrimaryColor: the frame. AccentColor: the ribbon. Glass and its two streaks of light are fixed.
For walls: 3 x 0.5, 3.4 high, back flush with the wall side.
"""
import math

from lowpoly import sweets
from mathutils import Matrix


def build(lp, p, seed, primary="whitewash", accent="dustyPink"):
    k = sweets.Kit(p, "small", primary, accent)
    rear, zc, a, b = 0.24, 1.42, 0.98, 1.22
    n, per = 14, 4
    m = n * per
    base = [(x, y) for x, y, _ in sweets.even([(a * math.cos(math.tau * i / 96), b * math.sin(math.tau * i / 96), 0) for i in range(96)], m)]
    scal = [0.115 * abs(math.sin(math.pi * i / per)) ** 0.7 for i in range(m)]
    ring = lambda d, y: [(x, y, zc + z) for x, z in sweets.grow(base, d)]
    out = lambda u, y: ring([u + s for s in scal], y)
    k.skin([out(0.05, rear), out(0.05, 0.09), out(0.0, 0.03), ring(-0.06, 0.0), ring(-0.15, 0.06), ring(-0.15, rear)], closed=True, colour="primary")
    g, val = p.grid, [0.55, 0.86, 0.99, 0.95, 0.60, 0.45]
    k._uv(p.last, "cloth", lambda f, v: (val[g[v][3]] if len(g[v]) < 4 else val[g[v][2]], 0.5))
    with k.on("Glass"):
        few = [(x, y) for x, y, _ in sweets.even([(x, y, 0) for x, y in base], 28)]
        oval = lambda s, y: [(x * s, y, zc + z * s) for x, z in few]
        k.skin([oval(0.87, rear), oval(0.87, 0.10)])
        k.tone(lambda co, nn: 0.80 + 0.14 * (co.z - zc) / b)
    with k.on("Trim"):  # light on the glass
        for x, w, L in ((-0.24, 0.085, 0.62), (0.02, 0.045, 0.40)):
            mark = k.mark()
            k.skin([[(px, py, z) for px, py in sweets.rounded(w, L, 10, 3.0)] for z in (0.0, 0.03)])
            k.tone(0.98)
            k.place(mark, Matrix.Translation((x, 0.112, zc + 0.22)) @ Matrix.Rotation(math.radians(90), 4, "X") @ Matrix.Rotation(math.radians(-32), 4, "Z"))
    # The ribbon.
    k.ribbon((0, 0.03, zc + b + 0.10), 0.86)
    for sx in (-1, 1):
        path = sweets.curve([(sx * 0.06, 0.0, zc + b + 0.06), (sx * 0.46, -0.03, zc + 1.12), (sx * 0.84, -0.02, zc + 0.80), (sx * 1.02, -0.05, zc + 0.42), (sx * 1.16, -0.03, zc + 0.10)], 11)
        secs = []
        for i, q in enumerate(path):
            t = (path[min(i + 1, 10)] - path[max(i - 1, 0)]).normalized()
            s = (t.z, -t.x)  # across the ribbon, in x and z
            w = 0.08 + 0.035 * min(1, i / 3) + 0.03 * (i > 8)
            cut = 0.12 if i == 10 else 0.0
            f = 0.035 * math.sin(i * 1.5)
            secs.append([(q.x - s[0] * w + t.x * cut, q.y + f, q.z - s[1] * w + t.z * cut), (q.x, q.y - 0.035, q.z), (q.x + s[0] * w + t.x * cut, q.y - f, q.z + s[1] * w + t.z * cut), (q.x, q.y + 0.03, q.z)])
        k.skin(secs)
        k.tone(lambda co, nn: 0.74 + 0.16 * math.sin(co.z * 5.2) - 0.10 * max(0.0, nn.y))
    k.attach("WallBack", (0, 0.25, zc))
    k.done((3, 0.5), [((0, 0.12, zc + 0.1), (2.2, 0.26, 2.8))], wall=True)
