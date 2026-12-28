"""Small scenes and town motifs for the village: things villagers use, and marks of a town that sews.

Each piece stands at its own origin (GROUPS), front to -Y; SOLID gives what one can't walk through.
PetalCrown and CozyCrown sit in the axes of architecture/petal_pine.py and cozy_corner.py.
Blender studs; Roblox is (-x, z, y).
"""
import math
import random

import cart
import cozy_corner
import hill_gate
import market
import notice_board as board
import petal_pine
import petal_rooms as rooms
import woodland
from mathutils import Matrix, Vector

from lowpoly import architecture as arch

TINT = {**cart.TINT, **woodland.TINT, **hill_gate.TINT, "Marble": "#DDD3C2", "Awning": "#EFA9B4", "Sky": "#A9CFE6", "Linen": "#F1E6D3", "Straw": "#EBCF9C", "Pink": "#E8A5AE", "Clay": "#D3926F", "Rose": "#E9929F"}
GROUPS, SOLID = {}, {}


def piece(name, *solid):
    def keep(fn):
        GROUPS[name], SOLID[name] = fn, solid
        return fn
    return keep


def ball(b, ch, at, r, scale=(1, 1, 1), detail=2, tone=0.80):
    b.use(ch).p.sphere(r=r, detail=detail, at=at, scale=scale, color="").smooth()
    b.tone(lambda co, n: tone + 0.16 * n.z - 0.04 * n.y)


def disc(r, n=24):
    return [(r * math.cos(math.tau * i / n), r * math.sin(math.tau * i / n)) for i in range(n)]


def button(b, ch, at, r, flat=False, holes="Cocoa", thick=0.16):
    """A sewing button with a rim and four holes: upright towards -Y, or flat on the ground."""
    x, y, z = at
    prof = [(0, 0, 0.8), (0.70 * r, 0, 0.82), (0.76 * r, 0.05, 0.62), (0.80 * r, thick * 0.9, 0.93), (0.94 * r, thick, 0.98), (r, thick * 0.6, 0.86), (r, -0.10, 0.6)]
    prof = [(q, h + (0.06 if i < 2 else 0), t) for i, (q, h, t) in enumerate(prof)]
    b.use(ch).turned(list(reversed(prof)), at, sides=28, rot=(0, 0, 0) if flat else (90, 0, 0))
    for sx in (-1, 1):
        for sy in (-1, 1):
            u, v = sx * 0.24 * r, sy * 0.24 * r
            p = (x + u, y + v, z + 0.05) if flat else (x + u, y - 0.05, z + v)
            b.use(holes).p.cylinder(r=0.12 * r, h=0.025, sides=10, at=p, rot=(0, 0, 0) if flat else (90, 0, 0), color="")
            b.tone(0.6)


def stitches(b, ch, pts, long=0.42, gap=0.26, wide=0.075, up=0.03):
    """A running stitch on the ground along points (x, y, z)."""
    pts = [Vector(p) for p in pts]
    run, at = long + gap, gap / 2
    for p, q in zip(pts, pts[1:]):
        d = (q - p)
        L, d = d.length, d.normalized()
        while at + long <= L:
            a, e = p + d * at, p + d * (at + long)
            side = Vector((-d.y, d.x, 0))
            b.use(ch).beam([(tuple(a + Vector((0, 0, 0))), wide * 0.5, 0.03), (tuple((a + e) / 2 + Vector((0, 0, up))), wide, 0.045), (tuple(e), wide * 0.5, 0.03)], tuple(side), (0, 0, 1), bevel=0.015).coat(0.95)
            at += run
        at = max(0.0, at - L)


def little_roof(b, z, half, deep, rise, ch, y=0.0):
    """A small roof of round shingles over a box, ridge along x."""
    L = math.hypot(deep, rise)
    for s in (-1, 1):
        rows = 4
        for k in range(rows):
            t0, t1 = k / rows, (k + 1.35) / rows
            for i in range(round(2 * half / 0.62)):
                w = 2 * half / round(2 * half / 0.62)
                x = -half + w * (i + 0.5 + 0.0 * k)
                q = lambda t, h: Vector((0, y + s * deep * (1 - min(t, 1.0)), z + rise * min(t, 1.0) + h))
                n = Vector((0, s * rise, deep)).normalized()
                lo, hi = q(t0, 0) + n * 0.09, q(t1, 0) + n * 0.015
                m = lo + (hi - lo) * 0.22
                hw = w * 0.48
                V = [(x - hw, *m[1:]), (x - hw * 0.62, *(lo + (m - lo) * 0.25)[1:]), (x, *lo[1:]), (x + hw * 0.62, *(lo + (m - lo) * 0.25)[1:]), (x + hw, *m[1:]), (x + hw, *hi[1:]), (x - hw, *hi[1:])]
                U = [0.86, 0.95, 0.98, 0.95, 0.86, 0.62, 0.62]
                b.use(ch).raw(V, [tuple(range(7))], [u - 0.06 * ((i + k) % 2) for u in U], out=tuple(n))
        n = Vector((0, s * rise, deep)).normalized()
        c = [Vector((sx * half, y + s * deep, z)) for sx in (-1, 1)] + [Vector((sx * half, y, z + rise)) for sx in (1, -1)]
        b.use("Timber").raw([tuple(p) for p in c], [(0, 1, 2, 3)], [0.55] * 4, out=tuple(-n))
        for sx in (-1, 1):  # boards along the gable ends
            b.use("Trim").beam([((sx * half, y + s * (deep + 0.06), z - 0.03), 0.07, 0.14), ((sx * half, y, z + rise + 0.03), 0.07, 0.14)], (1, 0, 0), tuple(n), bevel=0.03).coat(0.94)
    b.use("Trim").board((2 * half + 0.16, 0.26, 0.16), (0, y, z + rise + 0.05), bevel=0.05).coat(0.96)


