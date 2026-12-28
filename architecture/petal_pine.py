"""Petal & Pine: the garden furniture shop on Flower Hill (second furniture store).

Landmarks: a steep cottage gable with flared eaves in pine green; a chimney shaped like a clay
flowerpot with three giant tulips; a round plaque with a daisy between two pines; roses climbing round
the door; a glass conservatory on the side one arrives from. Original design with the
approved hands of the toy shop and The Cozy Corner, which stay as they are.

Room 26 x 24 with its floor at 0, front to -Y (Roblox -Z), +X here is Roblox -X (west, the greenhouse).
The rooms are in petal_rooms.py (boutique, counter, walk-in conservatory, kit of plants, furniture).
"""
import importlib.util
import math
import os
import random
import sys
from types import SimpleNamespace

from mathutils import Matrix, Vector

from lowpoly import architecture as arch

spec = importlib.util.spec_from_file_location("cozy_for_petal", os.path.join(os.path.dirname(os.path.abspath(__file__)), "cozy_corner.py"))
cc = importlib.util.module_from_spec(spec)  # a copy of its own: other measures, the same hands
spec.loader.exec_module(cc)
ts = cc.ts
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

W, D, H, T, DOOR = 26.0, 24.0, 11.0, 0.8, 9.2
FRONT = -D / 2
P, Q = 0.95, 0.42  # steep roof, flatter at the eaves
BREAK, EAVE = W / 2 + 0.5, W / 2 + 2.9
YF, YB = 14.2, 13.4
YS = FRONT - 0.5
SIGN = {"at": (0.0, YS - 0.42, 12.75), "size": (8.0, 1.75)}
SPOTS, SPOT = [], (0, 0)  # the arrangements are petal_rooms.FURNISH
HANG = [(x, y) for y in (-5.6, 5.0) for x in (-7.9, 7.9)]
LAMPS = []
BOWL = [(x, y, 9.2) for x, y in HANG]  # where the light of the room's lamps is
PATH = (4.1, FRONT - 0.02, -19.5)


def line(x):  # upper side of the roof, the same on both sides
    z = lambda q: H + 0.45 + P * (W / 2 - abs(q))
    return z(x) if abs(x) < BREAK else z(BREAK) - Q * (abs(x) - BREAK)


TOP = line(0)
PROFILE = [(x, line(x)) for x in (-EAVE, -BREAK, 0.0, BREAK, EAVE)]
LOOKS = {"petal": {"Wall": "#F6EFD9", "Inner": "#FBF4E2", "Ceiling": "#E8C795", "Panel": "#A9C6A4", "Accent": "#7FA886", "Timber": "#D9A76C", "Roof": "#7BA08A", "Awning": "#EFA9B4", "Curtain": "#F8D9DA", "Floor": "#DDB585", "Patio": "#D9CBB4", "Clay": "#D3926F", "Pine": "#5F8F6E", "Terra": "#DDA88C", "Straw": "#E6C795", "Honey": "#EABF72", "Sky": "#A9CFE6", "Rose": "#DE98A6", "Lilac": "#BDA9DA"}}
ts.LOOKS.update(LOOKS)
pick = ts.pick
tints = ts.tints
for mod, names in ((ts, "W D H T DOOR FRONT"), (cc, "W D H T DOOR FRONT P Q TOP YS SIGN line")):
    for n in names.split():
        setattr(mod, n, globals()[n])
ts.SIDEWIN = (-3.6, 3.6, 3.5, 8.5)
cc.DOORWAY, cc.FLAT, cc.BAY, cc.ATTIC = (-DOOR / 2, DOOR / 2, -1, 9.5), (-11.9, -6.2, 2.7, 8.6), (6.2, 11.9, 2.5, 8.6), (-1.5, 1.5, 14.6, 17.6)
FLAT, BAY = cc.FLAT, cc.BAY


