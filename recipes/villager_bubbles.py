"""Bubbles, the axolotl: dreamy, imaginative, easily distracted. A sister of the
approved walking plushies (sewn.biped, plush.eye, stitched smile): a wide soft
head without ears or nose, three plump coral gills on each side, star freckles,
an upright rounded paddle of a tail; a roomy seafoam jumper with a wavy hem and
sewn-on bubbles.

Own manner, for later clips: looks up at the sky and forgets the way, gills
flutter one after another, trails a hand in the fountain.
"""

import math

import numpy as np
from mathutils import Vector

from lowpoly import plush, sewn

SKIN = ["#D69A7E", "#EDB69A", "#F9CDB4", "#FDDFCC", "#FFF0E5"]
CORAL = ["#BE5558", "#DA6F6C", "#EE8A82", "#F8A89C", "#FCCBC0"]
BLUSH = ["#D98577", "#EC9C8C", "#F6B2A2", "#FBC8BA", "#FEE0D6"]
FOAM = ["#5FA793", "#79BFAA", "#98D4C1", "#B9E5D7", "#DCF4EB"]
WAVE, PALE, STAR = "#5FAF9D", "#E9FAF3", "#E9776F"
MUZZLE, MIDDLE = plush.toward(0, -0.95, -0.27), (0, 0.012, 0.75)

STARS = [(0.0, 0.9, 0.024), (0.085, 0.915, 0.017), (-0.095, 0.9, 0.019), (0.045, 0.852, 0.014), (0.212, 0.705, 0.016), (0.188, 0.672, 0.0125), (-0.212, 0.705, 0.016), (-0.188, 0.672, 0.0125)]
BACK = [(0.0, 0.87, 0.027), (0.12, 0.83, 0.02), (-0.13, 0.85, 0.022), (0.06, 0.75, 0.02), (-0.08, 0.74, 0.024), (0.17, 0.72, 0.022), (-0.19, 0.74, 0.018), (0.0, 0.66, 0.018)]
SMILE = [(0.056, 0.690), (0.047, 0.6775), (0.032, 0.6695), (0.016, 0.6665), (0.0, 0.6655)]


def skull():
    def loaf(d, q):  # wider and a little lower than the bear's
        return (q.x, q.y * (0.97 if d.y < 0 else 1.0), q.z * (0.95 if d.z < 0 else 0.98))

    return plush.former(MIDDLE, (0.300, 0.234, 0.232), MUZZLE, shape=loaf, bumps=[
        (MUZZLE, (34, 18), (0, -0.026, -0.002), 2.2),
        (plush.toward(0.86, -0.36, -0.42), (34, 30), 0.026, 2), (plush.toward(-0.86, -0.36, -0.42), (34, 30), 0.026, 2),
        (plush.toward(0, -0.78, -0.63), (24, 13), (0, -0.026, 0.002), 2)])


RINGS = (0, 9, 17, 24, 32, 42, 56, 72, 88, 104, 120, 138, 158, 180)


def no_ear(net, s, hole, form):
    """Close the place where an ear would grow, round like the head beside it."""
    mid = sum((net.at[i] for i in hole), net.at[hole[0]] * 0) / len(hole)
    ring = [net.add(form.find_nearest(net.at[i].lerp(mid, 0.5))[0], {"Head": 1.0}) for i in hole]
    net.bridge("head", hole, ring)
    net.fan("head", ring, net.add(form.find_nearest(mid)[0], {"Head": 1.0}))


def tail(net, hole):
    """A rounded paddle that stands upright, thin from side to side."""
    sewn.brush(net, hole, [(0, 0.19, 0.262), (0, 0.235, 0.258), (0, 0.285, 0.27), (0, 0.34, 0.305), (0, 0.385, 0.352), (0, 0.42, 0.405), (0, 0.438, 0.44)],
               [0.056, 0.092, 0.126, 0.132, 0.102, 0.056], tip=99, flat=0.42)


