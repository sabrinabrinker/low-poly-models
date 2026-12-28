"""Bonbon, the rabbit: energetic, fashionable, cheerful. A sibling of the approved
walking plushies, and no twin of the bunny among them: peach-pink, a rounder and
wider head, shorter broad ears set further apart, one standing and one folded
forward over the brow, heart-shaped cheeks, and a lavender pinafore with sweet
coloured buttons over a cream blouse with a scalloped collar.

Own manner, for later clips: twirls the skirt, claps at shop windows, the folded
ear bounces a beat late.
"""

import math

import numpy as np
from mathutils import Euler, Vector

from lowpoly import plush, sewn

PEACH = ["#D08F80", "#E5AC9C", "#F3C5B6", "#FADACE", "#FFEDE5"]
LAVENDER = ["#8878A8", "#A192C0", "#BAACD5", "#D1C6E5", "#E8E1F3"]
MILK = ["#CDB692", "#E6D4B6", "#F6EAD3", "#FCF5E7", "#FFFCF6"]
SWEETS = ("#F08FA4", "#F6C667", "#8FCFB4")
MUZZLE, MIDDLE = plush.toward(0, -0.93, -0.32), (0, 0.01, 0.75)
STAND, FOLD = ((0.125, 0.02, 0.915), (-5, 20, 6)), ((0.13, 0.02, 0.915), (-2, 22, 6))
TURN, UP = math.radians(142), 0.115


def skull():
    def round_(d, q):
        return (q.x * (1 - 0.05 * max(0.0, d.z) ** 1.2), q.y * (0.98 if d.y < 0 else 1.0), q.z * (0.94 if d.z < 0 else 1.0))

    return plush.former(MIDDLE, (0.266, 0.23, 0.238), MUZZLE, shape=round_, bumps=[
        (plush.toward(0.17, -0.92, -0.33), (13, 13), (0, -0.030, -0.002), 2.2), (plush.toward(-0.17, -0.92, -0.33), (13, 13), (0, -0.030, -0.002), 2.2),
        (plush.toward(0, -0.86, -0.12), (12, 12), (0, -0.012, 0), 2), (plush.toward(0, -0.78, -0.63), (26, 13), (0, -0.030, 0), 2),
        (plush.toward(0.86, -0.42, -0.4), (33, 29), 0.034, 2), (plush.toward(-0.86, -0.42, -0.4), (33, 29), 0.034, 2)])


def lip(k):
    return lambda a: k * (20 - 4 * abs(math.sin(math.radians(a))) ** 2)


RINGS = (0, lip(0.38), lip(0.75), lip(1.0), lip(1.3), 41, 56, 72, 88, 104, 120, 138, 158, 180)


def ear(net, s, hole, form):
    """Broad and soft; the villager's left one folds forward over the brow."""
    fold = s > 0

    def tip(t):
        return math.sqrt(max(0.03, 1 - (max(0.0, t - 0.5) / 0.505) ** 2))

    def width(t):
        return 0.094 * (0.7 + 0.3 * plush.smoothstep(0.0, 0.5, t)) * tip(t)

    def thick(t):
        return 0.05 * (1 - 0.15 * t) * tip(t) ** 0.8 * (0.86 if fold else 1)

    def bend(q):
        if not fold or q.z < UP:
            return Vector((q.x, q.y + (0 if fold else 0.3 * q.z**2), q.z))
        L = 0.15
        a = min(1.0, (q.z - UP) / L) * TURN
        R, rest = L / TURN, max(0.0, q.z - UP - L)
        # the middle line runs over forwards; q.y stays the distance across it
        y, z = -R * (1 - math.cos(a)) - rest * math.sin(a), UP + R * math.sin(a) + rest * math.cos(a)
        return Vector((q.x, y + q.y * math.cos(a), z + q.y * math.sin(a)))

    at, turn = FOLD if fold else STAND
    place = sewn.blade(at, Euler([math.radians(a) for a in turn], "XYZ").to_matrix(), 0.315 if fold else 0.285, width, thick, dish=0.6 if fold else 0.4, bend=bend, fill=(0.5, 0.85), root=0.3)
    sewn.leaf(net, s, hole, form, place, (0.12, 0.3, 0.46, 0.6, 0.74, 0.87, 0.975), MIDDLE, lining=(2, 5))


def tail(net, hole):
    sewn.brush(net, hole, [(0, 0.196, 0.272), (0, 0.226, 0.276), (0, 0.262, 0.28), (0, 0.287, 0.283), (0, 0.3, 0.285)], [0.064, 0.084, 0.08, 0.05], tip=0)


LIPS = [(0.049, 0.678), (0.041, 0.6655), (0.029, 0.659), (0.016, 0.659), (0.006, 0.664), (0.0, 0.6715)]


