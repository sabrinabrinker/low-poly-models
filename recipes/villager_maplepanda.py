"""Maple, the red panda (id MaplePanda): relaxed, crafty, slightly sarcastic. A
sibling of the approved walking plushies in warm russet: cream-rimmed pointed
ears, small cream brow marks and cheeks with a darker streak below the eyes, cocoa
arms and legs, and a big bushy ringed tail that curls up at the side. A knitted
olive slipover with a zigzag, over a cream shirt; one corner of the mouth up.

Own manner, for later clips: turns a found button over in the paws, shrugs, wraps
the tail round to sit on it.
"""

import math

import numpy as np
from mathutils import Euler, Vector

from lowpoly import plush, sewn

RUST = ["#8A4029", "#AB583B", "#C67152", "#DB9375", "#EFBBA2"]
DARK = ["#7A3726", "#8F4733", "#A65B45", "#BD7A65", "#D8A595"]
COCOA = ["#3E2A22", "#553A2E", "#6E4E3E", "#8A6855", "#A98873"]
CREAM = ["#CDB08A", "#E3CCA8", "#F2E2C6", "#FAF0DE", "#FFFBF2"]
OLIVE = ["#5F6638", "#7A814E", "#959C68", "#B1B78A", "#D0D4B4"]
MILK = ["#CDB692", "#E6D4B6", "#F6EAD3", "#FCF5E7", "#FFFCF6"]
MUZZLE, MIDDLE = plush.toward(0, -0.93, -0.31), (0, 0.012, 0.75)
TAIL = [(0, 0.196, 0.262), (0.035, 0.262, 0.236), (0.11, 0.335, 0.236), (0.2, 0.378, 0.272), (0.296, 0.39, 0.342), (0.358, 0.385, 0.43), (0.378, 0.38, 0.53), (0.362, 0.38, 0.615), (0.34, 0.38, 0.665), (0.332, 0.38, 0.682)]


def skull():
    def crown(d, q):  # wide and a little flat
        return (q.x * (1 - 0.05 * max(0.0, d.z) ** 1.3), q.y * (0.96 if d.y < 0 else 1.0), q.z * (0.94 if d.z < 0 else 0.97))

    return plush.former(MIDDLE, (0.278, 0.234, 0.238), MUZZLE, shape=crown, bumps=[
        (MUZZLE, (22, 16), (0, -0.056, -0.002), 2.3),
        (plush.toward(0.88, -0.34, -0.36), (32, 28), 0.032, 2), (plush.toward(-0.88, -0.34, -0.36), (32, 28), 0.032, 2),
        (plush.toward(0, -0.78, -0.63), (24, 13), (0, -0.03, 0.002), 2)])


def lip(k):
    return lambda a: k * (20 - 2.5 * abs(math.sin(math.radians(a))) ** 2)


RINGS = (0, lip(0.38), lip(0.75), lip(1.0), lip(1.26), 41, 56, 72, 88, 104, 120, 138, 158, 180)


def ear(net, s, hole, form):
    """A broad pointed ear with a soft tip, turned a little outwards."""
    def soft(t):
        return math.sqrt(max(0.03, 1 - (max(0.0, t - 0.36) / 0.645) ** 2))

    def width(t):
        return 0.12 * (1 - 0.26 * plush.smoothstep(0.2, 1.1, t)) * soft(t)

    def thick(t):
        return 0.052 * (1 - 0.35 * t) * soft(t)

    turn = Euler([math.radians(a) for a in (-4, 38, 14)], "XYZ").to_matrix()
    place = sewn.blade((0.2, 0.015, 0.862), turn, 0.165, width, thick, dish=0.3, fill=(0.55, 0.85), root=0.3, inner=lambda t: 0.64 - 0.34 * plush.smoothstep(0.4, 0.9, t) - 0.18 * plush.smoothstep(0.42, 0.2, t))
    sewn.leaf(net, s, hole, form, place, (0.1, 0.27, 0.47, 0.65, 0.81, 0.92, 0.985), MIDDLE, lining=(2, 5))


