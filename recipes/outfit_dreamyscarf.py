"""Moon Scarf: a long chunky scarf in periwinkle, wound once over the bow. One end hangs
in front with a honey crescent moon and a fringe, the other lies over the shoulder."""

import math

import numpy as np

PERI = ["#6E7FB5", "#8796C8", "#A3B1DB", "#C0CBE9", "#DEE4F5"]
DEEP = ["#5A6A9E", "#7382B3", "#8E9CC8", "#ABB7DA", "#CBD4EA"]
HONEY = ["#C2913F", "#D9AC57", "#EABF72", "#F3D498", "#FBE9C6"]


def build(O, V):
    o = O.Outfit("DreamyScarf")

    def ring(P):  # a soft tube round the neck, fuller in front where the bow is under it
        a = np.arctan2(P[:, 0], -P[:, 1] - 0.004)  # 0 in front
        f = np.exp(-((a / 1.05) ** 2))
        R, zc = 0.152 + 0.030 * f, 0.506 - 0.016 * f - 0.004 * np.cos(a)
        q, z = np.hypot(P[:, 0], P[:, 1] + 0.004) - R, P[:, 2] - zc
        t, h = 0.040 + 0.017 * f, 0.043 + 0.014 * f
        fold = 0.0045 * np.cos(z / 0.0135 + 2.2 * np.sin(a + 0.6)) * V.smooth(0.0, 0.02, q)  # drawn into folds by the winding
        r = np.sqrt((q / t) ** 2 + (z / h) ** 2)
        return (r - 1) * np.minimum(t, h) - fold

    knot = V.egg((0, -0.155, 0.445), (0.066, 0.040, 0.075))  # the bow's hanging ends lie under the front end
    skin = lambda P: np.minimum(np.minimum(o.skin(P), knot(P)), ring(P) + 0.020)

    def end(path, half, thick, over):
        L = V.curve(path, 6).astype(np.float32)
        L = V.settle(lambda P: over(P) - thick, L, 12)

        def f(P):
            best, x, run, at = np.full(len(P), 9.0, np.float32), np.zeros(len(P)), 0.0, np.zeros(len(P))
            for a, b in zip(L, L[1:]):
                e = b - a
                n = float(np.sqrt(e @ e))
                t = np.clip(((P - a) @ e) / n**2, 0, 1)
                q = P - a - t[:, None] * e
                m = (a + b) / 2
                out = np.array([m[0] * 0.25, m[1], 0.0])
                s = np.cross(e / n, out / np.sqrt(out @ out))
                s /= np.sqrt(s @ s)
                k = q @ s
                g = np.sqrt(np.maximum((q * q).sum(1) - k * k, 0))
                w = np.sqrt((np.abs(k) / half) ** 4 + (g / thick) ** 4) ** 0.5
                d = (w - 1) * thick
                take = d < best
                best[take], x[take], at[take] = d[take], k[take], (run + t * n)[take]
                run += n
            return best, x, at, run
        return f, L

    front, Lf = end([(0.004, -0.225, 0.488), (0.006, -0.205, 0.43), (0.012, -0.195, 0.36), (0.018, -0.205, 0.29), (0.022, -0.215, 0.225)], 0.066, 0.0185, skin)
    back, Lb = end([(-0.120, -0.060, 0.535), (-0.120, 0.03, 0.545), (-0.112, 0.105, 0.510), (-0.100, 0.150, 0.44), (-0.098, 0.180, 0.37), (-0.102, 0.200, 0.30)], 0.054, 0.0180, skin)

    def fringed(f):
        """The last bit of an end is cut into thick strands."""
        def g(P):
            d, x, at, run = f(P)
            down = at - run + 0.050
            gap = 0.0030 - np.abs((x / 0.0187 + 0.5) % 1.0 - 0.5) * 0.0187
            return V.smax(d, np.minimum(gap, down), 0.003)
        return g
    o.wear("scarf", ring, lambda c: knit(V, c, "ring"), tris=440, legs=0.0, arms=0.0, keep=0.05)
    o.wear("front", fringed(front), lambda c: knit(V, c, front, moon=True), tris=410, legs=0.0, arms=0.0, step=0.0044, keep=0.05)
    o.wear("back", fringed(back), lambda c: knit(V, c, back), tris=410, legs=0.0, arms=0.0, step=0.0044, keep=0.05)
    o.fine((0.015, 0.32), 0.055, 1.4)
    o.build()
    return o


def knit(V, c, f, moon=False):
    c.felt(PERI, low=0.3, span=0.55)
    if f == "ring":
        a = np.arctan2(c.x, -c.y)
        c.tone(V.ribs(a * 0.17, 0.0175, 0.12))
        return
    d, x, at, run = f(c.P.astype(np.float32))
    c.tone(V.ribs(x + 0.0088, 0.0175, 0.12) * (at < run - 0.05))
    for k in (0.066, 0.084):  # two woven stripes above the fringe
        c.felt(HONEY if k > 0.07 else ["#CDB692", "#E6D4B6", "#F6EAD3", "#FCF5E7", "#FFFCF6"], V.smooth(0.0052, 0.0040, np.abs(at - run + k)), low=0.32)
    c.felt(DEEP, V.smooth(run - 0.052, run - 0.049, at), low=0.42)
    if moon:
        s = c.stamp((0.013, 0.350), 0.037, 18, form=c.form)
        m = np.maximum(s.disc(0, 0, 1), -s.disc(0.48, 0.16, 0.82))
        s.lay("#C2913F", m - 0.07)
        s.lay("#EABF72", m + 0.05)
        s.stitches(m + 0.05, 60, 0.05, 0.16)
        s.lay("#FFF3D6", s.poly([(0.52 + math.sin(math.pi * i / 5) * r, 0.18 + math.cos(math.pi * i / 5) * r) for i, r in enumerate([0.30, 0.15] * 5)]))
