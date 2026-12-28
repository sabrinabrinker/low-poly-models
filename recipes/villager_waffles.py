"""Waffles, the duck: friendly, clumsy, always hungry. A sibling of the approved
walking plushies: their round head and body in golden yellow, with a short soft
bill that carries the smile, a fluffy rounded tuft, flat little wings with soft feathers, a
cocked tail and big webbed feet. An open cocoa checked waistcoat that does not
quite close over the cream belly; a spotted neckerchief that always sits askew.

Own manner, for later clips: waddles and nearly trips, tilts the head at the
smell of food, pats the belly.
"""

import math

import numpy as np
from mathutils import Vector

from lowpoly import plush, rig, sewn

GOLD = ["#C98F33", "#E2AE4C", "#F2C866", "#F9DB8E", "#FFEDBD"]
DEEP = ["#B9762A", "#D29440", "#E6B058", "#F0C67C", "#F9DDA6"]
ORANGE = ["#C2662F", "#DA8145", "#EC9A5E", "#F5B585", "#FCD3B1"]
COCOA = ["#5E4032", "#7A5644", "#946D58", "#AE8A74", "#C9AC99"]
BERRY = ["#A9484A", "#C4615F", "#D97C76", "#E79D95", "#F3C2BA"]
CARAMEL, DARK, MILK = "#C99D74", "#6B4A3A", "#FFF4DE"
MIDDLE, POLE = (0, 0.012, 0.75), plush.toward(0, -0.95, -0.2)


def skull():
    def crown(d, q):
        return (q.x * (1 - 0.08 * max(0.0, d.z) ** 1.3), q.y * (0.96 if d.y < 0 else 1.0), q.z * (0.94 if d.z < 0 else 1.0))

    return plush.former(MIDDLE, (0.27, 0.236, 0.24), POLE, shape=crown, bumps=[
        (plush.toward(0.86, -0.36, -0.42), (34, 30), 0.028, 2), (plush.toward(-0.86, -0.36, -0.42), (34, 30), 0.028, 2),
        (plush.toward(0, -0.8, 0.6), (46, 26), 0.014, 2)])


RINGS = (0, 8, 16, 23, 31, 41, 56, 72, 88, 104, 120, 138, 158, 180)


def no_ear(net, s, hole, form):
    """A duck shows none: close the head."""
    mid = sum((net.at[i] for i in hole), Vector()) / len(hole)
    net.fan("head", hole, net.add(form.find_nearest(mid)[0], {"Head": 1.0}))


def tail(net, hole):
    """A plump tail, cocked up to a round tip."""
    sewn.brush(net, hole, [(0, 0.196, 0.275), (0, 0.238, 0.3), (0, 0.27, 0.333), (0, 0.286, 0.37), (0, 0.29, 0.396), (0, 0.291, 0.408)], [0.064, 0.068, 0.056, 0.038, 0.022], tip=3)


def mouth(p):
    """One soft line round the bill's rim, low at the tip, up at the corners."""
    from mathutils.bvhtree import BVHTree

    p.bm.normal_update()
    tree, c = BVHTree.FromBMesh(p.bm), plush.surface(p, 0, 0.71)[0]
    pts = []
    for i in range(15):
        u = 2 * i / 14 - 1
        a, z = math.radians(80 * u), 0.7105 + 0.013 * abs(u) ** 2.6
        d = Vector((math.sin(a), -math.cos(a), 0))
        o = Vector((0, c.y + 0.03, z))
        hit = tree.ray_cast(o + d * 0.6, -d)[0]
        pts.append(hit + d * 0.0006)
    p.loft(plush._thread(pts, [0.0022] + [0.0042] * 13 + [0.0022], sides=5), color="cocoa")
    p.smooth()
    plush.felt(p, "cocoa", low=0.12, span=0.1)
    p.bind("Head")


BLADE = [(0.17, 0.005, 0.422), (0.222, 0.004, 0.405), (0.27, -0.004, 0.368), (0.312, -0.02, 0.312), (0.338, -0.03, 0.258), (0.35, -0.034, 0.226)]
BLADE_R = [0.045, 0.061, 0.064, 0.055, 0.041, 0.03]


def flat_arms(V, net):
    """The sewn arms pressed flat and slimmer to the end: what a wing hides."""
    P = np.array([tuple(c) for c in net.at])
    axis = np.array(sewn.ARM)
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(axis, axis=0), axis=1))])
    s, _, _ = V.along_arm(P.astype(np.float32), sewn.ARM)
    for i, w in enumerate(net.w):
        k = sum(x for b, x in w.items() if "arm" in b.lower())
        if k < 0.1:
            continue
        side = 1 if P[i, 0] > 0 else -1
        q = P[i] * (side, 1, 1)
        c = np.array([np.interp(s[i], run, axis[:, j]) for j in range(3)])
        t = float(V.smooth(0.09, 0.2, s[i])) * min(1.0, 1.6 * k)
        q[1] = c[1] + np.clip(q[1] - c[1], -0.09 + 0.045 * t, 0.09 - 0.045 * t)  # no thumb
        q = c + (q - c) * np.array([1, 1 - 0.66 * t, 1]) * (1 - 0.5 * t * float(V.smooth(0.17, 0.3, s[i])))
        net.at[i].x, net.at[i].y, net.at[i].z = q * (side, 1, 1)
    return net


