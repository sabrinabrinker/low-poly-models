"""Gingham Apron: a sage and cream bib apron with a gathered hem, one round pocket
with a daisy, wide straps that cross at the back, and a big bow above the cotton tail."""

import math

import numpy as np

SAGE = ["#5E8168", "#76997F", "#91B79B", "#AFCDB6", "#D0E3D4"]
CREAM = ["#CDB692", "#E6D4B6", "#F6EAD3", "#FCF5E7", "#FFFCF6"]
WAIST, HEM = 0.352, 0.142


def build(O, V):
    o = O.Outfit("PicnicApron")
    fall = V.lathe([(0.10, 0.284), (0.16, 0.272), (0.23, 0.250), (0.29, 0.226), (0.34, 0.186), (0.42, 0.13)], 0.9, folds=11, depth=0.007, from_z=0.33)
    core = O.trunk(o, 0.016, body=fall, bow=0.008)

    def off(P):  # > 0 where the apron has no cloth: a skirt open at the back, a bib with round corners
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
        back = np.where(y > 0, 0.112 + 0.10 * np.maximum(0.25 - z, 0) - x, -1.0)
        skirt = V.smax(V.smax(z - WAIST, HEM - z + 0.05 * V.smooth(0.05, 0.22, y), 0.0), back, 0.05)
        q = np.maximum(np.abs(np.column_stack([x, z - 0.38])) - np.array([0.112 - 0.035, 0.082 - 0.035]), 0)
        bib = np.maximum(np.sqrt((q * q).sum(1)) - 0.035, y + 0.02)
        return V.smin(skirt, bib, 0.012)
    form = V.ruffle(core, lambda P: HEM + 0.0 - P[:, 2], 0.036, 0.016, 22)
    o.wear("apron", O.torso_only(V.cloth(form, [off], thick=0.011, deep=0.05)), lambda c: gingham(V, c, off), tris=1560, legs=0.45, arms=0.4, keep=0.03)

    straps = []
    for s, lift in ((1, 0.012), (-1, 0.020)):
        path = [(0.085, -0.13, 0.412), (0.112, -0.11, 0.446), (0.152, -0.06, 0.476), (0.163, 0.0, 0.482), (0.148, 0.06, 0.472), (0.10, 0.115, 0.44), (0.02, 0.145, 0.40), (-0.075, 0.16, 0.355)]
        straps.append(O.lie(o.skin, [(s * x, y, z) for x, y, z in path], 0.030, lift))
    o.wear("straps", V.join(0.0, *straps), lambda c: strap(V, c), tris=440, arms=1.0, legs=0.0, keep=0.03)

    band = lambda P: V.smax(V.smax(core(P) - 0.010, np.abs(P[:, 2] - WAIST) - 0.017, 0.008), -core(P) - 0.006, 0.0)
    y = o.spot((0, 0.366), back=True, form=core)[0][1] + 0.012
    ends = ([(0.012, 0.012, -0.012), (0.062, 0.030, -0.055), (0.112, 0.040, -0.12), (0.132, 0.044, -0.185)], [0.016, 0.022, 0.027, 0.031])
    knot = O.big_bow((0, y + 0.012, 0.378), (0.138, 0.056, 0.036), ends, tilt=17)
    o.wear("band", band, lambda c: trim(V, c), tris=230, legs=0.2, arms=0.0, keep=0.03)
    o.wear("bow", knot, lambda c: trim(V, c), tris=540, rigid="Body")

    pocket = V.pocket(form, 0.088, 0.245, (0.062, 0.058), 0.011, 0.05)
    o.wear("pocket", pocket, lambda c: daisy(V, c), tris=150, legs=0.45, arms=0.0)
    for s in (1, -1):
        o.button((s * 0.086, 0.416), 0.0185, "#6B4C3B", holes=2, sides=9)
    o.fine((0.088, 0.245), 0.08, 1.5)
    o.build()
    return o


def gingham(V, c, off):
    c.felt(CREAM, low=0.36)
    u, w = np.arctan2(c.x, -c.y / 0.9) / math.tau * 24, c.z / 0.054
    f = lambda q: V.smooth(0.23, 0.27, np.abs(q % 1.0 - 0.5))
    a, b = f(u), f(w)
    c.felt(SAGE, 0.5 * a, low=0.33)
    c.felt(SAGE, 0.5 * b, low=0.33)
    c.felt(SAGE, a * b, low=0.28)
    d = off(c.P)  # a turned cream edge, and a sage line above the ruffle
    c.felt(CREAM, V.smooth(-0.012, -0.0105, d), low=0.4)
    line = np.abs(c.z - HEM - 0.04) * 1.0
    c.felt(SAGE, V.smooth(0.0045, 0.0033, line) * (d < -0.012), low=0.2)


def strap(V, c):
    c.felt(SAGE, low=0.32)


def trim(V, c):
    c.felt(SAGE, low=0.32)


def daisy(V, c):
    c.felt(CREAM, low=0.4)
    c.felt(SAGE, V.smooth(0.284, 0.2855, c.z), low=0.3)
    V.daisy(c, (0.088, 0.236), 0.034, petals=8, white="#FFFDF6", heart="#EABF72", leaf="#7FA58A")
