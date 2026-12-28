"""The money of Build a Plushie Factory: what piles up beside the register until its owner collects it.

  MoneyCoin     one gold coin with the shop's heart on both faces
  MoneyCoins    a small stack of four, not quite straight
  MoneyBundle   a small bundle of bills, pinched in the middle by its paper band
  MoneyBills    a large stack of bills, tied both ways, a heart seal on the crossing
  MoneyHeap     bundles, a stack and loose coins thrown together, as one model

Original designs: no real currency, no portraits, no numbers. The heart is the only mark. Every piece
has its middle at the origin (SIZE: width, depth, height), as the game lays it (Rules/Pile), and is
finished on all sides, because it turns over while it flies to its owner. Three colour channels, the
same as on the checkout (architecture/retail.py): Coin, Paper and Trim (the bands).
The cut edges of the paper are painted, not modelled: the sheet's "wood" strip has four fine lines.
"""
import math

from mathutils import Euler, Matrix, Vector

from lowpoly import architecture as arch
from lowpoly import furnish

TINT = {"Coin": "#F0C567", "Paper": "#B4CFA6", "Trim": "#FCF5E6"}
PIECES = ("MoneyCoin", "MoneyCoins", "MoneyBundle", "MoneyBills", "MoneyHeap")
BUDGET = {"MoneyCoin": 68, "MoneyCoins": 190, "MoneyBundle": 110, "MoneyBills": 190, "MoneyHeap": 640}
SIZE = {"MoneyCoin": (0.30, 0.30, 0.07), "MoneyCoins": (0.34, 0.34, 0.28), "MoneyBundle": (0.72, 0.38, 0.20), "MoneyBills": (0.76, 0.42, 0.40), "MoneyHeap": (0.90, 0.80, 0.44)}
SIDES, LEAN = 10, ((0.0, 0.0), (0.014, -0.006), (-0.008, 0.012), (0.010, 0.008))


LOBE = ((0.25, 0.42), (0.45, 0.33), (0.50, 0.10), (0.33, -0.16))  # half a heart of width 1, notch and point apart


def heart(b, w, M, look=1, u=0.60, lobe=LOBE):
    """The mark, flat on a face: M leads from the face's middle (z out of it) to the piece."""
    shape = [(0, 0.25), *lobe, (0, -0.48), *((-x, y) for x, y in reversed(lobe))]
    pts = [M @ Vector((x * w, y * w * look, 0.006 * look)) for x, y in shape]
    b.raw(pts, [tuple(range(len(pts)))], [u] * len(pts), out=M.to_3x3() @ Vector((0, 0, look)))


def coins(b, count, M=Matrix.Identity(4), lean=LEAN):
    """One coin, or some on each other as one skin; stands on M's floor. The rim is round: two bands."""
    r, h = SIZE["MoneyCoin"][0] / 2, SIZE["MoneyCoin"][2]
    b.use("Coin")
    ring = lambda q, z, o: [(o[0] + q * math.cos(t), o[1] + q * math.sin(t), z) for t in [math.tau * i / SIDES for i in range(SIDES)]]
    n, V, U = SIDES, [], []
    joint = [lean[0]] + [tuple((p + q) / 2 for p, q in zip(lean[i], lean[i + 1])) for i in range(count - 1)] + [lean[count - 1]]
    for i in range(count):  # each coin has its own edges, so the groove between two stays sharp
        V += ring(r * 0.90, i * h, joint[i]) + ring(r, (i + 0.5) * h, lean[i]) + ring(r * 0.90, (i + 1) * h, joint[i + 1])
        U += [0.36 if i else 0.52] * n + [0.90] * n + [0.84 if i == count - 1 else 0.36] * n
    F = [((3 * i + k) * n + j, (3 * i + k) * n + (j + 1) % n, (3 * i + k + 1) * n + (j + 1) % n, (3 * i + k + 1) * n + j) for i in range(count) for k in (0, 1) for j in range(n)]
    out = lambda c: M.to_3x3() @ (Vector((*(M.inverted() @ c).xy, 0)) - Vector((*lean[min(count - 1, max(0, int((M.inverted() @ c).z / h)))], 0)))
    b.raw([M @ Vector(v) for v in V], F, U, out=out, smooth=True)
    top = count * h
    for z, look, o, u in ((top, 1, lean[count - 1], 0.94), (0.0, -1, lean[0], 0.74)):
        b.raw([M @ Vector(v) for v in ring(r * 0.90, z, o)], [tuple(range(n))], [u] * n, out=M.to_3x3() @ Vector((0, 0, look)))
    heart(b, r * 1.02, M @ Matrix.Translation((*lean[count - 1], top)))
    if count == 1:
        heart(b, r * 1.02, M, look=-1, u=0.44, lobe=(LOBE[0], LOBE[2]))


