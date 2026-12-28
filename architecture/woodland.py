"""The Woodland Stall on the hilltop: a giant toadstool cap on four crooked trunks, a hollow log for a counter with
a very small round door in it, and shelves of moss velvet, toadstool fabric and acorns.

Order: build-a-plushie-factory/docs/orders/2026-12-25-bigger-village.md. Drawn with the market's hands (market.py).
Front to -Y, ground at 0. register(market) adds it as the stand "woodland".
"""
import math

import cart
import market
import sugar
from mathutils import Matrix, Vector

rooms, petal = cart.rooms, cart.petal
mark, place = sugar.mark, sugar.place

TINT = {"Cap": "#D67F6E", "Bark": "#A27A5C", "Moss": "#92AA5B", "MossLight": "#B3C578", "Nut": "#D9A464", "White": "#FFF8EA", "Panel": "#F6E3A8", "Cocoa": "#8A6252"}
HX, HY, Z0, RISE = 7.2, 5.5, 7.35, 3.7  # the cap: half of an egg, its rim and its height
C = Vector((0, 0, Z0))
PX, PY = 5.1, 3.2  # the trunks


# ---- wood, moss, small things

def curve(pts, step=0.45):
    """A soft line through points (x, y, z, radius)."""
    P = [Vector(p) for p in pts]
    P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out = []
    for a, p, q, d in zip(P, P[1:], P[2:], P[3:]):
        n = max(1, round((q - p).to_3d().length / step))
        for i in range(n):
            t = i / n
            out.append(0.5 * (2 * p + (q - a) * t + (2 * a - 5 * p + 4 * q - d) * t * t + (3 * p - a - 3 * q + d) * t ** 3))
    return out + [P[-2]]


def limb(b, pts, ch="Bark", n=14, seed=0.0, step=0.45, ends=(False, False)):
    """A trunk or branch with soft ridges of bark. ends: show the cut wood with its rings."""
    L = curve([Vector(p) for p in pts], step)
    axis = [q.to_3d() for q in L]
    e = None
    V, U, frames = [], [], []
    for j, q in enumerate(L):
        d = (axis[min(j + 1, len(L) - 1)] - axis[max(j - 1, 0)]).normalized()
        e = (e - d * e.dot(d) if e else d.cross(Vector((0.21, 0.94, 0.27)))).normalized()
        f = d.cross(e)
        frames.append((d, e, f))
        for i in range(n):
            a = math.tau * i / n
            k = math.sin(4 * a + seed + 0.45 * math.sin(j * 0.9 + seed)) + 0.5 * math.sin(7 * a + 2.1 * seed)
            V.append(axis[j] + (e * math.cos(a) + f * math.sin(a)) * q[3] * (1 + 0.075 * k))
            U.append(0.70 + 0.15 * k)
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(L) - 1) for i in range(n)]
    b.use(ch).raw(V, F, U, out=lambda m: tuple(m - min(axis, key=lambda p: (p - m).length)), smooth=True)
    for show, j, s in ((ends[0], 0, -1), (ends[1], len(L) - 1, 1)):
        ring = V[j * n:(j + 1) * n]
        way = frames[j][0] * s
        if not show:
            b.use(ch).raw(ring, [tuple(range(n))], [0.6] * n, out=tuple(way))
            continue
        c = axis[j]
        fr = (1.0, 0.88, 0.86, 0.66, 0.64, 0.42, 0.40, 0.20, 0.18)
        tn = (0.55, 0.62, 0.95, 0.93, 0.74, 0.93, 0.74, 0.93, 0.72)
        W = [c + (p - c) * q + way * (0.0 if q == 1 else 0.02) for q in fr for p in ring] + [c + way * 0.02]
        G = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(fr) - 1) for i in range(n)]
        G += [((len(fr) - 1) * n + i, (len(fr) - 1) * n + (i + 1) % n, len(fr) * n) for i in range(n)]
        b.use("Straw").raw(W, G, [t for t in tn for _ in range(n)] + [0.72], out=tuple(way))


