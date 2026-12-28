"""Miso, the marmalade cat: playful, curious, a little mischievous. A sibling of
the approved walking plushies (sewn.biped, button eyes, felt nose, stitched smile):
a broad round head with wide-set round-tipped triangle ears, marmalade stripes, one
cream paw, a long upright tail with a cream tip, and a smile that is higher on one
side. A teal cardigan with embroidered oranges.

Own manner, for later clips: peeks round corners, tilts the head at strangers,
the tail tip flicks before any mischief.
"""

import math

import numpy as np
from mathutils import Euler, Vector

from lowpoly import plush, sewn

ORANGE = ["#C07A48", "#D9965F", "#EBB07C", "#F5C99D", "#FCE0C2"]
MARMALADE = ["#A0562B", "#B96A38", "#CB7E4A", "#DB9765", "#E9B288"]
TEAL = ["#3F7C7C", "#569797", "#72B0AE", "#98C9C5", "#C2E0DC"]
MUZZLE, MIDDLE = plush.toward(0, -0.93, -0.33), (0, 0.01, 0.75)
EAR = (0.165, 0.015, 0.885), (-4, 24, 10)
TAIL = [(0, 0.196, 0.27), (0.004, 0.25, 0.262), (0.02, 0.305, 0.276), (0.042, 0.345, 0.318), (0.06, 0.36, 0.375), (0.068, 0.355, 0.435), (0.064, 0.345, 0.49), (0.056, 0.342, 0.528), (0.053, 0.342, 0.54)]


def skull():
    def broad(d, q):
        return (q.x * (1 - 0.05 * max(0.0, d.z)), q.y * (0.97 if d.y < 0 else 1.0), q.z * (0.95 if d.z < 0 else 0.98))

    return plush.former(MIDDLE, (0.272, 0.23, 0.236), MUZZLE, shape=broad, bumps=[
        (plush.toward(0.15, -0.92, -0.35), (13, 12), (0, -0.032, 0), 2.2), (plush.toward(-0.15, -0.92, -0.35), (13, 12), (0, -0.032, 0), 2.2),
        (plush.toward(0, -0.78, -0.63), (24, 13), (0, -0.026, 0.002), 2),
        (plush.toward(0.88, -0.36, -0.36), (32, 28), 0.036, 2), (plush.toward(-0.88, -0.36, -0.36), (32, 28), 0.036, 2)])


def lip(k):
    return lambda a: k * (21 - 4.5 * abs(math.sin(math.radians(a))) ** 2)


RINGS = (0, lip(0.38), lip(0.75), lip(1.0), lip(1.3), 41, 56, 72, 88, 104, 120, 138, 158, 180)


def ear(net, s, hole, form):
    """A short broad triangle with a round tip."""
    def soft(t):
        return math.sqrt(max(0.03, 1 - (max(0.0, t - 0.55) / 0.455) ** 2))

    def width(t):
        return 0.108 * (1 - 0.52 * plush.smoothstep(0.1, 1.1, t)) * soft(t)

    def thick(t):
        return 0.052 * (1 - 0.3 * t) * soft(t)

    turn = Euler([math.radians(a) for a in EAR[1]], "XYZ").to_matrix()
    place = sewn.blade(EAR[0], turn, 0.19, width, thick, dish=0.35, fill=(0.55, 0.88), root=0.3)
    sewn.leaf(net, s, hole, form, place, (0.1, 0.27, 0.47, 0.65, 0.81, 0.92, 0.985), MIDDLE, lining=(2, 4))


def tail(net, hole):
    sewn.brush(net, hole, TAIL, [0.052, 0.046, 0.045, 0.046, 0.048, 0.048, 0.043, 0.026], tip=5)


def build(V):
    def face(p):
        V.felt_nose(p, 0.716, (0.031, 0.021, 0.021), wide=0.4, ramp="rose")
        plush.stitch(p, [(0, 0.699), (0, 0.668)], 0.0049, flat=0.6, blunt=True)
        p.bind("Head")
        # cheeky: the villager's left corner goes higher and further out
        plush.stitch(p, [(-0.043, 0.673), (-0.036, 0.663), (-0.026, 0.658), (-0.014, 0.659), (-0.006, 0.664), (0, 0.6715),
                         (0.007, 0.663), (0.017, 0.658), (0.031, 0.6585), (0.044, 0.667), (0.053, 0.682)], 0.0051, flat=0.6)
        p.bind("Head")
        V.button_eyes(p, 0.128, 0.757, sides=16)
    v = V.Villager("Miso", height=2.6, ao=0.2, joints={"Ear": (0.17, 0.015, 0.93), "Tail": (0, 0.17, 0.265)}, gait={"ear": 4.0})
    v.plush(skull(), RINGS, ear, tail, face, tris=4600, middle=MIDDLE, build={"chest": 0.92, "hips": 0.95, "belly": 0.94, "arm": 0.93, "leg": 0.97})
    form, cuts = V.top(v, ease=0.02, sleeve=0.02, hem=0.2, back=0.215, side=0.21, neck=0.525, cuff=0.276, rib=(0.032, -0.002), cuffs=(0.032, -0.006), blouse=0.005, k=0.022, body=V.grow(v.parts["leg"], 0.022))
    band = V.pocket(form, 0, 0.3645, (0.029, 0.155), 0.007, 0.012)
    coat = V.join(0.006, V.cloth(form, cuts, thick=0.013), V.roll(0.512, 0.142, 0.024, 0.95, tilt=0.06))
    coat.split = form.split
    v.wear("cardigan", coat, wool, tris=2800, legs=0.6)
    v.wear("placket", V.both(band), lambda c: (c.felt(TEAL, low=0.36), c.tone(V.ribs(c.z, 0.0157, 0.06))), tris=300, legs=0.6)
    for z in (0.455, 0.385, 0.315, 0.245):
        v.button((0, z), 0.0165, "#F0A45C", holes=2)
    v.fine((0, 0.33), 0.17, 1.25)
    v.close.append(((0, 0.7), 0.15, 1.3, True))
    v.paint(fur)
    v.build()
    return v


