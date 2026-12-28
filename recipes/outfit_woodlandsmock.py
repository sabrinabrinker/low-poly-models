"""Garden Smock: a knee-length moss smock, gathered below a fitted yoke, with wide
sleeves to the elbow, two leaf-shaped pockets (a sprig stands in one) and pink
flowers embroidered round the hem."""

import math

import numpy as np

MOSS = ["#5F7350", "#768B64", "#90A57C", "#ACBE99", "#CDDABD"]
DARK = ["#4C5E40", "#5F7350", "#758A63", "#91A47F", "#B3C2A4"]
CREAM = ["#CDB692", "#E6D4B6", "#F6EAD3", "#FCF5E7", "#FFFCF6"]
LEAF = [(0.0, 1.0), (0.42, 0.72), (0.78, 0.36), (0.80, -0.10), (0.50, -0.62), (0.0, -1.02), (-0.50, -0.62), (-0.80, -0.10), (-0.78, 0.36), (-0.42, 0.72)]
HEM, YOKE = 0.128, 0.392


def build(O, V):
    o = O.Outfit("WoodlandSmock")
    o.armpit(0.55, 0.65)  # short wide sleeves stay with the arm
    fall = V.lathe([(0.10, 0.286), (0.16, 0.276), (0.23, 0.256), (0.30, 0.228), (0.36, 0.192), (0.392, 0.166), (0.42, 0.146), (0.5, 0.128)], 0.92)
    core = O.trunk(o, 0.021, body=V.join(0.02, fall, V.grow(o.parts["leg"], 0.018)), bow=0.010)

    def gathered(P):  # folds that begin at the yoke's seam and grow calmer and wider towards the hem
        a = np.arctan2(P[:, 0], -P[:, 1] / 0.92)
        z = P[:, 2]
        on = V.smooth(YOKE - 0.001, YOKE - 0.016, z)
        fine = np.abs(np.cos(13 * a)) ** 0.8 * V.smooth(0.26, 0.37, z)
        wide = np.cos(9 * a + 0.5) * V.smooth(0.33, 0.17, z)
        return core(P) - on * (0.004 + 0.006 * fine + 0.008 * wide) - 0.0035 * np.exp(-(((z - YOKE - 0.004) / 0.006) ** 2))
    gathered = V._like(gathered, core)
    hem, neck, tail = V.plane(HEM), V.above(0.512), O.tail_hole(o, 0.007)
    form = V.band(V.band(gathered, tail, 0.012, 0.005), hem, 0.016, 0.005)
    paint = lambda c: linen(V, c, form, tail)
    o.wear("smock", O.torso_only(V.cloth(form, [hem, neck, tail], thick=0.012, deep=0.035)), paint, tris=1580, legs=0.5, arms=0.7, keep=0.2)
    o.wear("sleeves", O.sleeves(o, 0.020, 0.178, (0.018, 0.006), blouse=0.004, wide=0.016), paint, tris=700)
    O.gusset(o, lambda c: c.felt(MOSS, low=0.28, span=0.5), tris=180)
    o.wear("collar", V.collar(core, lift=0.019, width=0.058, front=0.006, neck_z=0.506, r0=0.128, points=0.25, k=0.022), lambda c: c.felt(CREAM, low=0.42), tris=240, arms=0.8, legs=0.0, keep=0.03)
    for s in (1, -1):
        at = (s * 0.112, 0.246)
        leaf = [(s * a, b) for a, b in LEAF]
        o.wear(f"pocket{s}", V.patch(o, core, at, 0.056, leaf, lift=0.023, turn=-s * 24), lambda c, at=at, s=s, leaf=leaf: pocket(V, c, at, core, s, leaf), tris=150, legs=0.5, arms=0.0, keep=0.03)
        o.fine(at, 0.06, 1.3)
    # the sprig: a stem and three small leaves out of the bunny's left pocket
    x, z = 0.130, 0.300
    p, n = o.spot((x, z), form=form)
    at = p + n * 0.013
    stem = V.tube([at + np.array([-0.012, 0.0, -0.030]), at, at + np.array([0.010, -0.004, 0.034])], 0.0048, 3)
    blades = [V.egg(at + np.array(q), (0.0095, 0.0055, 0.0185), (8, t, 0)) for q, t in (((0.014, -0.004, 0.048), 14), ((-0.012, -0.003, 0.022), -52), ((0.024, -0.003, 0.018), 58))]
    o.wear("sprig", V.join(0.003, stem, *blades), lambda c: c.felt(["#4F7446", "#688F5B", "#84AA74", "#A5C495", "#CADDBD"], low=0.35), tris=140, rigid="Body", step=0.0034)
    o.build()
    return o


