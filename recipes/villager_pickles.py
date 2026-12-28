"""Pickles, the crocodile: outwardly serious, secretly very affectionate. A
brother of the approved walking plushies (sewn.biped, plush.eye, stitched
smile): round pistachio head with a short, wide, soft snout, two tiny teeth, a
row of round ridges over the head and down a thick tail; a boxy lavender
bowling shirt with white flowers.

Own manner, for later clips: arms folded, looks away when praised; now and then
a sudden, surprisingly cute toothy grin.
"""

import math

import numpy as np
from mathutils import Vector

from lowpoly import plush, sewn

GREEN = ["#6F8A58", "#8BA671", "#A6BF8B", "#C2D5AA", "#DEEACD"]
MOSS = ["#54704A", "#6C8A5D", "#86A374", "#A1BA90", "#C0D2B2"]
LAVENDER = ["#8873B0", "#A28DC8", "#BDABDD", "#D3C5EA", "#E9E0F5"]
GRAPE = ["#6B5594", "#8069AB", "#9680BF", "#AE9BD1", "#CBBDE3"]
MILK = "#FFFBF0"
MUZZLE, MIDDLE = plush.toward(0, -0.94, -0.30), (0, 0.012, 0.75)
SMILE = [(0.126, 0.7003), (0.112, 0.692), (0.102, 0.679), (0.082, 0.670), (0.055, 0.6655), (0.027, 0.6645), (0.0, 0.665)]
# the tail sweeps round to one side, so that it shows from the front
LINE = [(0, 0.188, 0.258), (0.02, 0.245, 0.232), (0.07, 0.31, 0.205), (0.145, 0.36, 0.178), (0.235, 0.378, 0.155), (0.325, 0.362, 0.143), (0.40, 0.33, 0.15), (0.45, 0.302, 0.17), (0.464, 0.294, 0.178)]
THICK = [0.092, 0.108, 0.108, 0.100, 0.086, 0.067, 0.045, 0.022]


def skull():
    def crown(d, q):
        return (q.x * (1 - 0.06 * max(0.0, d.z) ** 1.3), q.y * (0.97 if d.y < 0 else 1.0), q.z * (0.95 if d.z < 0 else 0.98))

    return plush.former(MIDDLE, (0.276, 0.234, 0.234), MUZZLE, shape=crown, bumps=[
        (MUZZLE, (37, 23), (0, -0.128, 0.006), 4.6),
        (plush.toward(0.55, -0.80, -0.2), (15, 13), (0.012, -0.014, 0), 2), (plush.toward(-0.55, -0.80, -0.2), (15, 13), (-0.012, -0.014, 0), 2),
        (plush.toward(0.86, -0.36, -0.42), (34, 30), 0.03, 2), (plush.toward(-0.86, -0.36, -0.42), (34, 30), 0.03, 2),
        (plush.toward(0, -0.78, -0.63), (30, 13), (0, -0.03, 0.002), 2)])


def lip(k):
    return lambda a: k * (19 + 17 * abs(math.cos(math.radians(a))) ** 1.6)


RINGS = (0, lip(0.38), lip(0.75), lip(1.0), lip(1.2), lambda a: 34 + 14 * abs(math.cos(math.radians(a))), 57, 72, 88, 104, 120, 138, 158, 180)


def no_ear(net, s, hole, form):
    """Close the place where an ear would grow, round like the head beside it."""
    mid = sum((net.at[i] for i in hole), net.at[hole[0]] * 0) / len(hole)
    ring = [net.add(form.find_nearest(net.at[i].lerp(mid, 0.5))[0], {"Head": 1.0}) for i in hole]
    net.bridge("head", hole, ring)
    net.fan("head", ring, net.add(form.find_nearest(mid)[0], {"Head": 1.0}))


def tail(net, hole):
    sewn.brush(net, hole, LINE, THICK, wide=1)


def hit(V, form, start, way, far=0.45):
    """The outermost point of form on a ray, and the way it faces there."""
    way = np.asarray(way, float) / np.linalg.norm(way)
    P = (np.asarray(start) + np.linspace(far, 0, 900)[:, None] * way).astype(np.float32)
    d = form(P) < 0
    i = int(np.argmax(d)) if d.any() else 899
    return P[i].astype(float), V.slope(form, P[i : i + 1])[0][0].astype(float)