# ---- things villagers use


@piece("NoticeBoard", ((0, 0, 2.2), (4.6, 0.8, 4.4)))
def notice_board(b):
    board.frame(b)  # architecture/notice_board.py; build() adds its papers


@piece("LendingLibrary", ((0, 0, 1.9), (1.9, 1.5, 3.8)))
def lending_library(b):
    b.use("Timber").board((0.46, 0.46, 1.9), (0, 0, 0), bevel=0.09, row=1)
    for s in (-1, 1):
        b.beam([((s * 0.12, 0, 1.0), 0.11, 0.11), ((s * 0.72, 0, 1.78), 0.11, 0.11)], (0, 1, 0), (-s * 0.6, 0, 0.8), bevel=0.03, row=0)
    b.use("Accent").board((2.2, 1.5, 0.18), (0, 0, 1.78), bevel=0.05).coat(0.92)
    for s in (-1, 1):
        b.board((0.14, 1.24, 1.92), (s * 0.94, 0, 1.94), bevel=0.03).coat(0.86)
    b.board((1.9, 0.12, 1.92), (0, 0.56, 1.94), bevel=0.02).coat(0.62, 0.66)
    b.use("Trim").board((1.8, 1.08, 0.10), (0, 0.02, 2.86), bevel=0.02).coat(0.88)
    for s in (-1, 1):
        b.use("Trim").board((0.16, 0.10, 1.92), (s * 0.94, -0.62, 1.94), bevel=0.03).coat(0.96)
    b.board((2.04, 0.10, 0.16), (0, -0.62, 3.78), bevel=0.03).coat(0.96)
    rng = random.Random(4)
    for z in (1.96, 2.96):  # books, one leaning
        x = -0.80
        for i in range(9):
            w, h = rng.uniform(0.11, 0.18), rng.uniform(0.56, 0.74)
            if x + w > 0.62:
                break
            ch = ("Rose", "Sky", "Butter", "Accent", "Lilac", "Cream", "Cocoa")[(i * 3 + (z > 2.5) * 2) % 7]
            b.use(ch).board((w, 0.62, h), (x + w / 2, -0.10 + rng.uniform(-0.04, 0.04), z), bevel=0.025).coat(0.86)
            x += w + 0.012
        b.use("Rose").beam([((x + 0.10, -0.10, z + 0.02), 0.07, 0.31), ((x + 0.32, -0.10, z + 0.56), 0.07, 0.31)], (0.92, 0, -0.38), (0, 1, 0), bevel=0.02).coat(0.88)
    # the glass door stands open: only its frame
    M = lambda u, v: (-1.02 - 0.42 * u, -0.66 - 0.82 * u, 1.98 + 1.76 * v)
    for a, e in (((0, 0), (1, 0)), ((0, 1), (1, 1)), ((0, 0), (0, 1)), ((1, 0), (1, 1)), ((0, 0.5), (1, 0.5))):
        up = (0, 0, 1) if a[1] == e[1] else (0.42, 0.82, 0)
        b.use("Trim").beam([(M(*a), 0.045, 0.07), (M(*e), 0.045, 0.07)], (0.82, -0.42, 0), up, bevel=0.02).coat(0.95)
    ball(b, "Honey", (-1.40, -1.40, 2.86), 0.07, detail=1)
    little_roof(b, 3.90, 1.30, 0.95, 0.80, "Rose")
    b.use("Accent").raw([(-0.98, -0.60, 3.92), (0.98, -0.60, 3.92), (0.98, 0.60, 3.92), (-0.98, 0.60, 3.92)], [(0, 1, 2, 3)], [0.6] * 4, out=(0, 0, 1))
    for s in (-1, 1):
        b.use("Trim").raw([(s * 1.0, -0.84, 3.92), (s * 1.0, 0.84, 3.92), (s * 1.0, 0, 4.64)], [(0, 1, 2)], [0.86] * 3, out=(s, 0, 0))
    for k, (x, y, w) in enumerate(((0.62, -0.42, 0.62), (0.60, -0.40, 0.54), (0.65, -0.44, 0.46))):  # returned books on a crate
        b.use(("Sky", "Butter", "Rose")[k]).board((w, 0.44, 0.13), (x + 0.75, y, 0.72 + 0.135 * k), bevel=0.03, yaw=0.2 * k).coat(0.88)
    b.use("Timber").board((0.95, 0.75, 0.70), (1.38, -0.42, 0.02), bevel=0.05, row=0)