RING = (0.16, 0.285, 0.41, 0.535)  # the pale rings, measured along the tail


def tail(net, hole):
    """As thick as the walking fox's brush, drawn in a little at every pale ring."""
    from lowpoly import villager as V
    line = V.curve(TAIL, 12)
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    stops = [0.0, 0.055, 0.1, 0.16, 0.222, 0.285, 0.347, 0.41, 0.472, 0.535, 0.592, run[-1] - 0.03, run[-1]]
    size = lambda s: float(np.interp(s, [0, 0.055, 0.12, 0.2, 0.3, 0.42, 0.52, 0.6, run[-1] - 0.03], [0.058, 0.086, 0.114, 0.135, 0.142, 0.14, 0.13, 0.106, 0.062]))
    radii = [size(s) * (0.8 if s in RING else 1.1 if 0.2 < s < 0.6 else 1.0) for s in stops[:-1]]
    sewn.brush(net, hole, [tuple(float(np.interp(s, run, line[:, k])) for k in range(3)) for s in stops], radii, wide=2)


# from one corner to the other: nearly level, one side drawn up
MOUTH = [(-0.045, 0.6705), (-0.034, 0.6635), (-0.02, 0.6625), (-0.008, 0.6655), (0.0, 0.670), (0.009, 0.6655), (0.022, 0.6635), (0.037, 0.6695), (0.048, 0.681), (0.053, 0.691)]


def build(V):
    def face(p):
        V.felt_nose(p, 0.72, (0.038, 0.025, 0.026), wide=0.28)
        plush.stitch(p, [(0, 0.698), (0, 0.6665)], 0.005, flat=0.6, blunt=True)
        p.bind("Head")
        plush.stitch(p, MOUTH, 0.0052, flat=0.6)
        p.bind("Head")
        V.button_eyes(p, 0.126, 0.757)
    v = V.Villager("MaplePanda", height=2.6, ao=0.2, joints={"Ear": (0.2, 0.012, 0.9), "Tail": (0, 0.17, 0.262)}, gait={"tail": 7.0, "sway": 0.024})
    v.plush(skull(), RINGS, ear, tail, face, tris=4600, middle=MIDDLE, build={"chest": 0.93, "hips": 0.93, "belly": 0.93, "arm": 0.93, "leg": 0.96, "foot": 1.0})

    under, cuts = V.top(v, ease=0.015, sleeve=0.016, blouse=0.007, hem=0.196, back=0.212, neck=0.525, cuff=0.262, rib=(0.014, 0.002), cuffs=(0.028, -0.003), k=0.035, body=V.grow(v.parts["leg"], 0.02))
    v.wear("shirt", V.cloth(under, cuts, thick=0.011), shirt, tris=1600, legs=0.6)
    form, cuts = V.top(v, ease=0.028, sleeves=False, hem=0.222, back=0.232, neck=0.53, dip=0.115, rib=(0.032, -0.003), body=V.grow(under.torso, 0.017))
    cuts[-1] = armhole
    v.wear("slipover", V.cloth(form, cuts, thick=0.021, deep=0.09), knitted, tris=1750, legs=0.6, arms=0)
    v.wear("collar", V.collar(V.join(0.0, under.torso), lift=0.03, width=0.066, front=0.002, neck_z=0.518, r0=0.122, points=0.35, k=0.016), lambda c: c.felt(MILK, low=0.35), tris=420, arms=0)
    # cheek ruffs: two soft tufts at either side of the face
    ruff = V.both(V.join(0.03, V.egg((0.204, -0.106, 0.688), (0.054, 0.052, 0.06)),
                         V.tube([(0.22, -0.08, 0.7), (0.27, -0.055, 0.697), (0.302, -0.038, 0.688), (0.324, -0.026, 0.676)], [0.046, 0.044, 0.034, 0.018], 4),
                         V.tube([(0.205, -0.085, 0.665), (0.242, -0.068, 0.636), (0.266, -0.056, 0.614), (0.282, -0.048, 0.598)], [0.046, 0.041, 0.031, 0.017], 4)))
    whole = lambda f: lambda P: np.maximum(f(P), -0.007)  # the skin beneath stays whole
    v.wear("ruff", whole(ruff), ruffed, tris=620, rigid="Head")
    v.button((0, 0.474), 0.012, "#C98B62", holes=2)
    v.fine((0, 0.33), 0.14, 1.2)
    v.close.append(((0, 0.7), 0.15, 1.2, True))
    v.paint(fur)
    v.build()
    return v