def grid(b, V, n, m, u, out, closed=False):
    """A smooth skin of m + 1 rows with n points each."""
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n if closed else n - 1)]
    b.raw(V, F, u, out=out, smooth=True)


def leaf(b, at, way, long, wide, rise, droop):
    """A long tulip leaf that bends outwards, both sides painted."""
    a, d = Vector(at), Vector((math.cos(way), math.sin(way), 0))
    s, m = Vector((-d.y, d.x, 0)), 6
    V, U = [], []
    for j in range(m + 1):
        t = j / m
        c = a + d * (long * t * t * droop + 0.3 * t) + Vector((0, 0, rise * (t - 0.32 * t * t * droop)))
        w = wide * math.sin(math.pi * min(1, 0.22 + 0.78 * t)) + 0.01
        for q in (-1, 0, 1):
            V.append(c + s * w * q + d * (0.22 * w * abs(q)))
            U.append(0.70 + 0.2 * t - (0.12 if q == 0 else 0))
    for side in (1, -1):
        b.use("Leaf")
        grid(b, [v + d * 0.03 * side for v in V], 3, m, U, tuple(d * side + Vector((0, 0, -0.4 * side))))


def tulip(b, at, r, h, channel, foot):
    """A closed bloom with five soft petal tips on a bent stem."""
    c, n, m = Vector(at), 20, 7
    f = Vector(foot)
    b.use("Leaf").beam([(tuple(f), 0.2, 0.2), (tuple(f.lerp(c, 0.55) + Vector((0, 0, 0.25))), 0.18, 0.18), (tuple(c + Vector((0, 0, 0.1))), 0.16, 0.16)], (1, 0, 0), (0, 1, 0), bevel=0.05).coat(0.8)
    for skin in (0, 1):
        V, U = [], []
        for j in range(m + 1):
            t = j / m
            for i in range(n):
                g = math.tau * i / n
                tip = abs(math.cos(2.5 * g))
                rr = r * (math.sin(math.pi * min(1, 0.10 + 0.62 * t)) ** 0.8) * (1 + 0.07 * tip) - 0.07 * skin
                V.append(c + Vector((rr * math.cos(g), rr * math.sin(g), h * t * (0.80 + 0.20 * tip * t))))
                U.append(0.62 + 0.30 * t - 0.14 * (1 - tip) * t - 0.22 * skin)
        b.use(channel)
        grid(b, V, n, m, U, (lambda q, s=1 - 2 * skin: (s * (q.x - c.x), s * (q.y - c.y), -0.2 * s)), closed=True)


