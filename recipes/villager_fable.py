"""Fable, the fox: quiet, mysterious, kind once you are friends. A relative of the
approved walking fox (its skull and build) in muted plum-gray: tall slim ears that
lean apart, dark in their upper half, a small oval cream muzzle, dark stockings,
a very full brush carried round one side; a long navy jumper with moon and
constellations and a burgundy scarf with one end hanging.

Own manner, for later clips: watches the stars, the brush curls round when
listening, a small nod instead of a wave.
"""

import math

import numpy as np
from mathutils import Euler, Vector

from lowpoly import plush, sewn

PLUM = ["#6E5F78", "#887893", "#A494AD", "#C0B3C7", "#DDD4E1"]
INK = ["#352B40", "#483C55", "#5E506C", "#7A6B88", "#9A8CA6"]
MAUVE = ["#B08A98", "#C6A2AE", "#DABBC4", "#E9D2D8", "#F6E8EB"]
NAVY = ["#25315A", "#323F6E", "#435285", "#5C6C9F", "#8290BC"]
WINE = ["#5A1A2C", "#74253A", "#8C354A", "#A85064", "#C98592"]
GOLD, MOON, THREAD = "#F8D27A", "#FFF1C4", "#B9C6EC"
MIDDLE = (0, 0.012, 0.747)
LIPS = [(0.040, 0.678), (0.034, 0.6675), (0.024, 0.6615), (0.013, 0.6615), (0.005, 0.6655), (0.0, 0.671)]


def lip(k):  # a small oval, wider below
    return lambda a: k * (21.5 - 4.5 * max(0.0, math.sin(math.radians(a))) ** 1.5 + 6 * abs(math.cos(math.radians(a))) ** 3)


RINGS = (0, lip(0.38), lip(0.75), lip(1.0), lip(1.24), 43, 57, 72, 88, 104, 120, 138, 158, 180)


def ear(net, s, hole, form):
    """Taller and slimmer than the walking fox's, leaning apart, tips curling out."""
    soft = lambda t: math.sqrt(max(0.03, 1 - (max(0.0, t - 0.34) / 0.665) ** 2))
    width = lambda t: 0.098 * (1 - 0.36 * plush.smoothstep(0.1, 1.1, t) + 0.16 * plush.smoothstep(0.32, 0.0, t)) * soft(t)
    thick = lambda t: 0.05 * (1 - 0.4 * t) * soft(t)
    turn = Euler([math.radians(a) for a in (-3, 15, 12)], "XYZ").to_matrix()
    place = sewn.blade((0.158, 0.015, 0.872), turn, 0.268, width, thick, dish=0.3, fill=(0.55, 0.85), root=0.42, bend=lambda q: Vector((q.x + 0.35 * q.z**2, q.y, q.z)),
                       inner=lambda t: 0.7 - 0.3 * plush.smoothstep(0.25, 0.55, t) - 0.18 * plush.smoothstep(0.42, 0.2, t))
    sewn.leaf(net, s, hole, form, place, (0.1, 0.25, 0.42, 0.58, 0.74, 0.88, 0.985), MIDDLE, lining=(2, 4))


BRUSH = [(0, 0.196, 0.26), (0.025, 0.248, 0.242), (0.085, 0.305, 0.226), (0.17, 0.338, 0.236), (0.262, 0.342, 0.276), (0.332, 0.33, 0.342), (0.366, 0.318, 0.42), (0.366, 0.312, 0.496), (0.345, 0.312, 0.556), (0.325, 0.312, 0.592), (0.315, 0.312, 0.606)]