def dome(b, ch, on, R, lift, lobes=0.0, seed=0.0, n=12, tone=0.92):
    """A soft cushion on a surface: on(u, v, h) gives the point h over it."""
    V, U = [], []
    for q, h, t in ((1.0, -0.80, tone - 0.20), (0.96, 0.45, tone - 0.06), (0.74, 0.88, tone), (0.38, 1.0, tone + 0.03)):
        for i in range(n):
            a = math.tau * i / n
            r = R * q * (1 + lobes * math.sin(3 * a + seed) + 0.7 * lobes * math.sin(5 * a + 2 * seed))
            V.append(on(r * math.cos(a), r * math.sin(a), h * lift))
            U.append(t)
    V.append(on(0, 0, lift * 1.02))
    U.append(tone + 0.04)
    F = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(3) for i in range(n)] + [(3 * n + i, 3 * n + (i + 1) % n, 4 * n) for i in range(n)]
    low = on(0, 0, -R)
    b.use(ch).raw(V, F, U, out=lambda m: tuple(m - low), smooth=True)


def egg(way, half, middle):
    """The surface of half an egg round the direction `way`, for dome()."""
    d = Vector(way).normalized()
    c = d * (1 / math.sqrt(sum((d[i] / half[i]) ** 2 for i in range(3))))
    nor = Vector([c[i] / half[i] ** 2 for i in range(3)]).normalized()
    e = nor.cross(Vector((0.01, 0.02, 1)) if abs(nor.z) < 0.98 else Vector((0, 1, 0))).normalized()
    f = nor.cross(e)

    def on(u, v, h):
        p = c + e * u + f * v
        p = p * (1 / math.sqrt(sum((p[i] / half[i]) ** 2 for i in range(3))))
        k = Vector([p[i] / half[i] ** 2 for i in range(3)]).normalized()
        return Vector(middle) + p + k * h
    return on


def cap(b, half, middle, n, m, curl, gills, wave=0.0):
    """A toadstool's hat: the skin, its rolled rim and the gills under it. gills: how far they rise to the middle."""
    hx, hy, rise = half
    x, y, z = middle
    w = lambda a: 1 + wave * math.sin(5 * a + 0.6)
    V, U = [], []
    rows = [(math.cos(math.pi / 2 * j / m), rise * math.sin(math.pi / 2 * j / m), 0.74 + 0.20 * math.sin(math.pi / 2 * j / m)) for j in range(m)]
    rows = [(0.90, -curl, 0.52), (0.965, -curl * 0.96, 0.60), (0.998, -curl * 0.5, 0.68)] + rows
    for q, h, t in rows:
        for i in range(n):
            a = math.tau * i / n
            V.append((x + hx * q * w(a) * math.cos(a), y + hy * q * w(a) * math.sin(a), z + h))
            U.append(t)
    V.append((x, y, z + rise))
    U.append(0.95)
    k = len(rows)
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k - 1) for i in range(n)] + [((k - 1) * n + i, (k - 1) * n + (i + 1) % n, k * n) for i in range(n)]
    b.use("Cap").raw(V, F, U, out=lambda p: (p.x - x, p.y - y, p.z - z - 0.25 * rise if p.z < z else p.z - z), smooth=True)
    g = 2 * n  # gills: folds from the rim to the middle
    V, U = [], []
    for q, t in ((0.93, 0.62), (0.50, 0.74), (0.10, 0.60)):
        for i in range(g):
            a = math.tau * i / g
            up = (0.05 if i % 2 else -0.05) * min(1, 2 * q) * (rise / 3.7) ** 0.5
            V.append((x + hx * q * w(a) * math.cos(a), y + hy * q * w(a) * math.sin(a), z - curl * 0.8 + gills * (1 - q) + up))
            U.append(t + (0.0 if i % 2 else 0.24))
    F = [(j * g + i, j * g + (i + 1) % g, (j + 1) * g + (i + 1) % g, (j + 1) * g + i) for j in range(2) for i in range(g)] + [tuple(range(2 * g, 3 * g))]
    b.use("Cream").raw(V, F, U, out=(0, 0, -1))


