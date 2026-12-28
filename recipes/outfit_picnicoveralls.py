"""Butter Overalls: soft butter-yellow dungarees with a high bib, two wooden buttons,
rolled cream cuffs, a slightly baggy seat with an opening for the tail, and a
cherry-brown patch sewn on one knee."""

import numpy as np

BUTTER = ["#C99B4A", "#E2B862", "#F3D184", "#F9E1A8", "#FEF0CF"]
CREAM = ["#CDB692", "#E6D4B6", "#F6EAD3", "#FCF5E7", "#FFFCF6"]
CHERRY = ["#6E3A34", "#8A4C43", "#A56256", "#BE8074", "#D8A79B"]
HEM = 0.120


def build(O, V):
    o = O.Outfit("PicnicOveralls")
    leg = V.both(V.tube([(0.09, 0.0, 0.26), (0.103, 0.0, 0.18), (0.110, -0.006, 0.11), (0.112, -0.008, 0.06)], [0.110, 0.111, 0.112, 0.112]))
    own, seat = o.parts["leg"], V.egg((0, 0.028, 0.262), (0.212, 0.186, 0.105))
    trunk = O.trunk(o, 0.017, bow=0.008)

    def core(P):
        low = V.smin(leg(P), own(P) - 0.020 + 0.05 * V.smooth(0.175, 0.13, P[:, 2]), 0.012)
        d = V.smin(V.smin(trunk(P), seat(P), 0.05), low, 0.028 * V.smooth(0.12, 0.22, P[:, 2]) + 0.002)
        # two legs: a deep fold between them (the bunny's own legs leave no room for a gap)
        return d + 0.007 * np.exp(-((P[:, 0] / 0.016) ** 2)) * V.smooth(0.225, 0.19, P[:, 2]) * (np.abs(P[:, 1]) > 0.04)
    hem = lambda P: HEM - P[:, 2]

    def top(P):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
        high, wide = np.where(y < 0, 0.462, 0.405), np.where(y < 0, 0.108, 0.082)
        spread = 0.9 * np.maximum(0.385 - z, 0) + 6 * np.maximum(0.352 - z, 0)
        qx, qz = x - wide - spread + 0.03, z - high + 0.03
        return np.hypot(np.maximum(qx, 0), np.maximum(qz, 0)) + np.minimum(np.maximum(qx, qz), 0) - 0.03
    tail = O.tail_hole(o, 0.010)
    form = V.band(V.band(core, tail, 0.014, 0.006), hem, 0.040, 0.012)
    o.wear("overalls", O.torso_only(V.cloth(form, [hem, tail, (top, False)], thick=0.012, deep=0.03)), lambda c: denim(V, c, hem, top, tail), tris=1950, legs=1.0, arms=0.4, keep=0.03)

    straps = []
    for s, lift in ((1, 0.013), (-1, 0.021)):
        path = [(0.082, -0.13, 0.425), (0.112, -0.11, 0.452), (0.152, -0.06, 0.476), (0.163, 0.0, 0.482), (0.148, 0.06, 0.472), (0.10, 0.115, 0.44), (0.045, 0.14, 0.405), (0.02, 0.15, 0.385)]
        straps.append(O.lie(o.skin, [(s * x, y, z) for x, y, z in path], 0.024, lift))
    o.wear("straps", V.join(0.0, *straps), lambda c: c.felt(BUTTER, low=0.24), tris=420, legs=0.0, keep=0.03)
    o.wear("pocket", V.pocket(form, 0, 0.362, (0.050, 0.034), 0.010, 0.012), lambda c: pocket(V, c), tris=130, arms=0.0, legs=0.0)
    at = (-0.115, 0.212)
    blob = [(-0.95, -0.8), (0.0, -0.95), (0.95, -0.85), (1.0, 0.05), (0.9, 0.9), (-0.05, 0.98), (-0.95, 0.85), (-1.02, 0.0)]
    o.wear("patch", V.patch(o, form, at, 0.040, blob, lift=0.008, turn=8), lambda c: patch(V, c, at, form, blob), tris=150)
    for s in (1, -1):
        o.button((s * 0.084, 0.430), 0.0195, "#B98255", holes=2, sides=10)
    o.fine((-0.115, 0.212), 0.06, 1.3)
    o.build()
    return o


def denim(V, c, hem, top, tail):
    c.felt(BUTTER, low=0.27, span=0.5)
    line = lambda d, w=0.0022: V.smooth(w + 0.001, w, np.abs(d))
    dark = ["#B98A3E", "#CFA250", "#DFB868", "#EBCB88", "#F5DFB2"]
    on = V.smooth(0.0, -0.004, top(c.P))
    c.felt(dark, line(top(c.P) + 0.013) * on, low=0.3)
    c.felt(dark, line(np.abs(c.z - 0.335)) * on, low=0.3)  # waist seam
    c.felt(dark, line(np.abs(np.abs(c.x) - 0.198) + 0.0) * (c.z < 0.33) * (c.z > 0.15) * on, low=0.3)
    c.felt(dark, line(c.x) * (c.z < 0.33) * on * 0.8, low=0.3)
    for s in (1, -1):  # slanted pockets at the hips
        t = c.stamp((s * 0.150, 0.285), 0.05, 0)
        d = np.abs(t.a * 0.8 * s + t.b * 0.6 - 0.1) - 0.045
        c.felt(dark, t.near * V.smooth(0.03, 0.0, d) * (np.abs(t.b) < 0.9) * (c.y < 0), low=0.25)
    h = -hem(c.P)
    c.felt(CREAM, V.smooth(0.041, 0.0395, h), low=0.36)
    c.felt(["#B99F7C", "#D2BC9A", "#E4D3B6", "#EFE3CD", "#F8F0E2"], line(h - 0.0405, 0.0022), low=0.2)
    c.felt(dark, V.smooth(-0.0145, -0.013, tail(c.P)) * (c.y > 0.05), low=0.35)


def pocket(V, c):
    c.felt(BUTTER, low=0.33, span=0.5)
    dark = ["#B98A3E", "#CFA250", "#DFB868", "#EBCB88", "#F5DFB2"]
    c.felt(dark, V.smooth(0.003, 0.002, np.abs(c.z - 0.382)), low=0.3)


def patch(V, c, at, form, blob):
    c.felt(CHERRY, low=0.3)
    s = c.stamp(at, 0.040, 8, form=form)
    d = s.poly(blob, 4)
    a = np.arctan2(s.b, s.a)
    s.lay("#F6EAD3", np.maximum(np.abs(d + 0.20) - 0.045, 0.14 - np.abs(np.sin(a * 9))), 0.05)  # running stitch