def flowerpot(b):
    """The chimney: a stone stack, on it a clay pot with three tulips."""
    cx, cy = 6.4, -6.6  # on the side one arrives from
    base = line(cx)
    m = b.mark()
    for i in range(-2, 3):
        for dx, w in ((-0.62, 1.2), (0.62, 1.2)) if i % 2 else ((-0.89, 0.66), (0.35, 1.74)):
            b.use("Stone").p.box((w, 2.4, 1.12), (cx + dx, cy, base - 1.6 + i * 1.15), color="").bevel(0.1)
            t = b.rng.uniform(0.6, 0.74)
            b.tone(lambda co, n, t=t: t + 0.2 * max(0, n.z))
    b.p.box((2.2, 2.2, 5.0), (cx, cy, base - 3.3), color="")
    b.tone(0.4)
    b.cut_below(m, (0, 0, TOP - 0.25), (P if cx > 0 else -P, 0, 1))
    b.use("Trim")
    up, e = Vector((0, 0, 1)), 1.23
    on = lambda x, y: (x, y, line(x) + 0.36)
    k = -1 if cx > 0 else 1  # k points up the roof
    for s in (-1, 1):
        b.beam([(on(cx - k * (e + 0.36), cy + s * 1.29), 0.10, 0.36), (on(cx + k * (e + 0.20), cy + s * 1.29), 0.10, 0.36)], (0, 1, 0), up, bevel=0.05).coat(0.9)
        w = 0.17 if s * k < 0 else 0.10
        b.beam([(on(cx + s * (e + w - 0.01), cy - 1.21), w, 0.34), (on(cx + s * (e + w - 0.01), cy + 1.21), w, 0.34)], (1, 0, 0), up, bevel=0.05).coat(0.9)
    top = base + 1.8
    b.use("Stone").p.box((3.0, 2.9, 0.36), (cx, cy, top), color="").bevel(0.1)
    b.tone(lambda co, n: 0.72 + 0.2 * max(0, n.z))
    z = top + 0.34
    b.use("Clay").turned([(1.05, 0, 0.62), (1.12, 0.12, 0.78), (1.42, 1.45, 0.86), (1.68, 1.5, 0.80), (1.74, 1.62, 0.95), (1.74, 2.08, 0.97), (1.64, 2.2, 1.0), (1.42, 2.2, 0.9), (1.36, 1.95, 0.5)], (cx, cy, z), sides=20)
    b.use("Soil").p.cylinder(r=1.44, h=0.12, sides=16, at=(cx, cy, z + 1.86), color="")
    b.tone(0.6)
    z += 1.95
    for (x, y, h, r), c in zip(((0.0, -0.15, 2.7, 0.92), (-1.45, 0.3, 1.6, 0.80), (1.4, 0.15, 1.95, 0.84)), ("Awning", "Butter", "White")):
        tulip(b, (cx + x, cy + y, z + h), r, 1.75 * r / 0.92 + 0.1, c, (cx + 0.35 * x, cy + 0.5 * y, z - 0.05))
    for g, long, rise in ((3.6, 1.5, 2.2), (5.6, 1.6, 2.0), (4.6, 1.3, 1.7), (0.6, 1.3, 2.1), (2.2, 1.3, 2.3)):
        leaf(b, (cx + 0.6 * math.cos(g), cy + 0.6 * math.sin(g), z - 0.05), g, long, 0.46, rise, 1.0)


