"""Pink Gingham Dress: a pinafore with puffed sleeves, a round cream collar, a bell
skirt in pink and cream gingham over a scalloped petticoat, and a berry ribbon at
the waist. The cotton tail comes out of a bound opening."""

import math

import numpy as np

from lowpoly import sewn

PINK = ["#BE6277", "#D77F91", "#EA9FAE", "#F4BFC9", "#FBDDE2"]
MILK = ["#CDB692", "#E6D4B6", "#F6EAD3", "#FCF5E7", "#FFFCF6"]
BERRY = ["#8E3344", "#A94556", "#C25E6D", "#D88491", "#EBB4BC"]
HEM = 0.148


def build(O, V):
    o = O.Outfit("StrawberryDress")
    fall = V.lathe([(0.11, 0.300), (0.17, 0.288), (0.23, 0.258), (0.29, 0.222), (0.345, 0.178), (0.42, 0.13)], 0.92, folds=10, depth=0.010, from_z=0.34)
    core = O.trunk(o, 0.020, body=V.join(0.02, fall, V.grow(o.parts["leg"], 0.018)), bow=0.009)
    neck, tail = V.above(0.512), O.tail_hole(o, 0.007)

    def hem(P):  # the petticoat's scallops
        a = np.arctan2(P[:, 0], -P[:, 1] / 0.92)
        return HEM - 0.040 + 0.018 * (1.05 - np.sqrt(np.cos(9 * a) ** 2 + 0.03)) - P[:, 2]
    # one cloth: below the gingham hem it steps back and is the petticoat
    skirt = V._like(lambda P: core(P) + 0.013 * V.smooth(HEM + 0.003, HEM - 0.004, P[:, 2]) - 0.004 * np.exp(-(((P[:, 2] - HEM - 0.008) / 0.008) ** 2)), core)
    form = V.band(skirt, tail, 0.012, 0.005)
    o.wear("dress", O.torso_only(V.cloth(form, [hem, neck, tail], thick=0.012, deep=0.022)), lambda c: gingham(V, c, hem, tail), tris=1620, legs=0.5, arms=0.45, keep=0.2)
    o.wear("sleeves", O.sleeves(o, 0.017, 0.142, (0.018, -0.010), blouse=0.020), lambda c: gingham(V, c, hem, tail), tris=620)

    band = lambda P: V.smax(V.smax(core(P) - 0.009, np.abs(P[:, 2] - 0.352) - 0.016, 0.008), -core(P) - 0.006, 0.0)
    y = o.spot((0, 0.366), back=True, form=core)[0][1]
    ends = ([(0.010, 0.012, -0.012), (0.056, 0.030, -0.055), (0.106, 0.050, -0.11), (0.128, 0.062, -0.165)], [0.014, 0.019, 0.023, 0.026])
    o.wear("ribbon", O.torso_only(V.join(0.004, band, O.big_bow((0, y + 0.020, 0.372), (0.108, 0.046, 0.030), ends, tilt=17, knot=(0.022, 0.02, 0.025))), 9), lambda c: c.felt(BERRY, low=0.3), tris=470, legs=0.5, arms=0.45, keep=0.03)
    o.wear("collar", V.collar(core, lift=0.019, width=0.084, front=0.004, neck_z=0.508, r0=0.128, k=0.030), lambda c: collar(V, c), tris=260, arms=0.8, keep=0.03)
    o.build()
    return o


def gingham(V, c, hem, tail):
    c.felt(MILK, low=0.36)
    a = c.on_arm()
    s, t = c.sleeve_uv(1 / math.tau * 8)
    u, w = np.arctan2(c.x, -c.y / 0.92) / math.tau * 26, c.z / 0.052
    f = lambda q: V.smooth(0.23, 0.27, np.abs(q % 1.0 - 0.5))
    one, two = f(u) * (1 - a) + f(s) * a, f(w) * (1 - a) + f(t / 0.05) * a
    c.felt(PINK, 0.52 * one, low=0.33)
    c.felt(PINK, 0.52 * two, low=0.33)
    c.felt(PINK, one * two, low=0.27)
    c.felt(PINK, V.smooth(HEM + 0.0135, HEM + 0.0125, c.z) * (1 - a), low=0.27)
    c.felt(MILK, V.smooth(0.124, 0.1255, t) * a, low=0.4)
    c.felt(BERRY, V.smooth(-0.013, -0.0115, tail(c.P)) * (c.y > 0.05) * (1 - a), low=0.35)
    milk(V, c, hem, V.smooth(HEM, HEM - 0.001, c.z) * (1 - a))


def milk(V, c, edge, on):
    c.felt(MILK, on, low=0.42)
    d = edge(c.P)
    c.felt(PINK, on * V.smooth(0.0026, 0.0016, np.abs(d + 0.007)), low=0.3)
    a = np.arctan2(c.x, -c.y / 0.92) * 9 / math.pi
    x = (a % 1.0 - 0.5) * math.pi / 9 * 0.28
    c.felt(PINK, on * V.smooth(0.0046, 0.0036, np.hypot(x, c.z - HEM + 0.020)), low=0.35)  # an eyelet in every scallop


def collar(V, c):
    c.felt(MILK, low=0.42)
    x, z = np.abs(c.x), c.z
    s = np.hypot(c.x, c.y) - 0.128 + np.maximum(0.508 - z, 0) * 0.9
    c.felt(BERRY, V.smooth(0.0026, 0.0016, np.abs(s - 0.070)) * (c.N[:, 2] > -0.3), low=0.35)
