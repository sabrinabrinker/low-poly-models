"""Meringue, the sheep: shy, artistic, soft-spoken. A sibling of the approved
walking plushies with a cream face in a cloud of lavender wool, every clump
modelled; drooping ears, two small round curled horns, woolly wrists and ankles.
A dusty pink dress with puffed sleeves, a scalloped collar, a frilled hem and
embroidered stars.

Own manner, for later clips: draws in a tiny sketchbook, hides half her face
behind it, sways a little when she thinks nobody is looking.
"""

import math

import numpy as np
from mathutils import Euler, Vector

from lowpoly import plush, sewn

WOOL = ["#83769C", "#A093B8", "#BDB1D0", "#D3CAE1", "#EAE4F1"]
FACE = ["#C9AE8E", "#E0CAAC", "#F1E1C9", "#FAF0E0", "#FFFBF4"]
PINK = ["#A8656F", "#C2838B", "#D9A0A6", "#E9BDC1", "#F7DEDF"]
HORN = ["#A98055", "#C49D70", "#DAB78B", "#EACFAA", "#F7E6CE"]
HOOF = ["#6B5468", "#836B80", "#9C859A", "#B7A3B4", "#D3C5D0"]
MILK = ["#CDB692", "#E6D4B6", "#F6EAD3", "#FCF5E7", "#FFFCF6"]
STAR = "#FBE3A6"
MUZZLE, MIDDLE = plush.toward(0, -0.93, -0.31), (0, 0.012, 0.745)
STARS = [(0.0, 0.225, 0.030, 6), (0.115, 0.252, 0.022, -10), (-0.118, 0.262, 0.024, 14), (0.078, 0.187, 0.017, 20), (-0.085, 0.192, 0.019, -8), (0.195, 0.2, 0.02, 10), (-0.2, 0.2, 0.017, 0), (0.045, 0.315, 0.017, 12), (-0.06, 0.335, 0.015, -14)]


def skull():
    def crown(d, q):
        return (q.x * (1 - 0.06 * max(0.0, d.z) ** 1.3), q.y * (0.97 if d.y < 0 else 0.96), q.z * (0.95 if d.z < 0 else 0.94))

    return plush.former(MIDDLE, (0.258, 0.23, 0.238), MUZZLE, shape=crown, bumps=[
        (MUZZLE, (23, 20), (0, -0.066, -0.004), 2.2),
        (plush.toward(0.86, -0.36, -0.42), (34, 30), 0.026, 2), (plush.toward(-0.86, -0.36, -0.42), (34, 30), 0.026, 2),
        (plush.toward(0, -0.78, -0.63), (24, 13), (0, -0.026, 0.002), 2)])


def lip(k):
    return lambda a: k * (21 - 1.5 * abs(math.sin(math.radians(a))) ** 2)


RINGS = (0, lip(0.38), lip(0.75), lip(1.0), lip(1.24), 41, 56, 72, 88, 104, 120, 138, 158, 180)


def ear(net, s, hole, form):
    """A soft leaf that hangs out sideways from under the wool."""
    def soft(t):
        return math.sqrt(max(0.03, 1 - (max(0.0, t - 0.45) / 0.555) ** 2))

    def width(t):
        return 0.066 * (0.66 + 0.34 * plush.smoothstep(0.0, 0.45, t)) * soft(t)

    def thick(t):
        return 0.044 * (1 - 0.2 * t) * soft(t) ** 0.8

    turn = Euler([math.radians(a) for a in (6, 104, 0)], "XYZ").to_matrix()
    place = sewn.blade((0.215, 0.0, 0.782), turn, 0.205, width, thick, dish=0.35, fill=(0.6, 0.9), root=0.3, bend=lambda q: Vector((q.x + 0.6 * q.z**2, q.y, q.z)),
                       inner=lambda t: 0.66 - 0.25 * plush.smoothstep(0.4, 0.15, t) - 0.3 * plush.smoothstep(0.55, 0.9, t))
    sewn.leaf(net, s, hole, form, place, (0.1, 0.28, 0.48, 0.66, 0.82, 0.925, 0.985), MIDDLE, lining=(2, 5))


def tail(net, hole):
    """A round woolly bob."""
    sewn.brush(net, hole, [(0, 0.19, 0.268), (0, 0.215, 0.268), (0, 0.25, 0.27), (0, 0.282, 0.272), (0, 0.296, 0.273)], [0.056, 0.072, 0.072, 0.045])


# small and a little uncertain
LIPS = [(0.036, 0.6765), (0.031, 0.6685), (0.022, 0.6635), (0.012, 0.6635), (0.005, 0.667), (0.0, 0.671)]


