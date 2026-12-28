"""Lavender Fluffy Vest: a thick sleeveless fleece vest whose edges swell like cloud
(one gathered surface), with a cream lining that shows at collar and armholes, and
one large wooden toggle with cord loops."""

import math

import numpy as np

LILAC = ["#9C86BE", "#B5A1D3", "#CDBDE5", "#DFD3F0", "#F1EAFA"]
CREAM = ["#D3BF9E", "#E9D9BE", "#F8EEDA", "#FDF7EC", "#FFFDF8"]
WOOD = ["#7E5535", "#9C6C46", "#B98255", "#D0A077", "#E6C3A2"]
CORD = ["#6E5A8F", "#836EA6", "#9A86BB", "#B4A3D0", "#D1C5E5"]


def build(O, V):
    o = O.Outfit("FluffyVest", ao=0.13)
    fall = V.lathe([(0.17, 0.238), (0.24, 0.236), (0.30, 0.222), (0.37, 0.182), (0.44, 0.150), (0.5, 0.130)], 0.9)
    core = O.trunk(o, 0.028, body=V.join(0.03, fall, V.grow(o.parts["leg"], 0.02)), bow=0.006)
    low, neck, tail = V.plane(0.196, back=0.190), V.above(0.508), O.tail_hole(o, 0.006)

    def hem(P):  # the edge itself rises and falls in soft bows
        return low(P) + 0.010 * np.abs(np.sin(7.5 * np.arctan2(P[:, 0], -P[:, 1]) + 0.4)) ** 0.8

    def front(P):
        half = 0.008 + 0.030 * V.smooth(0.31, 0.19, P[:, 2]) + 0.040 * V.smooth(0.37, 0.45, P[:, 2]) + 0.005 * np.sin(P[:, 2] / 0.0105)
        return np.minimum(half - np.abs(P[:, 0]), -P[:, 1] - 0.02)

    def hole(P):  # armholes: round the arm's root
        return np.minimum(np.abs(P[:, 0]) - 0.10, 0.004 + 0.074 - np.hypot(P[:, 1] * 0.95, P[:, 2] - 0.424))
    edge = lambda P: V.smax(hem(P), front(P), 0.06)
    every = lambda P: np.maximum(np.maximum(edge(P), tail(P)), hole(P))

    def fleece(P):  # clouds that gather and swell towards every edge, calm in the middle
        e = V.smooth(-0.075, -0.015, every(P))
        lump = 0.5 + 0.5 * (0.7 * V.clouds(P, 0.050, 11) + 0.3 * V.clouds(P, 0.028, 5))
        near = 1 - 0.8 * O.near_bow(P)
        return core(P) - near * ((0.010 + 0.016 * e) * lump + 0.010 * e)
    fleece = V._like(fleece, core)
    o.wear("vest", O.torso_only(V.cloth(fleece, [(edge, True), neck, tail, (hole, False)], thick=0.020, deep=0.03, k=0.022)), lambda c: wool(V, c, every), tris=1900, legs=0.45, arms=0.8, keep=0.05)

    # lining: a soft turned collar and a roll round each armhole
    ring = V.roll(0.472, 0.158, 0.032, 0.94, tilt=0.14, tall=0.95)
    collar = lambda P: V.smax(ring(P) - 0.004 * np.abs(np.sin(9 * np.arctan2(P[:, 0], -P[:, 1]))), np.minimum(0.050 - np.abs(P[:, 0]), -P[:, 1]), 0.016)
    o.wear("collar", collar, lambda c: lining(V, c), tris=380, arms=0.6, legs=0.0, keep=0.05)

    def arm(P):  # lies round the arm where the vest ends
        s, a, off = V.along_arm(P, O.sewn.ARM)
        return V._round(off - 0.072 - 0.003 * np.sin(7 * a), 0 * s, s - 0.086, 0.017, 1.0, 0.018)
    arm.split = lambda P: np.ones(len(P), np.float32)
    o.wear("armholes", arm, lambda c: lining(V, c), tris=360, legs=0.0, keep=0.05)

    z = 0.332
    y = o.spot((0.03, z), form=fleece)[0][1]
    stick = V.tube([(-0.056, y - 0.020, z + 0.008), (-0.030, y - 0.026, z + 0.004), (0.0, y - 0.028, z), (0.030, y - 0.026, z - 0.004), (0.056, y - 0.020, z - 0.008)], [0.0135, 0.0200, 0.0215, 0.0200, 0.0135], 2)
    o.wear("toggle", stick, lambda c: wood(V, c, z), tris=150, rigid="Body", step=0.004)
    cords = []
    for s in (1, -1):
        path = [(s * 0.004, z + 0.004), (s * 0.044, z + 0.016), (s * 0.080, z + 0.013), (s * 0.094, z), (s * 0.080, z - 0.013), (s * 0.044, z - 0.016), (s * 0.004, z - 0.004)]
        cords.append(V.tube([(x, o.spot((x if abs(x) > 0.03 else s * 0.03, h), form=fleece)[0][1] - 0.007, h) for x, h in path], 0.0078, 3))
    o.wear("cord", V.join(0.0, *cords), lambda c: c.felt(CORD, low=0.3), tris=260, rigid="Body", step=0.0036)
    o.build()
    return o


def wool(V, c, every):
    c.felt(LILAC, low=0.3, span=0.5)
    n = V.clouds(c.P, 0.030, 3) * 0.6 + V.clouds(c.P, 0.014, 5) * 0.4
    c.tone(0.022 * n)
    c.felt(LILAC, 0.55 * V.smooth(-0.045, -0.004, every(c.P)), low=0.42, span=0.5)
    c.tone(-0.035 * V.smooth(-0.15, -0.75, V.clouds(c.P, 0.050, 11) * 0.7 + V.clouds(c.P, 0.028, 5) * 0.3))  # shade in the hollows


def lining(V, c):
    c.felt(CREAM, low=0.36, span=0.5)
    c.tone(0.04 * V.clouds(c.P, 0.018, 7))


def wood(V, c, z):
    c.felt(WOOD, low=0.3, span=0.5)
    c.tone(0.07 * np.sin((c.z - z + 0.15 * c.x) * math.tau / 0.013))
    c.felt(CORD, V.smooth(0.0090, 0.0078, np.abs(c.x)), low=0.3)
