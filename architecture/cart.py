"""The Flower Cart on Flower Hill: a barrow full of flowers under a round striped awning, a sunflower on top.

Order: build-a-plushie-factory/docs/orders/2026-12-25-bigger-village.md. Drawn with the market's hands (market.py)
and the garden shop's plants (petal_rooms.py). Front to -Y, ground at 0. register(market) adds it as the stand "cart".
"""
import importlib.util
import math
import os
import random

import market
import sugar
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("petal_pine", os.path.join(HERE, "petal_pine.py"))
petal = importlib.util.module_from_spec(spec)
spec.loader.exec_module(petal)
rooms = petal.rooms
mark, place = sugar.mark, sugar.place

TINT = {"Butter": "#F2CF73", "Accent": "#8DB596", "White": "#FFF8EA", "Awning": "#EFA9B4", "Sky": "#A9C4E6", "Clay": "#D3926F", "Soil": "#7D5A43", "Cocoa": "#8A6252", "Tin": "#CBD5D3", "Panel": "#F6E3A8"}
HX, HY, Z0, RISE = 5.7, 4.2, 7.45, 2.5  # the awning: half sizes, edge, height of its arch
arc = lambda t, g=0.0: (-(HY + g) * math.cos(t), Z0 + (RISE + g) * math.sin(t))


def both(b):
    """Flowers of this build get an underside: the cart is seen from behind too."""
    front = b.flower

    def flower(at, r, petals, heart, lean=(0, 0), stem=0.5, n=5):
        front(at, r, petals, heart, lean=lean, stem=stem, n=n)
        top = Vector((at[0] + lean[0] * stem, at[1] + lean[1] * stem, at[2] + stem))
        tilt = Vector((lean[0], lean[1] - 0.75, 1.0)).normalized()
        u = tilt.cross(Vector((1, 0, 0.01))).normalized()
        v = tilt.cross(u)
        V = [top - tilt * 0.02] + [top + (u * math.cos(g) + v * math.sin(g)) * r * q + tilt * (r * h * 1.6 - 0.02) for i in range(n) for t, q, h in ((-0.42, 0.72, 0.16), (0.0, 1.0, 0.10), (0.42, 0.72, 0.16)) for g in (math.tau * (i + t) / n,)]
        b.use(petals).raw([tuple(q) for q in V], [(0, 1 + 3 * i, 2 + 3 * i, 3 + 3 * i) for i in range(n)], [0.5] + [0.72, 0.8, 0.72] * n, out=tuple(-tilt))
        w = Vector((0, 0.045, 0))  # the stem, seen from the side
        a, e = Vector(at), top
        for side in (-1, 1):
            b.use("Leaf").raw([tuple(a - w), tuple(a + w), tuple(e + w), tuple(e - w)], [(0, 1, 2, 3)], [0.4, 0.4, 0.7, 0.7], out=(side, 0, 0))
        return b

    b.flower = flower


def sunflower(b, at, r, lean=(0, 0), stem=1.2, leaves=True):
    """A small sunflower that looks up and a little to where it leans."""
    x, y, z = at
    if leaves:
        for a in (0.7, 3.6):
            petal.leaf(b, (x, y, z + 0.2 * stem), a, 0.30, 0.13, 0.35 * stem, 0.5)
    b.flower(at, r, "Yellow", "Cocoa", lean=lean, stem=stem, n=12)


