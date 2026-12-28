"""Marshmallow Cape: a short quilted cape to the elbows, three puffy rows in marshmallow
white between pink and blue piping, a small turned collar, and two pompoms on a cord."""

import math

import numpy as np

WHITE = ["#CFC2B4", "#E5DACD", "#F7F0E6", "#FDF9F3", "#FFFFFD"]
PINK = ["#C97A8C", "#DE95A5", "#F0B4C0", "#F7CDD5", "#FDE6EA"]
BLUE = ["#7E9DBB", "#98B5D0", "#B5CEE3", "#CFE0EF", "#E8F1F8"]
ROWS = (0.010, 0.105, 0.200, 0.295)  # along the cape, from the neck down


def build(O, V):
    o = O.Outfit("FluffyCape")
    t, a = o.parts["trunk"], o.parts["arm"]
    fall = V.lathe([(0.24, 0.330), (0.30, 0.318), (0.36, 0.290), (0.42, 0.238), (0.47, 0.176), (0.505, 0.138), (0.53, 0.122)], 0.80)
    body = lambda P: V.smin(V.smin(t(P) - 0.026, a(P) - 0.028, 0.06), fall(P), 0.05)

    def down(P):  # how far down the cape: to the elbows at the sides, above the tail behind
        return 1.62 * (0.508 - P[:, 2]) + 0.80 * (np.sqrt(np.maximum(np.abs(P[:, 0]) - 0.115, 0) ** 2 + 0.02**2) - 0.02)

    def quilt(P):
        s = down(P)
        out = np.zeros(len(P))
        for lo, hi in zip(ROWS, ROWS[1:]):
            m = np.clip((s - lo) / (hi - lo), 0, 1)
            out = np.maximum(out, np.sin(math.pi * m))
        ang = np.arctan2(P[:, 0], -P[:, 1])
        tuck = 0.86 + 0.14 * np.cos(18 * ang + 0.7)
        pipe = sum(np.exp(-(((s - q) / 0.012) ** 2)) for q in ROWS[1:])
        return body(P) - 0.021 * out * tuck - 0.005 * pipe

    form = V._like(lambda P: 0.75 * quilt(P), body)
    end = lambda P: (down(P) - ROWS[-1] - 0.012) / 1.65
    gap = lambda P: np.minimum(0.056 + 0.14 * np.maximum(0.40 - P[:, 2], 0) - np.abs(P[:, 0]), -P[:, 1] - 0.02)
    rim = lambda P: V.smax(end(P), gap(P), 0.05)
    neck = V.above(0.512)
    o.wear("cape", V.cloth(form, [rim, neck], thick=0.013, deep=0.03, k=0.012), lambda c: paint(V, c, down, gap), tris=2200, legs=0.0, arms=1.0, keep=0.03)
    o.rounds["cape"] = 14
    o.wear("collar", V.collar(body, lift=0.026, width=0.050, front=0.018, neck_z=0.504, r0=0.128, k=0.022), lambda c: c.felt(WHITE, low=0.42), tris=260, arms=0.5, legs=0.0, keep=0.03)

    # the cord comes out from under the bow; two pompoms of cut wool hang on it
    cords, poms = [], []
    for s, z1, w in ((1, 0.336, 0.034), (-1, 0.312, 0.030)):
        pts = [(s * 0.012, 0.462), (s * 0.026, 0.42), (s * 0.034, 0.385), (s * w, z1 + 0.02)]
        path = [(x, o.spot((x, z), form=o.skin)[0][1] - (0.012 if z > 0.40 else 0.030), z) for x, z in pts]
        cords.append(V.tube(path, 0.0062, 3))
        poms.append((path[-1][0], path[-1][1] - 0.012, z1))

    def pom(P):
        out = np.full(len(P), 9.0, np.float32)
        for c in poms:
            q = P - np.array(c)
            r = np.sqrt((q * q).sum(1)) + 1e-6
            d = q / r[:, None]
            out = np.minimum(out, r - 0.0285 - 0.0022 * (np.sin(9 * d[:, 0] + 1) * np.sin(9 * d[:, 1] + 2) + np.sin(10 * d[:, 2])))
        return out * 0.9
    o.wear("cord", V.join(0.0, *cords), lambda c: c.felt(PINK, low=0.28), tris=160, rigid="Charm", step=0.0036)
    o.wear("pompoms", pom, lambda c: tuft(V, c), tris=420, rigid="Charm", step=0.0045)
    o.build()
    return o


def paint(V, c, down, gap):
    c.felt(WHITE, low=0.34, span=0.55)
    s = down(c.P)
    for q, ramp in zip(ROWS[1:], (PINK, BLUE, PINK)):
        c.felt(ramp, V.smooth(0.0125, 0.0108, np.abs(s - q)), low=0.32)
    c.felt(BLUE, V.smooth(-0.010, -0.0085, gap(c.P)) * (s > 0.02) * (s < ROWS[-1] - 0.012), low=0.35)


def tuft(V, c):
    left = c.x > 0
    c.felt(PINK, 1.0 * left, low=0.36, span=0.5)
    c.felt(BLUE, 1.0 * ~left, low=0.36, span=0.5)
    c.tone(0.07 * V.clouds(c.P, 0.009, 4))