def roof(look, glass):
    b = arch.Build("Roof", pick(look, "Roof Timber Ceiling Wall Inner Trim Accent Stone Clay Soil Leaf Awning Butter White"), seed=6)
    p = b.p
    long, mid = YF + YB, (YB - YF) / 2

    def slab(th, z, y0, y1, trim=0.0):
        xs = [x + (trim if i == 0 else -trim if i == 4 else 0) for i, (x, _) in enumerate(PROFILE)]
        c = [(x, line(x) + z) for x in xs]
        p.loft([[(x, y, q) for x, q in c] + [(x, y, q - th) for x, q in reversed(c)] for y in (y0, y1)], color="")

    b.use("Roof")
    slab(0.34, 0.0, -YF, YB)
    b.tone(0.30)
    b.use("Timber")
    slab(0.22, -0.34, 0.12 - YF, YB - 0.12, 0.12)
    b.tone(lambda co, n: 0.62, lambda co: 0.24)
    for s in (-1, 1):
        b.use("Trim").board((0.24, long, 0.72), (s * (EAVE + 0.04), mid, line(EAVE) - 0.62), bevel=0.07).coat()
    for y in (-YF - 0.02, YB + 0.02):
        pts = [(PROFILE[0][0] - 0.12, PROFILE[0][1]), *PROFILE[1:4], (PROFILE[4][0] + 0.12, PROFILE[4][1])]
        b.use("Trim").beam([((x, y, z - 0.06), 0.17, 0.56) for x, z in pts], (0, 1, 0), (0, 0, 1), bevel=0.08).coat()
        if y < 0:
            b.use("Accent").beam([((x, y + 0.2, z - 0.72), 0.12, 0.36) for x, z in pts], (0, 1, 0), (0, 0, 1), bevel=0.05).coat()
    up = lambda s, k: Vector((s, 0, k)).normalized()
    hyp = lambda run, k: run * math.hypot(1, k)
    b.use("Roof")
    for s, y in ((-1, YB + 0.1), (1, -YF - 0.1)):
        b.shingles((s * (EAVE + 0.18), y, line(EAVE) - 0.12), (0, s, 0), up(-s, Q), long + 0.2, hyp(EAVE - BREAK + 0.5, Q), k=4)
        b.shingles((s * (BREAK + 0.12), y, line(BREAK) + 0.04), (0, s, 0), up(-s, P), long + 0.2, hyp(BREAK, P), k=4)
    b.ridge((0, 0.25 - YF, TOP - 0.28), (0, YB - 0.12, TOP - 0.28), r=0.85, pitch=P, rest=0.28)
    for s, y in ((-1, YF), (1, YB)):
        b.ridge((0, s * (y + 0.2), TOP - 0.28), (0, s * (y - 0.25), TOP - 0.28), r=0.85, pitch=P, rest=0.78, sink=0.12)
    cc.gable(b, 0, glass)
    cc.gable(b, 180, glass)
    under = lambda x, y: line(x) - 0.58
    for y0, y1 in ((-YF + 0.12, FRONT - 0.05), (D / 2 + 0.05, YB - 0.12)):
        for x0, x1 in ((0.0, BREAK), (BREAK, EAVE - 0.1), (-BREAK, 0.0), (-EAVE + 0.1, -BREAK)):
            ts.soffit(b, under, x0, x1, y0, y1, "x", 2 if abs(x1 - x0) > 5 else 1)
    for s in (-1, 1):
        a, c = sorted((s * (W / 2 + 0.05), s * (EAVE - 0.12)))
        ts.soffit(b, under, a, c, FRONT, D / 2, "y", 8)
    b.use("Ceiling")
    x1, y1, n = W / 2 - T - 0.1, D / 2 - 0.3, 9
    for s in (-1, 1):
        for i in range(n):
            a, c = x1 * i / n, x1 * (i + 1) / n
            y, k = -y1, i + (2 if s > 0 else 0)
            while y < y1 - 0.05:
                L = (9.0, 12.0, 7.0)[k % 3]
                d = y1 if y + L > y1 - 2.5 else y + L
                q = lambda u, v, deep: (s * v, u, line(abs(v)) - 0.61 + deep)
                g = 0.05
                V = [q(y, a, g), q(d, a, g), q(d, c, g), q(y, c, g), q(y + g, a + g, 0), q(d - g, a + g, 0), q(d - g, c - g, 0), q(y + g, c - g, 0)]
                u0, v0 = b.rng.uniform(0.62, 0.78), b.rng.choice((0.03, 0.20, 0.27, 0.50, 0.66))
                b.raw(V[4:], [(0, 1, 2, 3)], [u0, u0 + 0.10, u0 + 0.10, u0], [v0, v0 + 0.02, v0 + 0.28, v0 + 0.26], out=(0, 0, -1), tile="wood")
                t = b.rng.uniform(0.40, 0.48)
                b.raw(V, [(e, (e + 1) % 4, 4 + (e + 1) % 4, 4 + e) for e in range(4)], [t - 0.08] * 4 + [t + 0.14] * 4, out=(0, 0, -1))
                y, k = d, k + 1
    b.use("Timber").board((0.56, 2 * y1 - 0.2, 0.36), (0, 0, TOP - 0.86), bevel=0.07)
    for s in (-1, 1):
        b.board((0.3, D - 2 * T + 0.1, 0.9), (s * (W / 2 - T - 0.25), 0, H - 0.02), bevel=0.06, row=1 + s)
    for y in sorted({y for _, y in HANG}):
        b.board((W - 1.0, 0.5, 0.6), (0, y, H - 0.1), bevel=0, row=1)
        b.board((0.5, 0.5, TOP - H - 1.0), (0, y, H + 0.4), bevel=0, row=0)
    flowerpot(b)
    return b.finish(budget=26000)