def tail(net, hole):
    sewn.brush(net, hole, BRUSH, [0.058, 0.078, 0.105, 0.128, 0.142, 0.143, 0.128, 0.1, 0.066, 0.03], tip=6, wide=2)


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
    fox = V.approved("fox")

    def face(p):
        V.felt_nose(p, 0.716, (0.034, 0.025, 0.025), wide=0.28)
        V.smile(p, LIPS, top=0.696, r=0.0049)
        eyes(p, 0.124, 0.760, 0.0255)
    v = V.Villager("Fable", height=2.68, ao=0.2, joints={"Ear": (0.165, 0.01, 0.92), "Tail": (0, 0.165, 0.262)}, gait={"ear": 4.0, "tail": 5.0, "arm": 9})
    v.plush(fox.skull(), RINGS, ear, tail, face, tris=4300, middle=MIDDLE, long=1.02, build={"chest": 0.92, "hips": 0.9, "belly": 0.92, "arm": 0.9, "leg": 0.93})

    # a long jumper, almost a tunic, that rises over the hips
    fall = V.join(0.03, V.lathe([(0.12, 0.226), (0.22, 0.214), (0.31, 0.192), (0.4, 0.155), (0.5, 0.125)], 0.92), V.grow(v.parts["leg"], 0.022))
    form, cuts = V.top(v, ease=0.02, sleeve=0.016, hem=0.15, back=0.196, side=0.186, neck=0.53, cuff=0.284, rib=(0.026, 0.003), cuffs=(0.034, -0.002), body=fall, k=0.022)
    v.wear("jumper", V.cloth(form, cuts, thick=0.013), lambda c: night(c, cuts, form), tris=2700, legs=0.6)

    # scarf: one full wrap, a soft knot at the side, one broad end with a fringe
    wrap = V.roll(0.512, 0.148, 0.040, 0.94, tilt=0.09, tall=0.95)
    x0 = -0.075
    Z = np.array([0.30, 0.35, 0.40, 0.45, 0.49])
    Y = np.array([v.spot((x0 - 0.12 * (0.47 - z), z), form=form.torso)[0][1] - 0.016 for z in Z])
    Y = np.minimum(Y, Y[2] + 0.004)

    def end(P):
        y, x = np.interp(P[:, 2], Z, Y), P[:, 0] - x0 + 0.12 * (0.47 - P[:, 2])
        wide = 0.030 + 0.09 * (0.48 - P[:, 2])
        q = np.column_stack([np.abs(x) - wide, np.abs(P[:, 1] - y) - 0.012, np.abs(P[:, 2] - 0.405) - 0.085]) + 0.010
        d = np.sqrt((np.maximum(q, 0) ** 2).sum(1)) + np.minimum(q.max(1), 0) - 0.010
        for k in (-0.034, -0.0115, 0.0115, 0.034):  # four plump tassels
            f = np.sqrt((x - k) ** 2 + (P[:, 1] - y) ** 2 + np.maximum(np.maximum(0.290 - P[:, 2], P[:, 2] - 0.33), 0) ** 2) - 0.0098
            d = V.smin(d, f, 0.003)
        return 0.9 * d
    knot = V.egg((x0, float(Y[-1]) - 0.018, 0.490), (0.043, 0.032, 0.037), (0, 14, 0))
    v.wear("scarf", V.join(0.008, wrap, end, knot), scarf, tris=1250, step=0.005)
    v.fine((0.03, 0.32), 0.14, 1.35)
    v.close.append(((0, 0.7), 0.15, 1.3, True))
    v.paint(fur)
    v.build()
    return v


def fur(c):
    from lowpoly import villager as V
    c.felt(PLUM, near=[((0, 0, 0.53), 0.2, 0.2), ((0, 0, 0.15), 0.12, 0.16)])
    c.felt("cream", c.panel("muzzle", "tailtip"), low=0.38, span=0.46)
    # the mask: a broad muzzle that rounds off low on the cheeks
    x = np.abs(c.x)
    up = 0.722 - 0.024 * V.smooth(0.03, 0.12, x) - 0.026 * V.smooth(0.10, 0.21, x)
    down = 0.592 + 0.137 * np.clip(x / 0.235, 0, 1.2) ** 3.2
    c.felt("cream", V.smooth(0.003, -0.003, V.smax(c.z - up, down - c.z, 0.024)) * (c.y < 0.03) * (c.z > 0.55), low=0.38, span=0.46)
    c.felt(MAUVE, c.panel("earliningL", "earliningR", edge=0.005), low=0.4, span=0.25)
    c.felt(INK, V.smooth(1.0, 1.06, c.z))
    c.felt(INK, V.smooth(0.125, 0.055, c.z + 0.12 * np.minimum(c.y, 0)))
    a, _, off = c.along_arm()
    c.felt(INK, V.smooth(0.24, 0.33, a) * (off < 0.12) * (c.z < 0.45) * (c.y < 0.12))


