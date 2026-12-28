"""Berry cushion: a throw pillow sewn as a strawberry and stuffed by hand. A little uneven, it leans
back and settles on its seat; the top is dented and gathered where the felt leaf collar is sewn on, a side
seam with large hand stitches runs down both sides, the seeds are embroidered and draw in the plush.

PrimaryColor: the plush. AccentColor: the bow. Seeds, stitches and leaves are fixed. For seats, tables
and shelves, footprint 1.5 x 1, 1.4 high.
"""
import math

from mathutils import Matrix, Vector

from lowpoly import sweets
from lowpoly.sweets import smooth

A, B, H = 0.70, 0.40, 1.20
LEAN = Matrix.Translation((0, -0.13, 0.02)) @ Matrix.Rotation(math.radians(-13), 4, "X")
WIDE = [(0.0, 0.40), (0.06, 0.55), (0.22, 0.73), (0.42, 0.88), (0.62, 0.99), (0.74, 1.0), (0.86, 0.90), (0.95, 0.66), (1.0, 0.40)]


def build(lp, p, seed, primary="dustyPink", accent="cream"):
    k = sweets.Kit(p, "small", primary, accent)
    k.ceiling, k.soft = 2200, True
    n = 28

    def body(t, d):
        """A point of the plush: t from its foot to its shoulders, d round it."""
        q, c, s = smooth(WIDE, t), math.cos(d), math.sin(d)
        seam = math.exp(-((abs(s)) / 0.13) ** 2)  # both sides, where front and back are sewn together
        r = 1 - 0.055 * seam * (0.4 + 0.6 * math.sin(math.pi * min(1, t))) + 0.018 * math.sin(3 * d + 5 * t) + 0.015 * math.sin(2 * d - 4 * t + 1)
        x = A * q * r * math.copysign(abs(c) ** 0.90, c) + 0.05 * math.sin(2.6 * t + 0.3) - 0.03
        z = H * t + 0.045 * x * t + 0.05 * t * t * abs(c) ** 2 * (1.25 if c > 0 else 0.75)  # one shoulder is fuller
        return Vector((x, B * q ** 0.75 * r * s * (1.06 if s < 0 else 0.94), z))

    def way(t, d):
        a, b = body(t, d + 0.05) - body(t, d - 0.05), body(min(1, t + 0.03), d) - body(max(0, t - 0.03), d)
        return a.cross(b).normalized()

    seeds = [(t, math.tau * (i + f) / m) for t, m, f in ((0.20, 6, 0.0), (0.40, 8, 0.5), (0.60, 8, 0.0), (0.79, 8, 0.5)) for i in range(m)]
    seeds = [(t, d) for t, d in seeds if abs(math.sin(d)) > 0.25]
    dents = [body(t, d) for t, d in seeds]

    def soft(t, d):
        q = body(t, d)
        near = max(math.exp(-(q - e).length_squared / 0.008) for e in dents)
        return q - way(t, d) * 0.040 * near, near

    ts = [0.0, 0.05, 0.12, 0.20, 0.30, 0.40, 0.50, 0.60, 0.70, 0.79, 0.88, 0.95]
    rings, val = [], []
    for t in ts:
        line = [soft(t, math.tau * i / n) for i in range(n)]
        rings.append([tuple(q) for q, _ in line])
        val.append([0.86 - 0.30 * near - 0.26 * max(0.0, 1 - t / 0.16) - (0.30 if i % (n // 2) == 0 else 0.0) for i, (_, near) in enumerate(line)])
    for q, z, s, pinch in ((0.52, 1.035, 0.80, 0.05), (0.27, 1.00, 0.62, 0.12), (0.10, 0.90, 0.40, 0.0)):  # over the shoulders into the dent, gathered
        rings.append([(A * q * (1 - pinch * (i % 2)) * math.cos(math.tau * i / n) + 0.01, B * 1.2 * q * (1 - pinch * (i % 2)) * math.sin(math.tau * i / n), H * z - 0.03 * (i % 2) * (pinch > 0.1)) for i in range(n)])
        val.append([s - 0.16 * (i % 2) * (pinch > 0) for i in range(n)])
    rest = lambda q: (lambda w: (w.x, w.y, max(0.0, w.z)))(LEAN @ Vector(q))
    with k.on("Primary"):
        k.skin([[rest(q) for q in r] for r in rings])
        g = p.grid
        k._uv(p.last, "cloth", lambda f, v: (min(1.0, max(0.05, val[g[v][2]][g[v][3]])), 0.5 + 0.4 * math.sin(v.co.x * 3) * math.cos(v.co.z * 2.6)))

    mark = k.mark()
    for (t, d), e in zip(seeds, dents):  # embroidered: one thick stitch each
        o = way(t, d)
        up = (body(min(1, t + 0.04), d) - body(t - 0.04, d)).normalized()
        c = e - o * 0.030
        k.stitch(c - up * 0.066, c + up * 0.066, o, r=0.030, lift=0.0)
    for d in (0.0, math.pi):  # the side seams: large slanted stitches
        for i in range(6):
            t = 0.20 + 0.125 * i
            c, o = body(t, d), way(t, d)
            b = body(t + 0.028, d + 0.16) - o * 0.006
            a = body(t - 0.028, d - 0.16) - o * 0.006
            k.stitch(a, b, o, r=0.024, lift=0.5, shade=0.90)
    top = Vector((0.01, 0, H * 0.985))
    with k.on("Leaf"):
        for i in range(6):
            d = math.tau * (i + 0.5) / 6 + 0.12 * (i % 2)
            c, s = math.cos(d), math.sin(d) * 0.72
            L = (1.0, 0.72, 0.92, 1.0, 0.70, 0.88)[i]
            over = [Vector((A * q * math.cos(d) + 0.01, B * 1.2 * q * math.sin(d), H * z)) for q, z in ((0.05, 0.96), (0.28, 1.03), (0.54, 1.055))] + [body(t, d) + way(t, d) * 0.03 for t in (0.96, 0.89, 0.81)]
            # along the plush: over the shoulder, the tip lifting off
            length = [0.0]
            for u, v in zip(over, over[1:]):
                length.append(length[-1] + (v - u).length)
            path = []
            for t in (0.0, 0.22, 0.42, 0.62, 0.82, 1.0):
                q = t * L * length[-1]
                m = max(z for z in range(5) if length[z] <= q + 1e-9)
                path.append(tuple(over[m].lerp(over[m + 1], min(1.0, (q - length[m]) / (length[m + 1] - length[m]))) + Vector((c, s, 0.4)) * 0.07 * t ** 3))
            k.felt(path, (0.6 * c, 0.6 * s, 1), 0.17, 0.055, shade=0.70 + 0.05 * (i % 2))
        k.cord([(0.01, 0, H * 0.95), (0.01, 0, H + 0.09), (0.05, 0, H + 0.17), (0.09, 0, H + 0.205)], [0.075, 0.055, 0.062, 0.045], sides=7, shade=0.66)
    k.ribbon((-0.02, -0.345, H - 0.10), 0.29)
    k.place(mark, LEAN)
    k.done((1.5, 1), [((0, 0, 0.62), (1.3, 0.8, 1.24))])