@piece("GardenCart", ((0, 0, 1.0), (4.6, 2.5, 2.0)))
def garden_cart(b):
    cart.both(b)
    for x, y in ((-1.0, -1.18), (-1.0, 1.18)):
        cart.wheel(b, x, y, 0.92, 0.92)
    b.use("Timber").beam([((-1.0, -1.2, 0.92), 0.09, 0.09), ((-1.0, 1.2, 0.92), 0.09, 0.09)], (1, 0, 0), (0, 0, 1), bevel=0.02, row=0)
    for i in range(4):
        b.board((4.0, 0.47, 0.14), (0, -0.72 + 0.48 * i, 1.12), bevel=0.03, row=i % 3)
    for y in (-0.98, 0.98):
        b.use("Accent").board((4.1, 0.13, 0.46), (0, y, 1.14), bevel=0.04).coat(0.9)
        b.use("Timber").beam([((1.9, y * 0.86, 1.18), 0.08, 0.09), ((2.7, y * 0.86, 1.32), 0.08, 0.09), ((3.5, y * 0.80, 1.72), 0.07, 0.08)], (0, 1, 0), (0, 0, 1), bevel=0.03, row=0)
        b.board((0.15, 0.15, 1.12), (1.72, y * 0.8, 0.02), bevel=0.03, row=1)
    b.beam([((3.4, -0.86, 1.68), 0.07, 0.07), ((3.4, 0.86, 1.68), 0.07, 0.07)], (1, 0, 0), (0, 0, 1), bevel=0.02, row=0)
    b.use("Accent").board((0.13, 1.96, 0.46), (-2.0, 0, 1.14), bevel=0.04).coat(0.9)
    for x, y, r, kind, k in ((-1.45, -0.45, 0.42, "tulip", 1), (-0.45, 0.42, 0.40, "lavender", 2), (0.35, -0.48, 0.40, "daisy", 3), (-1.5, 0.48, 0.36, "bush", 4)):
        petal_pine.pot(b, (x, y, 1.26), r, 0.72)
        rooms.plant(b, (x, y, 1.90), r * 0.95, kind, k)
    market.sack(b, (1.18, 0.30, 1.26), 0.44, 0.95, "Linen", fill="Soil", tag=None, seed=3)
    market.sack(b, (2.35, -1.05, 0.0), 0.48, 1.05, "Straw", fill=None, tag=None, seed=5)
    water_can(b, (1.25, -0.52, 1.26), 0.34)


def water_can(b, at, r):
    x, y, z = at
    b.use("Sky").turned([(r, 0, 0.72), (r, 0.05, 0.9), (0.92 * r, 1.45 * r, 0.9), (0.70 * r, 1.62 * r, 0.96), (0.45 * r, 1.66 * r, 0.6)], at, sides=14)
    b.beam([((x - 0.85 * r, y, z + 0.45 * r), 0.055, 0.055), ((x - 1.7 * r, y, z + 1.55 * r), 0.045, 0.045)], (0, 1, 0), (0.7, 0, 0.7), bevel=0.01).coat(0.9)
    b.use("Honey").p.cylinder(r=0.13, h=0.09, sides=10, at=(x - 1.7 * r, y, z + 1.55 * r), rot=(0, -50, 0), color="")
    b.tone(0.9)
    n = 8
    b.use("Sky").beam([((x + r * (0.55 + 0.75 * math.sin(math.pi * i / n)), y, z + r * (0.35 + 1.75 * i / n)), 0.05, 0.04) for i in range(n + 1)], (0, 1, 0), (0, 0, 1), bevel=0.01).coat(0.95)


@piece("SeedBasket", ((0, 0, 0.6), (2.4, 1.5, 1.2)))
def seed_basket(b):
    market.basket(b, (-0.35, 0, 0), 0.82, 0.85)
    b.use("Soil").p.cylinder(r=0.72, h=0.08, sides=14, at=(-0.35, 0, 0.60), color="")
    b.tone(0.5)
    for i, (x, y, ch, tilt) in enumerate(((-0.78, -0.12, "Rose", -0.2), (-0.50, -0.30, "Butter", 0.08), (-0.20, -0.18, "Sky", 0.2))):  # packets of seed
        c, s = math.cos(tilt), math.sin(tilt)
        b.use(ch).beam([((x, y, 0.62), 0.17, 0.035), ((x + 0.55 * s, y - 0.06, 0.62 + 0.62 * c), 0.17, 0.035)], (c, 0, -s), (0, -1, 0.1), bevel=0.01).coat(0.92)
        hill_gate.daisy(b, (x + 0.36 * s, y - 0.085, 0.62 + 0.38 * c), 0.13, n=6)
    b.use("Timber").beam([((0.10, 0.18, 0.60), 0.06, 0.06), ((0.28, 0.24, 1.42), 0.07, 0.07)], (1, 0, 0), (0, 1, 0), bevel=0.02, row=1)
    b.use("Timber").beam([((0.05, 0.24, 1.44), 0.06, 0.06), ((0.52, 0.24, 1.40), 0.06, 0.06)], (0, 1, 0), (0, 0, 1), bevel=0.02, row=0)
    for k in (-1, 1):  # gloves over the rim
        ball(b, "Accent", (-0.35 + 0.78, -0.30 + 0.22 * k, 0.86), 0.17, (0.7, 0.9, 1.5), 1)
    petal_pine.pot(b, (1.05, 0.12, 0), 0.40, 0.62)
    petal_pine.pot(b, (1.05, 0.12, 0.34), 0.38, 0.62)
    petal_pine.pot(b, (0.92, -0.62, 0), 0.30, 0.46)
    rooms.plant(b, (0.92, -0.62, 0.40), 0.28, "daisy", 2)