def eyes(p, x, z, r=0.0265):
    """plush.eye, the approved button with its highlight, turned with sixteen sides."""
    for s in (-1, 1):
        # the head curves strongly here: lie on the plane through a ring about the eye
        ring = [plush.surface(p, s * x + 1.1 * r * math.cos(a), z + 1.1 * r * math.sin(a))[0] for a in (math.tau * i / 12 for i in range(12))]
        c = sum(ring, Vector((0, 0, 0))) / 12
        n = sum(((ring[i] - c).cross(ring[(i + 1) % 12] - c) for i in range(12)), Vector((0, 0, 0))).normalized()
        n = ((-n if n.y > 0 else n) + Vector((0, -0.7, 0))).normalized()
        p.lathe([(r * 0.95, -r * 1.1), (r, r * 0.05), (r * 0.72, r * 0.45), (0.0, r * 0.62)], sides=16, at=c + n * r * 0.15, rot=plush.aim(n), color="button")
        p.smooth()
        plush.felt(p, "button", low=0.1, span=0.4)
        p.bind("Head")
        up = (Vector((0, 0, 1)) - n * n.z).normalized()
        p.lathe([(r * 0.24, -r * 0.2), (r * 0.2, r * 0.05), (0.0, r * 0.1)], sides=9, at=c + n * r * 0.65 + up * r * 0.36 + n.cross(up) * r * 0.24, rot=plush.aim(n), color="cottage_cream")
        p.smooth().shade(0)
        p.bind("Head")


