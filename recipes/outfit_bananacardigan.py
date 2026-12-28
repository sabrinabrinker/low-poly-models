"""Banana Cardigan: an open knitted cardigan in pale banana yellow with thick ribbed
cuffs, hem and front band, three cocoa buttons and a small banana embroidered on
each pocket. It hangs longer at the back, and the tail comes out of the knit."""

import math

import numpy as np

BANANA = ["#C9A650", "#E0C06A", "#F2DA90", "#F9E8B4", "#FEF5D8"]
RIB = ["#BC9440", "#D4AE57", "#E8C878", "#F2DA9C", "#FAEBC4"]
CREAM = ["#CDB692", "#E6D4B6", "#F6EAD3", "#FCF5E7", "#FFFCF6"]
FRUIT = [(-0.95, 0.42), (-0.70, -0.10), (-0.25, -0.46), (0.30, -0.48), (0.78, -0.12), (0.98, 0.40), (0.80, 0.46), (0.50, 0.12), (0.10, -0.06), (-0.35, 0.02), (-0.72, 0.48)]


def build(O, V):
    o = O.Outfit("BananaCardigan")
    fall = V.lathe([(0.14, 0.236), (0.22, 0.232), (0.29, 0.216), (0.36, 0.176), (0.43, 0.142), (0.5, 0.125)], 0.9)
    core = O.trunk(o, 0.022, body=V.join(0.03, fall, V.grow(o.parts["leg"], 0.018)), bow=0.011)
    hem = V.plane(0.205, back=0.150, side=0.198)
    neck, tail = V.above(0.516), O.tail_hole(o, 0.005)

    def front(P):  # parts wider towards the hem
        z = np.clip(P[:, 2], 0.15, 0.5)
        half = 0.030 + 0.045 * V.smooth(0.42, 0.18, z)
        return np.minimum(half - np.abs(P[:, 0]), -P[:, 1] - 0.02)
    edge = lambda P: V.smax(hem(P), front(P), 0.05)  # round front corners
    form = V.band(V.band(core, edge, 0.030, 0.009), tail, 0.014, 0.006)
    o.wear("cardigan", O.torso_only(V.cloth(form, [edge, neck, tail], thick=0.014, deep=0.03)), lambda c: knit(V, c, edge, tail), tris=1420, legs=0.45, arms=1.0, keep=0.2)
    o.wear("sleeves", O.sleeves(o, 0.021, 0.238, (0.044, 0.004), blouse=0.007, wide=0.004), lambda c: knit(V, c, edge, tail), tris=880)
    O.gusset(o, lambda c: plain(V, c))
    for s in (1, -1):
        o.wear(f"pocket{s}", V.pocket(form, s * 0.130, 0.262, (0.043, 0.038), 0.010, 0.014), lambda c, s=s: pocket(V, c, s), tris=130, legs=0.45, arms=0.0)
        o.fine((s * 0.130, 0.262), 0.05, 1.5)
    for z in (0.375, 0.315, 0.255):  # on its left band
        x = 0.044 + 0.045 * float(V.smooth(0.42, 0.18, z))
        o.button((x, z), 0.0155, "#6B4C3B", holes=2, sides=9, form=form)
    o.build()
    return o


def plain(V, c):
    c.felt(BANANA, low=0.27, span=0.45)
    u, w = c.torso_uv()
    c.tone(V.knit(u, w, 0.0215, 0.085))


def knit(V, c, edge, tail):
    c.felt(BANANA, low=0.3, span=0.5)
    a = c.on_arm()
    s, t = c.sleeve_uv(0.075)
    u, w = c.torso_uv()
    d = edge(c.P)
    rib = np.maximum(V.smooth(-0.031, -0.0295, d) * (1 - a), V.smooth(0.193, 0.195, t) * a)
    c.felt(RIB, rib, low=0.36, span=0.45)
    # broad drawn ribs along the bands, a wide plain knit elsewhere
    low = d - (np.abs(c.x) < 0.10) * (c.y < 0) * (c.z > 0.225) * 9
    across = np.where(low > -1, u, c.z)
    across = across * (1 - (a > 0.5)) + s * (a > 0.5)
    c.tone(rib * V.ribs(across, 0.0150, 0.16))
    body = (1 - rib)
    c.tone(body * V.knit(np.where(a > 0.5, s, u), np.where(a > 0.5, t, w), 0.0215, 0.085))
    c.felt(RIB, V.smooth(-0.0145, -0.013, tail(c.P)) * (c.y > 0.05) * (1 - a), low=0.4)


def pocket(V, c, s):
    c.felt(BANANA, low=0.36, span=0.45)
    c.felt(RIB, V.smooth(0.2835, 0.285, c.z), low=0.36)
    c.tone((c.z > 0.285) * V.ribs(c.x, 0.013, 0.14))
    t = c.stamp((s * 0.130, 0.254), 0.026, -14 * s)
    t.a = t.a * s
    d = t.poly(FRUIT, 4)
    t.lay("#B98A2E", d - 0.10)
    t.lay("#F6C945", d + 0.02)
    t.lay("#FBE08A", np.maximum(d + 0.13, -t.b - 0.24))
    t.lay("#6B4C3B", np.maximum(d - 0.10, 0.80 - t.a))
    t.lay("#6B4C3B", np.maximum(d - 0.10, t.a + 0.84))