def fur(c):
    from lowpoly import villager as V
    c.felt(ORANGE, near=[((0, 0, 0.53), 0.2, 0.2), ((0, 0, 0.15), 0.12, 0.16)])
    head = c.v.parts["skull"]

    def stripe(at, pts, w, **kw):
        s = c.stamp(at, 1.0, form=head, **kw)
        c.felt(MARMALADE, s.near * V.smooth(0.003, -0.003, s.line(pts, w)))
    # forehead: three soft bars; cheeks: two on each side; back of the head: three
    stripe((0, 0.9), [(0, 0.055), (0, 0.01), (0, -0.034)], [0.014, 0.016, 0.006])
    for m in (1, -1):
        stripe((m * 0.062, 0.905), [(m * 0.004, 0.045), (0, 0.01), (-m * 0.006, -0.018)], [0.012, 0.013, 0.005])
        for z, drop in ((0.728, 0.004), (0.683, -0.004)):
            stripe((m * 0.232, z), [(m * 0.06, drop * 2), (m * 0.012, drop), (-m * 0.03, 0)], [0.014, 0.012, 0.004])
    for z, w in ((0.9, 0.07), (0.835, 0.1), (0.77, 0.075)):
        stripe((0, z), [(-w, 0.012), (0, 0), (w, 0.012)], [0.005, 0.016, 0.005], back=True)
    # tail and legs: rings, broad and even
    s, _, _ = V.along_arm(c.P, TAIL)
    on = V.smooth(0.2, 0.215, c.y) * (c.z < 0.6)
    ring = sum(V.smooth(0.0145, 0.0105, np.abs(s - q)) for q in (0.075, 0.13, 0.185))
    c.felt(MARMALADE, on * ring)
    c.felt("cream", on * V.smooth(0.235, 0.241, s), low=0.38, span=0.46)
    outer = V.smooth(0.115, 0.14, np.abs(c.x)) * (c.z < 0.25)
    c.felt(MARMALADE, outer * (V.smooth(0.0125, 0.0085, np.abs(c.z - 0.155)) + V.smooth(0.0125, 0.0085, np.abs(c.z - 0.105))))
    c.felt("cream", c.panel("muzzle"), low=0.38, span=0.46)
    c.felt("rose", c.ear(*EAR, (-0.006, 0.08), (0.045, 0.062), front=0.012), low=0.4, span=0.25)
    a, _, off = c.along_arm()
    c.felt("cream", (c.x < 0) * (off < 0.085) * (c.z < 0.42) * V.smooth(0.2, 0.21, a), low=0.38, span=0.46)  # the one cream paw


def wool(c):
    from lowpoly import villager as V
    c.felt(TEAL, near=[((0, 0, 0.56), 0.16, 0.2)])
    a = c.on_arm()
    u, w = c.torso_uv(r=0.2)
    s, t = c.sleeve_uv(0.07)
    ring = c.z > 0.49
    low = 0.2 + 0.01 * (np.abs(c.x) / np.hypot(c.x, c.y)) ** 2 + 0.015 * np.clip(c.y / np.hypot(c.x, c.y), 0, 1) ** 2
    band = np.maximum(V.smooth(0.036, 0.032, w - low) * (1 - a), V.smooth(0.241, 0.245, t) * a)
    band = np.where(ring & (a < 0.5), 1.0, band)
    c.tone(band * np.where(ring & (a < 0.5), V.ribs(u, 0.0314, 0.09), V.ribs(u, 0.0314, 0.09) * (1 - a) + V.ribs(s, 0.0275, 0.09) * a))
    c.tone((1 - band) * (V.ribs(w, 0.026, 0.025) * (1 - a) + V.ribs(t, 0.026, 0.025) * a))
    for back, spots in ((False, [(0.085, 0.43, 0), (-0.09, 0.355, 12), (0.1, 0.285, -14), (-0.085, 0.272, 5)]), (True, [(0.07, 0.43, 0), (-0.075, 0.385, 14), (0.115, 0.32, -8), (-0.12, 0.29, 6)])):
        for x, z, turn in spots:
            orange(c, (x, z), 0.0245, turn, back=back)


def orange(c, at, size, turn=0, **kw):
    """A sewn orange: fruit, one leaf, a stalk's dimple and a shine."""
    s = c.stamp(at, size, turn, **kw)
    s.sew("#6E9A58", s.disc(0.5, 1.12, 0.52, 0.25, 28), 40)
    s.sew("#F2A04E", s.disc(0, 0, 1), 25)
    s.lay("#B8652C", s.disc(0, 0.62, 0.11))
    s.lay("#FBD19A", s.disc(-0.42, 0.25, 0.13, 0.24, -25))
