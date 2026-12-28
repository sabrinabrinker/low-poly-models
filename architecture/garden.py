"""The market garden: the ground between the two shops and the four ingredient stands.

Curved slab paths lead from the shops over an arrival court to a planted heart with a pond,
and from there into four garden rooms, one stand each, closed by hedges and entered through
a gate. A room somebody has not opened yet has a rope and a sign in its gate.

PIECES are built once at their own origin and used many times (PLACED), so a hundred plants
cost a dozen meshes. Blender studs, front to -Y; Roblox is (-x, z, y).
"""
import math
import random

import market
import toy_shop
from mathutils import Matrix, Vector

from lowpoly import architecture as arch

TINT = {**market.TINT, "Grout": "#D3AC7E", "Water": "#A9D3DC", "Bark": "#A67B55", "Soil": "#8A654C", "Accent": "#7FAE95", "Bloom": "#F0B4C3", "Bloom2": "#FFFBF2", "Lilac": "#CFC0E7", "Bow": "#E8A5AE"}
ARRIVE, HEART = (0, -5), (1, -26)
R_ARRIVE, R_HEART, R_POND, R_COURT, R_ROOM = 8.5, 9.6, 4.6, 7.6, 10.6
COURT = {"cotton": (20, -9), "rainbow": (18, -38), "specialty": (-10, -46), "dreamy": (-26, -22)}
FROM = {"cotton": ARRIVE, "rainbow": HEART, "specialty": HEART, "dreamy": HEART}
BACK = {"cotton": 9.6, "rainbow": 9.4, "specialty": 9.4, "dreamy": 10.6}  # stand's middle behind the court's
WALK = 15.0  # the public sidewalk in front of the shops starts here


def unit(a, b):
    d = math.hypot(b[0] - a[0], b[1] - a[1])
    return (b[0] - a[0]) / d, (b[1] - a[1]) / d


def yaw_to(d):
    """Turn (degrees) that points a piece's front (-Y) along d."""
    return math.degrees(math.atan2(d[1], d[0])) + 90


GATE, STAND = {}, {}
for _n, _c in COURT.items():
    _d = unit(_c, FROM[_n])
    GATE[_n] = (_c[0] + _d[0] * R_ROOM, _c[1] + _d[1] * R_ROOM, yaw_to(_d))
    STAND[_n] = (_c[0] - _d[0] * BACK[_n], _c[1] - _d[1] * BACK[_n], yaw_to(_d))


def curve(pts, n=8):
    """Catmull-Rom through pts."""
    P = [Vector(p) for p in pts]
    P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    out = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        for i in range(n):
            t = i / n
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [P[-2]]


PATHS = [  # points, half width
    ([(0, -5), (0.8, -12), (1, -20)], 3.4),
    ([(0, 17), (0.6, 8), (0, -5)], 3.6),
    ([(-25, 17), (-20, 9), (-10, 3), (-3, -4)], 2.6),
    ([(25, 17), (19, 10), (9, 5), (3, -3)], 2.6),
    ([(0, -5), (9.7, -7), COURT["cotton"]], 2.9),
    ([HEART, GATE["rainbow"][:2], COURT["rainbow"]], 2.9),
    ([HEART, (-3.4, -33), GATE["specialty"][:2], COURT["specialty"]], 2.9),
    ([HEART, (-9, -25.4), GATE["dreamy"][:2], COURT["dreamy"]], 2.9),
]
LINES = [(curve(p), w) for p, w in PATHS]
DISCS = [(ARRIVE, R_ARRIVE), (HEART, R_HEART)] + [(c, R_COURT) for c in COURT.values()]


def seg(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / max(1e-9, ab.length_squared)))
    return (p - a - ab * t).length


def on_path(x, y):
    """Distance to the edge of the paved ground, below 0 on it."""
    p = Vector((x, y))
    d = min(math.hypot(x - c[0], y - c[1]) - r for c, r in DISCS)
    for pts, w in LINES:
        d = min(d, min(seg(p, a, b) for a, b in zip(pts, pts[1:])) - w)
    d += 0.35 * math.sin(x * 0.55 + 1.3 * math.sin(y * 0.4)) * math.cos(y * 0.5)  # a soft uneven edge
    return max(d, y - WALK, R_POND - 0.2 - math.hypot(x - HEART[0], y - HEART[1]))


