"""Sprout, the frog: optimistic, adventurous, happiest in the rain. A sibling of
the approved walking plushies: the same round head and chubby body in mint, but no
ears: the eyes sit on two round domes, one long mouth line runs across the whole
face above a pale yellow throat; no nose, two tiny nostrils, darker freckles. A yellow raincoat with leaf-shaped fasteners and
its hood down, and small green rain boots.

Own manner, for later clips: hops into puddles with both feet, holds out a hand to
feel the first drops.
"""

import math

import numpy as np
from mathutils import Euler, Vector

from lowpoly import plush, sewn

MINT = ["#6FA98A", "#8DC3A2", "#ABD7B9", "#C8E7CF", "#E4F5E6"]
FERN = "#68A07F"
LEMON = ["#CDB56E", "#E3CF8E", "#F2E4AE", "#F9F0CB", "#FFFAE6"]
RAIN = ["#CF9A34", "#E5B54A", "#F3CB66", "#FADE90", "#FFF0C0"]
BOOT = ["#446F4C", "#588862", "#70A079", "#90B997", "#B6D3B9"]
LEAF = [(0, -1.0), (0.4, -0.72), (0.64, -0.2), (0.52, 0.38), (0, 1.05), (-0.52, 0.38), (-0.64, -0.2), (-0.4, -0.72)]
MUZZLE, MIDDLE = plush.toward(0, -0.92, -0.38), (0, 0.01, 0.738)
EYE = (0.142, -0.03, 0.905)


def skull():
    def flat(d, q):  # broad and low
        return (q.x * (1 - 0.03 * max(0.0, d.z)), q.y * (0.98 if d.y < 0 else 1.0), q.z * (0.93 if d.z < 0 else 0.95))

    return plush.former(MIDDLE, (0.278, 0.236, 0.236), MUZZLE, shape=flat, bumps=[
        (plush.toward(0, -0.95, -0.3), (44, 18), (0, -0.012, 0), 2), (plush.toward(0, -0.78, -0.63), (28, 14), (0, -0.024, 0.002), 2),
        (plush.toward(0.88, -0.38, -0.36), (32, 28), 0.034, 2), (plush.toward(-0.88, -0.38, -0.36), (32, 28), 0.034, 2)])


def lip(k):  # the pale lower face: wide, low
    return lambda a: k * (24 + 17 * abs(math.cos(math.radians(a))) ** 1.6 - 5 * max(0.0, math.sin(math.radians(a))))


RINGS = (0, lip(0.36), lip(0.72), lip(1.0), lambda a: lip(1.0)(a) + 5, lambda a: 0.5 * lip(1.0)(a) + 31, 60, 74, 89, 104, 120, 138, 158, 180)


def ear(net, s, hole, form):
    """No ear: a round dome that carries the eye. It stays still with the head."""
    def ball(t):
        return math.sqrt(max(0.02, 1 - (max(0.0, t - 0.3) / 0.71) ** 2))

    first = len(net.at)
    turn = Euler([math.radians(a) for a in (6, 12, 0)], "XYZ").to_matrix()
    place = sewn.blade((EYE[0], EYE[1], 0.858), turn, 0.15, lambda t: 0.09 * ball(t), lambda t: 0.086 * ball(t), dish=0.95, fill=(0.0, 0.01))
    sewn.leaf(net, s, hole, form, place, (0.16, 0.34, 0.52, 0.68, 0.82, 0.93, 0.985), MIDDLE, lining=(90, 91))
    for i in range(first, len(net.at)):
        net.w[i] = {"Head": 1.0}


def tail(net, hole):
    """None: the hole closes flat."""
    mid = sum((net.at[i] for i in hole), Vector()) / len(hole) + Vector((0, 0.006, 0))
    net.fan("trunk", hole, net.add(mid, {"Body": 1.0}))


SMILE = [(x, 0.668 + 1.55 * x * x + 12 * max(0.0, abs(x) - 0.14) ** 2) for x in (-0.176, -0.155, -0.125, -0.085, -0.043, 0, 0.043, 0.085, 0.125, 0.155, 0.176)]  # one long line across the face