def toadstool(b, at, h, r, lean=(0.0, 0.0), spots=5, seed=0):
    """A small one of its own: h to the rim."""
    m0 = mark(b)
    b.use("Cream").turned([(r * 0.40, 0, 0.55), (r * 0.44, 0.10 * h, 0.78), (r * 0.30, 0.45 * h, 0.90), (r * 0.27, 0.85 * h, 0.88), (r * 0.36, h + 0.05 * r, 0.7)], (0, 0, 0), sides=10)
    b.use("Cream").turned([(r * 0.29, 0.62 * h, 0.7), (r * 0.46, 0.57 * h, 0.92), (r * 0.44, 0.61 * h, 0.95), (r * 0.27, 0.70 * h, 0.9)], (0, 0, 0), sides=10)
    half = (r, r, 0.78 * r)
    cap(b, half, (0, 0, h), 14, 4, 0.10 * r, 0.10 * r)
    dome(b, "White", egg((0.1, -0.15, 1), half, (0, 0, h)), 0.24 * r, 0.05 * r, 0.05, seed, 8, 0.93)
    for i in range(spots):
        a = math.tau * i / spots + seed
        dome(b, "White", egg((math.cos(a), math.sin(a), 0.62 + 0.25 * math.sin(2.4 * i + seed)), half, (0, 0, h)), r * (0.17 + 0.04 * math.sin(i * 1.9 + seed)), 0.045 * r, 0.05, i, 8, 0.93)
    place(b, m0, Matrix.Translation(at) @ Matrix.Rotation(lean[0], 4, "Y") @ Matrix.Rotation(lean[1], 4, "X"))


def acorn(b, at, s=0.2, turn=(0.0, 0.0, 0.0), sides=10):
    """Point down, its cup on top; s is the radius."""
    m0 = mark(b)
    b.use("Nut").p.lathe([(0, -1.45 * s), (0.16 * s, -1.28 * s), (0.62 * s, -0.95 * s), (0.90 * s, -0.35 * s), (0.88 * s, 0.10 * s)], sides=sides, at=(0, 0, 0), color="").smooth()
    b.tone(lambda co, n: 0.84 + 0.10 * n.z)
    b.use("Cocoa").p.lathe([(0.86 * s, -0.02 * s), (1.06 * s, 0.02 * s), (1.04 * s, 0.26 * s), (0.72 * s, 0.58 * s), (0.22 * s, 0.72 * s), (0.13 * s, 1.0 * s), (0, 1.02 * s)], sides=sides, at=(0, 0, 0), color="").smooth()
    b.tone(lambda co, n: 0.74 + 0.16 * n.z)
    x, y, z = turn
    place(b, m0, Matrix.Translation(at) @ Matrix.Rotation(z, 4, "Z") @ Matrix.Rotation(x, 4, "X") @ Matrix.Rotation(y, 4, "Y"))


def heap(b, at, r, n, s, rise=0.35):
    """Acorns in a basket: every one lies its own way."""
    x, y, z = at
    b.use("Cocoa").p.sphere(r=r * 0.95, detail=1, at=(x, y, z), scale=(1, 1, rise * 0.7), color="").smooth()
    b.tone(0.5)
    for i in range(n):
        q, a = r * 0.86 * math.sqrt((i + 0.4) / n), i * 2.4
        h = r * rise * math.sqrt(max(0, 1 - (q / r) ** 2))
        acorn(b, (x + q * math.cos(a), y + q * math.sin(a), z + h + 0.25 * s), s, (1.1 + 0.5 * math.sin(i * 1.7), 0.5 * math.cos(i * 2.3), i * 2.1), 8)


def oak(b, at, way, long, up=0.35, ch="Leaf"):
    """A lobed leaf, both sides painted. way: angle in XZ when it lies on a front."""
    x, y, z = at
    d, s = Vector((math.cos(way), 0, math.sin(way))), Vector((-math.sin(way), 0, math.cos(way)))
    side = [(0.0, 0.03), (0.14, 0.13), (0.24, 0.10), (0.38, 0.25), (0.50, 0.16), (0.66, 0.27), (0.78, 0.15), (0.92, 0.15), (1.0, 0.0)]
    for out in (-1, 1):
        V, U = [], []
        for t, w in side:
            for q in (-1, 0, 1):
                V.append(Vector((x, y, z)) + d * long * t + s * long * w * q + Vector((0, 0.02 * out - up * long * (0.30 * t * t + 0.16 * abs(q) * (w > 0.05)), 0)))
                U.append(0.86 - (0.16 if q == 0 else 0) + 0.06 * t)
        b.use(ch).raw(V, [(3 * j + i, 3 * j + i + 1, 3 * j + i + 4, 3 * j + i + 3) for j in range(len(side) - 1) for i in range(2)], U, out=(0, out, 0))