def armhole(P):
    return np.minimum(np.abs(P[:, 0]) - 0.1, (1 - np.hypot(P[:, 1] / 0.092, (P[:, 2] - 0.412) / 0.108)) * 0.092)


def ruffed(c):
    from lowpoly import villager as V
    c.felt(CREAM, low=0.38, span=0.44)
    c.felt(RUST, V.smooth(-0.012, 0.008, c.y))


def along(P, path):
    """How far along a line of points each P lies, in lengths."""
    from lowpoly import villager as V
    p = V.curve(path, 4)
    best, s, run = np.full(len(P), 9.0), np.zeros(len(P)), 0.0
    for a, b in zip(p, p[1:]):
        d = b - a
        L = math.sqrt(d @ d)
        t = np.clip((P - a) @ d / (L * L), 0, 1)
        r = np.sqrt(((P - a - t[:, None] * d) ** 2).sum(1))
        take = r < best
        best[take], s[take] = r[take], run + t[take] * L
        run += L
    return s, run


def lining(c, at, turn, long, half):
    """0..1 on the front of the ears, inside |x| < half(share of the length)."""
    from lowpoly import villager as V
    R, side = V.spin(turn), np.sign(c.x)[:, None] * np.array([1, 0, 0]) + np.array([0, 1, 1])
    q, n = (c.P * side - np.array(at)) @ R, (c.N * side) @ R
    return V.smooth(0.004, -0.004, np.abs(q[:, 0]) - half(q[:, 2] / long)) * V.smooth(0.35, 0.1, n[:, 1]) * V.smooth(0.0, 0.012, c.v.parts["skull"](c.P)) * (np.abs(q[:, 1]) < 0.08)