def build(V):
    def face(p):
        plush.stitch(p, SMILE, 0.0053, flat=0.6)
        p.bind("Head")
        V.button_eyes(p, 0.148, 0.918, 0.0265, sides=16)
    v = V.Villager("Sprout", height=2.6, ao=0.2, joints={"Ear": (0.142, -0.02, 0.9)}, gait={"ear": 0.0})
    v.plush(skull(), RINGS, ear, tail, face, tris=3500, middle=MIDDLE, long=1.12, ear_at=2, build={"chest": 0.94, "hips": 0.96, "belly": 0.96, "arm": 0.93, "leg": 0.95, "foot": 1.09})
    leg = v.parts["leg"]
    # boots first: a round foot, a shaft with a turned rim, a sole
    boot = lambda P: V.smax(leg(P) - 0.0155 - 0.006 * V.smooth(0.1, 0.118, P[:, 2]) - 0.004 * V.smooth(0.024, 0.018, P[:, 2]), -P[:, 2], 0.004)
    v.wear("boots", V.cloth(boot, [(lambda P: P[:, 2] - 0.135)], thick=0.0115, deep=0.02), rubber, tris=1300)
    # straight where the arms hang beside it, wide only below the hands
    skirt = V.lathe([(0.15, 0.252), (0.2, 0.236), (0.255, 0.219), (0.3, 0.21), (0.38, 0.178), (0.45, 0.15)], 0.98)
    form, cuts = V.top(v, ease=0.024, sleeve=0.02, hem=0.175, neck=0.525, cuff=0.262, rib=None, cuffs=(0.03, 0.002), blouse=0.0, k=0.025, body=skirt)
    hood = V.join(0.02, V.roll(0.512, 0.144, 0.026, 0.95, tilt=0.08), V.both(V.tube([(0.118, -0.05, 0.51), (0.128, 0.06, 0.505), (0.085, 0.145, 0.49), (0.0, 0.176, 0.475)], [0.024, 0.036, 0.05, 0.058], 5)))
    coat = V.join(0.008, V.cloth(form, cuts, thick=0.013, deep=0.03), hood)
    coat.split = form.split
    v.wear("raincoat", coat, oilskin, tris=3000, legs=0.35)
    v.wear("placket", V.pocket(form, 0, 0.361, (0.021, 0.156), 0.007, 0.01), lambda c: c.felt(RAIN, low=0.36), tris=160, legs=0.35)
    for i, z in enumerate((0.435, 0.35, 0.265)):
        turn = (72, -72, 72)[i]
        v.wear(f"leaf{i}", V.patch(v, form, (0, z), 0.031, LEAF, 0.017, turn, grow=0.1), lambda c, z=z, turn=turn: leaf(c, (0, z), 0.031, turn, form), tris=130, legs=0.35, step=0.0042)
    v.fine((0, 0.35), 0.1, 1.3)
    v.close.append(((0, 0.7), 0.17, 1.25, True))
    v.paint(skin)
    v.build()
    return v


def skin(c):
    from lowpoly import villager as V
    c.felt(MINT, near=[((0, 0, 0.53), 0.2, 0.2), ((0, 0, 0.15), 0.12, 0.16)])
    c.felt(LEMON, c.panel("tummy"), low=0.38, span=0.42)
    x = np.abs(c.x)  # the throat: everything below the mouth line, round at its sides
    c.felt(LEMON, V.smooth(0.003, -0.003, V.smax(c.z - 0.671 - 1.55 * x * x, 0.16 * (np.hypot(x / 0.222, (c.z - 0.69) / 0.16) - 1), 0.012)) * (c.y < 0) * (c.z > 0.53), low=0.36, span=0.42)
    head = c.v.parts["skull"]
    for x, z, r in ((0.0, 0.885, 0.0135), (0.045, 0.86, 0.01), (-0.05, 0.866, 0.0115), (0.012, 0.835, 0.0085), (0.232, 0.775, 0.0125), (0.206, 0.808, 0.009), (-0.228, 0.785, 0.0115), (-0.242, 0.75, 0.0085)):
        s = c.stamp((x, z), 1.0, form=head)
        s.lay(FERN, s.disc(0, 0, r), 0.003, 0.8)
    for x, z, r in ((0.0, 0.86, 0.015), (0.09, 0.82, 0.012), (-0.08, 0.8, 0.0135), (0.03, 0.745, 0.0115), (-0.16, 0.74, 0.012), (0.17, 0.71, 0.013), (-0.04, 0.68, 0.01)):
        s = c.stamp((x, z), 1.0, back=True, form=head)
        s.lay(FERN, s.disc(0, 0, r), 0.003, 0.8)
    for m in (1, -1):  # nostrils: two small stitches
        s = c.stamp((m * 0.021, 0.738), 1.0, form=head)
        s.lay("#5A7F69", s.disc(0, 0, 0.0058, 0.0045), 0.002)
        q = np.sqrt((c.x - m * 0.222) ** 2 + ((c.z - 0.745) * 1.25) ** 2)
        c.mix("#F2B79C", 0.3 * V.smooth(0.045, 0.0, q) * (c.y < 0))


def rubber(c):
    from lowpoly import villager as V
    c.felt(BOOT, low=0.27)
    c.felt(BOOT, V.smooth(0.109, 0.112, c.z), low=0.4, span=0.4)
    c.felt(BOOT, V.smooth(0.023, 0.019, c.z), low=0.08, span=0.3)


def oilskin(c):
    from lowpoly import villager as V
    c.felt(RAIN, low=0.28, near=[((0, 0, 0.6), 0.14, 0.15)])
    a = c.on_arm()
    s, _, _ = c.along_arm()
    seam = np.maximum(V.smooth(0.003, 0.0015, np.abs(c.z - 0.198)) * (1 - a), V.smooth(0.003, 0.0015, np.abs(s - 0.23)) * a)
    c.mix("#D9A33E", 0.7 * seam * (c.z < 0.46))


def leaf(c, at, size, turn, form):
    c.felt(BOOT, low=0.34)
    s = c.stamp(at, size, turn, form=form)
    s.lay("#CFE3C6", s.line([(0, -0.75), (0, 0), (0, 0.72)], 0.055))
    for b in (-0.3, 0.12):
        for m in (1, -1):
            s.lay("#CFE3C6", s.line([(0, b), (m * 0.3, b + 0.26)], 0.04))