def ledge(b, at, r, look=-1.0):
    """A bracket fungus: half a plate that grows out of wood, towards -Y when look is -1."""
    x, y, z = at
    n = 8
    V, U = [], []
    for q, h, t in ((1.0, 0.0, 0.95), (0.97, 0.10, 0.93), (0.55, 0.20, 0.82), (0.0, 0.24, 0.70)):
        for i in range(n + 1):
            a = math.pi * i / n
            V.append((x + r * q * math.cos(a), y + look * r * 0.72 * q * math.sin(a), z + h * r))
            U.append(t)
    F = [(k * (n + 1) + i, k * (n + 1) + i + 1, (k + 1) * (n + 1) + i + 1, (k + 1) * (n + 1) + i) for k in range(3) for i in range(n)]
    b.use("Panel").raw(V, F, U, out=lambda m: (m.x - x, m.y - y, m.z - z + 0.2 * r), smooth=True)
    b.use("Cream").raw([V[i] for i in range(n + 1)], [tuple(range(n + 1))], [0.70] * (n + 1), out=(0, 0, -1))


def moss_top(b, x, y, z, R, lift=0.10, seed=0.0, ch="Moss"):
    dome(b, ch, lambda u, v, h: Vector((x + u, y + v, z + h)), R, lift, 0.13, seed, 14, 0.86)


# ---- the stall