@piece("FabricCrates", ((0, 0, 1.1), (4.0, 2.2, 2.2)))
def fabric_crates(b):
    def crate(x, y, z, w, d, h, yaw=0.0):
        for s in (-1, 1):
            for k in range(3):
                b.use("Timber").board((w, 0.12, h / 3 - 0.05), (x, y + s * (d / 2 - 0.06), z + k * h / 3 + 0.02), bevel=0.03, row=k % 3)
                b.board((0.12, d - 0.2, h / 3 - 0.05), (x + s * (w / 2 - 0.06), y, z + k * h / 3 + 0.02), bevel=0.03, row=(k + 1) % 3)
            for q in (-1, 1):
                b.board((0.20, 0.10, h), (x + s * (w / 2 - 0.12), y + q * (d / 2 + 0.03), z), bevel=0.03, row=1)
        b.board((w - 0.1, d - 0.1, 0.10), (x, y, z + 0.02), bevel=0.02, row=0)

    crate(-0.95, 0, 0, 1.9, 1.7, 1.15)
    crate(1.05, 0.1, 0, 1.75, 1.6, 0.95)
    crate(-0.75, 0.05, 1.11, 1.6, 1.4, 0.85)
    for i, (x, ch) in enumerate(((-1.25, "Rose"), (-0.78, "Sky"), (-0.30, "Butter"))):  # rolls standing in the upper one
        z = 1.22
        b.use(ch).turned([(0.20, 0, 0.6), (0.21, 0.04, 0.86), (0.21, 1.26 - 0.18 * i, 0.92), (0.17, 1.30 - 0.18 * i, 0.7), (0.07, 1.28 - 0.18 * i, 0.5)], (x, 0.12 * (i % 2), z), sides=12)
        b.use("Straw").p.cylinder(r=0.07, h=0.14, sides=8, at=(x, 0.12 * (i % 2), z + 1.24 - 0.18 * i), color="")
        b.tone(0.8)
    b.use("Linen").board((1.45, 1.3, 0.54), (1.05, 0.1, 0.10), bevel=0.05).coat(0.8)
    for i in range(3):  # and folded cloth in the lower one
        b.use(("Lilac", "White", "Accent")[i]).board((1.28 - 0.06 * i, 1.1, 0.24), (1.05, 0.1, 0.62 + 0.245 * i), bevel=0.10).coat(0.9)
    b.use("Rose").board((0.12, 1.14, 0.78), (1.05, 0.1, 0.61), bevel=0.03).coat(0.92)
    market.spool(b, (1.62, -1.12, 0), 0.26, 0.56, "Rose")
    market.spool(b, (1.02, -1.20, 0), 0.22, 0.44, "Butter")
    button(b, "Honey", (-0.95, -0.94, 0.58), 0.30, thick=0.08)


@piece("PicnicRest", ((0.5, 0, 0.4), (1.6, 1.4, 0.8)))
def picnic_rest(b):
    n = 5  # the folded blanket: one check in two colours, its layers in front
    for k in range(3):
        b.use(("Rose", "White", "Rose")[k]).board((1.9 - 0.05 * k, 1.5 - 0.04 * k, 0.17), (-1.0, 0, 0.02 + 0.165 * k), bevel=0.075).coat(0.9)
    for i in range(n):
        for j in range(4):
            if (i + j) % 2:
                x, y = -1.0 - 0.86 + 1.72 * (i + 0.5) / n, -0.66 + 1.32 * (j + 0.5) / 4
                b.use("White").raw([(x - 0.17, y - 0.16, 0.523), (x + 0.17, y - 0.16, 0.523), (x + 0.17, y + 0.16, 0.523), (x - 0.17, y + 0.16, 0.523)], [(0, 1, 2, 3)], [0.92] * 4, out=(0, 0, 1))
    market.basket(b, (0.75, 0.05, 0), 0.72, 0.74, handles=False)
    m = 10
    b.use("Straw").beam([((0.75 + 0.70 * math.cos(math.pi * i / m), 0.05, 0.62 + 0.95 * math.sin(math.pi * i / m)), 0.075, 0.05) for i in range(m + 1)], (0, 1, 0), lambda i: (math.cos(math.pi * i / m), 0, math.sin(math.pi * i / m) + 0.01), bevel=0.02).coat(0.88)
    ball(b, "White", (0.75, 0.05, 0.72), 0.66, (1, 1, 0.26), 2, 0.86)
    for x, y, r in ((0.52, -0.16, 0.17), (0.92, 0.10, 0.18), (0.70, 0.36, 0.15)):  # strawberries on the napkin
        ball(b, "Cap", (x, y, 0.96), r, (1, 1, 1.1), 1)
        b.use("Leaf").p.cylinder(r=r * 0.7, h=0.03, sides=5, at=(x, y, 0.94 + r), color="")
        b.tone(0.7)
    b.use("Accent").turned([(0.17, 0, 0.7), (0.17, 0.42, 0.92), (0.07, 0.58, 0.95), (0.07, 0.72, 0.9), (0, 0.73, 0.7)], (0.02, -0.72, 0), sides=12)


