"""Pudding, the penguin: proper, tidy, an eye for beautiful things. A sister of
the approved walking plushies (sewn.biped, plush.eye, stitched smile): round
slate-blue head with a heart-shaped cream face, a golden beak that is also the mouth, flat
flippers, webbed peach feet; a chocolate beret worn on one side, a cream argyle
slipover with caramel ribbing and a small bow tie.

Own manner, for later clips: straightens the beret, stands very upright with
the flippers a little out, leans in close to shop windows.
"""

import math

import numpy as np
from mathutils import Vector

from lowpoly import plush, sewn

SLATE = ["#55708F", "#6B88A8", "#86A2BF", "#A5BCD3", "#C8D7E6"]
PEACH = ["#D98C62", "#EBA47B", "#F6BB97", "#FBD0B4", "#FEE5D3"]
CHOCO = ["#4A2F25", "#623F32", "#7A5243", "#936A59", "#B08B7B"]
MILK = ["#CDB692", "#E6D4B6", "#F6EAD3", "#FCF5E7", "#FFFCF6"]
CARAMEL = ["#96602F", "#B47A45", "#CE955C", "#E2B481", "#F1D2AE"]
GOLD = ["#C98A2B", "#E2A43C", "#F3BD55", "#FAD180", "#FEE6B2"]
MUZZLE, MIDDLE = plush.toward(0, -0.94, -0.28), (0, 0.012, 0.75)
RINGS = (0, 9, 17, 24, 32, 42, 56, 72, 88, 104, 120, 138, 158, 180)


def skull():
    def crown(d, q):
        return (q.x * (1 - 0.05 * max(0.0, d.z) ** 1.3), q.y * (0.97 if d.y < 0 else 1.0), q.z * (0.95 if d.z < 0 else 1.0))

    return plush.former(MIDDLE, (0.272, 0.236, 0.24), MUZZLE, shape=crown, bumps=[
        (MUZZLE, (26, 20), (0, -0.022, 0), 2.2),
        (plush.toward(0.86, -0.36, -0.42), (34, 30), 0.03, 2), (plush.toward(-0.86, -0.36, -0.42), (34, 30), 0.03, 2),
        (plush.toward(0, -0.78, -0.63), (24, 13), (0, -0.028, 0.002), 2)])


def no_ear(net, s, hole, form):
    """Close the place where an ear would grow, round like the head beside it."""
    mid = sum((net.at[i] for i in hole), net.at[hole[0]] * 0) / len(hole)
    ring = [net.add(form.find_nearest(net.at[i].lerp(mid, 0.5))[0], {"Head": 1.0}) for i in hole]
    net.bridge("head", hole, ring)
    net.fan("head", ring, net.add(form.find_nearest(mid)[0], {"Head": 1.0}))


def tail(net, hole):
    """A short blunt wedge."""
    sewn.brush(net, hole, [(0, 0.19, 0.262), (0, 0.222, 0.246), (0, 0.252, 0.228), (0, 0.272, 0.216)], [0.055, 0.046, 0.026])


def flippers(V, net):
    """The sewn arms pressed flat, a little longer and narrower at the end."""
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
        t = float(V.smooth(0.05, 0.2, s[i])) * min(1.0, 1.6 * k)
        d = q - c
        along = np.array([0.42, -0.1, -0.9])
        a = d @ along
        d -= a * along
        root = min(1.0, 1.6 * k) * float(V.smooth(0.17, 0.06, s[i]))  # slim where it leaves the side: a round armpit
        d = d * (1 - 0.34 * root)
        a *= 1 - 0.34 * root
        d *= np.array([1, 1 - 0.52 * t, 1]) * (1 + 0.10 * t - 0.42 * t * float(V.smooth(0.21, 0.34, s[i])))
        q = c + d + along * a * (1 + 0.55 * t)
        net.at[i].x, net.at[i].y, net.at[i].z = q * (side, 1, 1)
    return net