def clumps():
    """(middle, radius) of every clump of the head's wool."""
    point, _ = skull()
    out, n = [], 46
    look = Vector(plush.toward(0, -0.95, -0.17)).normalized()
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        a = i * 2.39996 + 0.4
        d = Vector((math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a), z))
        far = math.degrees(look.angle(d))
        if far < 57 or d.z < -0.62 or (d.z < -0.05 and d.y < -0.25):
            continue
        q = point(d)
        c = Vector(MIDDLE)
        r = 0.074 + 0.009 * math.sin(i * 1.7)
        out.append((tuple(c + (q - c) * 1.0), r))
    # the fringe, set by hand: an even row of curls over the brow
    for x, z, r in ((0.0, 0.915, 0.058), (0.092, 0.898, 0.054), (-0.092, 0.898, 0.054), (0.168, 0.85, 0.05), (-0.168, 0.85, 0.05)):
        d = Vector((x, -0.22, z - MIDDLE[2])).normalized()
        q = point(d)
        out.append((tuple(Vector(MIDDLE) + (q - Vector(MIDDLE)) * 0.97), r))
    for x, y, z, r in ((0.24, -0.13, 0.785, 0.05), (0.25, -0.115, 0.715, 0.052), (0.225, -0.095, 0.645, 0.052)):  # and down beside the cheeks
        for s in (1, -1):
            q = point(Vector((s * x, y, z - MIDDLE[2])).normalized())
            out.append((tuple(Vector(MIDDLE) + (q - Vector(MIDDLE)) * 0.97), r))
    return out


CLUMPS = clumps()
HORN_LINE = [(0.155, -0.075, 0.94), (0.205, -0.095, 0.975), (0.258, -0.11, 0.962), (0.279, -0.125, 0.913), (0.254, -0.142, 0.88), (0.223, -0.148, 0.898), (0.228, -0.148, 0.92)]
HORN_R = [0.038, 0.038, 0.035, 0.031, 0.027, 0.022, 0.017]


def build(V):
    def face(p):
        V.felt_nose(p, 0.714, (0.031, 0.022, 0.021), wide=0.25, ramp="rose")
        V.smile(p, LIPS, top=0.697, r=0.0047)
        V.button_eyes(p, 0.124, 0.752)
    v = V.Villager("Meringue", height=2.6, ao=0.2, joints={"Ear": (0.2, 0.0, 0.79), "Tail": (0, 0.17, 0.268)}, gait={"ear": 4.0, "twist": 3.5})
    v.plush(skull(), RINGS, ear, tail, face, tris=3000, middle=MIDDLE, ear_at=0, build={"chest": 0.92, "hips": 0.94, "belly": 0.94, "arm": 0.9, "leg": 0.93, "foot": 0.95})
    look = np.array(plush.toward(0, -0.95, -0.17).normalized(), np.float32)

    def base(P):  # wool also between the clumps
        q = P - np.array(MIDDLE, np.float32)
        r = np.sqrt((q * q).sum(1)) + 1e-6
        return V.smax(V.smax(v.parts["skull"](P) - 0.02, ((q @ look) / r - 0.34 - 0.24 * V.smooth(0.1, 0.35, q[:, 2] / r)) * 0.2, 0.01), (-0.6 - q[:, 2] / r) * 0.2, 0.01)
    wool = V.join(0.006, base, *[V.egg(c, (r, r, r)) for c, r in CLUMPS])

    def shy(f, reach=-1.0):  # near the face the skin stays whole beneath the wool
        def g(P):
            d, q = f(P), P - np.array(MIDDLE, np.float32)
            return np.where((q @ look) / (np.sqrt((q * q).sum(1)) + 1e-6) > reach, np.maximum(d, -0.007), d)
        return g
    v.wear("wool", shy(wool, 0.1), woolly, tris=2300, rigid="Head", step=0.0062)
    horn = V.tube(HORN_LINE, HORN_R, 5)
    v.wear("horns", V.both(horn), horny, tris=560, rigid="Head")

    # woolly rings at wrist and ankle
    def ring(at, axis, R, r, n):
        ax = Vector(axis).normalized()
        a = ax.cross(Vector((0, 1, 0))).normalized()
        b = ax.cross(a)
        return [V.egg(tuple(Vector(at) + (a * math.cos(math.tau * i / n) + b * math.sin(math.tau * i / n)) * R), (r, r, r * 0.95)) for i in range(n)]
    v.wear("wrists", shy(V.both(V.join(0.012, *ring((0.29, -0.012, 0.35), (0.5, -0.25, -0.8), 0.045, 0.035, 8)))), lambda c: c.felt(WOOL, low=0.33), tris=420)
    v.wear("ankles", shy(V.both(V.join(0.012, *ring((0.108, -0.002, 0.112), (0, 0, 1), 0.066, 0.036, 9)))), lambda c: c.felt(WOOL, low=0.3), tris=460)

    hem = 0.128
    form, cuts = V.top(v, ease=0.016, sleeve=0.02, blouse=0.014, hem=hem, neck=0.525, cuff=0.18, rib=None, cuffs=(0.02, -0.008), k=0.03,
                       body=V.skirt(v, waist=0.318, hem=hem, flare=0.262, deep=0.92, folds=7, depth=0.007, ease=0.014))
    v.wear("dress", V.cloth(V.ruffle(form, V.plane(hem), 0.026, 0.006, 14), cuts, thick=0.012), dress, tris=2500, legs=0.45)
    v.wear("collar", V.collar(form.torso, lift=0.022, width=0.082, front=0.001, neck_z=0.515, r0=0.122, scallops=12, bite=0.017, k=0.03), lambda c: c.felt(MILK, low=0.35), tris=620, arms=0)
    v.button((0, 0.452), 0.0145, "#FBE3A6", holes=2)
    v.fine((0, 0.24), 0.16, 1.15)
    v.close.append(((0, 0.7), 0.14, 1.2, True))
    v.paint(fur)
    v.build()
    return v