@piece("PotFence", ((0, 0.25, 1.0), (6.0, 0.7, 2.0)), ((-0.3, -0.55, 0.5), (4.4, 1.0, 1.0)))
def pot_fence(b):
    cart.both(b)
    for i, (x, h) in enumerate(((-2.8, 2.0), (-0.95, 2.12), (0.95, 2.02), (2.8, 2.1))):
        woodland.limb(b, [(x, 0.3, 0.0, 0.17), (x + 0.04, 0.3, 0.9, 0.15), (x - 0.03, 0.3, h, 0.14)], ch="Timber", n=8, seed=i, ends=(False, True))
    for z, lean in ((0.72, 0.06), (1.48, -0.05)):
        woodland.limb(b, [(-3.2, 0.10, z - lean, 0.11), (0, 0.12, z + 0.03, 0.12), (3.2, 0.10, z + lean, 0.10)], ch="Timber", n=8, seed=z, ends=(True, True))
    for x, y, r, h, kind, k in ((-2.1, -0.62, 0.52, 0.86, "hydrangea", 1), (-1.05, -0.46, 0.38, 0.62, "tulip", 2), (-0.25, -0.70, 0.30, 0.46, "daisy", 3), (1.45, -0.55, 0.46, 0.74, "lavender", 4)):
        petal_pine.pot(b, (x, y, 0), r, h)
        rooms.plant(b, (x, y, h - 0.06), r * 0.95, kind, k)
    for k in range(3):  # a pile of empty ones, and one that fell over
        petal_pine.pot(b, (0.55, -0.42, 0.24 * k), 0.30, 0.46)
    b.use("Clay").turned([(0.18, 0, 0.62), (0.25, 0.32, 0.84), (0.30, 0.33, 0.8), (0.30, 0.44, 0.97), (0.24, 0.44, 0.8), (0.17, 0.04, 0.4)], (2.35, -0.50, 0.28), sides=12, rot=(90, 0, -35))
    rooms.vine(b, [(2.8, 0.14, 0.2), (2.7, 0.10, 1.0), (2.4, 0.0, 1.56), (1.6, -0.02, 1.62), (0.9, 0.02, 1.58)], 0.30, 0.26, ("White", "Rose"), seed=6)


@piece("SpoolTable", ((0, 0, 0.9), (2.2, 2.2, 1.8)), ((-2.0, -0.6, 0.5), (1.1, 1.1, 1.0)), ((1.6, -1.4, 0.5), (1.1, 1.1, 1.0)), ((0.9, 1.9, 0.5), (1.1, 1.1, 1.0)))
def spool_table(b):
    market.spool(b, (0, 0, 0), 0.92, 1.62, "Accent", sides=20)
    button(b, "Honey", (0, 0, 1.68), 1.36, flat=True, thick=0.18)
    for x, y, ch in ((-2.0, -0.6, "Rose"), (1.6, -1.4, "Sky"), (0.9, 1.9, "Butter")):
        market.spool(b, (x, y, 0), 0.50, 0.92, ch)
        ball(b, "White" if ch != "Butter" else "Rose", (x, y, 0.94), 0.46, (1, 1, 0.30), 2, 0.86)
    b.use("White").turned([(0.16, 0, 0.8), (0.24, 0.05, 0.95), (0.27, 0.30, 0.98), (0.23, 0.30, 0.7), (0.0, 0.22, 0.5)], (-0.45, -0.30, 1.75), sides=12)
    b.use("Rose").board((0.52, 0.66, 0.12), (0.42, 0.18, 1.74), bevel=0.03, yaw=0.4).coat(0.9)
    b.use("Accent").turned([(0.13, 0, 0.8), (0.20, 0.18, 0.9), (0.09, 0.40, 0.95), (0.12, 0.46, 0.95), (0.07, 0.44, 0.5)], (0.35, -0.55, 1.75), sides=10)
    cart.both(b)
    b.flower((0.35, -0.55, 2.14), 0.24, "White", "Butter", stem=0.32, n=7)


# ---- marks of a town that sews


@piece("PlushStatue", ((0, 0, 1.6), (4.0, 4.0, 3.2)))
def plush_statue(b):
    """A stone bear that holds a flower, on a button."""
    button(b, "Stone", (0, 0, 0.10), 2.35, flat=True, holes="Rock", thick=0.42)
    b.use("Marble").turned([(1.40, 0.10, 0.6), (1.46, 0.42, 0.9), (1.18, 0.52, 0.86), (1.12, 1.45, 0.9), (1.30, 1.56, 0.95), (1.30, 1.78, 0.98), (0, 1.80, 0.94)], (0, 0, 0.12), sides=20)
    z = 1.90
    m = "Marble"
    ball(b, m, (0, 0.05, z + 0.78), 0.82, (1, 0.88, 1.02), 2)
    ball(b, m, (0, -0.06, z + 2.05), 0.80, (1.04, 0.94, 0.92), 2, 0.84)
    ball(b, m, (0, -0.72, z + 1.88), 0.31, (1.12, 0.75, 0.82), 2, 0.86)
    for s in (-1, 1):
        ball(b, m, (s * 0.62, 0.02, z + 2.62), 0.30, (1, 0.62, 1), 2)
        ball(b, "Stone", (s * 0.62, -0.13, z + 2.62), 0.18, (1, 0.45, 1), 1, 0.74)
        ball(b, m, (s * 0.48, -0.66, z + 0.24), 0.34, (0.9, 1.35, 0.8), 2)
        ball(b, "Stone", (s * 0.50, -1.08, z + 0.26), 0.21, (1, 0.35, 1), 1, 0.72)
        ball(b, m, (s * 0.60, -0.46, z + 1.06), 0.26, (0.95, 1.5, 0.9), 2)
        ball(b, "Cocoa", (s * 0.30, -0.76, z + 2.14), 0.085, (1, 0.6, 1.1), 1, 0.5)
    ball(b, "Cocoa", (0, -0.94, z + 1.99), 0.115, (1.2, 0.7, 0.85), 1, 0.5)
    b.use("Leaf").beam([((0, -0.88, z + 0.72), 0.05, 0.05), ((0.02, -0.90, z + 1.40), 0.045, 0.045)], (1, 0, 0), (0, 1, 0), bevel=0)
    hill_gate.daisy(b, (0.02, -0.93, z + 1.40), 0.42, "Rose", n=8)
    n = 24
    b.use("Rose").beam([((0.62 * math.cos(math.tau * i / n), 0.62 * math.sin(math.tau * i / n) - 0.02, z + 1.42), 0.10, 0.10) for i in range(n + 1)], lambda i: (math.cos(math.tau * i / n), math.sin(math.tau * i / n), 0), (0, 0, 1), bevel=0.03).coat(0.88)
    for s in (-1, 1):
        ball(b, "Rose", (s * 0.24, -0.72, z + 1.44), 0.19, (1.3, 0.55, 0.9), 1)
    stitches(b, "Rose", [(2.02 * math.cos(math.tau * i / 36), 2.02 * math.sin(math.tau * i / 36), 0.475) for i in range(37)], 0.34, 0.24)
    woodland.dome(b, "Moss", lambda u, v, h: Vector((0.75 + u, 0.55 + v, 1.91 + h)), 0.36, 0.10, 0.14, 2)
    woodland.dome(b, "MossLight", lambda u, v, h: Vector((-1.75 + u, 0.9 + v, 0.40 + h)), 0.42, 0.14, 0.14, 1)


