"""The gate of Flower Hill: two fieldstone piers, an arch of climbing roses and two picket doors.

Three pieces, each at its own origin (GROUPS): HillGate stands still, HillDoor is one leaf with its hinge
at the origin (the second leaf is the same one turned by 180 degrees), HillNotice hangs on the closed doors.
Blender studs, front to -Y; Roblox is (-x, z, y).
"""
import math
import random

import cart
import market
import petal_pine
import woodland
from mathutils import Matrix, Vector

from lowpoly import architecture as arch

TINT = {**cart.TINT, **woodland.TINT, "Stone": "#CFC2AE", "Rock": "#B9A893", "Rose": "#E9929F", "Blush": "#F7CBD0", "White": "#FFF8EA", "Accent": "#8DB596", "Clay": "#D3926F", "Soil": "#7D5A43"}
PIER, WIDE, TALL = 4.95, 1.70, 4.70  # middle of a pier, its width, its height without the cap
HINGE, LEAF = 3.98, 3.90  # the doors
SIGN = ((0, -1.42, 8.72), 3.0)
NOTICE = ((0, -0.42, 2.55), 1.62, 0.98)
SOLID = [((s * PIER, 0, 2.6), (1.9, 1.9, 5.2)) for s in (-1, 1)] + [((s * 5.15, -1.95, 0.8), (1.6, 1.6, 1.6)) for s in (-1, 1)]


def bow(t, r=0.0, y=0.0):
    """The arch: t runs 0..1 from the left pier to the right one, r stands off it."""
    a = math.pi * (1 - t)
    return Vector(((4.72 + r) * math.cos(a), y, 5.05 + (3.75 + r) * max(0.0, math.sin(a)) ** 0.86))


def pier(b, x, rng):
    high = TALL / 5
    for k in range(5):
        z, w = k * high, WIDE + 0.05 * math.sin(3 * k + x)
        cut = (0.60, 0.42, 0.54, 0.38, 0.58)[k if x > 0 else 4 - k]
        for i, (q, side) in enumerate(((cut, -1), (1 - cut, 1))):
            long, off = w * q - 0.05, side * w * (1 - q) / 2
            size, at = ((long, w, high - 0.05), (x + off, 0, z)) if k % 2 else ((w, long, high - 0.05), (x, off, z))
            b.use("Rock" if (k * 2 + i + (x > 0)) % 3 == 0 else "Stone").board(size, at, bevel=0.13).coat(rng.uniform(0.78, 0.90), 0.97, 0.10)
    b.use("Rock").p.box((WIDE - 0.22, WIDE - 0.22, TALL), at=(x, 0, 0), color="")  # mortar in the joints
    b.tone(0.50)
    b.use("Stone").board((WIDE + 0.42, WIDE + 0.42, 0.42), (x, 0, TALL), bevel=0.13).coat(0.92, 0.99, 0.10)
    for u, v, r, k in ((0.62, -0.55, 0.42, 1), (0.42, 0.62, 0.34, 2)):
        woodland.dome(b, "Moss" if k == 1 else "MossLight", lambda p, q, h, u=u, v=v: Vector((x + math.copysign(u, x) + p, v + q, TALL + 0.41 + h)), r, 0.13, 0.12, k)


def rose(b, at, r, ch, turn=0.0, up=0.0):
    m = b.mark()
    petal_pine.rose(b, (0, 0, 0), r, ch)
    b.place(m, Matrix.Translation(at) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Rotation(-up, 4, "X"))


