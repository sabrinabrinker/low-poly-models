"""Pip, the mouse: studious, polite, now and then a little nervous. The smallest
of the approved walking plushies' siblings: dusty blue-grey, with large egg-shaped
ears, a thin curled tail and round spectacles over the same black button eyes. A
cinnamon cardigan with wooden buttons, patch pockets and sewn-on elbows, over a
cream shirt collar.

Own manner, for later clips: pushes the spectacles up, reads a miniature book on
benches, folds the paws when somebody talks to them.
"""

import math

import numpy as np
from mathutils import Euler, Vector

from lowpoly import plush, sewn

GREY = ["#6F7D92", "#8B99AD", "#A7B4C5", "#C1CBD8", "#DEE4EB"]
PALE = ["#B4B3B4", "#CFCDCB", "#E4E1DC", "#F1EEE9", "#FCFAF6"]
PEACH = ["#CF9A80", "#E3B296", "#F1C7AC", "#F8D9C3", "#FDE9DA"]
CINNAMON = ["#87503A", "#A3684D", "#BC8163", "#D09F84", "#E6C5B1"]
DARK = ["#6D3F2E", "#85523D", "#9C6850", "#B4866F", "#D0AE9B"]
MILK = ["#CDB692", "#E6D4B6", "#F6EAD3", "#FCF5E7", "#FFFCF6"]
WOOD = "#D9B07C"
MUZZLE, MIDDLE = plush.toward(0, -0.93, -0.31), (0, 0.012, 0.745)


def skull():
    def crown(d, q):
        return (q.x * (1 - 0.04 * max(0.0, d.z) ** 1.3), q.y * (0.97 if d.y < 0 else 1.0), q.z * (0.95 if d.z < 0 else 1.0))

    return plush.former(MIDDLE, (0.258, 0.232, 0.236), MUZZLE, shape=crown, bumps=[
        (MUZZLE, (25, 20), (0, -0.058, 0.0), 2.0), (plush.toward(0, -0.95, -0.25), (13, 12), (0, -0.040, 0.002), 1.8),
        (plush.toward(0.86, -0.38, -0.42), (32, 28), 0.034, 2), (plush.toward(-0.86, -0.38, -0.42), (32, 28), 0.034, 2),
        (plush.toward(0, -0.78, -0.63), (24, 13), (0, -0.028, 0.002), 2)])


def lip(k):
    return lambda a: k * (19 - 1.5 * abs(math.sin(math.radians(a))) ** 2)


RINGS = (0, lip(0.38), lip(0.75), lip(1.0), lip(1.28), 41, 56, 72, 88, 104, 120, 138, 158, 180)


EAR_AT, EAR_TURN, EAR_LONG = (0.196, 0.022, 0.842), (-8, 58, 16), 0.27


def egged(t):
    """An egg's outline: widest above the middle, narrow at the root."""
    return 0.13 * (math.sqrt(max(0.02, 1 - ((t - 0.56) / 0.44) ** 2)) if t > 0.56 else 1 - 0.6 * ((0.56 - t) / 0.56) ** 1.7)


def ear(net, s, hole, form):
    """A large soft egg, set low at the side, its lower edge folded in at the root."""
    turn = Euler([math.radians(a) for a in EAR_TURN], "XYZ").to_matrix()

    def fold(q):
        k = 1 - plush.smoothstep(0.05, 0.6, q.z / EAR_LONG)
        return Vector((q.x - 0.25 * k * max(0.0, q.x), q.y - 0.55 * k * max(0.0, q.x), q.z))
    place = sewn.blade(EAR_AT, turn, EAR_LONG, egged, lambda t: 0.048 * (egged(t) / 0.13) ** 0.6 * (1 - 0.2 * t), dish=0.15, fill=(0.75, 0.97), root=0.16, bend=fold,
                       inner=lambda t: 0.74 - 0.2 * plush.smoothstep(0.35, 0.1, t) - 0.36 * plush.smoothstep(0.6, 0.93, t))
    sewn.leaf(net, s, hole, form, place, (0.1, 0.27, 0.46, 0.64, 0.8, 0.91, 0.975), MIDDLE, lining=(2, 6))


def tail(net, hole):
    """Thin, in one long curl that shows beside the body."""
    path = [(0, 0.196, 0.262), (0.0, 0.232, 0.246), (0.012, 0.275, 0.222), (0.05, 0.318, 0.2), (0.115, 0.35, 0.19), (0.19, 0.365, 0.2), (0.265, 0.362, 0.236), (0.32, 0.348, 0.295), (0.342, 0.328, 0.365), (0.325, 0.308, 0.428),
            (0.275, 0.294, 0.455), (0.23, 0.286, 0.432), (0.224, 0.28, 0.39), (0.248, 0.276, 0.368), (0.258, 0.274, 0.366)]
    sewn.brush(net, hole, path, [0.052, 0.036, 0.027, 0.024, 0.023, 0.022, 0.021, 0.021, 0.02, 0.02, 0.019, 0.019, 0.018, 0.014])