SKY = [(0.075, 0.425, 0.021), (0.135, 0.375, 0.016), (0.09, 0.322, 0.019), (0.145, 0.272, 0.016), (0.07, 0.235, 0.021)]
SKY_BACK = [(-0.125, 0.40, 0.021), (-0.06, 0.435, 0.016), (0.01, 0.405, 0.022), (0.075, 0.43, 0.016), (0.125, 0.385, 0.021), (0.065, 0.335, 0.018)]


def twinkle(c, at, r, colour=MOON, **kw):
    """A plump four-pointed star."""
    s = c.stamp(at, r, **kw)
    a, b = np.abs(s.a), np.abs(s.b)
    s.lay(colour, ((a + 1e-6) ** 0.62 + (b + 1e-6) ** 0.62) ** (1 / 0.62) - 1.0)


def night(c, cuts, form):
    from lowpoly import villager as V
    c.felt(NAVY, low=0.27, near=[((0, 0, 0.56), 0.16, 0.15)])
    a = c.on_arm()
    u, _ = c.torso_uv(r=0.2)
    s, t = c.sleeve_uv(0.07)
    hem = V.smooth(-0.030, -0.028, cuts[0](c.P)) * (1 - a)
    cuff = V.smooth(0.242, 0.244, t) * a
    c.tone(-0.12 * np.maximum(hem, cuff) + hem * V.ribs(u, 0.0314, 0.12) + cuff * V.ribs(s, 0.0275, 0.12))
    for sky, back in ((SKY, False), (SKY_BACK, True)):
        near = ((c.N[:, 1] > 0.1) if back else (c.N[:, 1] < -0.1)) & (a < 0.5)
        q = V.Stamp(c, c.x, c.z, near, c.texel)
        for (x1, z1, r1), (x2, z2, r2) in zip(sky, sky[1:]):
            n = math.hypot(x2 - x1, z2 - z1)
            dx, dz = (x2 - x1) / n, (z2 - z1) / n
            q.lay(THREAD, q.line([(x1 + dx * r1 * 0.9, z1 + dz * r1 * 0.9), (x2 - dx * r2 * 0.9, z2 - dz * r2 * 0.9)], 0.0024, 1), k=0.9)
        for i, (x, z, r) in enumerate(sky):
            twinkle(c, (x, z), r, GOLD if i % 2 else MOON, back=back, form=form.torso)
    moon(V, c, (-0.075, 0.245), 0.044, False, form)
    moon(V, c, (-0.1, 0.315), 0.054, True, form)
    for x, z, r, b in ((-0.15, 0.31, 0.013, 0), (0.005, 0.30, 0.012, 0), (-0.005, 0.205, 0.012, 0), (0.15, 0.29, 0.013, 1), (-0.15, 0.27, 0.012, 1)):
        twinkle(c, (x, z), r, THREAD, back=bool(b), form=form.torso)
    path = np.array(sewn.ARM)
    for side in (1, -1):
        for k, dz, r, col in ((2.4, 0.012, 0.017, GOLD), (3.6, -0.012, 0.014, THREAD), (4.4, 0.016, 0.016, MOON)):
            p = path[int(k)] * (1 - k % 1) + path[int(k) + 1] * (k % 1)
            twinkle(c, (side * p[0], p[2] + dz), r, col, form=c.form)


def moon(V, c, at, r, back, form):
    s = c.stamp(at, r, 22, back=back, form=form.torso)
    s.lay(GOLD, np.maximum(s.disc(0, 0, 1), -s.disc(0.46, 0.16, 0.80)) - 0.03)


def scarf(c):
    from lowpoly import villager as V
    c.felt(WINE, low=0.27)
    low = (c.z < 0.44) * (c.y < 0)
    c.mix(GOLD, 0.9 * low * V.smooth(0.0050, 0.0036, np.abs(c.z - 0.352)))