def room(name, x, y):
    c, s = Vector(COURT[name]), Vector(STAND[name][:2])
    return seg(Vector((x, y)), c, s) - R_ROOM


# ---- the ground

def paths(b, cell=2.6, step=1.4):
    b.use("Grout")
    V, F, at = [], [], {}
    def vert(x, y):
        k = (round(x, 3), round(y, 3))
        if k not in at:
            at[k] = len(V)
            V.append((x, y, 0.0))
        return at[k]
    x0, x1, y0, y1 = -42, 42, -62, WALK
    D = {}
    f = lambda i, j: D.setdefault((i, j), on_path(x0 + i * step, min(y1, y0 + j * step)) - 0.38 if y0 + j * step < y1 else on_path(x0 + i * step, y1 - 0.4) - 0.38)
    for j in range(math.ceil((y1 - y0) / step)):
        for i in range(round((x1 - x0) / step)):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            P = [(x0 + a * step, min(y1, y0 + c * step), f(a, c)) for a, c in q]
            poly = []
            for a, c in zip(P, P[1:] + P[:1]):
                if a[2] <= 0:
                    poly.append(vert(a[0], a[1]))
                if a[2] * c[2] < 0:
                    t = a[2] / (a[2] - c[2])
                    poly.append(vert(a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t))
            if len(set(poly)) == len(poly) > 2:
                F.append(tuple(poly))
    b.raw(V, F, [0.72 + 0.05 * math.sin(v[0] * 0.8) * math.cos(v[1] * 0.7) for v in V], [0.5] * len(V), out=(0, 0, 1))
    # Slabs: cells round jittered points, cut along the paths' curved edges.
    rng, g = random.Random(7), 0.075
    nx, ny = round((x1 - x0) / cell), round((y1 - y0) / cell)
    site = {(i, j): Vector((x0 + (i + 0.5 + (0.25 if j % 2 else -0.25) + rng.uniform(-0.2, 0.2)) * cell, y0 + (j + 0.5 + rng.uniform(-0.2, 0.2)) * cell)) for i in range(-1, nx + 1) for j in range(-1, ny + 1)}

    def cut(poly, n, m):
        new = []
        for a, c in zip(poly, poly[1:] + poly[:1]):
            sa, sb = a.dot(n) - m, c.dot(n) - m
            if sa <= 0:
                new.append(a)
            if sa * sb < 0:
                new.append(a + (c - a) * sa / (sa - sb))
        return new

    b.use("Path")
    for (i, j), c in site.items():
        d = on_path(*c)
        if d > 0.2:
            continue
        poly = [c + Vector(q) * cell * 2 for q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for (k, l), o in site.items():
            if (k, l) != (i, j) and abs(k - i) < 3 and abs(l - j) < 3 and poly:
                n = (o - c).normalized()
                poly = cut(poly, n, ((o + c) / 2).dot(n) - g)
        for _ in range(2):  # twice: a slab may touch two edges
            if len(poly) < 3:
                break
            w = max(poly, key=lambda q: on_path(*q))
            e = on_path(*w)
            if e > 0.0:
                h = 0.05
                n = Vector((on_path(w.x + h, w.y) - on_path(w.x - h, w.y), on_path(w.x, w.y + h) - on_path(w.x, w.y - h)))
                if n.length < 1e-4:
                    break
                n.normalize()
                poly = cut(poly, n, w.dot(n) - e)
        if len(poly) < 3:
            continue
        area = 0.5 * abs(sum(a.x * q.y - q.x * a.y for a, q in zip(poly, poly[1:] + poly[:1])))
        if area < 1.1:
            continue
        pos = [q for a, e in zip(poly, poly[1:] + poly[:1]) for q in (a.lerp(e, 0.17), a.lerp(e, 0.83)) if (e - a).length > 0.12]
        cc = sum(pos, Vector((0, 0))) / len(pos)
        k = len(pos)
        inn = [cc + (q - cc) * (1 - 0.13 / max(0.35, (q - cc).length)) for q in pos]
        t = 0.76 + rng.uniform(-0.07, 0.07)
        b.raw([(q.x, q.y, 0.0) for q in pos] + [(q.x, q.y, 0.05) for q in inn], [(a, (a + 1) % k, k + (a + 1) % k, k + a) for a in range(k)] + [tuple(range(k, 2 * k))], ([t - 0.14] * k + [t + 0.1] * k, {k: t}), out=(0, 0, 1))


def pond(b):
    """A great button lying in the garden, a cotton reel fountain in its middle."""
    b.use("Stone").p.lathe([(4.6, 0), (4.85, 0.12), (4.85, 1.05), (4.65, 1.25), (4.05, 1.25), (3.95, 1.1), (3.95, 0.5), (0, 0.5)], sides=30, color="").smooth()
    b.tone(lambda co, n: 0.74 + 0.18 * n.z)
    b.use("Water").p.cylinder(r=4.0, h=0.1, sides=30, at=(0, 0, 0.78), color="")
    b.tone(lambda co, n: 0.84 + 0.05 * math.sin(co.x * 2) * n.z)
    market.spool(b, (0, 0, 0.5), 1.35, 3.4, "Pink", 22)
    for z, r in ((3.9, 0.95), (4.35, 0.6)):
        b.use("Water").p.lathe([(0.12, 0.0), (r * 0.7, 0.12), (r, -0.08), (r * 0.98, -0.16), (r * 0.6, 0.02), (0.1, -0.12)], sides=18, at=(0, 0, z), color="").smooth()
        b.tone(0.95)
    b.p.cylinder(r=0.12, h=0.7, sides=8, at=(0, 0, 3.85), color="")
    b.tone(0.95)
    for a, r in ((0.6, 2.8), (2.5, 3.0), (4.4, 2.7)):  # button lily pads
        x, y = r * math.cos(a), r * math.sin(a)
        b.use("Leaf").p.lathe([(0, 0.0), (0.42, 0.0), (0.56, 0.07), (0.6, 0.0)], sides=14, at=(x, y, 0.89), color="").smooth()
        b.tone(0.8)
        b.flower((x, y, 0.84), 0.30, "Bloom2", "Yellow", stem=0.12, n=6)


# ---- plants and furniture, each at its own origin

def bed(b):
    """A small kerbed flower bed with round bushes, 3.7 x 1.9."""
    n = 14
    P = lambda k, q: (1.85 * q * math.copysign(abs(math.cos(math.tau * k / n)) ** 0.75, math.cos(math.tau * k / n)), 0.98 * q * math.copysign(abs(math.sin(math.tau * k / n)) ** 0.8, math.sin(math.tau * k / n)))
    b.use("Soil").raw([(*P(k, 0.92), 0.16) for k in range(n)], [tuple(range(n))], [0.5] * n, out=(0, 0, 1))
    b.use("Stone")
    for k in range(n):
        (x0, y0), (x1, y1) = P(k, 1), P(k + 1, 1)
        L = math.hypot(x1 - x0, y1 - y0)
        b.p.box((L + 0.06, 0.34, 0.34 + 0.05 * (k % 3)), ((x0 + x1) / 2, (y0 + y1) / 2, -0.02), rot=(0, 0, math.degrees(math.atan2(y1 - y0, x1 - x0))), color="").bevel(0.09)
        t = 0.66 + 0.07 * (k % 3)
        b.tone(lambda co, q, t=t: t + 0.2 * max(0, q.z))
    for x, y, r in ((-0.95, 0.04, 0.58), (0.10, -0.03, 0.70), (1.05, 0.02, 0.55)):
        b.foliage((x, y, 0.42 + r * 0.45), (r, r * 0.72, r * 0.8), 30, 0.42)
    for s in (-1, 1):  # flowers on both long sides: people come from everywhere
        mark = b.mark()
        for i in range(7):
            b.flower((-1.38 + 0.46 * i, -0.62 + 0.16 * (i % 2), 0.14), 0.27, "Bloom" if i % 3 != 1 else "Bloom2", "Yellow", lean=(0.12 * (-1) ** i, -0.25), stem=0.56 + 0.24 * (i % 2))
        for x, y, z in ((-0.9, -0.40, 0.98), (0.2, -0.44, 1.16), (1.0, -0.36, 0.90)):
            b.flower((x, y, z - 0.1), 0.22, "Bloom", "Yellow", lean=(0, -0.4), stem=0.14)
        if s > 0:
            b.place(mark, Matrix.Rotation(math.pi, 4, "Z"))


def hedge(b):
    """One length of hedge, 3.3 along x."""
    for x, h in ((-0.85, 1.42), (0.85, 1.5)):
        b.foliage((x, 0, h * 0.95), (1.25, 1.08, h), 66, 0.86, low=-0.75)


def bush(b):
    b.foliage((0, 0, 0.95), (1.35, 1.25, 1.05), 70, 0.74, low=-0.6)
    b.foliage((1.25, -0.45, 0.62), (0.85, 0.8, 0.7), 36, 0.58, low=-0.6)
    for a in range(7):
        g = a * 2.4
        b.flower((1.0 * math.cos(g), 0.92 * math.sin(g) - 0.2, 1.55 + 0.25 * math.sin(a * 1.7)), 0.24, "Bloom", "Yellow", lean=(0.3 * math.cos(g), 0.3 * math.sin(g)), stem=0.16)


def meadow(b):
    """Grass and a few daisies, scattered over the lawn."""
    rng = random.Random(3)
    for i in range(5):
        b.tuft((rng.uniform(-1.3, 1.3), rng.uniform(-0.9, 0.9), 0), h=rng.uniform(0.35, 0.65), blades=5)
    for i in range(4):
        b.flower((rng.uniform(-1.3, 1.3), rng.uniform(-0.9, 0.9), 0), 0.17, "Bloom2" if i % 2 else "Bloom", "Yellow", lean=(0, -0.2), stem=rng.uniform(0.3, 0.5))


def cotton_plant(b):
    for i in range(3):
        a = math.tau * i / 3 + 0.4
        x, y = 0.34 * math.cos(a), 0.34 * math.sin(a)
        b.use("Bark").p.cylinder(r=0.07, h=1.2, sides=6, at=(x, y, 0), rot=(6 * math.sin(a), 6 * math.cos(a), 0), color="")
        b.tone(0.6)
    b.foliage((0, 0, 1.0), (0.85, 0.85, 0.8), 30, 0.6)
    for i in range(7):
        a, z = i * 2.4, 1.05 + 0.17 * i
        r = 0.78 * math.sqrt(max(0.05, 1 - ((z - 1.1) / 1.2) ** 2))
        market.puff(b, (r * math.cos(a), r * math.sin(a), z), 0.33, n=3, turn=a)


def topiary(b):
    """Two clipped balls in a pot tied with a bow."""
    b.use("Bow").p.lathe([(0.62, 0), (0.70, 0.08), (0.88, 0.95), (0.98, 1.0), (0.98, 1.22), (0.80, 1.22), (0.76, 1.05), (0, 1.05)], sides=16, color="").smooth()
    b.tone(lambda co, n: 0.76 + 0.16 * n.z)
    b.use("Bark").p.cylinder(r=0.12, h=3.0, sides=7, at=(0, 0, 1.0), color="")
    b.tone(0.6)
    b.foliage((0, 0, 2.05), (0.95, 0.95, 0.88), 70, 0.42, low=-0.95)
    b.foliage((0, 0, 3.65), (0.66, 0.66, 0.62), 46, 0.36, low=-0.95)
    b.use("Bloom2")
    for s in (-1, 1):
        b.p.sphere(r=0.26, detail=1, at=(s * 0.27, -0.94, 0.62), scale=(1.2, 0.5, 0.8), color="").smooth()
        b.tone(0.92)
    b.p.sphere(r=0.13, detail=1, at=(0, -1.0, 0.62), color="").smooth()
    b.tone(0.85)


def lavender(b):
    rng = random.Random(8)
    b.foliage((0, 0, 0.35), (0.95, 0.8, 0.42), 30, 0.5)
    for i in range(13):
        a, q = i * 2.4, 0.75 * math.sqrt((i + 0.5) / 13)
        x, y, h = q * math.cos(a), q * math.sin(a), rng.uniform(1.0, 1.45)
        X, Y = x * 1.35, y * 1.35
        b.use("Leaf").beam([((x, y, 0.4), 0.03, 0.03), ((X, Y, h), 0.025, 0.025)], (1, 0, 0), (0, 1, 0), bevel=0).coat(0.7)
        b.use("Bloom").p.lathe([(0.05, 0), (0.13, 0.12), (0.12, 0.34), (0.05, 0.58), (0, 0.62)], sides=6, at=(X, Y, h - 0.08), color="").smooth()
        b.tone(lambda co, n, h=h: 0.70 + 0.35 * (co.z - h))


def star_lamp(b):
    b.use("Trim").turned([(0.42, 0, 0.75), (0.46, 0.1, 0.95), (0.16, 0.3, 0.8), (0.12, 2.6, 0.9), (0.24, 2.72, 0.95), (0.0, 2.85, 0.95)], (0, 0, 0), sides=10)
    b.use("Lamp").cutout(market.star(0.72, 0.54), 0.36, at=(0, 0, 3.35), bevel=0.11, upright=True).coat(0.94)


def gate(b):
    """A rose arch, 6.4 wide inside, with a board for the stand's name."""
    n = 10
    for y in (-0.55, 0.55):
        for s in (-1, 1):
            b.use("Timber").board((0.34, 0.34, 6.2), (s * 3.45, y, 0), bevel=0.08, row=1)
        pts = [(3.45 * math.cos(math.pi * i / n), 6.1 + 2.2 * math.sin(math.pi * i / n)) for i in range(n + 1)]
        b.beam([((x, y, z), 0.32, 0.34) for x, z in pts], (0, 1, 0), (0, 0, 1), bevel=0.07)
    b.use("Timber")
    for s in (-1, 1):
        for z in (1.4, 2.8, 4.2, 5.6):
            b.board((0.16, 1.1, 0.16), (s * 3.45, 0, z), bevel=0.04, row=0)
    for i in range(1, n):
        a = math.pi * i / n
        b.board((0.18, 1.35, 0.18), (3.45 * math.cos(a), 0, 6.02 + 2.2 * math.sin(a)), bevel=0.04, row=2)
    rng = random.Random(6)
    for s in (-1, 1):  # leaves climb both posts and meet over the top
        for z, r in ((0.7, 0.95), (2.2, 0.68), (3.7, 0.62), (5.2, 0.66), (6.5, 0.74)):
            b.foliage((s * (3.62 + 0.1 * (z < 1)), 0, z), (r * 0.72, r * 0.95, r), 30, 0.46, low=-0.9)
        for i, t in enumerate((0.13, 0.25, 0.37)):
            a = math.pi * (t if s > 0 else 1 - t)
            b.foliage((3.5 * math.cos(a), 0, 6.3 + 2.25 * math.sin(a)), (0.75, 0.85, 0.5), 28, 0.44, low=-0.6)
        for i in range(12):
            z = 0.7 + 0.55 * i
            b.flower((s * (3.55 + rng.uniform(-0.3, 0.35)), -0.62 + 1.24 * (i % 2 > 0), z), 0.28, "Bloom" if i % 3 else "Bloom2", "Yellow", lean=(0, -0.8 if i % 2 == 0 else 0.8), stem=0.12)
    market.name_board(b, (0, -0.86, 8.35), 3.0, "Cream", rim="Timber", high=0.62)
    for y in (-0.62,):
        for x in (-1.6, 1.6):
            b.use("Timber").board((0.2, 0.36, 0.9), (x, y, 7.85), bevel=0.04, row=2)


def lock(b):
    """The rope and sign in the gate of a room that is still closed."""
    for s in (-1, 1):
        pts = [(s * (3.3 - 1.05 * i / 6), 2.75 - 0.42 * math.sin(math.pi * i / 6 * 0.7)) for i in range(7)]
        b.use("Pink").beam([((x, 0, z), 0.12, 0.12) for x, z in pts], (0, 1, 0), (0, 0, 1), bevel=0.04).coat(0.84)
        b.use("Honey").p.lathe([(0.10, -0.06), (0.26, -0.06), (0.26, 0.06), (0.10, 0.06)], sides=12, at=(s * 3.27, 0, 2.75), rot=(0, 90, 0), color="")
        b.tone(0.88)
        b.use("Timber").board((0.3, 0.3, 4.2), (s * 1.9, 0.12, 0), bevel=0.07, row=1)
    market.name_board(b, (0, -0.10, 2.95), 2.35, "Cream", rim="Timber", high=1.12)


def tree(b):
    toy_shop.tree(b, (0, 0, 0))


def lamp(b):
    toy_shop.lamp(b, (0, 0, 0))


def bench(b):
    toy_shop.bench(b, (0, 0, 0))


PIECES = {"Paths": paths, "Pond": pond, "Bed": bed, "Hedge": hedge, "Bush": bush, "Meadow": meadow, "CottonPlant": cotton_plant, "Topiary": topiary, "Lavender": lavender, "StarLamp": star_lamp, "Gate": gate, "Lock": lock, "Tree": tree, "Lamp": lamp, "Bench": bench}
SIGN = {"Gate": {"at": (0, -1.04, 8.35), "size": (5.2, 0.95)}, "Lock": {"at": (0, -0.30, 2.95), "size": (3.9, 1.9)}}
# boxes that stop a player, round each piece's own origin: middle, size (Blender)
SOLID = {"Pond": [((0, 0, 0.62), (9.0, 6.0, 1.25)), ((0, 0, 0.62), (6.0, 9.0, 1.25)), ((0, 0, 2.2), (2.6, 2.6, 4.4))], "Bed": [((0, 0, 0.55), (3.5, 1.8, 1.1))], "Hedge": [((0, 0, 1.45), (3.4, 1.7, 2.9))], "Bush": [((0.2, 0, 0.8), (2.4, 2.0, 1.6))],
         "CottonPlant": [((0, 0, 1.0), (1.2, 1.2, 2.0))], "Topiary": [((0, 0, 2.0), (1.6, 1.6, 4.0))], "StarLamp": [((0, 0, 1.6), (0.7, 0.7, 3.2))], "Tree": [((0, 0, 4), (1.5, 1.5, 8))], "Lamp": [((0, 0, 4), (1.5, 1.5, 8))], "Bench": [((0, 0, 1.0), (5.4, 1.9, 2.0))],
         "Gate": [((3.5, 0, 3.4), (0.9, 1.4, 6.8)), ((-3.5, 0, 3.4), (0.9, 1.4, 6.8))]}
CLOSED = ((0, 0, 7.0), (8.0, 0.8, 14.0))  # only for players who have not opened the room; as high along its hedge: a jump from a bush clears 9 studs


# ---- what stands where: piece, x, y, turn in degrees, scale, colours, room

ROOM_LOOK = {
    "cotton": {"Bloom": "#FFF1CF", "Bloom2": "#FFFBF2"},
    "rainbow": {"Bloom": "#F0B4C3", "Bloom2": "#F4D991"},
    "specialty": {"Bloom": "#E08A90", "Bloom2": "#FFFBF2"},
    "dreamy": {"Bloom": "#BCABD9", "Bloom2": "#E6DCF5"},
}
CROWN = {"rainbow": ("#F3BFCB", "#D98FA2"), "dreamy": ("#CDBCE6", "#A28CC6"), "plain": (None, None)}


def crown(kind):
    a, c = CROWN[kind]
    return {"Leaf": a, "LeafDark": c} if a else {}


def layout():
    rng, out = random.Random(12), []
    put = lambda piece, x, y, yaw=0.0, k=1.0, tint=None, where=None: out.append((piece, round(x, 3), round(y, 3), round(yaw % 360, 2), round(k, 3), tint or {}, where))
    put("Paths", 0, 0)
    put("Pond", *HEART)
    solid = []  # x, y, r: nothing else may stand here
    for n, (x, y, t) in GATE.items():
        put("Gate", x, y, t, 1, ROOM_LOOK[n], n)
        solid.append((x, y, 4.6))
    # Hedges on the outline of every room, with a hole at its gate.
    for n in COURT:
        c, s = Vector(COURT[n]), Vector(STAND[n][:2])
        d = (s - c).normalized()
        e = Vector((-d.y, d.x))
        L = (s - c).length
        half = math.pi * R_ROOM
        total = 2 * half + 2 * L

        def point(t):
            t %= total
            if t < half:  # round the court, from one side past the gate to the other
                a = t / R_ROOM
                return c + e * R_ROOM * math.cos(a) - d * R_ROOM * math.sin(a), e * math.cos(a) - d * math.sin(a)
            t -= half
            if t < L:
                return c - e * R_ROOM + d * t, -e
            t -= L
            if t < half:
                a = t / R_ROOM
                return s - e * R_ROOM * math.cos(a) + d * R_ROOM * math.sin(a), -e * math.cos(a) + d * math.sin(a)
            return s + e * R_ROOM - d * (t - half), e

        t0, t1 = half / 2 + 5.6, half / 2 - 5.6 + total  # the gate is in the middle of the first half circle
        m = round((t1 - t0) / 3.25)
        for i in range(m + 1):
            p, o = point(t0 + (t1 - t0) * i / m)
            put("Hedge", p.x, p.y, math.degrees(math.atan2(o.y, o.x)) + 90 + rng.choice((0, 180)), rng.uniform(0.97, 1.05), None, n)
            solid.append((p.x, p.y, 1.9))
    # Beds and special plants between court and hedge.
    def ring(n, deg, r=8.55):
        g = math.atan2(FROM[n][1] - COURT[n][1], FROM[n][0] - COURT[n][0]) + math.radians(deg)
        return COURT[n][0] + r * math.cos(g), COURT[n][1] + r * math.sin(g), math.degrees(g) - 90
    seven = [market.TINT[c] for c in market.RAINBOW]
    for i, g in enumerate((-112, -84, -56, 44, 72, 100, 128)):
        x, y, t = ring("rainbow", g if g > 0 else g + 4, 8.7)
        put("Bed", x, y, t, 0.98, {"Bloom": seven[i], "Bloom2": "#FFFBF2"}, "rainbow")
    for g in (-108, -84, -60, 52, 76, 100):
        x, y, t = ring("cotton", g, 8.7)
        put("CottonPlant", x, y, t + 40 * g, rng.uniform(1.0, 1.2), None, "cotton")
    for g in (-36, 32):
        x, y, t = ring("cotton", g, 8.7)
        put("Bed", x, y, t, 0.9, ROOM_LOOK["cotton"], "cotton")
    for g in (-104, 104):
        x, y, t = ring("specialty", g, 8.7)
        put("Topiary", x, y, t, 1.05, {"Bow": "#91B79B"}, "specialty")
    for g in (-34, 34):
        x, y, t = ring("specialty", g, 8.6)
        put("Topiary", x, y, t, 1.0, None, "specialty")
    for g in (-70, 70):
        x, y, t = ring("specialty", g, 8.7)
        put("Bed", x, y, t, 1.0, ROOM_LOOK["specialty"], "specialty")
    for g in (-106, -90, -74, 74, 90, 106):
        x, y, t = ring("dreamy", g, 8.7)
        put("Lavender", x, y, t, rng.uniform(1.0, 1.25), {"Bloom": "#A894CF"}, "dreamy")
    for g in (-54, 54, -30, 30):
        x, y, t = ring("dreamy", g, 8.6)
        put("StarLamp" if abs(g) > 40 else "Lavender", x, y, t, 1.1, {"Bloom": "#BFA9DE"} if abs(g) < 40 else None, "dreamy")
    # The heart: benches looking at the pond, lamps and round bushes at the forks.
    for g, piece in ((62, "Bench"), (0, "Bench"), (155, "Bench")):
        a = math.radians(g)
        x, y = HEART[0] + 11.6 * math.cos(a), HEART[1] + 11.6 * math.sin(a)
        put(piece, x, y, yaw_to((-math.cos(a), -math.sin(a))))
        solid.append((x, y, 3.0))
    for x, y in ((10.4, -18.2), (-11.0, -34.4), (-7.6, -15.0), (14.5, 1.8), (-14.0, -1.5), (6.6, 11.5), (-6.4, 11.5)):
        put("Lamp", x, y)
        solid.append((x, y, 1.6))
    for x, y, k, look in ((9.6, -15.4, 1.0, "cotton"), (-9.4, -16.0, 1.1, "dreamy"), (12.8, -20.2, 0.9, "rainbow"), (3.6, -38.6, 1.05, "rainbow"), (-13.4, -31.6, 0.95, "specialty"), (-11.6, -9.0, 1.15, "rainbow"), (-11.8, 7.2, 1.1, "specialty"), (11.9, 10.4, 1.05, "cotton"), (-17.2, -8.8, 1.0, "dreamy"), (34, 6.4, 1.1, "rainbow"), (-32, 6.8, 1.1, "cotton"), (6.6, -45.5, 1.1, "specialty")):
        put("Bush", x, y, rng.uniform(0, 360), k, ROOM_LOOK[look])
        solid.append((x, y, 2.2))
    for x, y, t, look in ((-4.7, 13.0, 90, "rainbow"), (4.9, 13.0, 90, "rainbow"), (-30, 12.9, 0, "cotton"), (31, 12.9, 0, "dreamy"), (-13.4, 12.9, 0, "dreamy"), (14.2, 13.0, 0, "specialty")):
        put("Bed", x, y, t, 1.0, ROOM_LOOK[look])
        solid.append((x, y, 2.4))
    # Trees frame the rooms and close the view; blossom where a room has its own colour.
    for x, y, k, kind in ((30.5, -26.6, 0.8, "plain"), (4.4, -51.0, 1.0, "rainbow"), (-30.5, -3.0, 0.95, "dreamy"), (43.0, -22.5, 1.05, "plain"), (44.5, 1.5, 1.0, "plain"), (39.5, -36.0, 1.1, "rainbow"), (31.5, -57.0, 1.1, "rainbow"), (15.5, -56.5, 0.95, "plain"), (0.5, -65.5, 1.15, "plain"), (-14.0, -68.5, 1.1, "plain"), (-29.0, -61.5, 1.1, "plain"), (-31.0, -44.0, 1.0, "dreamy"), (-47.0, -37.5, 1.15, "dreamy"), (-51.0, -20.0, 1.1, "dreamy"), (-45.5, -7.0, 1.0, "plain"), (-40.0, 6.0, 0.9, "plain"),
                          (53.0, -10.0, 1.2, "plain"), (52.0, -42.0, 1.2, "plain"), (44.0, -58.0, 1.15, "plain"), (18.0, -70.0, 1.2, "plain"), (-44.0, -54.0, 1.15, "plain"), (-56.0, 4.0, 1.1, "plain"), (57.0, 10.0, 1.1, "plain")):
        put("Tree", x, y, rng.uniform(0, 360), k, crown(kind))
        solid.append((x, y, 2.4))
    k = 0
    while k < 74:  # grass and daisies on the lawn, close to where people walk
        x, y = rng.uniform(-46, 46), rng.uniform(-62, 14)
        d = on_path(x, y)
        if d < 1.6 or d > 14 or any(math.hypot(x - a, y - c) < r + 1.2 for a, c, r in solid) or any(room(n, x, y) < 0.4 for n in COURT) or math.hypot(x - HEART[0], y - HEART[1]) < 6.5:
            continue
        put("Meadow", x, y, rng.uniform(0, 360), rng.uniform(0.9, 1.3), {"Bloom": rng.choice(("#F4D991", "#F0B4C3", "#CFC0E7"))})
        solid.append((x, y, 1.0))
        k += 1
    return out


def build(name):
    b = arch.Build(name, TINT, seed=9)
    PIECES[name](b)
    return b.finish(20000)