def face(b, at, R, look=-1):
    """The big sunflower: two rings of petals round a seeded heart, looking to -Y."""
    x, y, z = at
    for ring, (n, r0, r1, w, d, t) in enumerate(((15, 0.42, 1.06, 0.17, 0.10, 0.80), (15, 0.40, 0.95, 0.15, -0.06, 0.94))):
        for i in range(n):
            a = math.tau * (i + 0.5 * ring) / n
            m = mark(b)
            pts = [(-w * 0.55, r0), (w * 0.55, r0), (w, r0 + 0.45 * (r1 - r0)), (w * 0.6, r0 + 0.8 * (r1 - r0)), (0, r1), (-w * 0.6, r0 + 0.8 * (r1 - r0)), (-w, r0 + 0.45 * (r1 - r0))]
            b.use("Yellow").cutout([(p * R, q * R) for p, q in pts], 0.13, at=(0, 0, 0), bevel=0.04).coat(t)
            place(b, m, Matrix.Translation((x, y + d * look * -1, z)) @ Matrix.Rotation(a, 4, "Y") @ Matrix.Rotation(math.radians(9 if ring else 4), 4, "X"))
    b.use("Cocoa").p.sphere(r=0.47 * R, detail=2, at=(x, y - 0.06, z), scale=(1, 0.42, 1), color="").smooth()
    b.tone(lambda co, n: 0.62 + 0.22 * max(0, -n.y))
    for i in range(26):
        a, q = i * 2.39996, 0.40 * R * math.sqrt((i + 0.5) / 26)
        yy = y - 0.06 - 0.42 * math.sqrt(max(0, (0.47 * R) ** 2 - q * q))
        b.use("Butter").p.sphere(r=0.045 * R, detail=0, at=(x + q * math.cos(a), yy, z + q * math.sin(a)), color="").smooth()
        b.tone(0.80)
    b.use("Leaf").p.cylinder(r=0.52 * R, h=0.14, sides=16, at=(x, y + 0.24, z), rot=(90, 0, 0), color="").bevel(0.05)
    b.tone(0.7)


def wheel(b, x, y, r, z):
    n = 24
    ring = lambda q: [((x + q * math.cos(math.tau * i / n), y, z + q * math.sin(math.tau * i / n)), 0.15, 0.13) for i in range(n + 1)]
    b.use("Accent").beam(ring(r - 0.12), (0, 1, 0), lambda i: (math.cos(math.tau * i / n), 0, math.sin(math.tau * i / n)), bevel=0.03).coat(0.86)
    for i in range(8):
        a = math.tau * (i + 0.5) / 8
        c, s = math.cos(a), math.sin(a)
        b.use("White").beam([((x + 0.2 * c, y, z + 0.2 * s), 0.09, 0.10), ((x + (r - 0.2) * c, y, z + (r - 0.2) * s), 0.09, 0.10)], (0, 1, 0), (-s, 0, c), bevel=0.03).coat(0.92)
    b.use("Butter").p.cylinder(r=0.34, h=0.42, sides=16, at=(x, y + 0.21, z), rot=(90, 0, 0), color="").bevel(0.07)
    b.tone(0.88)
    b.use("Awning").p.sphere(r=0.17, detail=1, at=(x, y - 0.22, z), scale=(1, 0.6, 1), color="").smooth()
    b.tone(0.9)


def bucket(b, at, r, h, ch="Tin"):
    b.use(ch).turned([(r * 0.74, 0, 0.6), (r * 0.78, 0.03, 0.85), (r * 0.97, h * 0.9, 0.92), (r * 1.05, h * 0.92, 0.97), (r * 1.05, h, 1.0), (r * 0.92, h, 0.7), (r * 0.88, h * 0.85, 0.4)], at, sides=14)
    x, y, z = at
    b.use("Soil").p.cylinder(r=r * 0.9, h=0.05, sides=14, at=(x, y, z + h * 0.84), color="")
    b.tone(0.5)


def fill(b, at, r, kind, seed=0):
    x, y, z = at
    if kind != "sun":
        return rooms.plant(b, at, r, kind, seed)
    for i in range(6):
        a, q = i * 2.4, 0.55 * r * math.sqrt(i / 6)
        sunflower(b, (x + q * math.cos(a), y + q * math.sin(a), z), 0.62 * r, (0.5 * math.cos(a) * (i > 0), 0.5 * math.sin(a) * (i > 0) - 0.35), stem=r * (2.1 if i == 0 else 1.35 + 0.2 * (i % 3)), leaves=i < 3)


