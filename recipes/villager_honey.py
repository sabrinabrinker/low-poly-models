"""Honey, the hamster: bubbly, generous, always waving. A sister of the approved
walking plushies (sewn.biped, plush.eye, felt nose, stitched smile): the
roundest head of all, tiny ears, cream cheek patches, a toffee stripe over the
crown; a golden gingham dress with puffed sleeves, a scalloped collar, a bee on
the pocket and a bow at the back.

Own manner, for later clips: waves at everyone, bounces on the toes, brings a
present out from behind the back.
"""

import math

import numpy as np
from mathutils import Euler, Vector

from lowpoly import plush, sewn

FUR = ["#A9713A", "#C48A4C", "#DBA465", "#EBC08C", "#F7DDBA"]
TOFFEE = ["#80502B", "#9C673B", "#B57F50", "#CB9B70", "#E0BD9B"]
GOLD = ["#CF9128", "#E8AC3B", "#F8C75A", "#FDDB8A", "#FFEDBF"]
MILK = ["#CDB692", "#E6D4B6", "#F6EAD3", "#FCF5E7", "#FFFCF6"]
APRICOT = ["#C06A33", "#DA8448", "#EC9E62", "#F6BC8C", "#FCDABC"]
MUZZLE, MIDDLE = plush.toward(0, -0.94, -0.28), (0, 0.012, 0.75)
LIPS = [(0.055, 0.689), (0.048, 0.676), (0.036, 0.6655), (0.022, 0.662), (0.009, 0.6645), (0.0, 0.671)]


def skull():
    def bun(d, q):  # as wide as it is high, fullest low down
        return (q.x * (1 - 0.09 * max(0.0, d.z) ** 1.3), q.y * (0.97 if d.y < 0 else 1.0), q.z * (0.96 if d.z < 0 else 0.98))

    return plush.former(MIDDLE, (0.290, 0.240, 0.238), MUZZLE, shape=bun, bumps=[
        (MUZZLE, (22, 16), (0, -0.038, -0.002), 2.2),
        (plush.toward(0.84, -0.40, -0.38), (36, 31), 0.040, 2), (plush.toward(-0.84, -0.40, -0.38), (36, 31), 0.040, 2),
        (plush.toward(0, -0.78, -0.63), (24, 13), (0, -0.03, 0.002), 2)])


def lip(k):
    return lambda a: k * (18 - 2 * abs(math.sin(math.radians(a))) ** 2)


RINGS = (0, lip(0.38), lip(0.75), lip(1.0), lip(1.35), 41, 56, 72, 88, 104, 120, 138, 158, 180)


def ear(net, s, hole, form):
    """A tiny round shell."""
    soft = lambda t: math.sqrt(max(0.03, 1 - (max(0.0, t - 0.1) / 0.905) ** 2))
    turn = Euler([math.radians(a) for a in (-6, 30, 14)], "XYZ").to_matrix()
    place = sewn.blade((0.176, 0.02, 0.905), turn, 0.092, lambda t: 0.070 * soft(t), lambda t: 0.036 * soft(t) ** 0.7, dish=0.35, fill=(0.6, 0.95), root=0.3, inner=lambda t: 0.78)
    sewn.leaf(net, s, hole, form, place, (0.12, 0.36, 0.6, 0.82, 0.985), MIDDLE, lining=(2, 5))


def tail(net, hole):
    sewn.brush(net, hole, [(0, 0.186, 0.258), (0, 0.204, 0.256), (0, 0.22, 0.255)], [0.04, 0.03])


def eyes(p, x, z, r=0.0265):
    """plush.eye, the approved button with its highlight, turned with sixteen sides."""
    for s in (-1, 1):
        c, n = plush.surface(p, s * x, z)
        n = (n + Vector((0, -1.2, 0))).normalized()
        p.lathe([(r * 0.95, -r * 0.6), (r, r * 0.05), (r * 0.72, r * 0.45), (0.0, r * 0.62)], sides=16, at=c - n * r * 0.25, rot=plush.aim(n), color="button")
        p.smooth()
        plush.felt(p, "button", low=0.1, span=0.4)
        p.bind("Head")
        up = (Vector((0, 0, 1)) - n * n.z).normalized()
        p.lathe([(r * 0.24, -r * 0.2), (r * 0.2, r * 0.05), (0.0, r * 0.1)], sides=9, at=c + n * r * 0.25 + up * r * 0.36 + n.cross(up) * r * 0.24, rot=plush.aim(n), color="cottage_cream")
        p.smooth().shade(0)
        p.bind("Head")