def emblem(b):
    """A daisy before two little pines, on a ledge; plaque's face at y = 0, ledge from z = 0."""
    for s in (-1, 1):
        x = s * 1.17
        b.use("Timber").board((0.2, 0.2, 0.4), (x, -0.16, 0.22), bevel=0)
        b.use("Pine")
        for w, z, h, d in ((0.62, 0.50, 0.66, 0.24), (0.50, 0.88, 0.60, 0.29), (0.36, 1.22, 0.56, 0.34)):
            b.cutout([(-w, 0), (-0.5 * w, -0.09), (0, -0.03), (0.5 * w, -0.09), (w, 0), (0.12, h), (-0.12, h)], d, at=(x, -d / 2 + 0.02, z), bevel=0.05).coat(0.72 + 0.12 * z)
    zc = 1.22
    for ring, (n, r, wide, y, u) in enumerate(((9, 1.24, 0.31, -0.40, 0.84), (9, 1.14, 0.28, -0.50, 0.95))):
        for i in range(n):
            g = math.tau * (i + 0.5 * ring) / n + 0.17
            c, s = math.cos(g), math.sin(g)
            shape = [(0.2, 0.09), (0.55 * r, wide), (0.85 * r, 0.8 * wide), (r, 0), (0.85 * r, -0.8 * wide), (0.55 * r, -wide), (0.2, -0.09)]
            b.use("White").cutout([(q * c - w * s, q * s + w * c) for q, w in reversed(shape)], 0.12, at=(0, y, zc), bevel=0.03).coat(u)
    b.use("Butter").turned([(0.48, 0, 0.7), (0.48, 0.12, 0.85), (0.38, 0.27, 0.95), (0.19, 0.35, 0.99), (0, 0.37, 1.0)], (0, -0.52, zc), sides=18, rot=(90, 0, 0))


def sign(look, glass):
    cc.couch, keep = emblem, cc.pick
    cc.pick = lambda l, names: keep(l, names + " Pine Butter")
    out = cc.sign(look, glass)
    cc.pick = keep
    return out


def roses(look, glass):
    """Climbing roses on a lattice at both sides of the door and over it."""
    b = arch.Build("Roses", pick(look, "Trim Leaf LeafDark Awning Butter White Clay Soil"), seed=21)
    rng = random.Random(4)
    y = FRONT - 0.62
    for s in (-1, 1):
        b.use("Clay").turned([(0.62, 0, 0.62), (0.80, 0.95, 0.85), (0.92, 1.0, 0.8), (0.92, 1.28, 0.97), (0.78, 1.3, 0.8), (0.74, 1.2, 0.5)], (s * 5.2, y - 0.25, 0.04), sides=14)
        b.use("Soil").p.cylinder(r=0.78, h=0.08, sides=12, at=(s * 5.2, y - 0.25, 1.17), color="")
        b.tone(0.6)
        for q in (-0.32, 0.32):
            b.use("Trim").board((0.11, 0.09, 8.7), (s * 5.2 + q, y + 0.12, 1.1), bevel=0).coat(0.88)
        for i in range(6):
            b.board((0.95, 0.07, 0.11), (s * 5.2, y + 0.06, 2.2 + 1.4 * i), bevel=0).coat(0.92)
    spots = [(s * (5.2 + 0.1 * math.sin(2.1 * i + s)), 1.75 + 1.02 * i, 0.54 - 0.01 * i) for s in (-1, 1) for i in range(9)]
    spots += [(x, 10.2 + 0.25 * math.cos(x * 0.6), 0.56) for x in (-4.4, -3.4, -2.35, 3.3, 4.3)]
    for i, (x, z, r) in enumerate(spots):
        b.foliage((x, y - 0.16, z), (r, 0.44, r * 1.02), 11, 0.46)
        for k in range(2):
            g = rng.uniform(0.2, 6.0)
            bx, bz = x + 0.36 * math.cos(g), z + 0.36 * math.sin(g)
            rose(b, (bx, y - 0.58, bz), rng.uniform(0.24, 0.33), ("Awning", "White", "Awning")[(i + k) % 3])
    return b.finish()