def gill(V, at, way, length):
    """A plump stalk with three pairs of rounded, finger-like fronds along it."""
    at, way = np.array(at), np.array(way, float)
    way /= np.linalg.norm(way)
    side = np.cross(way, (0, 1, 0))
    side /= np.linalg.norm(side)
    p = lambda t, w=0.0, y=0.0: tuple(at + way * length * t + side * w + np.array([0, y + 0.03 * t * t, 0]))
    f = [V.tube([p(-0.15), p(0.4), p(0.75), p(1.0)], [0.032, 0.029, 0.025, 0.021], 4)]
    for q, w, r in ((0.29, 0.060, 0.0190), (0.55, 0.057, 0.0185), (0.80, 0.047, 0.0175)):  # rounded, finger-like fronds along it
        for s in (1, -1):
            f.append(V.tube([p(q), p(q + 0.09, s * 0.62 * w), p(q + 0.22, s * w)], [r, r, r], 3))
    return V.join(0.009, *f)


GILLS = (((0.195, 0.05, 0.9), (0.60, 0, 0.82), 0.225), ((0.27, 0.05, 0.795), (1.0, 0, 0.16), 0.235), ((0.255, 0.045, 0.685), (0.9, 0, -0.52), 0.21))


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
        V.smile(p, SMILE, top=None, r=0.0052)
        eyes(p, 0.146, 0.748)
    v = V.Villager("Bubbles", height=2.55, ao=0.2, joints={"Ear": (0.25, 0.05, 0.79), "Tail": (0, 0.17, 0.26)}, gait={"ear": 5.0, "tail": 9.0})
    v.plush(skull(), RINGS, no_ear, tail, face, tris=4000, middle=MIDDLE, build={"chest": 0.95, "hips": 0.97, "belly": 0.96, "arm": 0.93, "leg": 0.96})
    fan = V.join(0.004, *[gill(V, *g) for g in GILLS])
    v.wear("gillsL", lambda P: np.maximum(fan(P), -P[:, 0]), coral, tris=1500, rigid="Ear.L", step=0.0048)
    v.wear("gillsR", lambda P: np.maximum(fan(P * np.array([-1, 1, 1], np.float32)), P[:, 0]), coral, tris=1500, rigid="Ear.R", step=0.0048)

    # a jumper a size too big: straight sides and a hem that runs in waves
    room = V.join(0.03, V.lathe([(0.12, 0.226), (0.2, 0.222), (0.28, 0.205), (0.36, 0.170), (0.43, 0.145), (0.5, 0.125)], 0.9), V.grow(v.parts["leg"], 0.024))
    form, cuts = V.top(v, ease=0.022, sleeve=0.018, neck=0.53, cuff=0.284, rib=None, cuffs=(0.036, -0.002), blouse=0.004, k=0.022, body=room)

    def waves(P):
        a = np.arctan2(P[:, 0], -P[:, 1])
        return 0.182 + 0.03 * np.clip(P[:, 1] / (np.hypot(P[:, 0], P[:, 1]) + 1e-6), 0, 1) ** 2 + 0.008 * np.cos(8 * a) - P[:, 2]
    cuts[0] = waves
    form = V.band(form, waves, 0.03, 0.0015)
    jumper = V.join(0.008, V.cloth(form, cuts, thick=0.013), V.roll(0.512, 0.15, 0.036, 0.95, tilt=0.08, tall=0.85))
    jumper.split = form.split
    v.wear("jumper", jumper, lambda c: wool(c, waves), tris=2800, legs=0.6)
    v.fine((0, 0.34), 0.13, 1.35)
    v.close.append(((0, 0.72), 0.2, 1.25, True))
    v.paint(skin)
    v.build()
    return v


def star(V, c, at, r, turn, back=False):
    s = c.stamp(at, 1.0, turn, back=back, form=c.v.parts["skull"])
    s.lay(STAR, s.poly([(math.sin(math.pi * i / 5) * r * k, math.cos(math.pi * i / 5) * r * k) for i, k in enumerate([0.86, 0.52] * 5)]) - 0.30 * r, 0.0016)