def set_in(V, v, sleeve, cuff, cuffs, blouse=0.0):
    """The sleeves as pieces of their own, set into a closed side like a toy's: a
    raised arm then has nothing to drag along. Values as in V.top()."""
    limb, end = v.parts["arm"], V.wrist(cuff, reach=0.25)  # past the widest part of the sleeve

    def tube(P):
        s, _, _ = V.along_arm(P)
        return limb(P) - sleeve - blouse * np.exp(-(((s - cuff + 0.055) / 0.045) ** 2))
    f = V.cloth(V.band(tube, end, *cuffs), [end], thick=0.013, deep=0.012)
    f.split = lambda P: np.ones(len(P), np.float32)
    return f


def side(V, f):
    """The rest of the garment: hangs on the body alone. Never deeper than 0.019, so
    that the sleeves' roots inside it are not cut away."""
    g = V._like(lambda P: np.maximum(f(P), -0.019), f)
    g.split = lambda P: -np.ones(len(P), np.float32)
    return g


def build(V):
    def face(p):
        V.felt_nose(p, 0.717, (0.027, 0.019, 0.02), wide=0.3, ramp="rose")
        V.smile(p, LIPS, top=0.702, r=0.005)
        eyes(p, 0.124, 0.762, 0.0272)
    v = V.Villager("Honey", height=2.5, ao=0.2, joints={"Ear": (0.18, 0.02, 0.905)}, gait={"cycle": 27, "arm": 14, "ear": 4.0})
    v.plush(skull(), RINGS, ear, tail, face, tris=3500, middle=MIDDLE, build={"chest": 0.96, "hips": 1.0, "belly": 1.0, "arm": 0.93, "leg": 0.96, "foot": 0.95})

    # Under the clothes the arms keep hardly any skin, and they cut nothing out of the
    # cloth (as in villager_pickles.py): a raised arm shows a whole cuff and no hole.
    skin, on = v.pieces[0], [i for i, b in enumerate(n for n in V.rig.joints() if n != "Root") if "arm" in b.lower()]
    skin.keep = np.where(v.dense[3][:, on].sum(1)[skin.F].mean(1) > 0.3, 0.0005, 0.0075)
    whole, trunk, legs, sk = skin.form, v.parts["trunk"], v.parts["leg"], v.parts["skull"]
    skin.form = lambda P: np.minimum(np.minimum(np.minimum(trunk(P), legs(P)), sk(P)), np.maximum(whole(P), -0.019))

    # dress: fitted top, a full skirt in soft folds with a frill, short puffed sleeves
    fall = V.join(0.02, V.lathe([(0.10, 0.296), (0.16, 0.284), (0.23, 0.250), (0.29, 0.206), (0.34, 0.170), (0.42, 0.135)], 0.92, folds=10, depth=0.010, from_z=0.34), V.grow(v.parts["leg"], 0.02))
    kw = dict(ease=0.02, hem=0.14, neck=0.525, rib=None, body=fall)
    form, cuts = V.top(v, sleeves=False, **kw)
    cuts = cuts[:2]
    form = V.ruffle(form, cuts[0], 0.03, 0.009, 20)
    v.wear("dress", side(V, V.cloth(form, cuts, thick=0.013)), lambda c: gingham(c, cuts), tris=2300, legs=0.5, arms=0.25, keep=0.2)
    v.wear("sleeves", set_in(V, v, 0.02, 0.2, (0.02, -0.008), 0.014), lambda c: gingham(c, cuts), tris=1200)
    band = lambda P: V.smax(V.smax(form.torso(P) - 0.010, np.abs(P[:, 2] - 0.372) - 0.017, 0.008), -form.torso(P) - 0.004, 0.0)
    y = v.spot((0, 0.372), back=True, form=form.torso)[0][1]
    loop = V.both(V.join(0.02, V.egg((0.066, y + 0.018, 0.386), (0.044, 0.026, 0.040), (0, -14, 12)), V.egg((0.03, y + 0.018, 0.376), (0.03, 0.02, 0.022))))
    ends = V.both(V.tube([(0.012, y + 0.014, 0.36), (0.036, y + 0.042, 0.315), (0.056, y + 0.066, 0.265)], [0.018, 0.024, 0.027], 4, flat=0.55))
    v.wear("sash", V.join(0.006, band, loop, ends, V.egg((0, y + 0.024, 0.374), (0.024, 0.023, 0.025))), lambda c: c.felt(APRICOT, low=0.33), tris=1100, legs=0.2, arms=0.0)
    v.wear("pocket", V.pocket(form, 0.105, 0.265, (0.062, 0.054), 0.011, 0.024), bee, tris=200, legs=0.5)
    v.wear("collar", V.collar(form.torso, lift=0.022, width=0.076, front=-0.004, neck_z=0.515, r0=0.122, scallops=8, bite=0.024, k=0.022), collar, tris=700)
    v.fine((0.105, 0.265), 0.08, 1.6)
    v.close.append(((0, 0.72), 0.2, 1.25, True))
    v.paint(fur)
    v.build()
    return v