def cart(b, text):
    both(b)
    market.deck(b, 7.0, 4.4)
    # posts and the frame under the awning
    b.use("Accent")
    for x in (-4.9, 4.9):
        for y in (-3.5, 3.5):
            b.board((0.42, 0.42, 7.2), (x, y, 0.2), bevel=0.07).coat(0.86)
            b.board((0.66, 0.66, 0.5), (x, y, 0.2), bevel=0.08).coat(0.80)
        b.board((0.34, 8.4, 0.36), (x, 0, 7.10), bevel=0.05).coat(0.84)
    for y in (-3.5, 3.5):
        b.board((11.4, 0.36, 0.38), (0, y, 7.09), bevel=0.06).coat(0.86)
    # the barrow: a painted chest on four wheels, with shafts to pull it by
    x0, x1, y0, y1 = -4.35, 4.35, -3.25, -1.15
    n = 9
    for i in range(n):  # upright boards, butter and cream by turns
        w = (x1 - x0) / n
        for y in (y0, y1):
            b.use("Butter" if i % 2 else "Panel").board((w - 0.03, 0.16, 1.42), (x0 + w * (i + 0.5), y, 1.20), bevel=0.04).coat(0.90)
    for x in (x0, x1):
        for k in range(2):
            b.use("Panel" if k else "Butter").board((0.16, 1.02, 1.42), (x, y0 + 0.53 + 1.04 * k, 1.20), bevel=0.04).coat(0.88)
    b.use("Accent")
    for z in (1.10, 2.44):
        b.board((x1 - x0 + 0.4, y1 - y0 + 0.4, 0.20), (0, (y0 + y1) / 2, z), bevel=0.06).coat(0.84)
    b.use("Timber").board((9.4, 3.0, 0.30), (0, -2.25, 2.62), bevel=0.11, row=2)
    edge = [(x0 - 0.30 + (x1 - x0 + 0.6) * i / 14, y0 - 0.50, 2.66) for i in range(15)]
    market.tongues(b, edge, 0.36, ("White", "Awning"), lambda m: (0, -1, 0))
    for x in (-2.95, 2.95):
        b.use("Timber").beam([((x, -3.75, 1.38), 0.13, 0.13), ((x, -0.65, 1.38), 0.13, 0.13)], (1, 0, 0), (0, 0, 1), bevel=0.04)
        for y in (-3.70, -0.70):
            wheel(b, x, y, 1.18, 1.38)
    for x in (-0.9, 0.9):  # painted daisies between the wheels
        rooms.knob(b, x, y0 + 0.04, 1.90, 2.6, "White")
    rooms.knob(b, 0, y0 + 0.02, 1.72, 2.0, "Awning")
    for y in (-2.95, -1.45):  # shafts
        b.use("Timber").beam([((4.2, y, 1.42), 0.12, 0.12), ((5.6, y, 1.50), 0.12, 0.12), ((6.5, y, 1.95), 0.11, 0.11), ((7.0, y, 2.25), 0.10, 0.10)], (0, 1, 0), (0, 0, 1), bevel=0.05)
    b.board((0.26, 1.9, 0.26), (6.72, -2.2, 1.98), bevel=0.07, row=1)
    b.board((0.22, 0.22, 1.42), (5.95, -2.95, 0.2), bevel=0.05, row=0)
    b.board((0.22, 0.22, 1.42), (5.95, -1.45, 0.2), bevel=0.05, row=0)
    # three steps of buckets at the back
    tiers = ((1.75, 0.95), (2.55, 2.30), (3.30, 3.65))
    for k, (y, z) in enumerate(tiers):
        b.use("Timber").board((9.2, 0.98, 0.16), (0, y, z - 0.16), bevel=0.05, row=k)
        b.use("Accent").board((9.2, 0.12, 0.30), (0, y - 0.46, z - 0.34), bevel=0.03).coat(0.84)
        for x in (-4.4, 0, 4.4):
            b.board((0.22, 0.6, z - 0.36), (x, y, 0.2), bevel=0.03).coat(0.76)
    kinds = (("daisy", "hydrangea", None, "lavender", "daisy"), ("tulip", "lavender", "daisy", "hydrangea", "sun"), ("sun", "daisy", "hydrangea", "lavender", "sun"))
    for k, (y, z) in enumerate(tiers):
        for i, kind in enumerate(kinds[k]):
            if kind:
                x = -3.6 + 1.8 * i
                bucket(b, (x, y, z), 0.56, 0.80, ("Tin", "White", "Clay")[(i + k) % 3])
                fill(b, (x, y, z + 0.70), 0.52, kind, 7 * k + i)
    # tubs beside it
    for x, y, r, h, kind, ch in ((-6.05, -5.35, 0.95, 1.15, "sun", "Clay"), (-4.35, -5.75, 0.68, 0.85, "hydrangea", "White"), (6.15, -5.5, 0.9, 1.0, "hydrangea", "Accent"), (4.65, -5.85, 0.6, 0.8, "tulip", "Clay")):
        bucket(b, (x, y, 0.0), r, h, ch)
        fill(b, (x, y, 0.86 * h), r * 0.92, kind, int(9 * r))
    # a jug at the end of the counter with wrapped flowers beside it
    b.use("Awning").turned([(0.30, 0, 0.7), (0.42, 0.10, 0.85), (0.46, 0.40, 0.92), (0.30, 0.72, 0.94), (0.36, 0.90, 0.98), (0.26, 0.86, 0.6), (0, 0.70, 0.4)], (-3.95, -1.6, 2.92), sides=14)
    fill(b, (-3.95, -1.6, 3.66), 0.42, "daisy", 4)
    # the awning: stripes, each a little full; the same shape again below for its lining
    n, m = 14, 14
    wx = 2 * HX / n
    for i in range(n):
        xa = -HX + wx * i
        V, U = [], []
        cols = 5
        for j in range(m + 1):
            t = math.pi * j / m
            for c in range(cols):
                y, z = arc(t, 0.07 * math.sin(math.pi * c / (cols - 1)))
                V.append((xa + wx * c / (cols - 1), y, z))
                U.append(0.80 + 0.12 * math.sin(math.pi * c / (cols - 1)) + 0.05 * math.sin(t))
        F = [(j * cols + c, j * cols + c + 1, (j + 1) * cols + c + 1, (j + 1) * cols + c) for j in range(m) for c in range(cols - 1)]
        ch = ("Sky", "White")[i % 2]
        b.use(ch).raw(V, F, U, out=lambda q: (0, q.y, max(0.2, q.z - Z0)), smooth=True)
    L = [(x, *arc(math.pi * j / m, -0.09)) for j in range(m + 1) for x in (-HX, HX)]
    b.use("White").raw(L, [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(m)], [0.62] * len(L), out=lambda q: (0, -q.y, -max(0.2, q.z - Z0)), smooth=True)
    for s in (-1, 1):  # ends: cloth in the arch, a rim, scallops
        pts = [arc(math.pi * j / m, -0.05) for j in range(m + 1)]
        for d in (-1, 1):
            b.use("White").raw([(s * (HX - 0.10) + d * s * 0.02, y, z) for y, z in pts], [tuple(range(m + 1))], [0.86 if d > 0 else 0.66] * (m + 1), out=(d * s, 0, 0))
        b.use("Accent").beam([((s * HX, *arc(math.pi * j / m, 0.02)), 0.15, 0.14) for j in range(m + 1)], (1, 0, 0), lambda j: (0, -math.cos(math.pi * j / m), math.sin(math.pi * j / m)), bevel=0.03).coat(0.88)
        b.board((0.26, 2 * HY + 0.1, 0.26), (s * HX, 0, Z0 - 0.15), bevel=0.05).coat(0.84)
        market.tongues(b, [(s * (HX + 0.14), -s * -1 * (HY - 2 * HY * k / 10) , Z0 - 0.06) for k in range(11)], 0.62, ("Sky", "White"), lambda q, s=s: (s, 0, 0))
        g = mark(b)
        rooms.knob(b, 0, 0, 0, 5.5, "Awning")
        place(b, g, Matrix.Translation((s * (HX - 0.10), 0, Z0 + 1.15)) @ Matrix.Rotation(math.radians(90 * s), 4, "Z") @ Matrix.Scale(0.45, 4, (0, 1, 0)))
    for s in (-1, 1):
        b.use("Accent").board((2 * HX + 0.2, 0.24, 0.26), (0, s * HY, Z0 - 0.15), bevel=0.05).coat(0.84)
        market.tongues(b, [(-s * (HX - 2 * HX * k / 14) * -1 * (1 if s < 0 else 1), s * (HY + 0.14), Z0 - 0.06) for k in range(15)], 0.70, ("Sky", "White"), lambda q, s=s: (0, s, 0))
    # name, and the sunflower with blossoms at its foot
    market.name_board(b, (0, -HY - 0.24, 8.42), 3.45, "Accent", high=0.72, back=-HY + 0.75, wide=0.8)
    text.append(("The Flower Cart", (0, -HY - 0.44, 8.42), 0.92, "Trim"))
    b.use("Leaf").p.cylinder(r=0.17, h=1.6, sides=8, at=(0, -2.1, 9.0), color="")
    b.tone(0.7)
    face(b, (0, -2.45, 11.15), 1.55)
    for s in (-1, 1):
        petal.leaf(b, (s * 0.1, -2.2, 9.35), 0.25 if s > 0 else math.pi - 0.25, 1.7, 0.55, 0.95, 0.3)
        for k, (dx, ch, r) in enumerate(((1.0, "Lilac", 0.52), (1.85, "Awning", 0.42), (2.55, "Sky", 0.36))):
            zz = Z0 + RISE * math.sqrt(1 - (2.6 / HY) ** 2)
            b.foliage((s * dx, -2.75, zz + 0.12), (0.62, 0.46, 0.34), 9, 0.42)
            c = Vector((s * dx, -2.95, zz + 0.42))
            b.use(ch).p.sphere(r=r, detail=2, at=tuple(c), color="").smooth()
            b.tone(lambda co, q: 0.68 + 0.18 * q.z)
            for j in range(16):
                u = 1 - 1.6 * (j + 0.5) / 16
                g, h = j * 2.4, math.sqrt(max(0, 1 - u * u))
                q = Vector((h * math.cos(g), h * math.sin(g), u))
                e = q.cross(Vector((0.1, 0.3, 1))).normalized()
                f = q.cross(e)
                b.raw([c + q * 1.03 * r + (e * math.cos(t) + f * math.sin(t)) * r * 0.21 * (1 if i % 2 == 0 else 0.6) for i in range(8) for t in (math.tau * i / 8,)], [tuple(range(8))], [0.96 if i % 2 == 0 else 0.82 for i in range(8)], out=tuple(q))
    for s in (-1, 1):
        market.lamp(b, (s * 3.9, -3.5, 5.35), 0.72)
        b.use("Metal").p.cylinder(r=0.035, h=0.70, sides=5, at=(s * 3.9, -3.5, 6.6), color="")
        b.tone(0.5)
        rooms.vine(b, [(s * 4.62, -3.75, 0.5 + 1.1 * k) for k in range(7)], 0.34, 0.3, ("Awning", "White"), seed=5 + s)