def build(V):
    def face(p):
        c, _ = plush.surface(p, 0, 0.71)
        # the bill is the mouth: one broad soft spoon, turned up a little at its tip
        plush.puff(p, c + Vector((0, 0.012, 0.002)), (0.106, 0.112, 0.045), sides=22, rings=(0, 18, 36, 54, 72, 88, 108), tilt=(-4, 0, 0),
                   shape=lambda d, q: (q.x * (0.88 + 0.14 * max(0.0, -d.y)), q.y, q.z * (0.86 + 0.22 * max(0.0, d.z) * (1 + d.y)) + 0.014 * max(0.0, -d.y) ** 3))
        plush.felt(p, "apricot", low=0.27, span=0.42)
        p.bind("Head")
        mouth(p)
        for s in (-1, 1):
            plush.dot(p, s * 0.028, 0.744, 0.0052, "cocoa", lift=0.1)
            plush.felt(p, "rust", low=0.15, span=0.2)
            p.bind("Head")
        V.button_eyes(p, 0.128, 0.77)
    v = V.Villager("Waffles", height=2.56, ao=0.2, joints={"Tail": (0, 0.17, 0.27)}, gait={"twist": 7.0, "lean": 7.5, "sway": 0.034, "tail": 10.0})
    sewn_biped, sewn_forms = V.sewn.biped, V.sewn_forms
    slim = V.both(V.tube(BLADE, [r - 0.012 for r in BLADE_R], 3, flat=0.5))
    V.sewn_forms = lambda *a, **k: {**sewn_forms(*a, **k), "arm": slim}  # so that nothing of the wing counts as hidden
    V.sewn.biped = lambda *a, **k: flat_arms(V, sewn_biped(*a, **k))
    try:
        v.plush(skull(), RINGS, no_ear, tail, face, tris=3600, middle=MIDDLE, patch=(0.14, 0.135, 0.32), build={"chest": 0.96, "hips": 1.04, "belly": 1.06, "arm": 0.92, "leg": 0.9, "foot": 0.95})
    finally:
        V.sewn.biped, V.sewn_forms = sewn_biped, sewn_forms

    tuft = V.join(0.012,  # three soft tufts swept back
                  V.tube([(0, -0.03, 0.972), (0, 0.004, 1.01), (0, 0.06, 1.036), (0, 0.118, 1.034), (0, 0.152, 1.018)], [0.03, 0.037, 0.035, 0.027, 0.017], 4),
                  V.both(V.tube([(0.026, -0.004, 0.962), (0.042, 0.022, 0.99), (0.058, 0.066, 1.002), (0.068, 0.108, 0.99)], [0.026, 0.032, 0.028, 0.017], 4)))
    v.wear("tuft", tuft, lambda c: c.felt(GOLD, low=0.4), tris=360, rigid="Head")

    # little wings: flat, tapering, with three soft feathers along the back edge
    blade = V.tube(BLADE, BLADE_R, 3, flat=0.56)
    wing = V.both(V.join(0.012, blade, V.egg((0.309, -0.026, 0.247), (0.026, 0.021, 0.05), (0, -14, 0)), V.egg((0.274, -0.018, 0.276), (0.026, 0.021, 0.05), (0, -8, 0)), V.egg((0.245, -0.01, 0.312), (0.024, 0.02, 0.044), (0, -2, 0))))
    wing.split = lambda P: np.ones(len(P))  # moves with the arm alone, also where a feather lies near the body
    v.wear("feathers", wing, wingtip, tris=820)

    # webbed feet: three round toes over the plushie's paw
    R = V.spin((0, 0, rig.TURN))

    def web(P):
        q = (np.column_stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]]) - np.array([0.112, 0, 0], np.float32)) @ R
        x = np.column_stack([np.abs(q[:, 0]), q[:, 1], q[:, 2]])
        d = V.join(0.035, V.egg((0, -0.03, 0.04), (0.088, 0.12, 0.05)), V.egg((0, -0.145, 0.03), (0.036, 0.062, 0.034)), V.egg((0.062, -0.122, 0.03), (0.036, 0.062, 0.034), (0, 0, 20)))(x)
        return V.smax(d, -P[:, 2], 0.01)
    v.wear("feet", web, lambda c: c.felt(ORANGE, low=0.3), tris=700)

    # the waistcoat: open in front, longer at the sides
    form, cuts = V.top(v, ease=0.024, sleeves=False, hem=0.212, back=0.222, neck=0.525, rib=(0.014, 0.003), body=V.grow(v.parts["leg"], 0.026))
    cuts[-1] = armhole
    cuts.append(lambda P: np.minimum(front(P[:, 2]) - np.abs(P[:, 0]), -P[:, 1] - 0.02) * 0.9)
    v.wear("vest", V.cloth(form, cuts, thick=0.014, deep=0.05), check, tris=1900, legs=0.6, arms=0)
    for s in (1, -1):
        v.wear("pocket", V.pocket(form, s * 0.128, 0.292, (0.034, 0.025), 0.008, 0.012), lambda c: c.felt(COCOA, low=0.2), tris=130, legs=0.6, arms=0)
    for z in (0.395, 0.335):
        v.button((front(z) + 0.022, z), 0.0155, "#F0CB7C", holes=2)

    def fall(P):  # the three-cornered end, askew
        a = 0.15 * (np.arctan2(P[:, 0], -P[:, 1]) - 0.45)
        edge = V.smax((np.abs(a) - (P[:, 2] - 0.392) * 0.95) * 0.72, P[:, 2] - 0.52, 0.012)
        return V.smax(V.smax(form(P) - 0.02, -(form(P) - 0.004), 0.004), edge, 0.01)
    v.wear("scarf", V.join(0.014, V.roll(0.52, 0.142, 0.031, 0.94, tilt=0.07, tall=0.95), fall), spots, tris=900, legs=0, arms=0)
    v.fine((0, 0.36), 0.14, 1.2)
    v.close.append(((0, 0.7), 0.15, 1.2, True))
    v.paint(feathers)
    v.build()
    return v


