"""Clover, the deer: gentle, thoughtful, loves everything that grows. A sister of
the approved walking plushies (sewn.biped, plush.eye, felt nose, stitched smile):
round head with a short soft muzzle, wide ears that stand out sideways, white
freckles, a small rounded tuft; ribbed green bib overalls with daisies over a
cream blouse.

Own manner, for later clips: reads outside, bends to look at flowers, follows a
butterfly with the eyes; the ears turn towards sounds one at a time.
"""

import math

import numpy as np
from mathutils import Euler, Vector

from lowpoly import plush, sewn

FUR = "caramel"
SAGE = ["#67875C", "#7F9F72", "#98B78A", "#B4CDA7", "#D3E3CB"]
MILK = ["#CDB692", "#E6D4B6", "#F6EAD3", "#FCF5E7", "#FFFCF6"]
TUFT = ["#6A4630", "#875C40", "#A37353", "#BC8F70", "#D5B198"]
SAGE_DARK, WHITE = "#7C9B70", "#FFF9EC"
MUZZLE, MIDDLE = plush.toward(0, -0.93, -0.31), (0, 0.012, 0.75)

FRECKLES = [(0.0, 0.905), (0.062, 0.93), (-0.068, 0.922), (0.1, 0.872), (-0.104, 0.866), (0.036, 0.856), (-0.036, 0.848)]
BACK = [(0.05, 0.9), (-0.07, 0.865), (0.13, 0.83), (-0.01, 0.805), (-0.15, 0.775), (0.08, 0.735), (0.17, 0.72), (-0.07, 0.7), (-0.12, 0.93), (0.01, 0.66)]


def skull():
    def crown(d, q):  # round, a touch narrower on top than the bear's
        return (q.x * (1 - 0.05 * max(0.0, d.z) ** 1.3), q.y * (0.96 if d.y < 0 else 1.0), q.z * (0.94 if d.z < 0 else 1.0))

    return plush.former(MIDDLE, (0.268, 0.234, 0.24), MUZZLE, shape=crown, bumps=[
        (MUZZLE, (25, 19), (0, -0.064, -0.004), 2.2), (plush.toward(0, -0.94, -0.25), (15, 12), (0, -0.032, -0.002), 2),
        (plush.toward(0.86, -0.36, -0.42), (34, 30), 0.028, 2), (plush.toward(-0.86, -0.36, -0.42), (34, 30), 0.028, 2),
        (plush.toward(0, -0.78, -0.63), (24, 13), (0, -0.03, 0.002), 2),
        (plush.toward(0, -0.8, 0.6), (46, 26), 0.014, 2)])


def lip(k):  # narrower and a little higher than the bear's
    return lambda a: k * (21 - 1.5 * abs(math.sin(math.radians(a))) ** 2)


RINGS = (0, lip(0.38), lip(0.75), lip(1.0), lip(1.24), 41, 56, 72, 88, 104, 120, 138, 158, 180)


def ear(net, s, hole, form):
    """A broad soft leaf that stands out sideways."""
    def soft(t):
        return math.sqrt(max(0.03, 1 - (max(0.0, t - 0.42) / 0.585) ** 2))

    def width(t):
        return 0.086 * (0.62 + 0.38 * plush.smoothstep(0.0, 0.45, t)) * soft(t)

    def thick(t):
        return 0.05 * (1 - 0.25 * t) * soft(t) ** 0.8

    turn = Euler([math.radians(a) for a in (4, 60, 0)], "XYZ").to_matrix()
    place = sewn.blade((0.2, 0.025, 0.862), turn, 0.27, width, thick, dish=0.35, fill=(0.6, 0.9), root=0.3, bend=lambda q: Vector((q.x + 0.5 * q.z**2, q.y, q.z)),
                       inner=lambda t: 0.7 - 0.25 * plush.smoothstep(0.4, 0.15, t) - 0.3 * plush.smoothstep(0.55, 0.9, t))
    sewn.leaf(net, s, hole, form, place, (0.1, 0.28, 0.48, 0.66, 0.82, 0.925, 0.985), MIDDLE, lining=(2, 5))


def tail(net, hole):
    """A short upturned scut, white at the end."""
    sewn.brush(net, hole, [(0, 0.196, 0.276), (0, 0.226, 0.3), (0, 0.25, 0.334), (0, 0.262, 0.366), (0, 0.266, 0.384)], [0.055, 0.056, 0.046, 0.028], tip=1)


# half of the mouth: small and gentle
LIPS = [(0.043, 0.679), (0.037, 0.6685), (0.027, 0.663), (0.015, 0.663), (0.006, 0.667), (0.0, 0.672)]