def linen(V, c, form, tail):
    c.felt(MOSS, low=0.3, span=0.52)
    a = c.on_arm()
    s, t = c.sleeve_uv(0.075)
    ang = np.arctan2(c.x, -c.y / 0.92)
    # the drawn shade of the gathers, and a dark seam at the yoke
    c.tone(-0.10 * (1 - a) * V.smooth(0.26, 0.385, c.z) * (c.z < YOKE - 0.004) * (1 - np.abs(np.cos(13 * ang)) ** 0.5))
    c.felt(DARK, V.smooth(0.0028, 0.0018, np.abs(c.z - YOKE + 0.004)) * (1 - a), low=0.3)
    hem = np.maximum(V.smooth(HEM + 0.0165, HEM + 0.0155, c.z) * (1 - a), V.smooth(0.1605, 0.1615, t) * a)
    c.felt(CREAM, hem, low=0.38)
    c.felt(DARK, V.smooth(-0.0125, -0.011, tail(c.P)) * (c.y > 0.05) * (1 - a), low=0.35)
    # flowers and leaves round the hem
    n = 15
    for i in range(n):
        g = math.tau * (i + 0.5) / n
        z = HEM + 0.047 + 0.008 * (i % 2)
        way = np.array([math.sin(g), -math.cos(g), 0.0])
        r = np.linspace(0.42, 0.1, 500)
        P = (r[:, None] * way + np.array([0, 0, z])).astype(np.float32)
        d = form(P) < 0
        if not d.any() or (way[1] > 0.93 and tail(P[int(np.argmax(d))][None])[0] > -0.03):
            continue
        p = P[int(np.argmax(d))].astype(float)
        m = way + np.array([0, 0, 0.1])
        b = c.stamp(p, 0.0205, i * 37, normal=m)
        b.near = b.near & (a < 0.5)
        for x in (-1, 1):
            q = c.stamp(p, 0.0205, 0, normal=m)
            q.near = q.near & (a < 0.5)
            q.lay("#5F7350", q.disc(x * 1.25, -0.35, 0.52, 0.24, x * 28))
        rr, aa = np.hypot(b.a, b.b), np.arctan2(b.b, b.a)
        e = rr - (0.64 + 0.36 * np.abs(np.cos(2.5 * aa)) ** 0.8)
        b.lay("#C97A8C", e - 0.08)
        b.lay("#F2B3C0" if i % 2 else "#F8CFD6", e)
        b.lay("#EABF72", rr - 0.27)


def pocket(V, c, at, form, s, leaf):
    c.felt(DARK, low=0.42, span=0.5)
    b = c.stamp(at, 0.056, -s * 24, form=form)
    d = b.poly(leaf, 4)
    c.felt(CREAM, b.near * V.smooth(0.03, 0.0, np.abs(d + 0.13) - 0.028) * 1.0, low=0.36)
    b.lay("#A9BD94", np.maximum(b.line([(0, -0.80), (0.02, 0.0), (0, 0.70)], [0.05, 0.045, 0.02]), d + 0.2))
    for y in (-0.42, -0.08, 0.26):
        for x in (-1, 1):
            b.lay("#A9BD94", np.maximum(b.line([(0, y), (x * 0.26, y + 0.17), (x * 0.46, y + 0.26)], [0.035, 0.03, 0.015]), d + 0.2))