def front(z):
    """Half the gap between the waistcoat's fronts."""
    return 0.052 + 0.30 * np.maximum(0.345 - z, 0) + 0.25 * np.maximum(z - 0.42, 0)


def armhole(P):
    return np.minimum(np.abs(P[:, 0]) - 0.1, 0.088 - np.hypot(P[:, 1], P[:, 2] - 0.425))


def feathers(c):
    from lowpoly import villager as V
    c.felt(GOLD, near=[((0, 0, 0.53), 0.2, 0.2), ((0, 0, 0.15), 0.12, 0.16)])
    c.felt("cream", c.panel("tummy"), low=0.35, span=0.46)
    c.felt(DEEP, c.panel("tailtip", edge=0.012))
    c.felt(ORANGE, V.smooth(0.112, 0.098, c.z), low=0.3)
    for px, pz in [(0, 0.90), (0.09, 0.86), (-0.09, 0.86), (0, 0.815), (0.1, 0.765), (-0.1, 0.765), (0, 0.715)]:  # a few feathers on the nape
        s = c.stamp((px, pz), 0.026, back=True, form=c.v.parts["skull"])
        s.lay("#DDA544", s.line([(-0.9, 0.35), (0, -0.5), (0.9, 0.35)], [0.08, 0.17, 0.08]), k=0.7)
    for s in (1, -1):
        q = np.sqrt((c.x - s * 0.185) ** 2 + ((c.z - 0.70) * 1.25) ** 2)
        c.mix("#F2A065", 0.45 * V.smooth(0.06, 0.0, q) * (c.y < 0))


def wingtip(c):  # dyed in from the wrist to the feathers' ends
    from lowpoly import villager as V
    c.felt(GOLD)
    s, _, _ = c.along_arm()
    c.felt(DEEP, V.smooth(0.25, 0.345, s))


def check(c):
    from lowpoly import villager as V
    c.felt(COCOA)
    u, w = c.torso_uv(deep=0.95, r=0.19)
    c.mix(CARAMEL, 0.62 * V.gingham(u, w - 0.012, 0.0597))  # ten squares to half the round
    d = np.where(c.y < 0, np.abs(c.x) - front(c.z), 1.0)
    hem = c.z - 0.212 - 0.01 * np.clip(c.y / np.hypot(c.x, c.y), 0, 1) ** 2
    hole = np.where(np.abs(c.x) > 0.09, np.hypot(c.y, c.z - 0.425) - 0.088, 1.0)
    c.mix(DARK, V.smooth(0.0135, 0.0115, np.minimum(np.minimum(d, hem), hole)))


def spots(c):
    from lowpoly import villager as V
    c.felt(BERRY)
    a = np.arctan2(c.x, -c.y) - 0.45
    fall = (c.z < 0.535) & (np.abs(a * 0.15) < (c.z - 0.392) * 0.95 + 0.004)
    u, w = a * 0.15, np.where(fall, c.z, 0.52 + 0.03 * np.arctan2(c.z - 0.52, np.hypot(c.x, c.y / 0.94) - 0.142))
    row = np.round((w - 0.52) / 0.03)
    du = ((u / 0.0393 + 0.5 * (row % 2)) % 1.0 - 0.5) * 0.0393
    edge = np.where(fall, (c.z - 0.392) * 0.95 - np.abs(u), 1)
    c.mix(MILK, V.smooth(0.0075, 0.0058, np.hypot(du, w - 0.52 - row * 0.03)) * (edge > 0.014) * ~(fall & (c.z > 0.5)))