# polite, a little tight
LIPS = [(0.034, 0.6735), (0.029, 0.6665), (0.021, 0.6625), (0.012, 0.6625), (0.005, 0.666), (0.0, 0.670)]


def spectacles(p, x, z, R=0.056, r=0.0068, off=0.011):
    """Two round wire frames that follow the face, a bridge and the temples."""
    from mathutils.bvhtree import BVHTree

    tree = BVHTree.FromBMesh(p.bm)
    ends = {}

    def wire():
        p.smooth()
        plush.felt(p, "caramel", low=0.42, span=0.0)
        p.bind("Head")

    def beside(s, y, up):  # just off the side of the head
        hit = tree.ray_cast(Vector((s * 2, y, z + up)), Vector((-s, 0, 0)))[0]
        return hit + Vector((s * 0.006, 0, 0))
    for s in (-1, 1):
        c, n = plush.surface(p, s * x, z)
        n = (n + Vector((0, -0.3, 0))).normalized()
        a = Vector((0, 0, 1)).cross(-n).normalized()
        a = a if a.x > 0 else -a
        b = a.cross(n) if a.cross(n).z > 0 else n.cross(a)
        T = np.arange(24) * math.tau / 24
        spot = [c + (a * math.cos(t) + b * math.sin(t)) * R for t in T]
        high = np.array([0.3 - (tree.ray_cast(q + n * 0.3, -n)[3] or 0.3) for q in spot])
        fit = np.stack([np.ones(24), np.cos(T), np.sin(T), np.cos(2 * T), np.sin(2 * T)], 1)
        soft = fit @ np.linalg.lstsq(fit, high, rcond=None)[0]
        soft += max(0.0, float((high - soft).max())) + off
        rows = []
        for i in list(range(24)) + [0]:
            out = a * math.cos(T[i]) + b * math.sin(T[i])
            q = spot[i] + n * float(soft[i])
            rows.append([tuple(q + (out * math.cos(u) + n * math.sin(u)) * r) for u in (math.tau * k / 6 for k in range(6))])
        p.loft(rows, color="cocoa")
        wire()
        at = lambda i: spot[i] + n * float(soft[i])
        ends[s] = (at(12), at(0)) if s > 0 else (at(0), at(12))  # towards the nose, towards the ear
    l, m = ends[-1][0], ends[1][0]
    top = tree.ray_cast(Vector((0, -2, (l.z + m.z) / 2 + 0.012)), Vector((0, 1, 0)))[0]
    mid = Vector((0, min(top.y - 0.012, (l.y + m.y) / 2 - 0.004), top.z))
    wires = [[l, l.lerp(mid, 0.5) + Vector((0, 0, 0.003)), mid, m.lerp(mid, 0.5) + Vector((0, 0, 0.003)), m]]
    for s in (-1, 1):
        e = ends[s][1]
        wires.append([e] + [beside(s, e.y + d, 0.004 + 0.1 * d) for d in (0.035, 0.075, 0.115, 0.15)])
    for w in wires:
        p.loft(plush._thread(w, [r * 0.9] * len(w), sides=6), color="cocoa")
        wire()


def build(V):
    def face(p):
        V.felt_nose(p, 0.72, (0.031, 0.025, 0.024), wide=0.18, ramp="rose")
        V.smile(p, LIPS, top=0.70, r=0.0047)
        V.button_eyes(p, 0.122, 0.762)
        spectacles(p, 0.122, 0.762)
    v = V.Villager("Pip", height=2.48, ao=0.2, joints={"Ear": (0.21, 0.02, 0.86), "Tail": (0, 0.17, 0.262)}, gait={"cycle": 28, "stride": 0.075, "ear": 4.0, "tail": 6.0})
    v.plush(skull(), RINGS, ear, tail, face, tris=4300, middle=MIDDLE, build={"chest": 0.9, "hips": 0.9, "belly": 0.9, "arm": 0.9, "leg": 0.92, "foot": 0.92})
    under, cuts = V.top(v, ease=0.008, sleeves=False, hem=0.36, neck=0.525, rib=None)
    v.wear("shirt", V.cloth(under, cuts[:2], thick=0.006), lambda c: c.felt(MILK, low=0.35), tris=420, arms=0)
    form, cuts = V.top(v, ease=0.022, sleeve=0.018, blouse=0.004, hem=0.192, back=0.206, neck=0.53, dip=0.105, cuff=0.268, rib=(0.03, -0.002), cuffs=(0.032, -0.005), k=0.03, body=V.grow(v.parts["leg"], 0.026))
    v.wear("cardigan", V.cloth(form, cuts, thick=0.012), knitted, tris=2350, legs=0.6)
    v.wear("placket", V.pocket(form, 0, 0.306, (0.021, 0.111), 0.008, 0.012), lambda c: (c.felt(DARK, low=0.27), c.tone(0.0)), tris=220, legs=0.6, arms=0)
    for s in (1, -1):
        v.wear("pocket", V.pocket(form, s * 0.108, 0.278, (0.040, 0.034), 0.009, 0.014), pocketed, tris=170, legs=0.6, arms=0)
    v.wear("collar", V.collar(under.torso, lift=0.03, width=0.068, front=0.002, neck_z=0.52, r0=0.122, points=0.3, k=0.02), lambda c: c.felt(MILK, low=0.35), tris=420, arms=0)
    for z in (0.392, 0.335, 0.278, 0.222):
        v.button((0, z), 0.0155, WOOD, holes=2)
    v.fine((0, 0.33), 0.13, 1.15)
    v.close.append(((0, 0.7), 0.15, 1.2, True))
    v.paint(fur)
    v.build()
    return v