def fur(c):
    from lowpoly import villager as V
    c.felt(WOOL, near=[((0, 0, 0.53), 0.2, 0.15), ((0, 0, 0.15), 0.12, 0.16)])
    c.felt(FACE, V.smooth(0.535, 0.555, c.z), near=[((0, 0, 0.53), 0.2, 0.2)], low=0.3)
    c.felt("rose", c.panel("earliningL", "earliningR", edge=0.006), low=0.42, span=0.25)
    a, _, off = c.along_arm()
    c.felt(FACE, V.smooth(0.252, 0.262, a) * (off < 0.1) * (c.z < 0.42), low=0.3)
    c.felt(HOOF, V.smooth(0.075, 0.06, c.z), low=0.35)
    for s in (1, -1):
        q = np.sqrt((c.x - s * 0.168) ** 2 + ((c.z - 0.688) * 1.3) ** 2)
        c.mix("#EFA3A6", 0.5 * V.smooth(0.058, 0.0, q) * (c.y < 0) * (c.z > 0.56))


def woolly(c):
    from lowpoly import villager as V
    C, R = np.array([k[0] for k in CLUMPS]), np.array([k[1] for k in CLUMPS])
    c.felt(WOOL, low=0.33)
    d = np.sqrt(((c.P[:, None] - C[None]) ** 2).sum(2)) - R
    o = np.sort(d, 1)
    c.tone(-0.13 * V.smooth(0.016, 0.0, o[:, 1] - o[:, 0]))  # deeper between the clumps


def horny(c):
    from lowpoly import villager as V
    c.felt(HORN, low=0.3)
    p, run = V.curve(HORN_LINE, 4), 0.0
    q = np.column_stack([np.abs(c.x), c.y, c.z])
    best, s = np.full(len(q), 9.0), np.zeros(len(q))
    for a, b in zip(p, p[1:]):
        d = b - a
        L = math.sqrt(d @ d)
        t = np.clip((q - a) @ d / (L * L), 0, 1)
        r = np.sqrt(((q - a - t[:, None] * d) ** 2).sum(1))
        take = r < best
        best[take], s[take] = r[take], run + t[take] * L
        run += L
    c.tone(-0.10 * V.smooth(0.006, 0.003, np.abs((s / 0.042) % 1.0 - 0.5) * 0.042))


def dress(c):
    from lowpoly import villager as V
    c.felt(PINK, low=0.3, near=[((0, 0, 0.56), 0.16, 0.15)])
    a = c.on_arm()
    u, w = c.sleeve_uv(0.07)
    c.tone(a * V.ribs(u, 0.036, 0.05) * V.smooth(0.08, 0.13, w))
    c.mix("#F9E9E2", 0.85 * V.smooth(0.0045, 0.003, np.abs(c.z - 0.158)) * (1 - a))  # a sewn ribbon above the frill
    for back in (False, True):
        for x, z, r, t in STARS:
            V.star(c, (-x if back else x, z), r, STAR, turn=t, fat=0.56, back=back, form=c.form)