def build(V):
    def face(p):
        V.felt_nose(p, 0.717, (0.036, 0.024, 0.025), wide=0.24)
        V.smile(p, LIPS, top=0.698, r=0.0049)
        V.button_eyes(p, 0.126, 0.76, sides=16)
    v = V.Villager("Clover", height=2.66, ao=0.2, joints={"Ear": (0.21, 0.025, 0.866), "Tail": (0, 0.17, 0.27)}, gait={"ear": 5.0})
    v.plush(skull(), RINGS, ear, tail, face, tris=3870, middle=MIDDLE, patch=(0.118, 0.12, 0.325),
            build={"chest": 0.92, "hips": 0.92, "belly": 0.93, "arm": 0.92, "leg": 0.95, "foot": 0.97})
    tuft = V.join(0.014,  # two plump locks, brushed to one side
                  V.tube([(-0.03, -0.02, 0.965), (-0.008, -0.055, 1.008), (0.036, -0.09, 1.008), (0.066, -0.105, 0.985)], [0.046, 0.046, 0.036, 0.02], 5),
                  V.tube([(-0.034, -0.02, 0.965), (-0.056, -0.06, 0.99), (-0.078, -0.09, 0.97)], [0.04, 0.034, 0.02], 5))
    v.wear("tuft", tuft, lambda c: c.felt(TUFT), tris=300, rigid="Head")

    # cream blouse: full sleeves gathered at the wrist, a round collar
    under, cuts = V.top(v, ease=0.013, sleeve=0.016, blouse=0.01, hem=0.27, neck=0.525, cuff=0.262, rib=None, cuffs=(0.026, -0.005), k=0.04)
    v.wear("blouse", V.cloth(under, cuts, thick=0.011), linen, tris=1560)

    # the green overalls: bib, straps, turned-up legs, a pocket
    form, cuts = V.trousers(v, under, ease=0.014, leg_r=0.09, ankle_r=0.092, hem=0.108, room=0.017, waist=0.33, bib=(0.09, 0.44, 0.024), bib_back=(0.085, 0.42, 0.03),
                            strap=(0.092, 0.019), cuffs=(0.03, 0.007), seat=0.006, neck=0.1)
    apart, legs, trunk = V.cut(form, V.egg((0, 0, 0.098), (0.024, 0.3, 0.052)), 0.02), v.parts["leg"], v.parts["trunk"]
    form = V._like(lambda P: np.minimum(apart(P), np.minimum(legs(P), trunk(P)) - 0.009), form)  # daylight between the legs, the skin stays covered
    v.wear("overalls", V.cloth(form, cuts, thick=0.013, deep=0.026), ribbed, tris=1920, arms=0)
    v.wear("pocket", V.pocket(form, 0, 0.386, (0.05, 0.032), 0.008, 0.014), ribbed, tris=180)
    v.wear("collar", V.collar(under.torso, lift=0.02, width=0.07, front=0.001, neck_z=0.515, r0=0.122, k=0.045), lambda c: c.felt(MILK, low=0.35), tris=420)
    for s in (1, -1):
        v.button((s * 0.078, 0.424), 0.0165, "#D9A877", holes=2)
    v.button((0, 0.478), 0.0125, "#D9A877", holes=2)
    v.fine((0, 0.36), 0.14, 1.35)
    v.close.append(((0, 0.7), 0.15, 1.3, True))
    v.paint(fur)
    v.build()
    return v


def fur(c):
    from lowpoly import villager as V
    c.felt(FUR, near=[((0, 0, 0.53), 0.2, 0.2), ((0, 0, 0.15), 0.12, 0.16)])
    c.felt("cream", c.panel("muzzle", "tailtip"), low=0.38, span=0.46)
    c.felt("rose", c.ear((0.2, 0.025, 0.862), (4, 60, 0), (0, 0.15), (0.05, 0.088), bend=0.5, front=0.012), low=0.4, span=0.25)
    c.felt("cocoa", V.smooth(0.072, 0.045, c.z), low=0.3, span=0.45)  # little hoofs, dyed in like the fox's paws
    c.felt(SAGE, V.smooth(0.05, 0.035, np.abs(c.x)) * V.smooth(0.104, 0.11, c.z) * (c.z < 0.2), low=0.2)  # inside the trousers, where the legs part
    for back, spots in ((False, FRECKLES), (True, BACK)):
        for i, at in enumerate(spots):
            s = c.stamp(at, 1.0, back=back, form=c.v.parts["skull"])
            s.lay(WHITE, s.disc(0, 0, (0.0145, 0.0115, 0.013)[i % 3]), 0.003)
    for s in (1, -1):
        for x, z, r in ((0.183, 0.69, 0.0085), (0.156, 0.672, 0.0075), (0.19, 0.66, 0.007)):
            q = c.stamp((s * x, z), 1.0, form=c.v.parts["skull"])
            q.lay(WHITE, q.disc(0, 0, r), 0.0025)


def linen(c):
    from lowpoly import villager as V
    c.felt(MILK, low=0.33, near=[((0, 0, 0.56), 0.16, 0.15)])
    u, w = c.sleeve_uv(0.07)
    c.tone(c.on_arm() * V.ribs(u, 0.036, 0.05) * V.smooth(0.15, 0.2, w))  # gathers above the cuff


def ribbed(c):
    from lowpoly import villager as V
    c.felt(SAGE, low=0.27)
    low = V.smooth(0.25, 0.2, c.z)
    u1, _ = c.torso_uv(r=0.18)
    u2, _ = c.leg_uv(0.09)
    c.tone((V.wales(u1, 0.0283, 0.09) * (1 - low) + V.wales(u2, 0.0283, 0.09) * low))  # broad, simple ribs
    c.mix(SAGE_DARK, 0.7 * V.smooth(0.004, 0.0025, np.abs(c.z - 0.322)) * (c.z > 0.3))
    for x, z, r, t in ((0.0, 0.382, 0.029, 8), (0.1, 0.278, 0.024, 20), (-0.112, 0.262, 0.027, -12), (0.135, 0.178, 0.021, 5), (-0.125, 0.168, 0.02, 25), (0.03, 0.238, 0.017, 0)):
        V.daisy(c, (x, z), r, turn=t, leaf="#6E9660" if r > 0.022 else None)
    for x, z, r, t in ((-0.11, 0.27, 0.025, 14), (0.115, 0.24, 0.022, 40), (0.12, 0.17, 0.02, 9), (-0.12, 0.175, 0.018, 9)):
        V.daisy(c, (x, z), r, turn=t, back=True, leaf="#6E9660" if r > 0.022 else None)