def rose(b, at, r, channel):
    """A small round rose turned to the street: a cup with a spiral of three rings."""
    for q, d, u in ((1.0, 0.0, 0.80), (0.72, 0.09, 0.92), (0.40, 0.16, 0.74)):
        b.use(channel).turned([(0.55 * q * r, 0, u - 0.18), (q * r, 0.10, u), (0.86 * q * r, 0.17, u + 0.06), (0, 0.13, u - 0.10)], (at[0], at[1] - d, at[2]), sides=8, rot=(90, 0, 0))


def pot(b, at, r, h, channel="Clay"):
    x, y, z = at
    b.use(channel).turned([(0.66 * r, 0, 0.62), (0.86 * r, 0.74 * h, 0.84), (r, 0.76 * h, 0.8), (r, h, 0.97), (0.84 * r, h, 0.85), (0.8 * r, 0.9 * h, 0.5)], at, sides=12)
    b.use("Soil").p.cylinder(r=0.84 * r, h=0.06, sides=10, at=(x, y, z + 0.86 * h), color="")
    b.tone(0.6)


def wall_arch(name, look):
    """The wall to the conservatory, with a square opening that rooms.archway() rounds."""
    b = arch.Build(name, pick(look, "Wall Inner Panel Trim Timber Stone"), seed=5)
    m = b.mark()
    a, _, top = rooms.ARCH
    hole = (-a, a, -1, top)
    ts.wall(b, D, W / 2, [hole], hole)  # yaw 0: the stone foot is open where the way goes
    ts.turn(b, m, 90, [], [])
    return b.finish()


def garden(look, glass):
    b = arch.Build("Garden", pick(look, "Path Grout Stone Leaf LeafDark Soil Awning Butter White Lilac Clay Accent Timber"), seed=11)
    w, y1, y0 = PATH
    b.use("Grout").ground(-w, w, y0, y1, z=0.0, tone=0.55)
    b.use("Path").paving(-w + 0.1, w - 0.1, y0, y1, z=0.04, seed=3)
    rng = random.Random(5)
    for x0, x1 in ((-13.4, -6.5), (6.5, 13.4)):
        y0b, y1b = (FRONT - 3.2, FRONT - 0.6) if x0 < 0 else (FRONT - 4.2, FRONT - 2.2)
        ts.kerb(b, [(x0, y1b), (x0, y0b), (x1, y0b), (x1, y1b)])
        b.use("Soil").ground(x0, x1, y0b, y1b, z=0.16, tone=0.6)
        yy = (y0b + y1b) / 2
        for x, r in ((x0 + 1.1, 0.95), (x1 - 1.1, 0.9)):
            b.foliage((x, yy, 0.8), (r, r * 0.95, r * 0.85), 18, 0.62)
        for i in range(5):  # tulips, as on the chimney
            q = x0 + 2.5 + (x1 - x0 - 5.0) * i / 4
            tulip(b, (q, yy + 0.35 * (-1) ** i, 0.95 + 0.2 * (i % 2)), 0.25, 0.52, ("Awning", "Butter", "White", "Lilac")[i % 4], (q, yy + 0.3 * (-1) ** i, 0.15))
            b.tuft((q, yy + 0.3 * (-1) ** i, 0.18), h=0.6, blades=5)
    rooms.outside(b)
    # a stepped plant stand under the eaves at the far side
    for i, (y, z) in enumerate(((-3.6, 0), (-3.6, 0), (-3.6, 0))):
        b.use("Timber").board((0.95, 6.0, 0.16), (-W / 2 - 0.95 - 0.95 * i, 0, 2.5 - 0.95 * i), bevel=0.04, row=i)
        for s in (-1, 1):
            b.board((0.8, 0.2, 2.5 - 0.95 * i), (-W / 2 - 0.95 - 0.95 * i, s * 2.7, 0), bevel=0, row=1)
        for k in range(4):
            at = (-W / 2 - 0.95 - 0.95 * i, -2.3 + 1.53 * k, 2.66 - 0.95 * i)
            pot(b, at, 0.38, 0.55, ("Clay", "White", "Accent")[(i + k) % 3])
            if (i + k) % 2:
                b.foliage((at[0], at[1], at[2] + 0.85), (0.46, 0.46, 0.45), 10, 0.36)
            else:
                for j in range(4):
                    g = math.tau * j / 4 + i
                    b.flower((at[0] + 0.18 * math.cos(g), at[1] + 0.18 * math.sin(g), at[2] + 0.5), 0.26, ("Awning", "Lilac", "White")[(k + j) % 3], "Butter", lean=(0.4 * math.cos(g), 0.4 * math.sin(g)), stem=0.42)
    return b.finish(budget=26000)