# ---- what it sells

GOODS = ("RollSunflower", "RollHydrangea", "RollDaisy", "RollPetal")


def flowerlet(b, a, h, r, ch, heart, n=8, wide=0.42):
    """A printed blossom on a standing roll."""
    for i in range(n):
        g = math.tau * i / n
        c, s = math.cos(g), math.sin(g)
        w = wide * r
        market.patch(b, ch, a, h, [(q * c - v * s, q * s + v * c) for q, v in ((0.15 * r, -0.3 * w), (0.65 * r, -w * 0.62), (r, 0), (0.65 * r, w * 0.62), (0.15 * r, 0.3 * w))], 0.94)
    market.patch(b, heart, a, h, [(0.30 * r * math.cos(math.tau * i / 8), 0.30 * r * math.sin(math.tau * i / 8)) for i in range(8)], 0.86, 0.022)


def good(b, name, before):
    H, R = market.GOOD_H, market.GOOD_R
    plain = dict(at=(0, 0, 0), L=H, r=R, along="z")
    if name == "RollSunflower":
        market.bolt(b, ch="Accent", **plain)
        for j in range(3):
            for i in range(4):
                flowerlet(b, math.tau * (i + 0.5 * (j % 2)) / 4, 0.36 + 0.52 * j, 0.30, "Yellow", "Cocoa", n=9)
    elif name == "RollHydrangea":
        market.bolt(b, ch="Sky", **plain)
        for j in range(5):
            for i in range(8):
                a = math.tau * (i + 0.5 * (j % 2)) / 8
                flowerlet(b, a, 0.22 + 0.33 * j, 0.17, ("Lilac", "White", "Lilac")[(i + j) % 3], "Butter", n=4, wide=0.9)
    elif name == "RollDaisy":
        market.bolt(b, ch="Butter", **plain)
        for j in range(3):
            z = 0.36 + 0.52 * j
            sugar.band(b, "Leaf", z - 0.035, z + 0.035, 0.75)
            for i in range(6):
                flowerlet(b, math.tau * (i + 0.5 * (j % 2)) / 6, z, 0.22, "White", "Yellow", n=7)
    elif name == "RollPetal":
        market.bolt(b, ch="Awning", **plain)
        for j in range(4):  # single petals that drift down
            for i in range(6):
                k = i + 6 * j
                g, q = 0.9 * math.sin(k * 2.1) + (0.5 if j % 2 else -0.5), 0.17
                pts = [(0, -1.0), (0.55, -0.45), (0.72, 0.25), (0.42, 0.85), (0, 0.66), (-0.42, 0.85), (-0.72, 0.25), (-0.55, -0.45)]
                pts = [(q * (u * math.cos(g) - v * math.sin(g)), q * (u * math.sin(g) + v * math.cos(g))) for u, v in pts]
                market.patch(b, ("White", "Rose")[(i + j) % 2], math.tau * (i + 0.5 * (j % 2)) / 6, 0.27 + 0.40 * j, pts, 0.94)
    else:
        before(b, name)