def fur(c):
    from lowpoly import villager as V
    soft = [((0, 0, 0.53), 0.2, 0.2), ((0, 0, 0.15), 0.12, 0.16)]
    c.felt(RUST, near=soft)
    # ears: cream with a dark lining, russet behind
    lug = c.panel("earL", "earR", "earliningL", "earliningR", edge=0.006) * V.smooth(0.0, 0.01, c.v.parts["skull"](c.P))
    c.felt(CREAM, lug * V.smooth(0.42, 0.1, c.N[:, 1]), low=0.4, span=0.4)
    c.felt(DARK, lining(c, (0.2, 0.015, 0.862), (-4, 38, 14), 0.165, lambda t: 0.086 * (1.08 - 0.34 * t) * np.sqrt(np.maximum(0, 1 - np.abs((t - 0.44) / 0.39) ** 2.3)) - 0.02 * (np.abs(t - 0.44) > 0.39)), low=0.2, span=0.3)
    c.felt(CREAM, lining(c, (0.2, 0.015, 0.862), (-4, 38, 14), 0.165, lambda t: 0.046 * np.sqrt(np.maximum(0, 1 - ((t - 0.3) / 0.24) ** 2)) - 0.02 * (np.abs(t - 0.3) > 0.24)), low=0.4, span=0.4)  # a pale tuft low in the ear, painted so that it moves with it
    # face: muzzle, cheeks, brow marks, and the streak from the eye down to the jaw
    c.felt(CREAM, c.panel("muzzle"), low=0.38, span=0.46)
    for s in (1, -1):
        k = c.stamp((s * 0.2, 0.70), 1.0, form=c.v.parts["skull"])
        k.near = (c.y < 0.02) & (c.x * s > 0) & (c.z > 0.5)
        k.lay("#F6E8CF", k.disc(s * 0.014, -0.008, 0.055, 0.045, -s * 32), 0.007)
        k = c.stamp((s * 0.142, 0.668), 1.0, form=c.v.parts["skull"])
        k.lay("#A2553E", k.line([(-0.018 * s, 0.058), (-0.005 * s, 0.025), (0.004 * s, -0.012), (-0.004 * s, -0.045)], [0.010, 0.019, 0.021, 0.008]), 0.006, 0.8)
        k = c.stamp((s * 0.118, 0.818), 1.0, form=c.v.parts["skull"])
        k.lay("#F9EDD6", k.disc(0, 0, 0.034, 0.0165, s * 14), 0.004)
    # cocoa arms and legs, dyed in; cocoa belly
    s, _, off = c.along_arm()
    body = c.v.dense_net and c.z < 0.5
    c.felt(COCOA, V.smooth(0.12, 0.21, s) * (off < 0.1) * body * (c.y < 0.12), low=0.28)
    c.felt(COCOA, V.smooth(0.25, 0.19, c.z) * (c.y < 0.19), low=0.28, near=soft[1:])
    # tail: broad soft rings, the tip dark
    t = c.panel("tail", edge=0.004)
    if t.any():
        q, run = along(c.P, TAIL)
        q = q + 0.004 * V.clouds(c.P, 0.05, 2)
        ring = np.zeros(len(q))
        for a in RING:
            ring = np.maximum(ring, V.smooth(0.034, 0.024, np.abs(q - a)))
        c.felt(RUST, t)
        c.felt("butter", t * ring, low=0.3)
        c.felt(COCOA, t * V.smooth(run - 0.085, run - 0.065, q), low=0.3)


def shirt(c):
    from lowpoly import villager as V
    c.felt(MILK, low=0.33, near=[((0, 0, 0.56), 0.16, 0.15)])
    u, w = c.sleeve_uv(0.07)
    a = c.on_arm()
    c.mix("#E3CBA6", 0.8 * a * V.smooth(0.0035, 0.002, np.abs(w - 0.232)))


def knitted(c):
    from lowpoly import villager as V
    c.felt(OLIVE, low=0.27)
    u, w = c.torso_uv(r=0.2)
    y = np.clip(c.y / np.hypot(c.x, c.y), 0, 1) ** 2
    hem = c.z - 0.222 - 0.01 * y
    neck = 0.53 - 0.115 * np.maximum(0, 1 - np.abs(c.x) / 0.075) * V.smooth(0.02, -0.04, c.y) - c.z
    hole = np.where(np.abs(c.x) > 0.09, (np.hypot(c.y / 0.092, (c.z - 0.412) / 0.108) - 1) * 0.092, 1.0)
    edge = np.minimum(np.minimum(hem - 0.014, neck * 0.8), hole)
    band = V.smooth(0.019, 0.016, edge)
    c.tone(V.knit(u, w, 0.0393, 0.07) * (1 - band) + V.ribs(u, 0.0314, 0.1) * band)
    # a broad zigzag round the middle, sixteen points
    period = 0.2 * math.tau / 16
    zig = 0.034 * (np.abs((u / period) % 1.0 - 0.5) * 2 - 0.5)
    for at, wide, col in ((0.318, 0.0085, "#F4E3BE"), (0.294, 0.0085, "#CF7C55")):
        c.mix(col, 0.95 * V.smooth(wide, wide - 0.002, np.abs(c.z - at - zig)) * (1 - band))
    c.felt(["#4F5630", "#686F42", "#828A58", "#9DA477", "#BCC19F"], band * 0.75, low=0.27)