@piece("ButtonInlay")
def button_inlay(b):
    button(b, "Honey", (0, 0, 0.06), 1.45, flat=True, thick=0.12)
    b.use("Stone")
    for i in range(14):
        a = math.tau * i / 14
        ball(b, "Stone", (1.72 * math.cos(a), 1.72 * math.sin(a), 0.04), 0.27, (1.12, 1.12, 0.36), 1, 0.82)


@piece("FlowerInlay")
def flower_inlay(b):
    """An embroidered flower laid in stone: petals, a heart and a ring of stitches."""
    b.use("Marble").turned([(1.62, -0.05, 0.6), (1.62, 0.09, 0.9), (1.54, 0.12, 0.96), (0, 0.12, 0.93)], (0, 0, 0), sides=28)
    for i in range(6):
        a = math.tau * i / 6
        b.use("Rose" if i % 2 else "Blush").p.sphere(r=1.0, detail=1, at=(0.62 * math.cos(a), 0.62 * math.sin(a), 0.12), rot=(0, 0, math.degrees(a)), scale=(0.42, 0.27, 0.07), color="").smooth()
        b.tone(0.86)
        g = a + math.tau / 12
        b.use("Accent").p.sphere(r=1.0, detail=1, at=(0.98 * math.cos(g), 0.98 * math.sin(g), 0.12), rot=(0, 0, math.degrees(g)), scale=(0.24, 0.10, 0.05), color="").smooth()
        b.tone(0.82)
    ball(b, "Butter", (0, 0, 0.13), 0.28, (1, 1, 0.35), 1, 0.86)
    stitches(b, "Accent", [(1.34 * math.cos(math.tau * i / 32), 1.34 * math.sin(math.tau * i / 32), 0.13) for i in range(33)], 0.26, 0.20, 0.06, 0.02)


@piece("StitchKerb")
def stitch_kerb(b):
    """Six studs of kerb with a running stitch on it."""
    for i, (x, w) in enumerate(((-2.2, 1.5), (-0.6, 1.6), (1.05, 1.6), (2.45, 1.1))):
        b.use("Marble" if i % 2 else "Stone").board((w, 0.52, 0.30), (x, 0, -0.02), bevel=0.10).coat(0.88)
    stitches(b, "Rose", [(-2.9, 0, 0.285), (2.95, 0, 0.285)], 0.44, 0.28, 0.07, 0.03)


@piece("GateApron")
def gate_apron(b):
    """Dressed stones in a half round before the gate of Flower Hill, a flower in the middle."""
    rng = random.Random(3)
    for r0, r1, n in ((1.75, 3.0, 7), (3.1, 4.5, 11)):
        for i in range(n):
            a0, a1 = math.pi + math.pi * i / n + 0.02, math.pi + math.pi * (i + 1) / n - 0.02
            m = 3
            top = [(r1 * math.cos(a0 + (a1 - a0) * k / m), r1 * math.sin(a0 + (a1 - a0) * k / m)) for k in range(m + 1)] + [(r0 * math.cos(a1 + (a0 - a1) * k / m), r0 * math.sin(a1 + (a0 - a1) * k / m)) for k in range(m + 1)]
            c = Vector((sum(p[0] for p in top) / len(top), sum(p[1] for p in top) / len(top)))
            t, h = rng.uniform(0.80, 0.93), 0.10 + rng.uniform(0, 0.03)
            inner = [c + (Vector(p) - c) * 0.90 for p in top]
            k = len(top)
            V = [(p[0], p[1], -0.05) for p in top] + [(p[0], p[1], h * 0.6) for p in top] + [(p.x, p.y, h) for p in inner]
            F = [(j, (j + 1) % k, k + (j + 1) % k, k + j) for j in range(k)] + [(k + j, k + (j + 1) % k, 2 * k + (j + 1) % k, 2 * k + j) for j in range(k)] + [tuple(range(2 * k, 3 * k))]
            b.use(("Stone", "Marble", "Rock")[(i * 2 + (n > 8)) % 3]).raw(V, F, [t - 0.2] * k + [t] * k + [t + 0.05] * k, out=lambda q, c=c: (q.x - c.x, q.y - c.y, 0.6))