def register(m):
    m.TINT.update({k: v for k, v in TINT.items() if k not in m.TINT})
    m.STANDS += ("cart",)
    m.NAMES["cart"] = "The Flower Cart"
    m.LOCK["cart"] = 20
    m.BASE["cart"] = 2.92
    m.DISPLAY["cart"] = [(x, -2.60, 2.92 + m.SHOW_H, t, 1.0) for x, t in ((-2.2, -8), (0, 0), (2.2, 8))]
    m.ATTEND["cart"] = (-1.1, 0.35, 1.50, "Bear", 1.2)
    m.SIGN["cart"] = ((0, -HY - 0.44, 8.42), 3.05)
    m.SAMPLE["cart"] = (("RollSunflower", None), ("RollHydrangea", None), ("RollPetal", None))
    m.SOLID["cart"] = [((0, 0, 0.12), (14, 8.8, 0.24)), ((0, -2.25, 1.55), (9.6, 3.2, 3.1)), ((0, 2.6, 2.4), (9.6, 2.7, 4.8)), ((-1.1, 0.35, 2.6), (2.4, 1.4, 5.2)), ((6.0, -2.2, 1.3), (2.3, 1.9, 2.6)),
                       ((-6.05, -5.35, 1.5), (1.9, 1.9, 3.0)), ((-4.35, -5.75, 1.0), (1.5, 1.4, 2.0)), ((6.15, -5.5, 1.2), (1.9, 1.8, 2.4)), ((4.65, -5.85, 0.9), (1.3, 1.2, 1.8))]
    m.SOLID["cart"] += [((x, y, 3.8), (0.8, 0.8, 7.6)) for x in (-4.9, 4.9) for y in (-3.5, 3.5)]
    before = m.good
    m.good = lambda b, name: good(b, name, before)
    m.cart = cart
