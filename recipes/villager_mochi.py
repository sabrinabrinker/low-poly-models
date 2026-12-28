"""Mochi, the bear cub: sleepy, cuddly, wide awake for food. The approved walking
bear (recipes/plush_walk_bear.py: its skull, ears, tail and face) in cream with
cocoa ears, a little rounder, in a butter-yellow jumper with a slice of toast.

Own manner, for later clips: nods off on benches, rubs an eye, looks up at once
when there is something to eat.
"""

import numpy as np

CREAM = ["#C5A27A", "#DCBE97", "#ECD5B3", "#F6E6CE", "#FDF4E6"]
BUTTER = ["#CB9A45", "#E3B95E", "#F2D07C", "#F9E09F", "#FFF0C6"]
COCOA = ["#5C4034", "#765445", "#8F6957", "#A9836F", "#C2A08D"]
PEACH = ["#CF9A80", "#E3B296", "#F1C7AC", "#F8D9C3", "#FDE9DA"]
EAR = (0.207, 0.02, 0.928), (-6, 27, 14)  # where the bear's ears are set
TOAST = dict(at=(0, 0.335), size=0.078, turn=-7)


# the bear's smile, a little wider and higher at its corners
LIPS = [(0.058, 0.686), (0.050, 0.6735), (0.037, 0.6645), (0.022, 0.6615), (0.009, 0.6645), (0.0, 0.6715)]


def build(V):
    bear = V.approved("bear")

    def face(p):
        V.felt_nose(p, 0.722)
        V.smile(p, LIPS)
        V.button_eyes(p, 0.130, 0.748, sides=16)
    v = V.Villager("Mochi", height=2.55, ao=0.2)
    v.plush(bear.skull(), bear.RINGS, bear.ear, bear.tail, face, tris=4600, build={"chest": 0.95, "hips": 0.98, "belly": 0.98, "arm": 0.94})
    form, cuts = V.top(v, ease=0.022, sleeve=0.022, hem=0.19, back=0.215, neck=0.53, side=0.2, cuff=0.284, rib=(0.036, -0.003), cuffs=(0.034, -0.008), blouse=0.006, k=0.022, body=V.grow(v.parts["leg"], 0.026))
    jumper = V.join(0.008, V.cloth(form, cuts, thick=0.013), V.roll(0.517, 0.143, 0.033, 0.95, tilt=0.06, tall=0.95))
    jumper.split = form.split
    v.wear("jumper", jumper, wool, tris=3000, legs=0.6)
    patch = V.patch(v, form, TOAST["at"], TOAST["size"], V.TOAST, 0.009, TOAST["turn"], grow=0.06)
    v.wear("toast", patch, lambda c: (c.fill("#A9693A"), V.toast(c, **TOAST, form=form)), tris=320, legs=0.6)
    v.fine((0, 0.335), 0.1, 1.4)
    v.close.append(((0, 0.7), 0.15, 1.3, True))
    v.paint(fur)
    v.build()
    return v


def fur(c):
    from lowpoly import villager as V
    c.felt(CREAM, near=[((0, 0, 0.53), 0.2, 0.2), ((0, 0, 0.15), 0.12, 0.16)])
    c.felt("cream", c.panel("muzzle"), low=0.42, span=0.46)
    c.felt(COCOA, c.ear(*EAR, (0, 0.0, 0.032), (0.114, 0.085, 0.086), edge=0.004))
    c.felt(PEACH, c.ear(*EAR, (0, 0.022), (0.059, 0.052), front=0.02), low=0.4, span=0.25)
    c.felt(PEACH, c.panel("soleL", "soleR"), low=0.5, span=0.2)
    for s in (1, -1):  # the faintest warmth on the cheeks
        q = np.sqrt((c.x - s * 0.185) ** 2 + ((c.z - 0.688) * 1.25) ** 2)
        c.mix("#F4B79A", 0.38 * V.smooth(0.062, 0.0, q) * (c.y < 0))


def wool(c):
    from lowpoly import villager as V
    c.felt(BUTTER, low=0.27, span=0.45, near=[((0, 0, 0.56), 0.16, 0.2)])
    a = c.on_arm()
    u, w = c.torso_uv(r=0.2)
    s, t = c.sleeve_uv(0.07)
    ring = c.z > 0.483
    hem = 0.19 + 0.01 * (np.abs(c.x) / np.hypot(c.x, c.y)) ** 2 + 0.025 * np.clip(c.y / np.hypot(c.x, c.y), 0, 1) ** 2
    band = np.maximum(V.smooth(0.040, 0.036, w - hem) * (1 - a), V.smooth(0.248, 0.252, t) * a)
    band = np.where(ring & (a < 0.5), 1.0, band)
    plain = V.knit(u, w, 0.0393, 0.07) * (1 - a) + V.knit(s, t, 0.0366, 0.07) * a
    rib = np.where(ring & (a < 0.5), V.ribs(u, 0.0314, 0.1), V.ribs(u, 0.0314, 0.1) * (1 - a) + V.ribs(s, 0.0275, 0.1) * a)
    c.tone(plain * (1 - band) + rib * band)