def web(V, turn):
    """A flat foot with three round toes and a skin between them, for the left."""
    R, c = V.spin((0, 0, turn)), np.array([0.112, 0, 0], np.float32)
    ray = [V.tube([(0.3 * x, 0.0, 0.034), (0.7 * x, 0.6 * y, 0.03), (x, y, 0.027)], [0.036, 0.031, 0.027], 2) for x, y in ((-0.066, -0.125), (0, -0.155), (0.066, -0.125))]
    heel = V.egg((0, 0.004, 0.036), (0.090, 0.092, 0.046))
    pan = V.pad((0, -0.062, 0.019), (0.058, 0.066, 0.018), 0.016)
    f = V.join(0.03, heel, pan, *ray)
    return V.both(lambda P: V.smax(f((P - c) @ R), -P[:, 2], 0.008))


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


def build(V):
    def face(p):
        eyes(p, 0.118, 0.760)
    v = V.Villager("Pudding", height=2.6, ao=0.2, joints={"Tail": (0, 0.17, 0.25)}, gait={"cycle": 30, "stride": 0.075, "lean": 7.0, "tail": 5.0})
    sewn_biped = V.sewn.biped
    V.sewn.biped = lambda *a, **k: flippers(V, sewn_biped(*a, **k))
    try:
        v.plush(skull(), RINGS, no_ear, tail, face, tris=3700, middle=MIDDLE, build={"chest": 0.98, "hips": 1.05, "belly": 1.10, "arm": 0.95, "leg": 0.93, "foot": 0.86}, long=0.86)
    finally:
        V.sewn.biped = sewn_biped
    sk = v.parts["skull"]
    v.wear("feet", web(V, 12), lambda c: c.felt(PEACH, low=0.3), tris=900, step=0.0058)
    y = v.spot((0, 0.712), form=sk)[0][1]
    beak = V.join(0.01, V.egg((0, y - 0.006, 0.712), (0.056, 0.062, 0.031), (8, 0, 0)), V.egg((0, y - 0.002, 0.690), (0.043, 0.046, 0.021), (4, 0, 0)))
    v.wear("beak", beak, gold, tris=420, rigid="Head", step=0.004)

    # slipover: V neck, deep armholes, ribbed edges in caramel
    form, cuts = V.top(v, ease=0.022, hem=0.188, back=0.21, neck=0.516, dip=0.09, sleeves=False, rib=(0.034, -0.002), body=V.join(0.04, V.egg((0, -0.040, 0.305), (0.222, 0.212, 0.150)), V.grow(v.parts["leg"], 0.024)))
    # closed at the sides, a ribbed ring where the flipper comes out: nothing gapes when it lifts
    cuts = [*cuts[:2], lambda P: np.minimum(np.abs(P[:, 0]) - 0.10, 0.056 - np.hypot(P[:, 1], P[:, 2] - 0.415))]
    base = V.band(form, cuts[2], 0.020, 0.005)
    slim = V._like(lambda P: base(P) + 0.010 * V.smooth(0.43, 0.49, P[:, 2]) * V.smooth(0.02, -0.04, P[:, 1]), form)  # flat behind the bow
    vest = V.cloth(slim, cuts[:2], thick=0.011)
    vest.split = lambda P: -np.ones(len(P), np.float32)  # hangs on the body, not on the flippers
    trunk, legs = v.parts["trunk"], v.parts["leg"]
    v.pieces[0].form = lambda P: np.minimum(np.minimum(trunk(P), legs(P)), sk(P))  # the flippers cut and shade nothing
    # the whole root of the flippers stays, though the slipover hides it: it shows when they lift
    skin, on = v.pieces[0], [i for i, b in enumerate(n for n in V.rig.joints() if n != "Root") if "arm" in b.lower()]
    skin.keep = np.where(v.dense[3][:, on].sum(1)[skin.F].mean(1) > 0.3, 0.3, 0.0075)
    v.wear("slipover", vest, lambda c: argyle(c, cuts), tris=2300, legs=0.6, arms=0.2)
    y = v.spot((0, 0.468), form=v.parts["trunk"])[0][1] + 0.010
    wing = V.both(V.join(0.02, V.egg((0.058, y - 0.02, 0.477), (0.034, 0.019, 0.036), (0, -8, -10)), V.egg((0.028, y - 0.02, 0.474), (0.028, 0.016, 0.02))))
    v.wear("bow", V.join(0.004, wing, V.egg((0, y - 0.026, 0.473), (0.020, 0.02, 0.0215))), lambda c: c.felt(CHOCO, low=0.35), tris=380, step=0.0045)

    lean = V.spin((5, 15, 0))
    c0 = np.array([0.03, 0.02, 0.945], np.float32)

    def beret(P):
        q = (P - c0) @ lean
        plate = V.egg((0.022, 0.0, 0.048), (0.222, 0.208, 0.066))(q)
        brim = V._round(np.hypot(q[:, 0], q[:, 1]) - 0.168, 0 * q[:, 0], q[:, 2] - 0.0, 0.027, 1.0, 0.026)
        stalk = V.tube([(0.02, 0, 0.1), (0.022, 0, 0.133), (0.030, 0, 0.148)], [0.018, 0.013, 0.014], 3)(q)
        return np.maximum(V.smin(V.smin(plate, brim, 0.03), stalk, 0.016), -sk(P) - 0.006)  # hollow, so the head beneath stays whole
    v.wear("beret", beret, lambda c: felt(c, c0, lean), tris=900, rigid="Head", step=0.0062)
    v.fine((0, 0.33), 0.14, 1.2)
    v.close.append(((0, 0.72), 0.2, 1.25, True))
    v.paint(feathers)
    v.build()
    return v