def woodland(b, text):
    cart.both(b)
    market.deck(b, 7.0, 4.4)
    # four crooked trunks and the branches between them carry the cap
    for k, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        x, y = PX * sx, PY * sy
        limb(b, [(x + 0.10 * sx, y + 0.08 * sy, 0.10, 0.62), (x + 0.03 * sx, y, 0.55, 0.44), (x - 0.12 * sx, y, 2.4, 0.33), (x + 0.16 * sx, y + 0.05 * sy, 4.6, 0.30), (x, y, 6.4, 0.32), (x - 0.05 * sx, y, 7.30, 0.36)], seed=1.7 * k)
        for i in range(4):  # roots
            a = math.tau * i / 4 + 0.5 + k
            limb(b, [(x + 0.2 * math.cos(a), y + 0.2 * math.sin(a), 0.62, 0.17), (x + 0.55 * math.cos(a), y + 0.55 * math.sin(a), 0.36, 0.15), (x + 0.85 * math.cos(a), y + 0.85 * math.sin(a), 0.22, 0.07)], n=7, seed=i, step=0.3)
        limb(b, [(x - 0.02 * sx, y, 5.5, 0.17), (x - 0.75 * sx, y, 6.2, 0.15), (x - 1.35 * sx, y, 7.0, 0.15)], n=8, seed=k)  # a brace
        for j in range(3):  # moss at its foot
            a = 1.9 * j + k
            moss_top(b, x + 0.62 * math.cos(a), y + 0.62 * math.sin(a), 0.33, 0.34 + 0.06 * (j % 2), 0.15, j + k, ("Moss", "MossLight")[j % 2])
    for y in (-PY, PY):
        limb(b, [(-5.75, y, 7.02, 0.20), (-2.6, y, 7.12, 0.23), (1.2, y, 7.04, 0.22), (5.75, y, 7.10, 0.19)], n=10, seed=y, step=0.8, ends=(True, True))
    for x in (-PX, PX):
        limb(b, [(x, -3.75, 7.06, 0.18), (x, 0.2, 7.12, 0.20), (x, 3.75, 7.06, 0.18)], n=10, seed=x, step=0.8, ends=(True, True))
    # the cap
    half = (HX, HY, RISE)
    cap(b, half, C, 40, 9, 0.34, 0.55, 0.012)
    dots = ((-38, 0.42, 0.80), (-142, 0.36, 0.74), (-90, 1.05, 0.66), (-8, 0.30, 0.62), (22, 0.66, 0.85), (60, 0.34, 0.78), (98, 0.62, 0.70), (128, 0.24, 0.60), (155, 0.52, 0.86), (188, 0.28, 0.66), (-165, 0.95, 0.58), (-25, 1.15, 0.62), (40, 1.7, 0.60), (112, 1.5, 0.52), (80, 0.12, 0.40), (4, 0.09, 0.36))
    for i, (g, up, r) in enumerate(dots):
        a = math.radians(g)
        dome(b, "White", egg((math.cos(a) * HX, math.sin(a) * HY, up * RISE), half, C), r, 0.13, 0.05, 1.3 * i, 14, 0.93)
    # moss on its crown, and a small family that grows there
    dome(b, "Moss", egg((-0.55, 0.15, 2.0), half, C), 1.75, 0.16, 0.10, 0.7, 22, 0.84)
    dome(b, "MossLight", egg((-0.95, -0.05, 1.7), half, C), 0.85, 0.27, 0.10, 2.0, 16, 0.88)
    top = lambda x, y: Z0 + RISE * math.sqrt(1 - (x / HX) ** 2 - (y / HY) ** 2)
    toadstool(b, (-0.95, 0.10, top(-0.95, 0.10) + 0.05), 1.05, 0.82, (0.05, 0.05), 6, 0.4)
    toadstool(b, (-2.05, -0.05, top(-2.05, -0.05) + 0.05), 0.62, 0.52, (-0.18, 0.10), 5, 1.4)
    toadstool(b, (0.10, -0.15, top(0.10, -0.15) + 0.05), 0.48, 0.40, (0.20, 0.12), 5, 2.2)
    rooms.plant(b, (-1.55, 0.75, top(-1.55, 0.75) + 0.05), 0.42, "fern", 3)
    # the name on a slab of wood, acorns and oak leaves over it
    yb, zb = -HY - 0.30, 8.38
    market.name_board(b, (0, yb, zb), 3.75, "Cocoa", rim="Nut", high=0.72, back=-HY + 0.9, wide=0.8)
    text.append(("The Woodland Stall", (0, yb - 0.20, zb), 0.86, "Trim"))
    for way, long, ch in ((0.35, 1.25, "Leaf"), (math.pi - 0.35, 1.25, "Leaf"), (1.05, 0.95, "MossLight"), (math.pi - 1.05, 0.95, "MossLight")):
        oak(b, (0, yb - 0.10, zb + 0.78), way, long, 0.12, ch)
    for x, s, t in ((-0.30, 0.27, 0.35), (0.30, 0.27, -0.35)):
        acorn(b, (x, yb - 0.22, zb + 1.02), s, (0, t, 0), 12)
    # the counter: a hollow log with boards on top
    yl, zl, rl = -2.42, 1.52, 1.24
    limb(b, [(-4.75, yl, zl, rl), (-1.6, yl, zl - 0.02, rl * 0.98), (1.6, yl, zl + 0.02, rl * 0.98), (4.75, yl, zl, rl * 1.02)], n=26, seed=0.9, step=0.9, ends=(True, True))
    for x in (-3.4, 3.4):  # it lies in two cradles
        b.use("Timber").board((0.5, 2.5, 0.50), (x, yl, 0.2), bevel=0.08, row=1)
    b.use("Timber").board((9.6, 3.0, 0.30), (0, -2.25, 2.62), bevel=0.11, row=2)
    # somebody very small lives in it
    xd, zd, yd = 0.95, 1.28, yl - rl - 0.02
    round_ = lambda r, n=20: [(r * math.cos(math.tau * i / n), r * math.sin(math.tau * i / n)) for i in range(n)]
    b.use("Nut").cutout(round_(0.80), 0.24, at=(xd, yd, zd), bevel=0.05).coat(0.90)
    b.use("Accent").cutout(round_(0.63), 0.12, at=(xd, yd - 0.12, zd), bevel=0.03).coat(0.88)
    for i in (-1, 0, 1):
        b.use("Accent").board((0.03, 0.03, 1.0 - 0.14 * abs(i)), (xd + 0.27 * i, yd - 0.185, zd - 0.5 + 0.07 * abs(i)), bevel=0).coat(0.62)
    b.use("Butter").p.sphere(r=0.075, detail=1, at=(xd + 0.40, yd - 0.22, zd - 0.05), color="").smooth()
    b.tone(0.92)
    b.use("Stone").board((1.1, 0.55, 0.16), (xd, yd - 0.22, 0.24), bevel=0.05).coat(0.84)
    for x in (xd - 1.45, xd + 1.40):
        b.use("Nut").cutout(round_(0.37, 14), 0.20, at=(x, yd, zd + 0.22), bevel=0.04).coat(0.88)
        b.use("Lamp").cutout(round_(0.26, 14), 0.08, at=(x, yd - 0.09, zd + 0.22), bevel=0.02).coat(0.96)
        b.use("Nut").board((0.05, 0.05, 0.52), (x, yd - 0.145, zd - 0.04), bevel=0).coat(0.8)
        b.board((0.52, 0.05, 0.05), (x, yd - 0.145, zd + 0.195), bevel=0).coat(0.8)
    for x, z, r in ((-2.55, 1.75, 0.46), (-3.15, 1.35, 0.36), (-2.35, 1.12, 0.30), (3.75, 1.60, 0.42), (3.35, 1.12, 0.32)):
        ledge(b, (x, yl - math.sqrt(max(0.1, (rl * 0.93) ** 2 - (z - zl) ** 2)), z), r)
    for x, r, s in ((-4.25, 0.50, 0), (-3.6, 0.36, 1), (4.3, 0.46, 2), (2.95, 0.30, 3)):  # moss over the log's shoulder, under the boards
        on = lambda u, v, h, x=x: Vector((x + u, yl - (rl + 0.03 + h) * math.cos(0.45 + v / rl), zl + (rl + 0.03 + h) * math.sin(0.45 + v / rl)))
        dome(b, ("Moss", "MossLight")[s % 2], on, r, 0.12, 0.12, s, 14, 0.86)
    # shelves behind: what the stall sells, and what the woods gave
    ys = 3.05
    zs = (1.75, 3.65, 5.45)
    market.shelf(b, -4.3, 4.3, ys, zs, deep=1.35, h=6.3)
    b.use("Timber").board((0.24, 1.2, 5.3), (0, ys, 0.3), bevel=0.05, row=2)
    for x in (-2.1, 2.1):
        b.board((4.0, 0.12, 0.30), (x, ys - 0.62, 5.27), bevel=0.03, row=0)
    for z, row in ((zs[0] + 0.2, ((-3.95, "Moss"), (0.25, "Cap"))), (zs[1] + 0.2, ((0.45, "MossLight"),))):
        for x, ch in row:
            for i in range(2 if z < 3 else 3):
                market.bolt(b, (x, ys - 0.28 + (0.56 * i if z < 3 else 0.5 * i), z + 0.28), 1.75 if z > 3 else 1.7, 0.27, (ch, "Panel", ch)[i % 3], tail=0.0)
    market.bolt(b, (-3.95, ys, zs[0] + 0.2 + 0.74), 1.7, 0.25, "MossLight")
    market.bolt(b, (0.25, ys, zs[0] + 0.2 + 0.74), 1.7, 0.25, "Cream")
    market.folded(b, (-1.15, ys, zs[0] + 0.2), 1.5, 1.05, 3, ("Cap", "Cream", "Moss"))
    market.folded(b, (3.1, ys, zs[0] + 0.2), 1.6, 1.05, 3, ("Moss", "Panel", "Cap"))
    market.basket(b, (-3.2, ys, zs[1] + 0.2), 0.62, 0.68, handles=False)
    heap(b, (-3.2, ys, zs[1] + 0.2 + 0.60), 0.52, 9, 0.17)
    toadstool(b, (-1.75, ys, zs[1] + 0.2), 0.62, 0.46, (0, 0), 5, 0.8)
    toadstool(b, (-1.0, ys + 0.1, zs[1] + 0.2), 0.40, 0.32, (0.1, 0), 5, 1.9)
    cart.bucket(b, (3.35, ys, zs[1] + 0.2), 0.48, 0.66, "Clay")
    rooms.plant(b, (3.35, ys, zs[1] + 0.80), 0.44, "fern", 5)
    for i, x in enumerate((-3.4, -2.3)):  # jars of small things
        b.use("Cream").turned([(0.32, 0, 0.6), (0.40, 0.08, 0.84), (0.42, 0.48, 0.92), (0.30, 0.66, 0.9), (0.30, 0.74, 0.8)], (x, ys, zs[2] + 0.2), sides=14)
        b.use("Moss" if i else "Cap").turned([(0.35, 0.70, 0.7), (0.37, 0.76, 0.9), (0.34, 0.88, 0.95), (0, 0.92, 0.95)], (x, ys, zs[2] + 0.2), sides=14)
    market.basket(b, (-0.9, ys, zs[2] + 0.2), 0.60, 0.58, handles=False)
    for i in range(5):
        a = i * 1.257
        moss_top(b, -0.9 + 0.28 * math.cos(a), ys + 0.28 * math.sin(a), zs[2] + 0.66, 0.30, 0.26, i, ("Moss", "MossLight")[i % 2])
    market.spool(b, (0.9, ys, zs[2] + 0.2), 0.36, 0.72, "Cap", 14, 4)
    market.spool(b, (1.75, ys, zs[2] + 0.2), 0.36, 0.72, "Moss", 14, 4)
    cart.bucket(b, (3.2, ys, zs[2] + 0.2), 0.42, 0.56, "White")
    rooms.plant(b, (3.2, ys, zs[2] + 0.70), 0.36, "daisy", 6)
    # lanterns, and acorns on strings
    for s in (-1, 1):
        market.lamp(b, (s * 3.0, -PY, 5.30), 0.72)
        b.use("Metal").p.cylinder(r=0.035, h=0.55, sides=5, at=(s * 3.0, -PY, 6.5), color="")
        b.tone(0.5)
        for dx, drop in ((-1.25, 0.62), (-1.62, 0.95)):
            x = s * (3.0 + dx)
            b.use("Cocoa").p.cylinder(r=0.025, h=drop, sides=5, at=(x, -PY, 7.0 - drop), color="")
            b.tone(0.6)
            acorn(b, (x, -PY, 7.0 - drop - 0.18), 0.19, (0, 0, dx), 10)
    for sx, n, seed in ((1, 27, 4), (-1, 17, 9)):  # a vine that winds up each front trunk
        bend = lambda z: 0.16 * math.sin((z - 3.2) * 1.05) if z > 1 else 0.0  # as the trunk leans
        rooms.vine(b, [(sx * (PX + bend(z)) + q * math.cos(a), -PY + q * math.sin(a), z) for k in range(n) for z, a in ((0.45 + 0.22 * k, -1.9 + 0.62 * k * sx),) for q in (0.40 if z > 0.9 else 0.55,)], 0.30, 0.26, ("White", "Butter"), seed=seed)
    # in front to the left: a basket of acorns and one that rolled away; to the right: a stump with a toadstool family
    market.basket(b, (-6.0, -5.45, 0), 0.98, 1.15)
    heap(b, (-6.0, -5.45, 1.05), 0.82, 13, 0.26)
    for x, y, t in ((-4.75, -5.9, 0.4), (-4.4, -5.35, 2.2), (-5.1, -6.55, 1.2)):
        acorn(b, (x, y, 0.21), 0.22, (1.45, 0.1, t), 10)
    rooms.plant(b, (-7.25, -4.65, 0.0), 0.62, "fern", 8)
    limb(b, [(6.05, -5.35, 0.0, 1.05), (6.05, -5.35, 0.35, 0.86), (6.05, -5.35, 1.15, 0.80)], n=18, seed=2.0, step=0.4, ends=(False, True))
    moss_top(b, 6.35, -5.10, 1.16, 0.42, 0.12, 1.0)
    toadstool(b, (6.42, -5.05, 1.24), 0.62, 0.50, (0.10, 0.05), 5, 0.9)
    toadstool(b, (5.72, -5.60, 1.15), 0.36, 0.30, (-0.15, 0.10), 5, 2.0)
    toadstool(b, (4.65, -5.65, 0.0), 1.05, 0.72, (-0.08, 0.08), 6, 0.2)
    toadstool(b, (7.25, -5.95, 0.0), 0.62, 0.48, (0.16, 0.10), 5, 1.1)
    toadstool(b, (5.15, -6.45, 0.0), 0.42, 0.34, (-0.10, 0.15), 5, 2.6)
    for x, y, r in ((4.75, -5.75, 0.55), (7.2, -5.9, 0.45), (5.2, -6.4, 0.36), (6.9, -4.6, 0.42)):
        moss_top(b, x, y, 0.0, r, 0.10, x, "MossLight" if r < 0.45 else "Moss")


