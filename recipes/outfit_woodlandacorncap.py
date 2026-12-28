"""Acorn Cap: an acorn's cup worn as a bowl-shaped cap: rows of overlapping scales in
chestnut, a thick honey rim, a bent stalk with one small oak leaf. Harder and rounder
than the beret; both ears come out of round openings."""

import math

import numpy as np

CHEST = ["#6B442B", "#865A3B", "#A3724D", "#BD9069", "#D8B592"]
SHADE = ["#4F311F", "#66422B", "#80563A", "#9B7152", "#B99474"]
HONEY = ["#C2913F", "#D9AC57", "#EABF72", "#F3D498", "#FBE9C6"]
OAK = ["#71804C", "#8A9A60", "#A6B57A", "#C1CC9C", "#DEE5C5"]
AT, LEAN = (0.0, -0.012, 0.918), (7, 4, 0)
WIDE, TALL, ROWS = 0.205, 0.178, 5
BLADE = [(0.0, -1.0), (0.16, -0.72), (0.50, -0.62), (0.40, -0.34), (0.70, -0.12), (0.48, 0.12), (0.60, 0.44), (0.30, 0.56), (0.0, 1.0), (-0.30, 0.56), (-0.60, 0.44), (-0.48, 0.12), (-0.70, -0.12), (-0.40, -0.34), (-0.50, -0.62), (-0.16, -0.72)]


def build(O, V):
    o = O.Outfit("WoodlandAcornCap")
    to, holes = O.frame(AT, LEAN), O.ear_holes(o, 0.009, 0.05)

    def polar(P):
        q = to(P)
        x, y, z = q[:, 0] / WIDE, q[:, 1] / (WIDE * 0.96), q[:, 2] / TALL
        r = np.sqrt(x * x + y * y + z * z) + 1e-6
        return q, r, np.degrees(np.arccos(np.clip(z / r, -1, 1))) / 90, np.arctan2(q[:, 0], -q[:, 1])

    def bowl(P):
        q, r, t, a = polar(P)
        tile, _, _ = scale(t, a)
        d = (r - 1) * 0.185 - 0.013 * tile
        return V.smax(d, -q[:, 2] + 0.004, 0.01)

    def rim(P):
        q = to(P)
        return V._round(np.hypot(q[:, 0], q[:, 1] / 0.96) - 0.196, 0 * q[:, 0], q[:, 2] - 0.004, 0.026, 1.0, 0.025)
    form = V.join(0.004, bowl, rim)
    o.wear("cup", lambda P: V.smax(form(P), holes(P), 0.008), lambda c: bark(V, c, polar, to, holes), tris=960, rigid="Head", step=0.0073)

    R = V.spin(LEAN)
    w = lambda *p: tuple(np.array(AT) + R @ np.array(p))
    y = -0.050  # in front of the ears
    top = 0.172
    stalk = V.tube([w(0, y, top - 0.012), w(0.0, y, top + 0.024), w(0.010, y - 0.004, top + 0.052), w(0.032, y - 0.010, top + 0.070)], [0.021, 0.0145, 0.0135, 0.0175], 4)
    o.wear("stalk", stalk, lambda c: c.felt(SHADE, low=0.4, span=0.55), tris=100, rigid="Head", step=0.0045)

    leaf = O.frame(w(-0.046, y - 0.010, top + 0.036), (62, -28, 24))

    def oak(P):
        q = leaf(P)
        size = 0.050
        d = V._poly(q[:, 0] / size, q[:, 2] / size, BLADE, 3) * size
        n = q[:, 1] + 0.9 * q[:, 0] ** 2 / size * 0.35 - 0.10 * q[:, 2] ** 2 / size
        return V.smax(d, np.abs(n) - 0.0062, 0.004)
    o.wear("leaf", oak, lambda c: green(V, c, leaf), tris=170, rigid="Head", step=0.0036)
    o.build()
    return o


def scale(t, a):
    """Overlapping scales: height 0..1, distance to a scale's lower edge, and its row. t: 0 crown .. 1 rim."""
    best, edge, row = np.zeros(len(t)), np.full(len(t), 9.0), np.zeros(len(t))
    for k in range(ROWS):  # upper rows lie over the lower ones
        lo = 1.02 - 0.19 * k  # where the row's tips are
        n = (16, 14, 12, 9, 6)[k]
        u = ((a / math.tau * n + 0.5 * (k % 2)) % 1.0 - 0.5) * 2
        tip = lo - 0.085 * np.abs(u) ** 2.2
        inside = tip - t  # > 0 above the scale's lower edge
        h = np.where(inside > 0, 0.45 + 0.55 * np.exp(-inside / 0.13), 0.0) * np.clip(inside / 0.022, 0, 1) * (1 - 0.35 * np.abs(u) ** 4)
        take = inside > 0
        best = np.where(take, h, best)
        edge, row = np.where(take, inside, edge), np.where(take, k, row)
    return best, edge, row


def bark(V, c, polar, to, holes):
    q, r, t, a = polar(c.P)
    h, edge, row = scale(t, a)
    c.felt(CHEST, low=0.3, span=0.52)
    c.tone(0.05 * (row % 2) - 0.02)
    c.felt(SHADE, V.smooth(0.034, 0.012, edge) * 0.0 + V.smooth(0.45, 0.2, h) * 0.8, low=0.3)
    c.mix("#D8B592", 0.45 * V.smooth(0.010, 0.022, edge) * V.smooth(0.052, 0.030, edge))
    on = V.smooth(0.0285, 0.0270, q[:, 2]) * (np.hypot(q[:, 0], q[:, 1]) > 0.165)
    c.felt(HONEY, on, low=0.3, span=0.52)
    c.felt(HONEY, V.smooth(-0.011, -0.0095, holes(c.P)), low=0.3)


def green(V, c, leaf):
    c.felt(OAK, low=0.32, span=0.5)
    q = leaf(c.P) / 0.050
    c.felt(["#5B683B", "#71804C", "#8A9A60", "#A6B57A", "#C1CC9C"], V.smooth(0.07, 0.045, np.abs(q[:, 0])) * (q[:, 2] < 0.75), low=0.25)