def set_in(V, v, sleeve, cuff, cuffs, blouse=0.0):
    """The sleeves as pieces of their own, set into a closed side like a toy's: a
    raised arm then has nothing to drag along. Values as in V.top()."""
    limb, end = v.parts["arm"], V.wrist(cuff, reach=0.25)  # past the widest part of the hand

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
        V.smile(p, SMILE, top=None, r=0.0054)
        eyes(p, 0.130, 0.802)
        for s in (1, -1):  # two tiny round teeth under the lip
            c, _ = plush.surface(p, s * 0.07, 0.660)
            plush.puff(p, c + Vector((0, 0.001, 0)), (0.0125, 0.009, 0.0165), sides=12, rings=(0, 35, 65, 95, 130, 180))
            plush.felt(p, "cream", low=0.75, span=0.2)
            p.bind("Head")
    v = V.Villager("Pickles", height=2.7, ao=0.2, joints={"Tail": (0, 0.17, 0.25)}, gait={"tail": 6.0, "lean": 5.5})
    v.plush(skull(), RINGS, no_ear, tail, face, tris=4100, middle=MIDDLE, build={"chest": 1.05, "hips": 1.03, "belly": 1.02, "arm": 1.02, "leg": 1.04, "foot": 1.03})

    sk = v.parts["skull"]
    knobs = []
    for deg, r in ((62, 0.034), (88, 0.04), (114, 0.043), (140, 0.042), (164, 0.037)):
        a = math.radians(deg)
        p, _ = hit(V, sk, MIDDLE, (0, -math.cos(a), math.sin(a)))
        knobs.append(V.egg(p, (0.72 * r, r, r)))
    v.wear("ridge", V.join(0.01, *knobs), lambda c: c.felt(MOSS), tris=420, rigid="Head")
    # nostrils: two soft bumps on top of the snout's end
    bumps = []
    for s in (1, -1):
        y = v.spot((s * 0.05, 0.750), form=sk)[0][1]
        bumps.append(V.egg((s * 0.05, y + 0.022, 0.756), (0.027, 0.032, 0.0155)))
        NOSE.append((s * 0.052, y - 0.002, 0.764))
    v.wear("nostrils", V.join(0.01, *bumps), nostrils, tris=260, rigid="Head", step=0.0045)
    knobs, L = [], V.curve([(*p, r) for p, r in zip(LINE, THICK + [0.0])], 6)
    for i, r in ((9, 0.040), (15, 0.040), (21, 0.038), (27, 0.034), (33, 0.029), (39, 0.022)):
        d = L[i + 1][:3] - L[i - 1][:3]
        d /= np.linalg.norm(d)
        up = np.array([0, 0, 1.0]) - d * d[2]
        up /= np.linalg.norm(up)
        knobs.append(V.egg(L[i][:3] + up * L[i][3] * 0.97, (0.8 * r, 0.9 * r, 1.05 * r)))
    v.wear("tailridge", V.join(0.01, *knobs), lambda c: c.felt(MOSS), tris=300, rigid="Tail")

    # bowling shirt: boxy, short wide sleeves, an open flat collar with points
    box = V.join(0.03, V.lathe([(0.12, 0.252), (0.2, 0.235), (0.28, 0.204), (0.36, 0.168), (0.43, 0.145), (0.5, 0.128)], 0.9), V.grow(v.parts["leg"], 0.024))
    kw = dict(ease=0.022, hem=0.178, back=0.255, side=0.178, neck=0.525, rib=(0.02, 0.003), body=box)
    form, cuts = V.top(v, sleeves=False, **kw)
    cuts = cuts[:2]
    # the arms stay only where they show: under a sleeve they would come through when it lifts
    skin, on = v.pieces[0], [i for i, b in enumerate(n for n in V.rig.joints() if n != "Root") if "arm" in b.lower()]
    skin.keep = np.where(v.dense[3][:, on].sum(1)[skin.F].mean(1) > 0.3, 0.0005, 0.0075)
    # and they cut no hole into the shirt's side or the sleeves' lining, which show when an arm lifts
    whole, trunk, legs = skin.form, v.parts["trunk"], v.parts["leg"]
    skin.form = lambda P: np.minimum(np.minimum(np.minimum(trunk(P), legs(P)), sk(P)), np.maximum(whole(P), -0.019))
    v.wear("shirt", side(V, V.cloth(form, cuts, thick=0.013)), lambda c: flowers(c, form), tris=1700, legs=0.6, arms=0.25, keep=0.2)
    v.wear("sleeves", set_in(V, v, 0.019, 0.205, (0.026, 0.003)), lambda c: flowers(c, form), tris=1200)
    v.wear("placket", V.pocket(form, 0, 0.336, (0.024, 0.152), 0.008, 0.008), grape, tris=220, legs=0.6)
    v.wear("pocket", V.pocket(form, 0.118, 0.365, (0.043, 0.038), 0.009, 0.014), grape, tris=170, legs=0.6)
    v.wear("collar", V.collar(form.torso, lift=0.02, width=0.062, front=-0.004, neck_z=0.515, r0=0.13, points=0.6, back=0.9, k=0.02), grape, tris=460)
    for z in (0.41, 0.345, 0.28, 0.215):
        v.button((0, z), 0.0165, MILK, holes=2, sides=10)
    v.fine((0, 0.33), 0.15, 1.2)
    v.close.append(((0, 0.72), 0.2, 1.25, True))
    v.paint(scales)
    v.build()
    return v