def feathers(c):
    from lowpoly import villager as V
    c.felt(SLATE, near=[((0, 0, 0.53), 0.2, 0.2), ((0, 0, 0.15), 0.12, 0.16)])
    c.felt(PEACH, V.smooth(0.07, 0.062, c.z), low=0.3)
    x = np.abs(c.x)
    # the heart: two round lobes about the eyes, one full oval below
    d = V.smin(np.hypot(x - 0.098, (c.z - 0.766) / 1.05) - 0.092, np.hypot(x / 1.24, (c.z - 0.688) / 0.84) - 0.137, 0.03)
    c.felt("cream", V.smooth(0.003, -0.003, d) * (c.y < 0) * (c.z > 0.53), low=0.38, span=0.46)
    c.felt("cream", V.smooth(0.03, -0.03, np.hypot(x / 0.125, (c.z - 0.41) / 0.17) - 1) * (c.y < 0) * (c.z < 0.58), low=0.38, span=0.46)
    for s in (1, -1):
        q = np.sqrt((c.x - s * 0.165) ** 2 + ((c.z - 0.692) * 1.25) ** 2)
        c.mix("#F7AE8C", 0.5 * V.smooth(0.05, 0.0, q) * (c.y < 0))


def gold(c):
    from lowpoly import villager as V
    c.felt(GOLD, low=0.35)
    c.mix("#B9772A", V.smooth(0.0034, 0.0020, np.abs(c.z - 0.6955 - 6.5 * c.x**2)))


def argyle(c, cuts):
    from lowpoly import villager as V
    c.felt(MILK, low=0.33)
    u = np.arctan2(c.x, -c.y / 0.9)
    p, q = u / (math.tau / 12), (c.z - 0.335) / 0.066  # twelve columns of tall diamonds
    a, b = np.abs(p - np.round(p)), np.abs(q - np.round(q))
    odd = (np.round(p) + np.round(q)) % 2 == 0
    p2, q2 = p / 1.0, q / 1.0
    d = np.abs(p2 - 2 * np.round(p2 / 2)) + np.abs(q2 - 2 * np.round(q2 / 2)) - 0.93
    light = np.round(p2 / 2) % 2 == 0
    c.felt(CARAMEL, V.smooth(0.03, -0.03, d) * light, low=0.33)
    c.felt(GOLD, 0.75 * V.smooth(0.03, -0.03, d) * ~light, low=0.45)
    hem, neck, hole = (f(c.P) for f in cuts[:3])
    edge = np.maximum(np.maximum(V.smooth(-0.036, -0.034, hem), V.smooth(-0.026, -0.024, neck)), V.smooth(-0.022, -0.020, hole))
    c.felt(CARAMEL, edge, low=0.3)
    c.tone(edge * V.ribs(u * 0.2, 0.0314, 0.1))


def felt(c, c0, lean):
    from lowpoly import villager as V
    c.felt(CHOCO, low=0.3)
    q = (c.P - c0) @ lean
    c.tone(-0.22 * V.smooth(0.022, 0.014, q[:, 2]))