def frame(b):
    rng = random.Random(12)
    for s in (-1, 1):
        pier(b, s * PIER, rng)
    n = 20
    for y in (-0.62, 0.62):  # two bows with slats across, under the leaves
        b.use("Trim").beam([(tuple(bow(i / n, -0.42, y)), 0.14, 0.17) for i in range(n + 1)], (0, 1, 0), lambda i: tuple((bow(i / n) - Vector((0, 0, 5.0))).normalized()), bevel=0.05).coat(0.93)
    for i in range(1, 16):
        p = bow(i / 16, -0.42)
        b.use("Trim").beam([((p.x, y, p.z), 0.13, 0.07) for y in (-0.60, 0.60)], tuple((bow(i / 16 + 0.01) - bow(i / 16 - 0.01)).normalized()), tuple((p - Vector((0, 0, 5.0))).normalized()), bevel=0.03).coat(0.88)
    spots = [(i / 17, 0.72 + 0.06 * math.sin(2.3 * i)) for i in range(18)]
    for i, (t, r) in enumerate(spots):  # roses all over the arch
        c = bow(t, 0.26 + 0.05 * math.sin(3.1 * i))
        b.foliage(tuple(c), (r * 0.98, 0.98, r * 0.76), 34, 0.46, low=-0.75)
        way = (c - Vector((0, 0, 5.0))).normalized()
        for k in range(5):
            look, a = (0.0, math.pi)[k % 2], rng.uniform(-0.55, 0.55)
            e = Vector((way.z, 0, -way.x))
            at = c + e * a + way * rng.uniform(-0.12, 0.42) + Vector((0, -0.93 if look == 0 else 0.93, 0))
            if look == 0 and abs(at.x) < 3.3 and at.z < 9.45:
                continue  # the board hangs here
            rose(b, tuple(at), rng.uniform(0.25, 0.37), ("Rose", "Blush", "Rose", "White")[(i + k // 2) % 4], look + 0.25 * way.x, 0.22)
        top = c + way * r * 0.74
        rose(b, tuple(top), 0.32, ("Blush", "Rose", "White")[i % 3], 0.0 if i % 2 else math.pi, 0.95)
    for s in (-1, 1):  # a rose bush climbs the outer side of each pier
        for i, (x, y, z, r) in enumerate(((6.05, 0.15, 0.75, 0.95), (6.0, -0.35, 1.95, 0.72), (5.95, 0.25, 3.05, 0.68), (5.98, -0.10, 4.15, 0.70), (5.72, 0.0, 5.15, 0.66))):
            b.foliage((s * x, y, z), (0.62 * r + 0.12, r, r), 32, 0.44, low=-0.85)
            for k, (look, a, h) in enumerate(((0.0, 0.0, 0.1), (math.pi, 0.1, -0.1), (s * math.pi / 2, 0.0, 0.25))):
                d = Vector((math.sin(look), -math.cos(look), 0))
                rose(b, (s * x + d.x * (0.62 * r + 0.10) + 0.2 * a, y + d.y * (r * 0.96), z + h), 0.25 + 0.04 * (k + i) % 0.1 + 0.03, ("Rose", "White", "Blush")[(i + k) % 3], look, 0.15)
        petal_pine.pot(b, (s * 5.15, -1.95, 0.0), 0.72, 1.05)
        b.foliage((s * 5.15, -1.95, 1.12), (0.66, 0.66, 0.44), 26, 0.36, low=-0.2)
        for k in range(7):
            g = 0.5 + k * 2.4
            q = 0.12 + 0.075 * k
            b.flower((s * 5.15 + q * math.cos(g), -1.95 + q * math.sin(g), 1.28), 0.27, ("White", "Butter", "Lilac")[k % 3], "Honey" if k % 3 != 1 else "Cocoa", lean=(0.5 * math.cos(g), 0.5 * math.sin(g)), stem=0.42 - 0.03 * k, n=7)
    (x, y, z), half = SIGN
    market.name_board(b, (x, y, z), half, "Cocoa", rim="Honey", high=0.74, back=-0.5)
    for s in (-1, 1):  # a daisy at both ends of the name
        daisy(b, (s * (half + 0.12), y - 0.10, z + 0.62), 0.40)


def daisy(b, at, r, ch="White", n=9, look=-1):
    """A flat wooden daisy that looks to -Y, or to +Y when look is 1."""
    for i in range(n):
        g = math.tau * i / n
        b.use(ch).p.sphere(r=1.0, detail=1, at=(at[0] + 0.60 * r * math.cos(g), at[1], at[2] + 0.60 * r * math.sin(g)), rot=(0, -math.degrees(g), 0), scale=(0.42 * r, 0.05 + 0.05 * r, 0.21 * r), color="").smooth()
        b.tone(lambda co, m: 0.86 + 0.1 * abs(m.y))
    b.use("Butter").p.sphere(r=1.0, detail=1, at=(at[0], at[1] + 0.03 * look, at[2]), scale=(0.27 * r, 0.07 + 0.09 * r, 0.27 * r), color="").smooth()
    b.tone(lambda co, m: 0.78 + 0.16 * m.z)


def picket(w, h, k=5):
    return [(-w / 2, 0), (w / 2, 0)] + [(w / 2 * math.cos(math.pi * i / k), h - w / 2 + w / 2 * math.sin(math.pi * i / k)) for i in range(k + 1)]


def door(b):
    """One leaf: hinge at the origin, free edge at +x, the same from both sides."""
    top = lambda x: 3.05 + 1.35 * (1 - x / LEAF) ** 2
    for look in (-1, 1):  # a daisy and a knob on both sides
        daisy(b, (1.36, 0.15 * look, 2.02), 0.72, look=look)
        b.use("Honey").turned([(0.10, 0.0, 0.7), (0.07, 0.12, 0.7), (0.13, 0.20, 0.85), (0.11, 0.30, 0.95), (0, 0.33, 0.95)], (LEAF - 0.15, 0.14 * look, 1.75), sides=10, rot=(-90 * look, 0, 0))
    for x, w in ((0.17, 0.32), (LEAF - 0.15, 0.28)):
        b.use("Accent").board((w, 0.30, top(x) + 0.14), (x, 0, 0.16), bevel=0.07).coat(0.88)
        b.use("Honey").p.sphere(r=0.19, detail=1, at=(x, 0, top(x) + 0.42), color="").smooth()
        b.tone(lambda co, m: 0.8 + 0.15 * m.z)
    for i in range(6):
        x = 0.62 + 0.525 * i
        b.use("Accent").cutout(picket(0.40, top(x) + 0.34 - 0.30), 0.13, at=(x, 0, 0.30), bevel=0.04).coat(0.96)
    for y in (-0.13, 0.13):
        b.use("Accent").board((LEAF - 0.44, 0.13, 0.26), (LEAF / 2, y, 0.62), bevel=0.04).coat(0.82)
        b.beam([((0.30 + (LEAF - 0.58) * i / 8, y, top(0.30 + (LEAF - 0.58) * i / 8) - 0.42), 0.065, 0.13) for i in range(9)], (0, 1, 0), (0, 0, 1), bevel=0.03).coat(0.82)
    b.use("Metal")
    for z in (0.75, 3.15):  # the hinges reach into the pier
        b.board((0.34, 0.12, 0.16), (-0.06, 0, z), bevel=0.03).coat(0.7)


def notice(b):
    (x, y, z), half, high = NOTICE
    market.name_board(b, (x, y, z), half, "Cream", rim="Timber", high=high)
    for s in (-1, 1):  # hung over the doors' tops
        market.rod(b.use("Pink"), (s * 0.95, y + 0.06, z + high + 0.08), (s * 0.62, -0.22, 3.62), 0.055, 6)
        b.tone(0.85)
        market.rod(b.use("Pink"), (s * 0.62, -0.22, 3.62), (s * 0.62, 0.20, 3.60), 0.055, 6)
        b.tone(0.85)
    daisy(b, (0, y - 0.12, z + high + 0.16), 0.36)


GROUPS = {"HillGate": frame, "HillDoor": door, "HillNotice": notice}


def build(name):
    b = arch.Build(name, {**market.TINT, **TINT}, seed=5)
    cart.both(b)
    GROUPS[name](b)
    return b.finish(40000)