@piece("RoseFence", ((0, 0, 0.9), (5.6, 0.7, 1.8)))
def rose_fence(b, way=1):
    """A low white fence that climbing roses have reached; stands beside the gate's piers."""
    for x in (-2.7, 0, 2.7):
        b.use("Trim").board((0.26, 0.26, 1.95), (x, 0.06, 0), bevel=0.05).coat(0.94)
        ball(b, "Honey", (x, 0.06, 2.05), 0.17, detail=1)
    for z in (0.52, 1.30):
        b.use("Trim").board((5.5, 0.11, 0.18), (0, 0.06, z), bevel=0.03).coat(0.88)
    for i in range(10):
        x = -2.34 + 0.52 * i
        b.use("Trim").cutout(hill_gate.picket(0.30, 1.52 + 0.10 * math.sin(i * 1.1)), 0.10, at=(x, -0.06, 0.12), bevel=0.025).coat(0.97)
    rng = random.Random(8)
    for i, (x, z, r) in enumerate(((2.5, 0.62, 0.62), (2.0, 1.35, 0.52), (1.15, 1.62, 0.46), (0.25, 1.52, 0.42), (-0.6, 1.66, 0.34), (-1.4, 1.45, 0.26))):
        x *= way
        b.foliage((x, -0.02, z), (r * 1.15, 0.42, r * 0.8), 18, 0.32, low=-0.8)
        for k in range(3 if r > 0.4 else 1):
            hill_gate.rose(b, (x + rng.uniform(-0.3, 0.3), -0.42 if k < 2 else 0.42, z + rng.uniform(-0.15, 0.25)), rng.uniform(0.19, 0.26), ("Rose", "Blush", "White")[(i + k) % 3], 0 if k < 2 else math.pi, 0.2)


@piece("RoseFenceLeft", ((0, 0, 0.9), (5.6, 0.7, 1.8)))
def rose_fence_left(b):
    rose_fence(b, -1)


@piece("HangBasket")
def hang_basket(b):
    """An iron arm with a basket of flowers; the origin lies where the arm meets its post or wall."""
    cart.both(b)
    b.use("Metal").board((0.22, 0.10, 0.9), (0, 0.0, -0.62), bevel=0.03).coat(0.7)
    b.beam([((0, 0, 0.12), 0.05, 0.05), ((0, -0.6, 0.24), 0.05, 0.05), ((0, -1.12, 0.16), 0.045, 0.045), ((0, -1.25, 0.0), 0.04, 0.04)], (1, 0, 0), (0, 0.2, 1), bevel=0.01).coat(0.72)
    b.beam([((0, 0, -0.48), 0.04, 0.04), ((0, -0.42, -0.20), 0.04, 0.04), ((0, -0.78, 0.20), 0.035, 0.035)], (1, 0, 0), (0, 0.6, 0.6), bevel=0.01).coat(0.7)
    c = Vector((0, -1.25, -1.42))
    for i in range(3):
        a = math.tau * i / 3 + 0.5
        market.rod(b.use("Metal"), (0, -1.25, 0.02), (c.x + 0.62 * math.cos(a), c.y + 0.62 * math.sin(a), c.z + 0.05), 0.022, 5)
        b.tone(0.6)
    b.use("Straw").turned([(0.0, -0.58, 0.5), (0.34, -0.50, 0.66), (0.60, -0.20, 0.80), (0.68, 0.02, 0.92), (0.72, 0.10, 0.97), (0.62, 0.10, 0.7)], tuple(c), sides=14)
    b.foliage((c.x, c.y, c.z + 0.16), (0.74, 0.74, 0.40), 26, 0.34, low=-0.5)
    for i in range(9):
        a, q = i * 2.4, 0.18 + 0.055 * i
        b.flower((c.x + q * math.cos(a), c.y + q * math.sin(a), c.z + 0.42 - 0.02 * i), 0.24, ("Rose", "White", "Lilac")[i % 3], "Butter", lean=(0.7 * math.cos(a), 0.7 * math.sin(a)), stem=0.20, n=6)
    for i in range(4):
        a = i * 1.57 + 0.4
        p = Vector((c.x + 0.68 * math.cos(a), c.y + 0.68 * math.sin(a), c.z + 0.10))
        rooms.vine(b, [p, p + Vector((0.12 * math.cos(a), 0.12 * math.sin(a), -0.28)), p + Vector((0.05 * math.cos(a), 0.05 * math.sin(a), -0.52 - 0.15 * (i % 2)))], 0.27, 0.085, ("White", "Rose"), seed=i)


@piece("SpoolPost", ((0, 0, 0.9), (0.9, 0.9, 1.8)))
def spool_post(b):
    """A thread spool as a bollard, its end of thread in a loop."""
    b.use("Stone").turned([(0.52, 0, 0.6), (0.54, 0.16, 0.9), (0.44, 0.24, 0.95), (0, 0.24, 0.9)], (0, 0, 0), sides=14)
    market.spool(b, (0, 0, 0.22), 0.40, 1.25, "Rose", wind=4)
    n = 14
    b.use("Rose").beam([((0.33 + 0.16 * math.sin(math.pi * i / n) + 0.22 * i / n, -0.12, 0.62 - 0.52 * i / n), 0.032, 0.032) for i in range(n + 1)], (0, 1, 0), (0.7, 0, 0.7), bevel=0).coat(0.85)
    ball(b, "Honey", (0, 0, 1.58), 0.19, detail=1)