def scales(c):
    from lowpoly import villager as V
    c.felt(GREEN, near=[((0, 0, 0.53), 0.2, 0.2), ((0, 0, 0.15), 0.12, 0.16)])
    sk = c.v.parts["skull"]
    head = c.z > 0.53
    # cream lower jaw and throat, belly, underside of the tail
    line = 0.6645 + 0.0276 * np.clip(np.abs(c.x) / 0.112, 0, 1.6) ** 2.4
    jaw = V.smooth(0.003, -0.003, c.z - line) * V.smooth(0.0, -0.06, c.y) * V.smooth(0.03, -0.03, np.hypot(c.x / 0.158, (c.z - 0.648) / 0.102) - 1) * head
    c.felt("cream", np.maximum(jaw, c.panel("tummy")), low=0.38, span=0.46)
    c.felt("cream", (c.y > 0.2) * (c.z < 0.4) * V.smooth(-0.35, -0.5, c.N[:, 2]), low=0.5, span=0.4)
    # a few soft scale spots on brow, cheeks and all over the back of the head
    for i, (x, z, back) in enumerate(((0.06, 0.875, 0), (-0.07, 0.868, 0), (0.115, 0.892, 0), (-0.125, 0.885, 0), (0.205, 0.80, 0), (-0.205, 0.80, 0), (0.225, 0.755, 0), (-0.225, 0.755, 0),
                                      (0.1, 0.87, 1), (-0.1, 0.87, 1), (0.16, 0.8, 1), (-0.16, 0.8, 1), (0.095, 0.775, 1), (-0.095, 0.775, 1), (0.185, 0.72, 1), (-0.185, 0.72, 1), (0.105, 0.685, 1), (-0.105, 0.685, 1))):
        s = c.stamp((x, z), 1.0, back=bool(back), form=sk)
        r = (0.0165, 0.0135, 0.015)[i // 2 % 3]
        s.lay("#8FAC7B", s.disc(0, 0, r, 0.8 * r), 0.003, 0.85)
    for s in (1, -1):
        q = np.sqrt((c.x - s * 0.21) ** 2 + ((c.z - 0.70) * 1.3) ** 2)
        c.mix("#F0A998", 0.42 * V.smooth(0.055, 0.0, q) * (c.y < 0))
    # three cream nails on every foot
    R = V.spin((0, 0, 9))
    q = (np.column_stack([np.abs(c.x), c.y, c.z]) - np.array([0.112, 0, 0])) @ R
    for x in (-0.044, 0.0, 0.044):
        d = np.hypot((q[:, 0] - x) / 0.0135, (q[:, 2] - 0.035) / 0.019) - 1
        c.felt("cream", V.smooth(0.12, -0.12, d) * (q[:, 1] < -0.09) * (c.z < 0.1), low=0.5, span=0.4)


NOSE = []


def nostrils(c):
    from lowpoly import villager as V
    c.felt(GREEN, near=[((0, 0, 0.53), 0.2, 0.2)])
    for at in NOSE[-2:]:
        q = (c.P - np.array(at)) / np.array([0.0115, 0.012, 0.0085])
        c.mix("#7A6650", 0.85 * V.smooth(1.3, 0.7, np.sqrt((q * q).sum(1))))


def grape(c):
    c.felt(GRAPE, low=0.3)


def bloom(V, c, at, size, turn, normal):
    s = c.stamp(at, size, turn, normal=normal)
    r, a = np.hypot(s.a, s.b), np.arctan2(s.b, s.a)
    d = r - (0.62 + 0.38 * np.abs(np.cos(2.5 * a)) ** 0.8)
    s.lay("#9680BF", d - 0.10, k=0.6)
    s.lay(MILK, d)
    s.lay("#F4C762", r - 0.27)


def flowers(c, form):
    from lowpoly import villager as V
    c.felt(LAVENDER, low=0.27, near=[((0, 0, 0.56), 0.16, 0.15)])
    a = c.on_arm()
    _, t = c.sleeve_uv(0.07)
    hem = 0.178 + 0.077 * np.clip(c.y / np.hypot(c.x, c.y), 0, 1) ** 2
    c.felt(GRAPE, np.maximum(V.smooth(0.017, 0.015, c.z - hem) * (1 - a), V.smooth(0.182, 0.184, t) * a), low=0.3)
    n = 0
    for j, (z, m) in enumerate(((0.235, 11), (0.293, 11), (0.351, 10), (0.405, 9), (0.455, 7))):
        for i in range(m):
            n += 1
            ang = math.tau * (i + 0.5 * (j % 2) + 0.12 * math.sin(n * 2.4)) / m
            p, nn = hit(V, form.torso, (0, 0, z + 0.007 * math.sin(n * 1.7)), (math.sin(ang), -math.cos(ang), 0))
            if (abs(p[0]) < 0.052 and p[1] < 0) or (p[1] > 0 and p[2] < 0.29) or (abs(p[0]) > 0.165 and 0.28 < p[2] < 0.44):
                continue
            bloom(V, c, p, (0.022, 0.0175, 0.02)[n % 3], n * 47, nn)
    path = np.array(sewn.ARM)
    for side in (1, -1):
        for i, (k, ang) in enumerate(((2.1, 75), (2.1, -75), (2.75, 5), (3.25, 75), (3.25, -70))):
            q = path[int(k)] * (1 - k % 1) + path[int(k) + 1] * (k % 1)
            g = math.radians(ang)
            p, nn = hit(V, c.form, q, (0.45 * math.cos(g), -math.sin(g), 0.9 * math.cos(g)), 0.14)
            m = np.array([side, 1, 1])
            bloom(V, c, p * m, (0.0185, 0.021)[i % 2], i * 50, nn * m)