def build(V):
    def face(p):
        V.felt_nose(p, 0.716, (0.030, 0.020, 0.021), wide=0.4, ramp="rose")
        V.smile(p, LIPS, top=0.699, r=0.005)
        V.button_eyes(p, 0.125, 0.76, sides=16)
    v = V.Villager("Bonbon", height=2.58, ao=0.2, joints={"Ear": (0.13, 0.02, 0.95), "Tail": (0, 0.17, 0.262)}, gait={"ear": 6.0})
    v.plush(skull(), RINGS, ear, tail, face, tris=4200, middle=MIDDLE, long=1.1, patch=(0.12, 0.118, 0.32), ear_at=2,
            build={"chest": 0.9, "hips": 0.93, "belly": 0.93, "arm": 0.92, "leg": 0.96, "foot": 1.02})
    under, cuts = V.top(v, ease=0.014, slit=0, hem=0.3, neck=0.525, rib=None, cuffs=None, k=0.03)
    # the blouse has no armholes: each puff sleeve is a closed piece of its own that turns
    # with the upper arm, so a raised arm neither crumples it nor drags the side along
    v.wear("blouse", V.cloth(under.torso, [(c, False) for c in cuts[:2]]), linen, tris=560, arms=0)
    # the pinafore: a sleeveless bodice and a skirt that swings out in soft folds
    form, cuts = V.top(v, ease=0.024, sleeves=False, hem=0.165, neck=0.485, rib=None, body=V.skirt(v, waist=0.345, hem=0.165, flare=0.262, deep=0.92, folds=10, depth=0.009, ease=0.022))
    v.wear("pinafore", V.cloth(form, cuts, thick=0.014, deep=0.03), dress, tris=2100, legs=0.35, arms=0)
    for side, m in (("L", 1), ("R", -1)):
        v.wear("sleeve", puff(V, m), sleeve, tris=400, rigid=f"UpperArm.{side}", loose=True)
    v.wear("collar", V.collar(under.torso, lift=0.028, width=0.085, front=0.002, neck_z=0.512, r0=0.122, scallops=9, bite=0.02, k=0.02), lambda c: c.felt(MILK, low=0.36), tris=620)
    for i, z in enumerate((0.405, 0.35, 0.295)):
        v.button((0, z), 0.0175, SWEETS[i], holes=2)
    v.fine((0, 0.26), 0.17, 1.2)
    v.close.append(((0, 0.7), 0.16, 1.3, True))
    v.paint(fur)
    v.build()
    return v


def puff(V, m):
    """One short puff sleeve, gathered into a narrow band."""
    ball, end = V.tube(sewn.ARM[:6], [0.074, 0.087, 0.093, 0.087, 0.073, 0.07]), V.wrist(0.187, path=sewn.ARM)
    form = V.band(ball, end, 0.018, 0.004, 0.004)
    return lambda P: V.smax(form(P * np.array([m, 1, 1], P.dtype)), end(P), 0.008)


def fur(c):
    from lowpoly import villager as V
    c.felt(PEACH, near=[((0, 0, 0.53), 0.2, 0.2), ((0, 0, 0.15), 0.12, 0.16)])
    c.felt("cream", c.panel("muzzle", "tailtip"), low=0.38, span=0.46)
    c.felt("cream", (c.x < 0) * c.ear(*STAND, (0, 0.16), (0.054, 0.088), bend=0, front=0.022), low=0.42, span=0.3)
    c.felt("cream", (c.x > 0) * c.panel("earliningL", edge=0.004), low=0.42, span=0.3)
    c.felt("rose", c.panel("soleL", "soleR"), low=0.5, span=0.2)
    for s in (1, -1):  # hearts on the cheeks, painted softly
        V.heart(c, (s * 0.192, 0.69), 0.03, "#EE8C98", turn=-s * 6, soft=0.003, k=0.8, form=c.v.parts["skull"])


def linen(c):
    from lowpoly import villager as V
    c.felt(MILK, low=0.33, near=[((0, 0, 0.56), 0.16, 0.15)])


def sleeve(c):
    from lowpoly import villager as V
    c.felt(MILK, low=0.4)
    _, w = c.sleeve_uv(0.075)
    c.mix("#DCC7A4", 0.55 * V.smooth(0.0035, 0.001, np.abs(w - 0.168)))  # the seam of the band


def dress(c):
    from lowpoly import villager as V
    c.felt(LAVENDER, low=0.27, near=[((0, 0, 0.56), 0.16, 0.15)])
    u, w = c.torso_uv(deep=0.92, r=0.24)
    c.mix("#8E7DB0", 0.6 * V.smooth(0.004, 0.0025, np.abs(w - 0.345)))
    around = np.arctan2(c.x, -c.y) * 9 / math.tau * 2
    c.mix("#FFF6E8", V.smooth(0.0035, 0.001, w - 0.187 - 0.008 * np.abs(np.cos(around * math.pi))) * (w > 0.12))  # a scalloped cream border
    for back in (False, True):
        for i, (x, z, turn) in enumerate(((-0.17, 0.225, -14), (-0.075, 0.24, 12), (0.075, 0.232, -10), (0.17, 0.24, 14)) if not back else ((-0.16, 0.23, 10), (0.16, 0.235, -12), (-0.085, 0.3, 8), (0.09, 0.305, -8))):
            sweet(c, (x, z), 0.018, SWEETS[(i + back) % 3], turn, back=back)


def sweet(c, at, size, colour, turn=0, **kw):
    """A wrapped sweet: a round middle between two fans."""
    s = c.stamp(at, size, turn, **kw)
    for m in (1, -1):
        s.sew("#FFF1DC", s.poly([(m * 0.75, 0), (m * 1.75, 0.8), (m * 1.6, 0), (m * 1.75, -0.8)]), 0)
    s.sew(colour, s.disc(0, 0, 1), 30)
    s.lay("#FFF9EF", s.line([(-0.55, 0.45), (0, 0), (0.55, -0.45)], 0.13))