def pitched(line, xs, front, low, draw):
    for x in xs:
        for s in (-1, 1):
            draw(s * x, (s * x, front, line(x) - low), s)


@piece("PetalCrown")
def petal_crown(b):
    """Petal & Pine: a great daisy on the ridge and small ones along the gable's boards."""
    top, y = petal_pine.TOP, -petal_pine.YF
    b.use("Accent").turned([(0.62, 0, 0.7), (0.66, 0.22, 0.9), (0.34, 0.40, 0.95), (0.20, 0.62, 0.9), (0.15, 1.7, 0.92)], (0, y + 0.55, top + 0.10), sides=14)
    hill_gate.daisy(b, (0, y + 0.42, top + 2.75), 1.45, n=11)
    hill_gate.daisy(b, (0, y + 0.68, top + 2.75), 1.45, n=11, look=1)
    for s in (-1, 1):
        for t in range(2):
            out = Vector((s * (0.85 - 0.1 * t), 0, 0.42 + 0.1 * t))
            c = Vector((0, y + 0.55, top + 0.95 + 0.45 * t))
            b.use("Leaf").p.sphere(r=1.0, detail=1, at=tuple(c + out * 0.6), rot=(0, -s * 32, 0), scale=(0.62, 0.09, 0.22), color="").smooth()
            b.tone(lambda co, n: 0.78 + 0.15 * n.z)
    pitched(petal_pine.line, (2.6, 5.4, 8.2, 11.0), y - 0.14, 0.62, lambda x, at, s: hill_gate.daisy(b, at, 0.46, n=8))


@piece("CozyCrown")
def cozy_crown(b):
    """The Cozy Corner: a plump heart cushion with a button on the ridge, buttons along the gable's boards, wisteria at a corner."""
    top, y = cozy_corner.TOP, -cozy_corner.YF
    b.use("Timber").turned([(0.60, 0, 0.7), (0.64, 0.20, 0.9), (0.30, 0.38, 0.95), (0.20, 0.95, 0.9)], (0, y + 0.55, top + 0.10), sides=14)
    n, c = 40, Vector((0, y + 0.55, top + 2.35))
    V, U = [], []
    rows = 7
    for j in range(rows):  # a soft heart: rings from the front to the back
        g = math.pi * (j + 0.5) / rows
        for i in range(n):
            t = math.tau * i / n
            hx, hz = 1.25 * math.sin(t) ** 3, 1.02 * math.cos(t) - 0.40 * math.cos(2 * t) - 0.16 * math.cos(3 * t) - 0.05 * math.cos(4 * t)
            k = math.sin(g) ** 0.55
            V.append(tuple(c + Vector((hx * k, -0.52 * math.cos(g), hz * k * 1.05))))
            U.append(0.80 + 0.12 * (hz > 0) * k)
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(rows - 1) for i in range(n)] + [tuple(range(n)), tuple(range((rows - 1) * n, rows * n))]
    b.use("Rose").raw(V, F, U, out=lambda q: tuple(q - c), smooth=True)
    for look in (-1, 1):
        ball(b, "Butter", (0, c.y + look * 0.50, c.z + 0.12), 0.24, (1, 0.4, 1), 1, 0.86)
    pitched(cozy_corner.line, (3.0, 6.0, 9.0, 12.0), y - 0.06, 0.62, lambda x, at, s: button(b, "Rose" if round(abs(x)) % 2 else "Butter", at, 0.36, thick=0.10, holes="Cocoa"))
    fy = cozy_corner.FRONT - 0.55
    petal_pine.pot(b, (15.6, fy - 0.35, 0), 0.78, 1.05)
    woodland.limb(b, [(15.6, fy - 0.35, 0.9, 0.15), (15.2, fy - 0.2, 2.8, 0.13), (15.45, fy - 0.15, 5.2, 0.12), (15.1, fy - 0.2, 7.6, 0.10), (14.2, fy - 0.3, 9.6, 0.09)], ch="Bark", n=7)
    for i, (x, z, r) in enumerate(((15.5, 1.5, 0.75), (15.3, 3.4, 0.62), (15.4, 5.2, 0.66), (15.2, 7.0, 0.72), (14.7, 8.6, 0.80), (13.6, 9.9, 0.74), (12.2, 10.25, 0.62), (10.9, 10.3, 0.5))):
        b.foliage((x, fy - 0.25, z), (r, 0.5, r * 0.8), 20, 0.36, low=-0.7)
        for k in range(2 if i else 1):  # hanging clusters
            px, pz = x + (k - 0.5) * r * 0.9, z - 0.35 * r
            for j in range(4):
                ball(b, "Lilac", (px, fy - 0.68, pz - 0.27 * j), 0.23 - 0.042 * j, (1, 0.9, 1), 1, 0.80 + 0.04 * (j % 2))


def build(name):
    if name == "NoticeBoard":
        return board.build({**market.TINT, **TINT})
    b = arch.Build(name, {**market.TINT, **TINT}, seed=5)
    GROUPS[name](b)
    return b.finish(40000)