def build(look, glass, want=None):
    a, c = "WallPlusX", "WallMinusX"
    rooms.furnish()
    return {"WallFront": cc.wall_front(look, glass), "WallBack": ts.wall_back(look, glass), a: ts.wall_side(a, -90, look, glass), c: wall_arch(c, look),
            "Roof": roof(look, glass), "Sign": sign(look, glass), "Roses": roses(look, glass), "Counter": rooms.counter(look), "Boutique": rooms.boutique(look),
            "Conservatory": rooms.conservatory(look), "GreenFloor": rooms.green_floor(look), "Centre": rooms.centre(look), "GardenRoom": rooms.garden_room(look),
            "InsidePlanks": ts.inside_floor("Planks", look, glass), "Garden": garden(look, glass)}


def collision():
    side = (W - DOOR) / 2
    out = [((0, D / 2 - T / 2, H / 2), (W, T, H)), ((0, FRONT + T / 2, 10.25), (DOOR, T, 1.5)), ((-W / 2 + T / 2, 0, H / 2), (T, D, H))]
    for s in (-1, 1):
        out += [((s * (DOOR / 2 + side / 2), FRONT + T / 2, H / 2), (side, T, H)), ((s * 5.6, FRONT - 0.7, 1.2), (1.6, 1.4, 2.4))]
    out.append((((BAY[0] + BAY[1]) / 2, FRONT - 0.95, 4.4), (6.7, 1.9, 8.8)))
    out.append(((-W / 2 - 1.9, 0, 1.6), (3.0, 6.0, 3.2)))
    return out + rooms.collision()


def solid_roof(steps=7, thick=0.5):
    out = []
    pts = [(-x, z) for x, z in reversed(PROFILE)]
    for (xa, za), (xb, zb) in zip(pts, pts[1:]):
        L, roll = math.hypot(xb - xa, zb - za), math.atan2(zb - za, xb - xa)
        out.append(["Slope", [L, thick, YF + YB], [(xa + xb) / 2 + math.sin(roll) * thick / 2, (za + zb) / 2 - math.cos(roll) * thick / 2, (YB - YF) / 2], roll])
    for z in (FRONT + T / 2, D / 2 - T / 2):
        h = (TOP - 0.6 - H) / steps
        for i in range(steps):
            y = H + (i + 0.5) * h
            out.append(["Gable", [2 * (TOP - 0.6 - y) / P, h, T], [0, y, z], 0.0])
    return out


import petal_rooms as rooms  # noqa: E402  the two rooms; it draws with this file's hands

rooms.pp = SimpleNamespace(**globals())  # this file is loaded by path, so it is not in sys.modules
COUNTER, KEEPER = rooms.COUNTER, rooms.KEEPER

ROUTES = {"in": [(1.6, -24), (1.6, -11), (1.6, -8)], **rooms.ROUTES}