def skin(c):
    from lowpoly import villager as V
    c.felt(SKIN, near=[((0, 0, 0.53), 0.2, 0.2), ((0, 0, 0.15), 0.12, 0.16)])
    for s in (1, -1):
        q = np.sqrt((c.x - s * 0.2) ** 2 + ((c.z - 0.688) * 1.2) ** 2)
        c.mix("#F79C8C", 0.4 * V.smooth(0.075, 0.0, q) * (c.y < 0))
    for i, (x, z, r) in enumerate(STARS):
        star(V, c, (x, z), r, (i * 37) % 50 - 25)
    for i, (x, z, r) in enumerate(BACK):
        star(V, c, (x, z), r, (i * 41) % 50 - 25, True)
    c.felt(BLUSH, 0.85 * V.smooth(0.10, 0.03, c.z))
    a, _, off = c.along_arm()
    c.felt(BLUSH, 0.85 * V.smooth(0.275, 0.33, a) * (off < 0.12) * (c.z < 0.45))
    rim = np.sqrt(((c.y - 0.315) / 0.135) ** 2 + ((c.z - 0.315) / 0.15) ** 2)
    c.felt(CORAL, V.smooth(0.70, 1.0, rim) * (c.y > 0.24) * (c.z < 0.5))


def coral(c):
    from lowpoly import villager as V
    c.felt(CORAL)
    P = np.column_stack([np.abs(c.x), c.y, c.z])
    d = np.full(len(P), 9.0)
    for at, way, n in GILLS:
        w = np.array(way) / np.linalg.norm(way)
        q = P - np.array(at)
        t = np.clip(q @ w, 0, n)
        d = np.minimum(d, np.hypot(*(q - t[:, None] * w)[:, [0, 2]].T))
    c.felt(BLUSH, 0.9 * V.smooth(0.022, 0.060, d))


def bubble(V, c, at, r, back=False, form=None):
    s = c.stamp(at, r, back=back, form=form)
    d = np.hypot(s.a, s.b) - 1
    s.lay(WAVE, np.abs(d) - 0.17)
    s.lay("#F6FFFC", np.abs(d) - 0.10)
    s.lay("#CDEFF0", d + 0.17, k=0.85)
    s.lay("#FFD0C6", np.maximum(d + 0.17, -s.disc(-0.24, 0.24, 0.92)), k=0.85)
    s.lay("#FFFFFF", s.line([(-0.5, 0.16), (-0.38, 0.40), (-0.14, 0.52)], 0.1))


def wool(c, waves):
    from lowpoly import villager as V
    c.felt(FOAM, low=0.27, near=[((0, 0, 0.56), 0.16, 0.2)])
    a = c.on_arm()
    u, _ = c.torso_uv(r=0.2)
    s, t = c.sleeve_uv(0.07)
    neck = V.smooth(0.478, 0.482, c.z) * (a < 0.5)
    up = -waves(c.P)
    for lo, hi, col in ((-0.03, 0.017, WAVE), (0.017, 0.029, PALE), (0.029, 0.041, WAVE)):
        c.mix(col, 0.9 * V.smooth(lo - 0.001, lo + 0.001, up) * V.smooth(hi + 0.001, hi - 0.001, up) * (1 - a))
    c.mix(WAVE, 0.9 * V.smooth(0.243, 0.245, t) * a)
    c.tone(neck * V.ribs(u, 0.0314, 0.1))
    for x, z, r in ((-0.05, 0.335, 0.052), (0.075, 0.375, 0.034), (0.055, 0.292, 0.022), (-0.135, 0.395, 0.02), (0.145, 0.31, 0.017), (-0.135, 0.28, 0.018), (0.0, 0.415, 0.015)):
        bubble(V, c, (x, z), r)
    for x, z, r in ((0.06, 0.37, 0.046), (-0.075, 0.40, 0.03), (-0.115, 0.32, 0.022), (0.145, 0.315, 0.02), (-0.03, 0.445, 0.016)):
        bubble(V, c, (x, z), r, True)