def ring8(d, h, c, x):
    """A block's outline across its length: eight points, the corners cut by c."""
    return [(x, y, z) for y, z in ((-d + c, h), (d - c, h), (d, h - c), (d, -h + c), (d - c, -h), (-d + c, -h), (-d, -h + c), (-d, h - c))]


EDGE = (0.93, 0.99, 0, 0.72, 0.60, 0.72, 0, 0.99)  # shade of each side of ring8; 0: a cut edge with its lines


def paper(b, rings, ends, M):
    """Bills lying on each other: a skin over some outlines, with lines wherever the paper is cut."""
    b.use("Paper")
    for a, e in rings:
        for k in range(8):
            q = [a[k], a[(k + 1) % 8], e[(k + 1) % 8], e[k]]
            face = [M @ Vector(v) for v in q]
            mid = sum((Vector(v) for v in q), Vector()) / 4
            look = M.to_3x3() @ Vector((0, 0 if k in (0, 4) else mid.y, 0 if k in (2, 6) else mid.z))
            if EDGE[k]:
                b.raw(face, [(0, 1, 2, 3)], [EDGE[k]] * 4, out=look)
            else:
                b.raw(face, [(0, 1, 2, 3)], [0.62, 0.62, 0.80, 0.80], [1, 0, 0, 1] if k == 2 else [0, 1, 1, 0], out=look, tile="wood")
    for r, s in ends:
        top = max(v[2] for v in r)
        b.raw([M @ Vector(v) for v in r], [tuple(range(8))], [0.50 + 0.6 * abs(v[1]) for v in r], [0.5 + v[2] / (2 * top) for v in r], out=M.to_3x3() @ Vector((s, 0, 0)), tile="wood")


def band(b, stations, M):
    """A paper band: outlines along the way, first and last let into the bills it holds."""
    b.use("Trim")
    for i, (a, e) in enumerate(zip(stations, stations[1:])):
        for k in range(8):
            q = [Vector(v) for v in (a[k], a[(k + 1) % 8], e[(k + 1) % 8], e[k])]
            mid = sum(q, Vector()) / 4
            side = Vector((0, 0 if k in (0, 4) else mid.y, 0 if k in (2, 6) else mid.z))
            b.raw([M @ v for v in q], [(0, 1, 2, 3)], [0.97 if k < 2 or k == 7 else 0.88 if k in (2, 6) else 0.74] * 4 if i == 1 else [0.66] * 4, out=M.to_3x3() @ side)


def prints(b, d, w, x0, x1, z0, z1, M):
    """The printed field of the top bill, left and right of the band."""
    b.use("Paper")
    for s in (-1, 1):
        P = [(s * x0, -d, z0), (s * x1, -d, z1), (s * x1, d, z1), (s * x0, d, z0)]
        b.raw([M @ Vector((x, y, z + 0.005)) for x, y, z in P], [(0, 1, 2, 3)], [0.52, 0.62, 0.62, 0.52], out=M.to_3x3() @ Vector((0, 0, 1)))