def fur(c):
    from lowpoly import villager as V
    c.felt(FUR, near=[((0, 0, 0.53), 0.2, 0.2), ((0, 0, 0.15), 0.12, 0.16)])
    x, head = np.abs(c.x), c.z > 0.53
    # toffee stripe from the brow over the crown and down the back of the head
    way = np.arctan2(c.z - 0.75, -(c.y - 0.012))  # 0 front, pi/2 crown, pi back
    way = np.where(way < -1.6, way + math.tau, way)
    half = 0.058 * V.smooth(0.72, 1.35, way) * V.smooth(3.65, 2.6, way)
    c.felt(TOFFEE, V.smooth(0.004, -0.004, x - half) * (half > 0.002) * head)
    # cream cheeks that meet in the muzzle
    d = V.smin(np.hypot((x - 0.185) / 1.05, (c.z - 0.668) / 0.90) - 0.082, np.hypot(x / 1.15, (c.z - 0.683) / 0.84) - 0.074, 0.05)
    c.felt("cream", V.smooth(0.003, -0.003, d) * (c.y < 0.02) * head, low=0.38, span=0.46)
    for s in (1, -1):
        q = np.sqrt((c.x - s * 0.198) ** 2 + ((c.z - 0.688) * 1.2) ** 2)
        c.mix("#F9A78B", 0.55 * V.smooth(0.058, 0.0, q) * (c.y < 0))
    c.felt("rose", c.panel("earliningL", "earliningR", edge=0.005), low=0.42, span=0.25)
    c.felt("cream", V.smooth(0.085, 0.055, c.z), low=0.38, span=0.4)
    a, _, off = c.along_arm()
    c.felt("cream", V.smooth(0.285, 0.315, a) * (off < 0.12) * (c.z < 0.45), low=0.38, span=0.4)


def gingham(c, cuts):
    from lowpoly import villager as V
    c.felt(MILK, low=0.36, near=[((0, 0, 0.56), 0.16, 0.15)])
    a = c.on_arm()
    u, w = np.arctan2(c.x, -c.y / 0.92) / math.tau * 24, c.z / 0.056
    s, t = c.sleeve_uv(1.0 / math.tau * 9)
    f = lambda q: V.smooth(0.23, 0.27, np.abs(q % 1.0 - 0.5))
    one = f(u) * (1 - a) + f(s) * a
    two = f(w) * (1 - a) + f(t / 0.056) * a
    c.felt(GOLD, 0.55 * one, low=0.33)
    c.felt(GOLD, 0.55 * two, low=0.33)
    c.felt(GOLD, one * two, low=0.27)
    hem = cuts[0](c.P)
    c.felt(MILK, V.smooth(-0.016, -0.014, hem) * (1 - a), low=0.36)
    c.felt(APRICOT, V.smooth(0.0036, 0.0024, np.abs(hem + 0.0205)) * (1 - a), low=0.33)
    c.felt(MILK, V.smooth(0.184, 0.186, t) * a, low=0.36)


def collar(c):
    c.felt(MILK, low=0.36)


def bee(c):
    from lowpoly import villager as V
    c.felt(MILK, low=0.36)
    c.felt(GOLD, V.smooth(0.302, 0.304, c.z), low=0.3)
    s = c.stamp((0.105, 0.255), 0.036, 10)
    wing = np.minimum(s.disc(-0.10, 0.62, 0.32, 0.46, 24), s.disc(0.36, 0.60, 0.27, 0.40, -22))
    s.lay("#8FBFD4", wing - 0.06)
    s.lay("#D3ECF5", wing + 0.03)
    body = s.disc(0.05, 0, 0.84, 0.56)
    s.lay("#D9962A", body - 0.05)
    s.lay("#FBC943", body + 0.04)
    for x in (-0.24, 0.14, 0.50):
        s.lay("#6A4330", np.maximum(np.abs(s.a - x + 0.15 * s.b**2) - 0.09, body + 0.04))
    s.lay("#3A3233", s.disc(-0.52, 0.08, 0.085))
    for x in (-0.62, -0.45):
        s.lay("#6A4330", s.line([(x, 0.36), (x - 0.12, 0.62)], 0.045))
        s.lay("#6A4330", s.disc(x - 0.12, 0.64, 0.085))