# ---- what it sells

GOODS = ("RollMoss", "RollToadstool", "Acorns")


def good(b, name, before):
    H, R = market.GOOD_H, market.GOOD_R
    plain = dict(at=(0, 0, 0), L=H, r=R, along="z")
    if name == "RollMoss":  # velvet with cushions of moss pressed into it, and a few star blossoms
        market.bolt(b, ch="Moss", **plain)
        for j in range(5):
            for i in range(6):
                k = i + 6 * j
                a, h = math.tau * (i + 0.5 * (j % 2) + 0.12 * math.sin(k * 2.2)) / 6, 0.24 + 0.32 * j
                market.patch(b, "MossLight" if k % 3 else "Leaf", a, h, market.blob(0.150 + 0.035 * math.sin(k * 1.7), 11, 0.16, k, 0.84), 0.88 if k % 3 else 0.76)
                if k % 4 == 1:
                    market.patch(b, "White", a + math.tau / 12, h + 0.02, market.star(0.062, 0.45), 0.96, 0.024)
    elif name == "RollToadstool":
        market.bolt(b, ch="Cap", **plain)
        for j in range(4):
            for i in range(5):
                k = i + 5 * j
                r = (0.165, 0.11, 0.14)[k % 3]
                market.patch(b, "White", math.tau * (i + 0.5 * (j % 2) + 0.1 * math.sin(k * 1.9)) / 5, 0.29 + 0.39 * j + 0.03 * math.sin(k * 2.3), market.blob(r, 12, 0.06, k), 0.95)
                if k % 2:
                    market.patch(b, "White", math.tau * (i + 0.5 + 0.5 * (j % 2)) / 5, 0.29 + 0.39 * j + 0.10, market.blob(0.05, 8), 0.95)
    elif name == "Acorns":
        market.basket(b, (0, 0, 0), 0.68, 0.80, handles=False)
        market.puff(b, (0, 0, 0.74), 0.44, "Panel")
        for i in range(6):
            a = math.tau * i / 6 + 0.3
            acorn(b, (0.40 * math.cos(a), 0.40 * math.sin(a), 1.02), 0.15, (0.9, 0.3 * math.sin(3 * i), a + math.pi / 2), 9)
        acorn(b, (0.02, -0.05, 1.33), 0.19, (0.5, 0.2, 0.4), 10)
    else:
        before(b, name)