def lining(c, at, turn, long, half):
    """0..1 on the front of the ears, inside |x| < half(share of the length)."""
    from lowpoly import villager as V
    R, side = V.spin(turn), np.sign(c.x)[:, None] * np.array([1, 0, 0]) + np.array([0, 1, 1])
    q, n = (c.P * side - np.array(at)) @ R, (c.N * side) @ R
    return V.smooth(0.004, -0.004, np.abs(q[:, 0]) - half(q[:, 2] / long)) * V.smooth(0.35, 0.1, n[:, 1]) * V.smooth(0.0, 0.012, c.v.parts["skull"](c.P)) * (np.abs(q[:, 1]) < 0.08)


def fur(c):
    from lowpoly import villager as V
    c.felt(GREY, near=[((0, 0, 0.53), 0.2, 0.2), ((0, 0, 0.15), 0.12, 0.16)])
    c.felt(PALE, c.panel("muzzle"), low=0.38, span=0.46)
    c.felt(PEACH, lining(c, EAR_AT, EAR_TURN, EAR_LONG, lambda t: 0.091 * np.sqrt(np.maximum(0, 1 - ((t - 0.56) / 0.37) ** 2)) * (0.8 + 0.35 * t) - 0.02 * (np.abs(t - 0.56) > 0.37)), low=0.4, span=0.25)
    c.felt(PEACH, c.panel("tail") * V.smooth(0.215, 0.245, c.y + np.abs(c.x)), low=0.33, span=0.4)
    c.felt(PEACH, c.panel("soleL", "soleR"), low=0.5, span=0.2)
    for s in (1, -1):
        q = np.sqrt((c.x - s * 0.175) ** 2 + ((c.z - 0.678) * 1.3) ** 2)
        c.mix("#E9AFA0", 0.42 * V.smooth(0.055, 0.0, q) * (c.y < 0))


def knitted(c):
    from lowpoly import villager as V
    c.felt(CINNAMON, low=0.27, near=[((0, 0, 0.56), 0.16, 0.15)])
    a = c.on_arm()
    u, w = c.torso_uv(r=0.2)
    s, t = c.sleeve_uv(0.07)
    hem = c.z - 0.192 - 0.014 * np.clip(c.y / np.hypot(c.x, c.y), 0, 1) ** 2
    band = np.maximum(V.smooth(0.033, 0.030, hem) * (1 - a), V.smooth(0.234, 0.237, t) * a)
    c.tone((V.ribs(u, 0.0314 * 1.25, 0.07) * (1 - a) + V.ribs(s, 0.0366, 0.07) * a) * (1 - band))  # broad soft ribs
    c.felt(DARK, band, low=0.27)
    neck = 0.53 - 0.105 * np.maximum(0, 1 - np.abs(c.x) / 0.075) * V.smooth(0.02, -0.04, c.y) - c.z
    c.felt(DARK, V.smooth(0.022, 0.019, neck) * (1 - a), low=0.27)
    # elbows: a clean oval of darker cloth on the back of the sleeve
    along, turn, off = c.along_arm()
    q = np.hypot((along - 0.165) / 0.042, off * np.cos(turn) / 0.034)
    c.felt(DARK, a * V.smooth(1.04, 0.98, q) * (c.y > 0.0), low=0.3)


def pocketed(c):
    from lowpoly import villager as V
    c.felt(CINNAMON, low=0.3)
    c.felt(DARK, V.smooth(0.296, 0.299, c.z), low=0.27)