def bundle(b, M=Matrix.Identity(4)):
    """Middle at the origin. The band draws the waist in, the ends spread: soft paper, no brick."""
    w, d, h = (q / 2 for q in SIZE["MoneyBundle"])
    c, tight, x = 0.022, 0.80, 0.115
    end = lambda s: ring8(d, h, c, s * w)
    waist = lambda s: ring8(d - 0.018, h * tight, c, s * x)
    paper(b, [(end(-1), waist(-1)), (waist(1), end(1))], [(end(-1), -1), (end(1), 1)], M)
    on = lambda s, k, lift: ring8(d - 0.018 + lift, h * tight + lift, c, s * k)
    band(b, [on(-1, x + 0.004, -0.004), on(-1, x - 0.012, 0.014), on(1, x - 0.012, 0.014), on(1, x + 0.004, -0.004)], M)
    at = lambda q: h * tight + h * (1 - tight) * (q - x) / (w - x)
    prints(b, d - 0.075, w, x + 0.045, w - 0.05, at(x + 0.045), at(w - 0.05), M)
    b.use("Paper")
    heart(b, 0.135, M @ Matrix.Translation((0, 0, h * tight + 0.014)), u=0.40)


def bills(b, M=Matrix.Identity(4)):
    """Three thick wads, tied together both ways."""
    w, d, h = (q / 2 for q in SIZE["MoneyBills"])
    w, d, h, c = w - 0.012, d - 0.012, h - 0.012, 0.022
    n = 3
    t = 2 * h / n
    for i in range(n):
        o = Matrix.Translation(((0.006, -0.008, 0.004)[i], (0.004, -0.004, 0.002)[i], -h + t * (i + 0.5)))
        a, e = ring8(d - 0.006, t / 2, c, -w + 0.008), ring8(d - 0.006, t / 2, c, w - 0.008)
        paper(b, [(a, e)], [(a, -1), (e, 1)], M @ o)
    for half, depth, wide, turn, lift in ((w, d, 0.085, 0, 0.012), (d, w, 0.060, 90, 0.008)):  # across, then along
        T = M @ Matrix.Rotation(math.radians(turn), 4, "Z")
        on = lambda s, k, q: ring8(depth + q, h + q, c, s * k)
        band(b, [on(-1, wide + 0.006, -0.012), on(-1, wide - 0.006, lift), on(1, wide - 0.006, lift), on(1, wide + 0.006, -0.012)], T)
    b.use("Coin")
    heart(b, 0.17, M @ Matrix.Translation((0, 0, h + 0.012)), u=0.86)


def heap(b):
    """The mixed heap: two bundles, one leaning on the other, coins before and on them."""
    low = -SIZE["MoneyHeap"][2] / 2
    rot = lambda x, y, z: Euler([math.radians(q) for q in (x, y, z)]).to_matrix().to_4x4()
    put = lambda x, y, z, *a: Matrix.Translation((x, y, low + z)) @ rot(*a)
    bundle(b, put(-0.05, 0.12, 0.10, 0, 0, 4))
    bundle(b, put(0.03, 0.09, 0.285, 0, 7, -19))
    coins(b, 3, put(-0.27, -0.22, 0, 0, 0, 10))
    coins(b, 1, put(0.05, -0.24, 0, 0, 0, 40))
    coins(b, 1, put(0.29, -0.18, 0, 0, 0, 75))
    coins(b, 1, put(0.17, -0.23, 0.071, 0, 5, 20))


def build(name):
    b = arch.Build(name, TINT, seed=5)
    if name == "MoneyCoin":
        coins(b, 1, Matrix.Translation((0, 0, -SIZE[name][2] / 2)))
    elif name == "MoneyCoins":
        coins(b, 4, Matrix.Translation((0, 0, -SIZE[name][2] / 2)))
    else:
        {"MoneyBundle": bundle, "MoneyBills": bills, "MoneyHeap": heap}[name](b)
    return b.finish(BUDGET[name])