def register(m):
    m.TINT.update({k: v for k, v in TINT.items() if k not in m.TINT})
    m.STANDS += ("woodland",)
    m.NAMES["woodland"] = "The Woodland Stall"
    m.LOCK["woodland"] = 26
    m.BASE["woodland"] = 2.92
    m.DISPLAY["woodland"] = [(x, -2.60, 2.92 + m.SHOW_H, t, 1.0) for x, t in ((-3.35, -8), (-1.35, -3), (3.0, 8))]
    m.ATTEND["woodland"] = (0.85, 0.30, 1.50, "Fox", 1.2)
    m.SIGN["woodland"] = ((0, -HY - 0.50, 8.38), 3.75)
    m.SAMPLE["woodland"] = (("RollMoss", None), ("RollToadstool", None), ("Acorns", None))
    m.SOLID["woodland"] = [((0, 0, 0.12), (14, 8.8, 0.24)), ((0, -2.35, 1.55), (9.9, 3.1, 3.1)), ((0, 3.05, 3.2), (9.0, 1.7, 6.4)), ((0.85, 0.30, 2.6), (2.4, 1.6, 5.2)),
                           ((-6.0, -5.45, 0.9), (2.3, 2.2, 1.8)), ((6.05, -5.35, 1.2), (2.0, 2.0, 2.4)), ((4.65, -5.65, 0.8), (1.3, 1.3, 1.6))]
    m.SOLID["woodland"] += [((x, y, 3.8), (1.0, 1.0, 7.6)) for x in (-PX, PX) for y in (-PY, PY)]
    before = m.good
    m.good = lambda b, name: good(b, name, before)
    m.woodland = woodland
