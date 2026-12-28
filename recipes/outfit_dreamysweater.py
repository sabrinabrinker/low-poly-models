"""Constellation Sweater: a loose navy jumper with a rolled neck and long sleeves.
Cream stars joined by running stitches make a little bear across the chest; a few
single stars lie on back and sleeves. The cotton tail comes out under the back hem."""

import math

import numpy as np

NAVY = ["#2C3558", "#3A466E", "#4C5A86", "#6A78A3", "#96A2C4"]
RIBS = ["#252D4C", "#323D61", "#434F78", "#5E6B95", "#8995B8"]
CREAM = "#FFF3D6"
# the little bear, seen from its side as it walks: nose, brow, ear, nape, back, rump, legs; a, b in stamp units
STARS = [(-1.00, 0.24), (-0.80, 0.56), (-0.56, 0.88), (-0.36, 0.54), (0.20, 0.66), (0.78, 0.46), (0.98, -0.02), (0.84, -0.66), (0.46, -0.66), (0.36, -0.14), (-0.20, -0.16), (-0.24, -0.66), (-0.60, -0.66), (-0.64, 0.00)]
LINES = [(i, (i + 1) % 14) for i in range(14)]
BIG = {0: 1.1, 2: 1.35, 4: 1.15, 5: 1.35, 7: 1.15, 12: 1.2}


def build(O, V):
    o = O.Outfit("DreamySweater")
    fall = V.lathe([(0.15, 0.224), (0.21, 0.238), (0.28, 0.230), (0.35, 0.190), (0.43, 0.152), (0.5, 0.130)], 0.89)
    core = O.trunk(o, 0.024, body=V.join(0.03, fall, V.grow(o.parts["leg"], 0.018)), bow=0.011)
    hem, neck, tail = V.plane(0.176), V.above(0.512), O.tail_hole(o, 0.005)
    form = V.band(V.band(core, tail, 0.014, 0.005), hem, 0.034, -0.007)
    paint = lambda c: wool(V, c, form, tail)
    o.wear("jumper", O.torso_only(V.cloth(form, [hem, neck, tail], thick=0.013, deep=0.03)), paint, tris=1350, legs=0.45, arms=0.8, keep=0.2)
    o.wear("sleeves", O.sleeves(o, 0.021, 0.252, (0.030, -0.006), blouse=0.016), paint, tris=980)
    O.gusset(o, lambda c: c.felt(NAVY, low=0.28, span=0.5), half=0.066, floor=0.326)
    ring = V.roll(0.474, 0.156, 0.033, 0.94, tilt=0.14, tall=0.90)
    o.wear("neck", ring, lambda c: rolled(V, c), tris=400, legs=0.0, arms=0.5, keep=0.05)
    o.fine((0.0, 0.275), 0.115, 1.35)
    o.build()
    return o


def wool(V, c, form, tail):
    c.felt(NAVY, low=0.3, span=0.55)
    a = c.on_arm()
    s, t = c.sleeve_uv(0.075)
    u, w = c.torso_uv()
    arm = a > 0.5
    c.tone(V.knit(np.where(arm, s, u), np.where(arm, t, w), 0.0195, 0.075))
    rib = np.maximum(V.smooth(0.2115, 0.2100, c.z) * (1 - a), V.smooth(0.2205, 0.222, t) * a)
    c.felt(RIBS, rib, low=0.36, span=0.5)
    c.tone(rib * V.ribs(np.where(arm, s, u), 0.0150, 0.17))
    c.felt(RIBS, V.smooth(-0.0145, -0.013, tail(c.P)) * (c.y > 0.05) * (1 - a), low=0.36)
    # the bear, sewn on the chest below the bow
    size, at = 0.100, (0.0, 0.288)
    b = c.stamp(at, size, 0, form=form)
    for i, j in LINES:
        p, q = np.array(STARS[i]), np.array(STARS[j])
        d = q - p
        L = np.sqrt(d @ d)
        p, L = p + d / L * 0.13, L - 0.26
        n = max(2, round(L / 0.135))
        for k in range(n):  # running stitches
            m, e = p + d / np.sqrt(d @ d) * L * (k + 0.22) / n, p + d / np.sqrt(d @ d) * L * (k + 0.80) / n
            b.lay("#DCCFB4", b.line([tuple(m), tuple(e)], 0.021, 1))
    for i, p in enumerate(STARS):
        V.star(c, place(c, b, at, size, p), 0.0125 * BIG.get(i, 0.92), CREAM, fat=0.52, turn=i * 23, form=form)
    # single stars
    for x, z, r, back in ((-0.165, 0.375, 0.010, 0), (0.160, 0.235, 0.009, 0), (-0.150, 0.228, 0.011, 0), (0.09, 0.405, 0.014, 1), (-0.10, 0.36, 0.011, 1), (0.150, 0.300, 0.010, 1), (-0.155, 0.245, 0.013, 1), (-0.02, 0.440, 0.009, 1)):
        V.star(c, (x, z), r, CREAM, fat=0.52, turn=40 * x / 0.1, back=bool(back), form=form)
    for side in (1, -1):
        for x, y, z, r in ((0.205, -0.075, 0.428, 0.012), (0.285, -0.075, 0.375, 0.010), (0.255, 0.075, 0.415, 0.013), (0.245, 0.0, 0.478, 0.011), (0.330, 0.02, 0.375, 0.010)):
            n = np.array([side * (x - 0.22) * 2.2, y, 0.03 + (z - 0.40)])
            V.star(c, (side * x, y, z), r, CREAM, fat=0.52, turn=x * 300, normal=n)


def place(c, b, at, size, p):
    """The point (x, z) of the drawing's own (a, b): front view, seen from outside."""
    return (at[0] + p[0] * size, at[1] + p[1] * size)


def rolled(V, c):
    c.felt(NAVY, low=0.42, span=0.55)
    c.tone(V.ribs(np.arctan2(c.x, -c.y) * 0.16, 0.0160, 0.16))
