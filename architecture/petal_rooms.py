"""Petal & Pine from within: the boutique, its counter and the walk-in conservatory.

User's order: build-a-plushie-factory/docs/orders/2026-12-26-petal-pine-interior.md. Everything is in the
building's own axes (petal_pine.py): +X is the conservatory's side, -Y the street.

KIT: plants, lamps and bundles modelled once at their own origin and set many times (KIT[group] is a list of
x, y, z, turn in degrees, scale), so the game loads each mesh once. FURNISH: approved catalog furniture:
item, x, y, z, turn, wood or main colour, second colour. Turn 0 looks to -Y, 90 to +X.
"""
import math
import os
import random
import sys

from mathutils import Matrix, Vector

from lowpoly import architecture as arch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)  # before scripts/, which has a market.py too
import market  # noqa: E402  the stands' hands: baskets, scallops, lanterns
import sugar  # noqa: E402  ovals, and groups moved by piece number

mark, place = sugar.mark, sugar.place
W, D, H, T = 26.0, 24.0, 11.0, 0.8
IX, IY = W / 2 - T, D / 2 - T  # inner faces of the room's walls
ARCH = (4.6, 6.0, 9.2)  # half width, where the curve begins, its top
# conservatory: house side, its first frame, far end, half depth; sill, eaves and ridge
X0, XV, XE, GY = W / 2 + 0.36, 16.5, 32.0, 10.0
SILL, EV, RI = 1.9, 7.4, 14.8
N = 5
BAY = (XE - XV) / N
FX = [XV + BAY * i for i in range(N + 1)]
DOOR = (FX[1], FX[3])  # the garden door, in the wall to the street
CX, CY = (DOOR[0] + DOOR[1]) / 2, 0.6  # the flower table
COUNTER = (0.0, 6.1, 7.4, 2.7, 3.3)
KEEPER = (0.0, 8.75, 0.75)
KIT, FURNISH = {}, []
GREEN, TILTED, WEDGE = [], [], []  # panes: upright, of the roof (tilt about X), gable triangles
slope = (RI - EV) / GY
zr = lambda y: RI - slope * abs(y)
pp = None  # petal_pine, set by it


def put(group, x, y, z=0.0, turn=0.0, k=1.0):
    KIT.setdefault(group, []).append((x, y, z, turn, k))


def show(item, x, y, z=0.0, turn=0.0, primary=None, accent=None):
    FURNISH.append((item, x, y, z, turn, primary, accent))


def vine(b, pts, size=0.34, every=0.42, flowers=None, seed=1, off=(0, 0, 0)):
    """A climbing stem along points, with leaves to both sides and a few blossoms."""
    rng = random.Random(seed)
    pts = [Vector(p) for p in pts]
    for p, q in zip(pts, pts[1:]):  # a thin three-sided stem
        d = (q - p).normalized()
        e = d.cross(Vector((0.31, 0.17, 0.94)) if abs(d.z) < 0.9 else Vector((1, 0.2, 0))).normalized() * 0.035
        f = d.cross(e)
        ring = [e * math.cos(t) + f * math.sin(t) for t in (0, math.tau / 3, 2 * math.tau / 3)]
        b.use("LeafDark").raw([p + r for r in ring] + [q + r for r in ring], [(i, (i + 1) % 3, (i + 1) % 3 + 3, i + 3) for i in range(3)], [0.5] * 6, out=(lambda m, p=p, d=d: tuple((m - p) - d * (m - p).dot(d))))
    V, F, U, k = [], [], [], 0
    spots = []
    for p, q in zip(pts, pts[1:]):
        d = q - p
        for i in range(max(1, round(d.length / every))):
            c = p.lerp(q, (i + rng.random()) / max(1, round(d.length / every)))
            way = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.8, 0.35))).normalized()
            side = way.cross(Vector((0.1, 0.2, 1))).normalized()
            up = side.cross(way)
            s = size * rng.uniform(0.75, 1.2)
            for sign in (1, -1):
                a = len(V)
                V += [c, c + way * s * 0.55 + side * s * 0.40, c + way * s * 1.15, c + way * s * 0.55 - side * s * 0.40]
                V[-3:] = [v + up * 0.012 * sign for v in V[-3:]]
                F.append((a, a + 1, a + 2, a + 3) if sign > 0 else (a + 3, a + 2, a + 1, a))
                t = rng.uniform(0.6, 0.9)
                U += [t - 0.15, t, t + 0.1, t]
            k += 1
            if flowers and k % 4 == 0:
                spots.append(c + way * 0.18)
    b.use("Leaf").raw(V, F, U)
    for i, c in enumerate(spots):
        b.use(flowers[i % len(flowers)]).p.sphere(r=0.095, detail=1, at=tuple(c), scale=(1, 1, 0.8), color="").smooth()
        b.tone(lambda co, n: 0.8 + 0.15 * n.z)


def plant(b, at, r, kind, seed=0):
    """What grows in a pot of radius r whose rim is at `at`."""
    x, y, z = at
    rng = random.Random(seed)
    if kind == "bush":
        b.foliage((x, y, z + 0.8 * r), (1.25 * r, 1.25 * r, 1.2 * r), 16, 0.75 * r)
        return
    if kind == "lavender":
        for i in range(11):
            a, q = i * 2.4, 0.62 * r * math.sqrt(i / 11)
            h = r * rng.uniform(2.0, 2.9)
            tip = (x + q * math.cos(a) * 1.7, y + q * math.sin(a) * 1.7, z + h)
            b.use("Leaf").beam([((x + q * math.cos(a), y + q * math.sin(a), z - 0.05), 0.05, 0.05), (tip, 0.04, 0.04)], (1, 0, 0), (0, 1, 0), bevel=0).coat(0.62)
            b.use("Lilac").p.lathe([(0.03, -0.10), (0.11, 0.0), (0.09, 0.22), (0.10, 0.30), (0.06, 0.48), (0, 0.56)], sides=6, at=tip, color="").smooth()
            b.tone(lambda co, n: 0.72 + 0.2 * n.z)
    elif kind == "tulip":
        for i, c in enumerate(("Awning", "White", "Butter", "Awning", "Rose")):
            a = i * 1.257
            q = 0 if i == 0 else 0.62 * r
            pp.tulip(b, (x + 1.3 * q * math.cos(a), y + 1.3 * q * math.sin(a), z + r * (2.0 if i == 0 else 1.45 + 0.2 * (i % 2))), 0.42 * r, 0.85 * r, c, (x + 0.5 * q * math.cos(a), y + 0.5 * q * math.sin(a), z - 0.05))
        for i in range(5):
            pp.leaf(b, (x, y, z - 0.05), i * 1.257 + 0.6, 1.0 * r, 0.22 * r, 1.5 * r, 1.0)
    elif kind == "daisy":
        for i in range(9):
            a, q = i * 2.4, 0.7 * r * math.sqrt(i / 9)
            c = ("White", "Awning", "White", "Lilac")[i % 4]
            b.flower((x + q * math.cos(a), y + q * math.sin(a), z), 0.52 * r, c, "Butter", lean=(0.45 * math.cos(a) * (i > 0), 0.45 * math.sin(a) * (i > 0)), stem=r * rng.uniform(0.95, 1.6), n=7)
        b.tuft((x, y, z), h=1.1 * r, blades=8)
    elif kind == "hydrangea":
        b.foliage((x, y, z + 0.45 * r), (1.15 * r, 1.15 * r, 0.75 * r), 12, 0.7 * r)
        for i in range(5):
            a, q = i * 1.257, 0 if i == 4 else 0.78 * r
            c = Vector((x + q * math.cos(a), y + q * math.sin(a), z + (1.5 if i == 4 else 1.05) * r))
            b.use(("Lilac", "Awning", "Sky", "Lilac", "Sky")[i])
            b.p.sphere(r=0.42 * r, detail=1, at=tuple(c), color="").smooth()
            b.tone(lambda co, n: 0.62 + 0.15 * n.z)
            for k in range(13):  # little four-petal florets on the ball
                u = 1 - 1.5 * (k + 0.5) / 13
                g, s = k * 2.4, math.sqrt(max(0, 1 - u * u))
                n = Vector((s * math.cos(g), s * math.sin(g), u))
                e = n.cross(Vector((0.1, 0.3, 1))).normalized()
                f = n.cross(e)
                o = c + n * 0.44 * r
                rr = 0.19 * r
                b.raw([o + (e * math.cos(t) + f * math.sin(t)) * rr * (1 if j % 2 == 0 else 0.62) for j in range(8) for t in (math.tau * j / 8,)], [tuple(range(8))], [0.95 if j % 2 == 0 else 0.8 for j in range(8)], out=tuple(n))
    elif kind == "fern":
        for i in range(12):
            a = i * 2.4
            L, up = r * rng.uniform(1.6, 2.3), r * rng.uniform(1.0, 1.9)
            d, s = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
            pts = [Vector((x, y, z)) + d * L * t + Vector((0, 0, up * (1.9 * t - 1.35 * t * t))) for t in (0, 0.3, 0.6, 0.85, 1.0)]
            wide = [0.05, 0.26, 0.24, 0.14, 0.01]
            for sign in (1, -1):
                V = [p + s * w * r * q for p, w in zip(pts, wide) for q in (-1, 1)]
                b.use("Leaf" if i % 3 else "LeafDark").raw([v + Vector((0, 0, 0.01 * sign)) for v in V], [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(4)], [0.55, 0.55, 0.7, 0.7, 0.8, 0.8, 0.88, 0.88, 0.95, 0.95], out=(0, 0, sign))


def potted(name, kind, r=0.55, h=0.8, ch="Clay", seed=0):
    b = arch.Build(name, pp.pick("petal", "Clay White Accent Soil Leaf LeafDark Lilac Awning Butter Rose Sky"), seed=seed + 3)
    pp.pot(b, (0, 0, 0), r, h, ch)
    plant(b, (0, 0, 0.9 * h), r, kind, seed)
    return b.finish()


def kit(look):
    """Everything that stands or hangs more than once."""
    out = {
        "PotDaisy": potted("PotDaisy", "daisy", seed=1), "PotLavender": potted("PotLavender", "lavender", 0.5, 0.75, "White", 2), "PotTulip": potted("PotTulip", "tulip", 0.55, 0.8, "Clay", 3),
        "PotHydrangea": potted("PotHydrangea", "hydrangea", 0.7, 0.95, "Accent", 4), "PotFern": potted("PotFern", "fern", 0.6, 0.85, "Clay", 5),
    }
    # a citrus tree in a big clay pot
    b = arch.Build("Citrus", pp.pick(look, "Clay Soil Timber Leaf LeafDark Butter White"), seed=8)
    pp.pot(b, (0, 0, 0), 0.95, 1.4)
    b.use("Timber").beam([((0, 0, 1.1), 0.26, 0.26), ((0.06, 0, 2.4), 0.22, 0.22), ((0, 0, 3.6), 0.18, 0.18)], (1, 0, 0), (0, 1, 0), bevel=0.05)
    b.foliage((0, 0, 4.5), (1.35, 1.35, 1.35), 34, 0.72)
    for k in range(11):
        a, u = 2.4 * k, 0.75 - 1.25 * k / 11
        s = math.sqrt(1 - u * u) * 1.33
        b.use("Butter").p.sphere(r=0.21, detail=1, at=(s * math.cos(a), s * math.sin(a), 4.45 + 1.3 * u), scale=(1, 1, 1.22), color="").smooth()
        b.tone(lambda co, n: 0.78 + 0.17 * n.z)
    out["Citrus"] = b.finish()
    # a hanging basket: origin at the hook
    b = arch.Build("Hanging", pp.pick(look, "Straw Metal Leaf LeafDark Awning White Lilac Butter"), seed=9)
    for i in range(3):
        a = math.tau * i / 3 + 0.3
        b.use("Metal").beam([((0, 0, 0), 0.035, 0.035), ((0.72 * math.cos(a), 0.72 * math.sin(a), -1.75), 0.035, 0.035)], (1, 0, 0), (0, 1, 0), bevel=0).coat(0.6)
    b.use("Straw").turned([(0.12, -2.6, 0.55), (0.48, -2.45, 0.68), (0.74, -2.05, 0.82), (0.80, -1.78, 0.95), (0.70, -1.72, 0.9), (0, -1.80, 0.5)], (0, 0, 0), sides=16)
    b.foliage((0, 0, -1.5), (0.86, 0.86, 0.5), 18, 0.5)
    for i in range(13):
        a, q = 2.4 * i, 0.86 * math.sqrt((i + 1) / 13)
        c = ("Awning", "White", "Lilac", "Awning", "Butter")[i % 5]
        b.flower((q * math.cos(a), q * math.sin(a), -1.45 - 0.25 * q), 0.27, c, "Butter" if c != "Butter" else "White", lean=(0.8 * math.cos(a) * q, 0.8 * math.sin(a) * q), stem=0.42)
    for i in range(6):
        a = math.tau * i / 6 + 0.2
        L = 0.9 + 0.35 * (i % 3)
        vine(b, [(0.7 * math.cos(a), 0.7 * math.sin(a), -1.7), (0.95 * math.cos(a), 0.95 * math.sin(a), -2.0), (0.93 * math.cos(a), 0.93 * math.sin(a), -2.0 - L)], 0.26, 0.24, ("White",), seed=i)
    out["Hanging"] = b.finish()
    # a pot whose plant hangs down over a shelf's edge, to -Y
    b = arch.Build("Trailing", pp.pick(look, "White Soil Leaf LeafDark Lilac"), seed=10)
    pp.pot(b, (0, 0, 0), 0.38, 0.55, "White")
    b.foliage((0, 0, 0.68), (0.42, 0.42, 0.3), 10, 0.34)
    for i in range(4):
        x = -0.33 + 0.22 * i
        vine(b, [(x * 0.8, -0.2, 0.62), (x * 1.2, -0.52, 0.45), (x * 1.5, -0.56, -0.5 - 0.35 * ((i * 2) % 3))], 0.24, 0.2, seed=20 + i)
    out["Trailing"] = b.finish()
    # flowers drying upside down, tied with a ribbon: origin at the nail
    b = arch.Build("Dried", pp.pick(look, "Straw Leaf Awning Lilac Butter Rose White"), seed=11)
    b.use("Straw").p.cylinder(r=0.03, h=0.35, sides=5, at=(0, 0, -0.35), color="")
    b.tone(0.7)
    for i in range(12):
        a, q = 2.4 * i, 0.42 * math.sqrt(i / 12)
        tip = (q * math.cos(a) * 1.3, q * math.sin(a), -1.55 - 0.35 * ((i * 5) % 4) / 3)
        b.use("Leaf").beam([((0.18 * q * math.cos(a), 0.18 * q * math.sin(a), -0.15), 0.045, 0.045), ((0.25 * q * math.cos(a), 0.25 * q * math.sin(a), -0.5), 0.04, 0.04), (tip, 0.035, 0.035)], (1, 0, 0), (0, 1, 0), bevel=0).coat(0.5)
        b.use(("Lilac", "Rose", "Butter", "Awning", "White")[i % 5]).p.lathe([(0, 0.12), (0.10, 0.02), (0.17, -0.14), (0.11, -0.24), (0, -0.22)], sides=8, at=tip, color="").smooth()
        b.tone(lambda co, n: 0.66 + 0.12 * n.z)
    b.use("Awning").p.lathe([(0.10, -0.60), (0.15, -0.54), (0.15, -0.44), (0.10, -0.38)], sides=10, at=(0, 0, 0), color="").smooth()
    b.tone(0.88)
    for s in (-1, 1):
        b.p.sphere(r=0.13, detail=1, at=(s * 0.15, -0.15, -0.47), scale=(1.3, 0.5, 0.8), color="").smooth()
        b.tone(0.9)
    out["Dried"] = b.finish()
    # a lamp like a hanging blossom: origin at its hook
    b = arch.Build("BlossomLamp", pp.pick(look, "Metal Leaf Curtain Lamp Awning"), seed=12)
    b.use("Metal").p.cylinder(r=0.04, h=1.0, sides=6, at=(0, 0, -1.0), color="")
    b.tone(0.6)
    b.use("Leaf").turned([(0.10, -1.0, 0.9), (0.30, -1.12, 0.8), (0.42, -1.3, 0.7), (0.30, -1.30, 0.6)], (0, 0, 0), sides=10)
    n, m = 30, 6
    for skin in (0, 1):
        V, U = [], []
        for j in range(m + 1):
            t = j / m
            for i in range(n):
                g = math.tau * i / n
                tip = abs(math.cos(3 * g))
                rr = 0.28 + 0.72 * t ** 1.25 * (1 + 0.10 * tip * t) - 0.05 * skin
                V.append((rr * math.cos(g), rr * math.sin(g), -1.18 - (0.95 + 0.22 * tip) * t))
                U.append(0.80 + 0.16 * t - 0.12 * (1 - tip) * t)
        b.use("Lamp" if skin else "Curtain")
        pp.grid(b, V, n, m, U, (lambda q, s=1 - 2 * skin: (s * q.x, s * q.y, 0)), closed=True)
    b.use("Lamp").p.sphere(r=0.26, detail=2, at=(0, 0, -1.75), color="").smooth()
    b.tone(0.97)
    out["BlossomLamp"] = b.finish()
    # a lantern that hangs: origin at its hook
    b = arch.Build("Lantern", pp.pick(look, "Metal Lamp"), seed=13)
    b.use("Metal").p.cylinder(r=0.035, h=0.8, sides=5, at=(0, 0, -0.8), color="")
    b.tone(0.5)
    pp.ts.lantern(b, (0, 0, -2.2), 0.95)
    out["Lantern"] = b.finish()
    return out


# ---- the shop's room

def on_wall(b, x, y, z, side):
    """Runs a drawing made on a wall that looks to -Y at y = 0 to its place: side 'back', 'left', 'right'."""
    turn = {"back": 0, "left": 90, "right": -90}[side]
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z")


def picture(b, at, w, h, kind, frame="Timber"):
    m = mark(b)
    b.use("Trim").board((w - 0.1, 0.06, h - 0.1), (0, -0.05, -h / 2 + 0.05), bevel=0).coat(0.95)
    for s in (-1, 1):
        b.use(frame).board((0.16, 0.16, h + 0.16), (s * w / 2, -0.08, -h / 2 - 0.08), bevel=0.04, row=1)
        b.board((w + 0.16, 0.16, 0.16), (0, -0.081, s * h / 2 - 0.08), bevel=0.04, row=0)
    y = -0.10
    b.use("Leaf").board((0.06, 0.03, 0.55 * h), (0, y, -0.4 * h), bevel=0).coat(0.6)
    for s, z in ((-1, -0.22 * h), (1, -0.08 * h)):
        b.cutout([(0, 0), (s * 0.12 * w, 0.02 * h), (s * 0.26 * w, 0.14 * h), (s * 0.10 * w, 0.11 * h)][:: s], 0.03, at=(0, y + 0.015, z), bevel=0).coat(0.7)
    if kind == "tulip":
        k = 0.2 * w
        b.use("Rose").cutout([(-0.6 * k, 0), (0.6 * k, 0), (k, 0.8 * k), (0.9 * k, 1.9 * k), (0.42 * k, 1.35 * k), (0, 2.0 * k), (-0.42 * k, 1.35 * k), (-0.9 * k, 1.9 * k), (-k, 0.8 * k)], 0.04, at=(0, y, 0.10 * h), bevel=0).coat(0.88)
    elif kind == "lavender":
        for i in range(7):
            s = (i % 2) * 2 - 1
            b.use("Lilac").p.sphere(r=0.07 * w, detail=1, at=(s * 0.055 * w * (i < 6), y, 0.02 * h + 0.055 * h * i), scale=(1, 0.4, 1.1), color="").smooth()
            b.tone(0.85)
    else:
        for i in range(8):
            g = math.tau * i / 8
            c, s, r = math.cos(g), math.sin(g), 0.27 * w
            b.use("Butter" if kind == "sun" else "Awning").cutout([(q * c - v * s, q * s + v * c) for q, v in ((0.05 * w, -0.03 * w), (0.6 * r, -0.09 * w), (r, 0), (0.6 * r, 0.09 * w), (0.05 * w, 0.03 * w))], 0.03, at=(0, y, 0.20 * h), bevel=0).coat(0.9)
        b.use("Timber" if kind == "sun" else "Butter").p.cylinder(r=0.09 * w, h=0.05, sides=12, at=(0, y - 0.01, 0.20 * h), rot=(90, 0, 0), color="")
        b.tone(0.8)
    place(b, m, at)


def wreath(b, at, r=0.95, colours=("Awning", "White", "Lilac")):
    m = mark(b)
    n = 14
    for i in range(n):
        a = math.tau * i / n
        b.foliage((r * math.cos(a), -0.16, r * math.sin(a)), (0.27, 0.2, 0.27), 5, 0.36, low=-0.9)
    for i in range(9):
        a = math.tau * (i + 0.3) / 9
        q = r + 0.08 * (-1) ** i
        pp.rose(b, (q * math.cos(a), -0.36, q * math.sin(a)), 0.19 + 0.05 * (i % 2), colours[i % len(colours)])
    b.use("Awning")
    for s in (-1, 1):
        b.p.sphere(r=0.26, detail=1, at=(s * 0.27, -0.42, -r), scale=(1.25, 0.5, 0.8), color="").smooth()
        b.tone(lambda co, n: 0.82 + 0.1 * n.z)
        b.cutout([(0, 0), (s * 0.35, -0.7), (s * 0.18, -0.66), (s * 0.08, -0.8)][:: -s], 0.05, at=(s * 0.04, -0.38, -r), bevel=0).coat(0.84)
    place(b, m, at)


def paper(b, at, x0, x1, z0, z1, skip=()):
    """Botanical wallpaper: small sprigs, set by turns, printed on the wall."""
    M, y = at, -0.022
    V = {c: ([], [], []) for c in ("Panel", "Awning", "Lilac", "Butter")}

    def poly(c, pts, t):
        v, f, u = V[c]
        f.append(tuple(range(len(v), len(v) + len(pts))))
        v += [M @ Vector((p[0], y, p[1])) for p in pts]
        u += [t] * len(pts)

    cols, rows = max(1, round((x1 - x0) / 1.25)), max(1, round((z1 - z0) / 1.15))
    for i in range(cols):
        for j in range(rows):
            x, z = x0 + (x1 - x0) * (i + 0.5) / cols, z0 + (z1 - z0) * (j + 0.28 + 0.44 * (i % 2)) / rows
            if any(a - 0.3 < x < c + 0.3 and e - 0.3 < z < g + 0.3 for a, c, e, g in skip):
                continue
            s = 1 if (i + j) % 2 else -1
            poly("Panel", [(x - 0.02, z - 0.34), (x + 0.02, z - 0.34), (x + 0.03 * s + 0.02, z), (x + 0.03 * s - 0.02, z)], 0.9)
            for q, h in ((1, -0.22), (-1, -0.12)):
                poly("Panel", [(x, z + h), (x + 0.10 * q, z + h - 0.01), (x + 0.21 * q, z + h + 0.11), (x + 0.07 * q, z + h + 0.09)], 0.92)
            r = 0.13
            poly(("Awning", "Lilac", "Awning")[(i + 2 * j) % 3], [(x + 0.03 * s + r * (1 if k % 2 else 0.55) * math.sin(math.pi * k / 5), z + 0.08 + r * (1 if k % 2 else 0.55) * math.cos(math.pi * k / 5)) for k in range(10)], 0.95)
    out = (M.to_3x3() @ Vector((0, -1, 0)))
    for c, (v, f, u) in V.items():
        if f:
            b.use(c).raw(v, f, u, out=tuple(out))


def rug(b, x, y, r, z=0.012, base="Panel"):
    """A round rug: scalloped border, a wreath of leaves and a daisy in the middle."""
    n = 60
    disc = lambda q, wav: [(x + (q + wav * abs(math.sin(math.pi * 10 * i / n))) * math.cos(math.tau * i / n), y + (q + wav * abs(math.sin(math.pi * 10 * i / n))) * math.sin(math.tau * i / n)) for i in range(n)]
    for ch, q, wav, t in (("White", r - 0.12, 0.16, 0.86), (base, r - 0.34, 0.12, 0.84), ("White", 0.70 * r, 0, 0.93), (base, 0.66 * r, 0, 0.90)):
        b.use(ch).raw([(p, s, z) for p, s in disc(q, wav)], [tuple(range(n))], [t] * n, out=(0, 0, 1))
        z += 0.012
    for i in range(16):
        a = math.tau * i / 16
        c, s = math.cos(a), math.sin(a)
        f = lambda u, v: (x + u * c - v * s, y + u * s + v * c, z)
        q = 0.50 * r
        b.use("Leaf").raw([f(q - 0.05 * r, 0), f(q, -0.045 * r), f(q + 0.10 * r, 0), f(q, 0.045 * r)], [(0, 1, 2, 3)], [0.75] * 4, out=(0, 0, 1))
    for i in range(10):
        a = math.tau * i / 10
        c, s = math.cos(a), math.sin(a)
        f = lambda u, v: (x + u * c - v * s, y + u * s + v * c, z + 0.004 * (i % 2))
        b.use("White").raw([f(0.05 * r, -0.03 * r), f(0.22 * r, -0.085 * r), f(0.34 * r, 0), f(0.22 * r, 0.085 * r), f(0.05 * r, 0.03 * r)], [(0, 1, 2, 3, 4)], [0.96] * 5, out=(0, 0, 1))
    b.use("Butter").raw([(x + 0.10 * r * math.cos(math.tau * i / 14), y + 0.10 * r * math.sin(math.tau * i / 14), z + 0.012) for i in range(14)], [tuple(range(14))], [0.9] * 14, out=(0, 0, 1))


def knob(b, x, y, z, k=1.0, ch="White"):
    """A little ceramic flower for a drawer handle, looking to -Y."""
    for i in range(5):
        a = math.tau * i / 5 + 0.3
        b.use(ch).p.sphere(r=0.085 * k, detail=0, at=(x + 0.09 * k * math.sin(a), y - 0.05 * k, z + 0.09 * k * math.cos(a)), scale=(1, 0.6, 1), color="").smooth()
        b.tone(0.93)
    b.use("Butter").p.sphere(r=0.06 * k, detail=0, at=(x, y - 0.11 * k, z), color="").smooth()
    b.tone(0.9)


def register(b, at):
    """An old cash register in cream and rose with a dial, keys and a drawer."""
    x, y, z = at
    b.use("Timber").board((1.75, 1.35, 0.16), (x, y, z), bevel=0.05, row=1)
    b.use("Rose").board((1.6, 1.2, 0.40), (x, y, z + 0.14), bevel=0.07).coat(0.86)
    b.use("White").board((1.2, 0.06, 0.24), (x, y - 0.61, z + 0.22), bevel=0.02).coat(0.93)
    knob(b, x, y - 0.64, z + 0.34, 0.8, "Honey")
    b.use("Rose").cutout([(-0.55, 0), (0.55, 0), (0.55, 0.62), (0.15, 1.12), (-0.55, 1.12)], 1.44, rot=(0, 0, 90), at=(x, y, z + 0.52), bevel=0.08).coat(0.88)
    s = Vector((0, -0.40, -0.50)).normalized()  # down the slanted face, which looks to -Y
    up = Vector((0, -0.50, 0.40)).normalized()
    top = Vector((x, y - 0.15, z + 1.64))
    for j in range(3):
        for i in range(4):
            c = top + s * (0.14 + 0.18 * j) + up * 0.03 + Vector((-0.42 + 0.28 * i, 0, 0))
            b.use(("White", "Butter", "White")[j]).p.sphere(r=0.085, detail=1, at=tuple(c), scale=(1, 1, 0.8), color="").smooth()
            b.tone(0.93)
    b.use("White").cutout([(0.5 * math.cos(math.pi * i / 10), 0.36 * math.sin(math.pi * i / 10)) for i in range(11)] + [(-0.5, -0.16), (0.5, -0.16)], 0.3, at=(x, y + 0.32, z + 1.80), bevel=0.05).coat(0.92)
    b.use("Metal").board((0.05, 0.03, 0.26), (x + 0.06, y + 0.15, z + 1.72), bevel=0).coat(0.5)
    b.use("Honey").beam([((x + 0.78, y + 0.1, z + 0.85), 0.07, 0.07), ((x + 1.0, y + 0.1, z + 0.9), 0.07, 0.07), ((x + 1.05, y - 0.05, z + 1.35), 0.07, 0.07)], (0, 1, 0), (1, 0, 0), bevel=0.02).coat(0.9)
    b.p.sphere(r=0.11, detail=1, at=(x + 1.05, y - 0.06, z + 1.42), color="").smooth()
    b.tone(0.92)


def counter(look):
    b = arch.Build("Counter", pp.pick(look, "Accent Panel Timber White Trim Honey Butter Rose Metal Awning Lilac Clay Soil Leaf LeafDark Curtain"), seed=14)
    x, y, w, d, h = COUNTER
    hx, hy, r = w / 2 - 0.3, d / 2 - 0.25, 1.05
    ring = lambda g, z, k=5: [(p, q + y, z) for p, q in sugar.oval(hx + g, hy + g, r + g, k, 12, 2)]
    away = lambda m: (m.x if abs(m.x) > hx - r else 0.03 * m.x, (m.y - y), 0)
    n = len(ring(0, 0))
    base, body = ring(0.06, 0), ring(0, 0)
    sugar.rings(b, "Accent", [ring(0.10, 0.0), ring(0.10, 0.34), ring(0.0, 0.42)], [0.5, 0.74, 0.84], away)
    # upright boards, one a step of the ring, each with a light edge
    for i in range(n):
        p, q = Vector(body[i]), Vector(body[(i + 1) % n])
        e = (q - p) * 0.045
        o = Vector(away((p + q) / 2)).normalized()
        V = [p + e, q - e, q - e, p + e, p, q, q, p]
        zs = [0.42, 0.42, h - 0.34, h - 0.34] * 2
        V = [Vector((v.x, v.y, z)) - (o * 0.05 if k > 3 else o * 0) for k, (v, z) in enumerate(zip(V, zs))]
        t = 0.80 + 0.03 * (i % 3)
        b.use("Panel").raw(V, [(0, 1, 2, 3), (0, 3, 7, 4), (1, 5, 6, 2)], [t - 0.12, t - 0.12, t + 0.05, t + 0.05, 0.4, 0.4, 0.5, 0.5], out=tuple(o))
    edge = ring(0.10, h - 0.34, 4)
    edge = [(p, q, h - 0.33) for p, q in ((a, c + y) for a, c in sugar.oval(hx + 0.1, hy + 0.1, r + 0.1, 3, 9, 2))]
    market.tongues(b, [*edge, edge[0]], 0.42, ("White", "Awning"), away)
    top = [ring(0.05, h - 0.34), ring(0.30, h - 0.28), ring(0.34, h - 0.14), ring(0.26, h - 0.02), ring(0.16, h)]
    b.use("Timber")
    sugar.rings(b, "Timber", top, [0.5, 0.66, 0.78, 0.92, 0.88], lambda m: (*away(m)[:2], 0.6 if m.z > h - 0.1 else -0.1))
    x0, x1 = -hx - 0.1, hx + 0.1
    pts = top[-1]
    b.raw([(p, q, z) for p, q, z in pts], [tuple(range(n))], [(p - x0) / (x1 - x0) for p, _, _ in pts], [0.1 + 0.8 * (q - y + hy) / (2 * hy) for _, q, _ in pts], out=(0, 0, 1), tile="wood")
    under = top[0]
    b.raw(under, [tuple(range(n))], [0.3] * n, out=(0, 0, -1))
    f = y - hy
    for i in (-1, 0, 1):  # three painted drawers to the customers
        for j, zz in enumerate((0.75, 1.62)):
            b.use("White").board((1.45, 0.10, 0.70), (1.6 * i, f - 0.03, zz), bevel=0.05).coat(0.90)
            b.use("Accent").board((1.25, 0.06, 0.50), (1.6 * i, f - 0.09, zz + 0.10), bevel=0.03).coat(0.86)
            knob(b, 1.6 * i, f - 0.12, zz + 0.35)
    register(b, (1.75, y + 0.15, h))
    for i, c in enumerate(("Lilac", "White", "Rose", "Butter")):  # seed catalogs, the top one with a picture
        b.use(c).board((0.95, 0.72, 0.09), (-0.35 + 0.05 * (i % 2), y - 0.45 + 0.04 * (i % 3), h + 0.09 * i), bevel=0.02).coat(0.86)
        b.use("Trim").board((0.90, 0.66, 0.05), (-0.33 + 0.05 * (i % 2), y - 0.47 + 0.04 * (i % 3), h + 0.09 * i + 0.02), bevel=0).coat(0.96)
    b.use("Rose").flower((-0.33, y - 0.45, h + 0.34), 0.2, "Rose", "White", stem=0.03)
    # a jug of garden flowers
    b.use("White").turned([(0.30, 0, 0.7), (0.44, 0.10, 0.85), (0.50, 0.42, 0.92), (0.34, 0.78, 0.94), (0.40, 0.98, 0.98), (0.34, 0.96, 0.8), (0.28, 0.80, 0.5), (0, 0.80, 0.4)], (-2.35, y - 0.1, h), sides=16)
    plant(b, (-2.35, y - 0.1, h + 0.86), 0.52, "daisy", 5)
    plant(b, (-2.35, y - 0.1, h + 0.80), 0.36, "lavender", 6)
    b.use("Honey").turned([(0.24, 0, 0.6), (0.24, 0.05, 0.85), (0.19, 0.16, 0.95), (0.06, 0.24, 0.95), (0, 0.31, 0.98)], (0.55, y - 0.75, h), sides=12)
    kx, ky, kz = KEEPER
    b.use("Timber").board((2.6, 1.5, 0.22), (kx, ky, kz - 0.22), bevel=0.07, row=0)
    for sx in (-1, 1):
        b.board((0.24, 1.3, kz - 0.22), (kx + sx * 1.0, ky, 0), bevel=0.04, row=1)
    return b.finish()


def seed_cabinet(b, x, y, w=6.6, h=6.0):
    """A tall cabinet of little drawers against the back wall, a scalloped crown and a shelf on top."""
    d = 0.95
    f = y - d
    b.use("Accent").board((w, d, h - 0.3), (x, y - d / 2, 0.15), bevel=0.05).coat(0.80)
    b.use("Timber").board((w + 0.3, d + 0.2, 0.24), (x, y - d / 2 - 0.05, 0), bevel=0.06, row=1)
    b.board((w + 0.5, d + 0.3, 0.22), (x, y - d / 2 - 0.08, h - 0.2), bevel=0.07, row=2)
    cols, rows = 7, 6
    cw, rh = (w - 0.3) / cols, (h - 0.75) / rows
    colours = ("White", "White", "Panel", "White", "Curtain")
    for i in range(cols):
        for j in range(rows):
            cx, z = x - w / 2 + 0.15 + cw * (i + 0.5), 0.38 + rh * j
            b.use(colours[(i * 3 + j * 2) % 5]).board((cw - 0.08, 0.10, rh - 0.08), (cx, f - 0.03, z), bevel=0.03).coat(0.90)
            b.use("Butter" if (i + j) % 3 else "Rose").p.sphere(r=0.075, detail=1, at=(cx, f - 0.12, z + 0.30 * rh), color="").smooth()
            b.tone(0.93)
            b.use("Trim").board((0.42, 0.03, 0.18), (cx, f - 0.09, z + 0.56 * rh), bevel=0).coat(0.97)
    edge = [(x - w / 2 - 0.15 + (w + 0.3) * i / 11, f - 0.14, h - 0.2) for i in range(12)]
    market.tongues(b, edge, 0.30, ("White", "Awning"), lambda m: (0, -1, 0))


def shelf(b, at, w, things=True, seed=1):
    """A wall shelf with little vases; its board's top is at the place given."""
    m = mark(b)
    b.use("Timber").board((w, 0.85, 0.18), (0, -0.44, -0.18), bevel=0.05, row=1)
    for q in (-w / 2 + 0.5, w / 2 - 0.5):
        b.cutout([(0, 0), (0.62, 0.62), (0.62, 0.74), (0, 0.74)], 0.18, rot=(0, 0, -90), at=(q, -0.01, -0.92), bevel=0.03)
    rng = random.Random(seed)
    n = max(2, round(w / 0.95))
    for i in range(n if things else 0):
        x = -w / 2 + w * (i + 0.5) / n
        c, k = ("White", "Rose", "Lilac", "Panel", "Butter")[(i * 2 + seed) % 5], rng.uniform(0.85, 1.2)
        prof = (((0.16, 0, 0.7), (0.26, 0.14, 0.85), (0.25, 0.34, 0.92), (0.11, 0.52, 0.94), (0.15, 0.64, 0.98), (0.10, 0.62, 0.5), (0, 0.55, 0.4)), ((0.20, 0, 0.7), (0.22, 0.30, 0.88), (0.17, 0.42, 0.9), (0.21, 0.50, 0.98), (0.15, 0.48, 0.5), (0, 0.42, 0.4)))[(i + seed) % 2]
        b.use(c).turned([(p * k, z * k, t) for p, z, t in prof], (x, -0.45, 0), sides=12)
        if i % 2 == seed % 2:
            for j in range(3):
                a = 2.1 * j + i
                b.flower((x + 0.05 * math.cos(a), -0.45 + 0.05 * math.sin(a), 0.5 * k), 0.17, ("Awning", "White", "Lilac")[(i + j) % 3], "Butter", lean=(0.4 * math.cos(a), 0.3 * math.sin(a)), stem=0.42 + 0.1 * j)
    place(b, m, at)


def display_table(b, x, y, r=1.7, h=2.5):
    """A round table with a flower's outline for the season's little things."""
    n = 48
    rim = lambda g, z: [(x + (r + g) * (1 + 0.07 * math.cos(8 * math.tau * i / n)) * math.cos(math.tau * i / n), y + (r + g) * (1 + 0.07 * math.cos(8 * math.tau * i / n)) * math.sin(math.tau * i / n), z) for i in range(n)]
    loops = [rim(-0.1, h - 0.24), rim(0.0, h - 0.16), rim(0.0, h - 0.05), rim(-0.08, h)]
    sugar.rings(b, "Timber", loops, [0.45, 0.7, 0.85, 0.92], lambda m: (m.x - x, m.y - y, 0.1))
    b.use("Timber").raw(loops[-1], [tuple(range(n))], [0.5 + 0.4 * (p[0] - x) / r for p in loops[-1]], [0.5 + 0.4 * (p[1] - y) / r for p in loops[-1]], out=(0, 0, 1), tile="wood")
    b.raw(loops[0], [tuple(range(n))], [0.3] * n, out=(0, 0, -1))
    b.turned([(1.0, 0, 0.6), (1.02, 0.12, 0.85), (0.80, 0.24, 0.9), (0.30, 0.42, 0.75), (0.24, 0.9, 0.8), (0.36, 1.25, 0.9), (0.22, 1.7, 0.82), (0.34, 2.1, 0.8), (0.75, h - 0.22, 0.6)], (x, y, 0), sides=16)
    return h


def boutique(look):
    b = arch.Build("Boutique", pp.pick(look, "Timber Accent Panel Trim White Awning Rose Lilac Butter Curtain Clay Soil Leaf LeafDark Straw Metal Honey Sky"), seed=15)
    back, left, right = (lambda x, z: on_wall(b, x, IY, z, "back")), (lambda y, z: on_wall(b, -IX, y, z, "left")), (lambda y, z: on_wall(b, IX, y, z, "right"))
    paper(b, back(0, 0), -11.6, 11.6, 3.5, 10.3, [(-3.5, 3.5, 3.0, 6.3)])
    paper(b, left(0, 0), -10.6, 10.6, 3.5, 10.3, [(-4.6, 4.6, 3.0, 9.2)])  # its x runs along the wall
    seed_cabinet(b, 0, IY)
    wreath(b, back(0, 8.3), 1.05)
    for x, s in ((-8.3, 1), (8.5, 2)):
        shelf(b, back(x, 7.3 if s == 1 else 8.0), 4.6, True, s)
    for i, (y, z, w, h, kind) in enumerate(((-9.4, 7.1, 1.5, 2.0, "tulip"), (-7.4, 7.5, 1.7, 2.4, "daisy"), (-5.4, 7.1, 1.5, 2.0, "lavender"))):
        picture(b, left(y, z), w, h, kind, "Timber" if i % 2 == 0 else "White")
    picture(b, left(7.4, 7.7), 1.9, 2.4, "lavender", "White")
    picture(b, left(9.6, 7.3), 1.4, 1.8, "sun")
    picture(b, right(-9.3, 7.5), 1.7, 2.2, "sun", "White")
    picture(b, right(-7.1, 7.2), 1.5, 1.9, "tulip")
    wreath(b, right(8.0, 7.6), 0.85, ("Butter", "White", "Rose"))
    rug(b, 0, -7.6, 2.9)
    rug(b, -8.6, -7.4, 2.9, base="Curtain")
    rug(b, 8.6, -6.5, 3.0)
    # the season's table on the way in
    x, y = -2.2, -1.0
    h = display_table(b, x, y)
    market.basket(b, (x - 0.75, y + 0.35, h), 0.55, 0.5)
    for i in range(7):  # dried lavender and balls of twine in it
        a = i * 0.9
        b.use(("Lilac", "Awning", "Butter")[i % 3]).p.sphere(r=0.2, detail=1, at=(x - 0.75 + 0.27 * math.cos(a) * (i > 0), y + 0.35 + 0.27 * math.sin(a) * (i > 0), h + 0.52), color="").smooth()
        b.tone(lambda co, n: 0.76 + 0.18 * n.z)
    b.use("White").board((0.62, 0.55, 0.62), (x + 0.75, y + 0.55, h), bevel=0.03).coat(0.9)  # a bird house
    b.use("Rose").cutout([(-0.5, 0), (0.5, 0), (0, 0.45)], 0.72, at=(x + 0.75, y + 0.55, h + 0.6), bevel=0.04).coat(0.85)
    b.use("Metal").p.cylinder(r=0.11, h=0.03, sides=10, at=(x + 0.75, y + 0.28, h + 0.36), rot=(90, 0, 0), color="")
    b.tone(0.3)
    for i, c in enumerate(("Rose", "Lilac", "Butter")):  # candles
        b.use(c).p.cylinder(r=0.13, h=0.42 + 0.14 * i, sides=12, at=(x + 0.15 + 0.36 * i, y - 0.95 + 0.12 * (i % 2), h), color="").bevel(0.03)
        b.tone(0.9)
    # beside the door: a bucket of cut flowers and a tulip lamp
    b.use("Straw").turned([(0.55, 0, 0.6), (0.62, 0.05, 0.8), (0.76, 1.25, 0.88), (0.82, 1.32, 0.97), (0.70, 1.30, 0.6), (0, 1.15, 0.4)], (5.45, -10.1, 0), sides=16)
    plant(b, (5.45, -10.1, 1.2), 0.85, "daisy", 9)
    plant(b, (5.45, -10.1, 1.2), 0.62, "lavender", 10)
    lx, ly = -6.6, -10.2
    b.use("Accent").turned([(0.75, 0, 0.6), (0.78, 0.08, 0.85), (0.5, 0.2, 0.9), (0.12, 0.34, 0.8)], (lx, ly, 0), sides=16)
    b.use("Leaf").p.cylinder(r=0.085, h=4.6, sides=8, at=(lx, ly, 0.25), color="")
    b.tone(0.75)
    for a in (0.4, 2.3, 4.4):
        pp.leaf(b, (lx, ly, 0.3), a, 0.55, 0.24, 2.3 + 0.2 * a, 1.0)
    pp.tulip(b, (lx, ly, 4.75), 0.85, 1.55, "Curtain", (lx, ly, 4.6))
    # the name on a board that hangs from the first beam, to whoever comes in
    b.use("Timber")
    for s in (-1, 1):
        b.use("Metal").board((0.05, 0.05, 1.0), (s * 1.9, -5.6, H - 1.0), bevel=0).coat(0.6)
    b.use("Trim").cutout(pp.cc.rounded(5.4, 1.35, 0.6), 0.20, at=(0, -5.6, 9.4), bevel=0.05).coat(0.92)
    b.use("Accent").cutout(pp.cc.rounded(5.0, 0.98, 0.45), 0.10, at=(0, -5.74, 9.4), bevel=0.03).coat(0.84)
    b.cutout(pp.cc.rounded(5.0, 0.98, 0.45), 0.10, at=(0, -5.46, 9.4), bevel=0.03).coat(0.84)
    # window sills with ceramics; ivy round the arch
    a, z0, z1 = ARCH
    pts = [(IX - 0.25, -a - 0.55, 0.9 + 1.0 * i) for i in range(6)] + [(IX - 0.25, -(a + 0.55) * math.cos(math.pi * i / 12), z0 + (z1 - z0 + 0.5) * math.sin(math.pi * i / 12)) for i in range(1, 8)]
    vine(b, pts, 0.36, 0.26, ("White", "Awning"), seed=40)
    pp.pot(b, (IX - 0.75, -a - 0.65, 0), 0.5, 0.75)
    return b.finish(budget=60000)


def furnish():
    KIT.clear()
    FURNISH.clear()
    # flower armchair by the window
    show("Armchair", -9.7, -8.5, 0.05, 140, "honey", "dustyPink")
    show("RibbonSideTable", -10.6, -4.9, 0, 90, "cream", "dustyPink")
    show("FlowerVase", -10.6, -4.9, 2.68, 90)
    # reading nook in lavender
    show("CloudNineRug", -8.4, 6.6, 0, 0)
    show("Bookcase", -10.3, 10.3, 0, 0, "birch", "lavender")
    show("Bookcase", -7.2, 10.3, 0, 0, "birch", "lavender")
    show("Armchair", -10.0, 6.3, 0.18, 70, "birch", "lavender")
    show("SideTable", -7.0, 7.9, 0.18, 0, "birch", "cream")
    show("BookStack", -7.0, 7.9, 2.48, 20)
    # couch and coffee table
    show("PicnicCouch", 9.0, -9.5, 0, 180, "honey", "dustyPink")
    show("ScallopedTeaTable", 8.9, -6.1, 0, 0, "honey", "sage")
    show("TeaSet", 8.9, -6.1, 2.73, 0, "honey", "dustyPink")
    # cabinet beside the arch
    show("DisplayCabinet", 8.4, 9.5, 0, 0, "honey", "sage")
    put("PotTulip", 6.6, 9.6, 4.81, 0, 0.8)
    put("PotHydrangea", 7.16, 9.5, 1.61, 0, 0.8)
    put("PotDaisy", 9.64, 9.5, 1.61, 30, 0.95)
    put("PotFern", 8.5, 9.6, 4.81, 40, 0.75)
    put("PotLavender", 10.3, 9.6, 4.81, 0, 0.85)
    put("Trailing", -9.9, 10.35, 4.94)
    put("Trailing", -2.6, 10.6, 6.02)
    put("Trailing", 2.7, 10.6, 6.02, 0, 0.9)
    for y in (-2.4, 2.4):
        put("PotDaisy" if y < 0 else "PotLavender", -IX + 0.42, y, 3.42, 90, 0.62)
    for x, y in pp.HANG:
        put("BlossomLamp", x, y, H - 0.08)
    for i, (x, y) in enumerate(((-4.6, -5.6), (4.6, -5.6), (-11.0, 5.0), (-4.4, 5.0), (4.4, 5.0), (11.0, 5.0))):
        put("Dried", x, y, H - 0.08, 50 * i, 0.95 + 0.05 * (i % 3))
    # ---- the conservatory
    for i in range(4):
        a = math.radians(45 + 90 * i)
        show("BlossomChair", CX + 3.25 * math.cos(a), CY + 3.25 * math.sin(a), 0.04, math.degrees(math.atan2(-math.cos(a), math.sin(a))), "whitewash", ("dustyPink", "lavender", "butter", "sage")[i])
    show("FlowerBicycle", 28.9, -12.4, 0, 0)
    show("GardenLantern", 14.9, 6.2, 0.04, 0, "whitewash", "sage")
    show("WickerHamper", 30.4, 3.9, 0.04, -90, "honey", "dustyPink")
    for x, y, k in ((15.0, -8.3, 1.0), (15.0, 8.4, 1.0), (30.4, -8.2, 1.05)):
        put("Citrus", x, y, 0.04, 30 * x, k)
    kinds = ("PotTulip", "PotHydrangea", "PotDaisy", "PotFern", "PotLavender", "PotHydrangea", "PotDaisy")
    for i, g in enumerate(kinds):  # on the long bench behind, on two levels
        put(g, 17.6 + 1.42 * i, 8.0 if i % 2 else 8.1, 2.62, 40 * i, 0.95 + 0.1 * (i % 2))
    for i, g in enumerate(("PotFern", "PotDaisy", "PotTulip", "PotLavender", "PotFern", "PotTulip")):
        put(g, 18.0 + 1.6 * i, 9.0, 3.72, 70 * i, 0.8)
    for x, y, g, k in ((18.0, -8.9, "PotHydrangea", 1.2), (18.4, -7.5, "PotTulip", 1.0), (27.4, -9.0, "PotHydrangea", 1.15), (28.3, -8.0, "PotLavender", 1.2), (28.0, 8.9, "PotFern", 1.0)):
        put(g, x, y, 0.04, 33 * x, k)
    for x in (FX[1], FX[4]):  # baskets on the collar beams, away from heads
        for y in (-3.9, 3.9):
            put("Hanging", x, y, 10.75, 25 * x + y, 1.05)
    for x in (FX[0] + 0.4, FX[5] - 0.6):
        put("Lantern", x, 0.0, 10.75 if x > 20 else 12.6, 0, 1.0)
    put("Dried", 31.2, 6.4, 6.6, 0, 0.8)


# ---- the conservatory

def arch_curve(a, z0, z1, n=16):
    return [(-a, z0)] + [(-a * math.cos(math.pi * i / n), z0 + (z1 - z0) * math.sin(math.pi * i / n)) for i in range(1, n)] + [(a, z0)]


def archway(b):
    """Fills the corners of the wall's square opening and trims the curve on both sides. The wall runs along y."""
    a, z0, z1 = ARCH
    pts = arch_curve(a, z0, z1)
    edge, w = a + 0.50, 0.56  # half width of the casing, and the ring's own width
    top = z1 + 0.62
    for x, o in ((IX - 0.10, -1), (W / 2 + 0.32, 1)):  # a square casing over the corners
        b.use("Trim")
        for (p0, q0), (p1, q1) in zip(pts, pts[1:]):
            b.raw([(x, p0, q0), (x, p1, q1), (x, p1, top), (x, p0, top)], [(0, 1, 2, 3)], [0.9] * 4, [0.5] * 4, out=(o, 0, 0))
        for s in (-1, 1):
            b.raw([(x, s * a, z0), (x, s * edge, z0), (x, s * edge, top), (x, s * a, top)], [(0, 1, 2, 3)], [0.9] * 4, [0.5] * 4, out=(o, 0, 0))
            b.raw([(x, s * edge, z0), (x - o * 0.45, s * edge, z0), (x - o * 0.45, s * edge, top), (x, s * edge, top)], [(0, 1, 2, 3)], [0.8] * 4, out=(0, s, 0))
        b.board((0.45, 2 * edge + 0.3, 0.26), (x - o * 0.12, 0, top - 0.05), bevel=0.05).coat(0.95)
    full = [(-a, 0.0)] + pts + [(a, 0.0)]
    for (p0, q0), (p1, q1) in zip(full, full[1:]):  # the lining
        c = Vector((0, (p0 + p1) / 2, (q0 + q1) / 2 - 3.4))
        b.use("Trim").raw([(IX - 0.1, p0, q0), (W / 2 + 0.33, p0, q0), (W / 2 + 0.33, p1, q1), (IX - 0.1, p1, q1)], [(0, 1, 2, 3)], [0.80, 0.92, 0.92, 0.80], [0.5] * 4, out=(0, -c.y, -c.z))
    wide = [(p * (a + w) / a, q if q <= z0 else z0 + (q - z0) * (z1 - z0 + w) / (z1 - z0)) for p, q in full]
    for x, o in ((IX - 0.10, -1), (W / 2 + 0.32, 1)):  # the raised ring on both sides
        f = x + o * 0.16
        for k in range(len(full) - 1):
            i0, i1, o0, o1 = full[k], full[k + 1], wide[k], wide[k + 1]
            b.raw([(f, *i0), (f, *i1), (f, *o1), (f, *o0)], [(0, 1, 2, 3)], [0.95] * 4, [0.5] * 4, out=(o, 0, 0))
            m = Vector((0, (o0[0] + o1[0]) / 2, (o0[1] + o1[1]) / 2 - 3.4))
            b.raw([(x, *o0), (x, *o1), (f, *o1), (f, *o0)], [(0, 1, 2, 3)], [0.76, 0.76, 0.9, 0.9], [0.5] * 4, out=tuple(m))
            b.raw([(x, *i0), (x, *i1), (f, *i1), (f, *i0)], [(0, 1, 2, 3)], [0.85, 0.85, 0.94, 0.94], [0.5] * 4, out=tuple(-m))
        for s in (-1, 1):  # a foot to each side
            b.board((0.62, 0.98, 1.05), (x + o * 0.02, s * (a + 0.45), 0), bevel=0.06).coat(0.94)
    b.use("Accent").turned([(0.5, 0, 0.7), (0.5, 0.1, 0.9), (0.36, 0.2, 0.95), (0, 0.24, 0.98)], (IX - 0.24, 0, z1 + 0.24), sides=16, rot=(0, -90, 0))


def conservatory(look):
    b = arch.Build("Conservatory", pp.pick(look, "Trim Accent Stone Wall Inner Timber Honey"), seed=31)
    GREEN.clear()
    TILTED.clear()
    WEDGE.clear()
    rng = random.Random(12)
    archway(b)
    # foundation: two rows of blocks and a painted sill; open at the garden door
    runs = [((XE, -GY), (XE, GY)), ((X0, GY), (XE, GY)), ((X0, -GY), (DOOR[0], -GY)), ((DOOR[1], -GY), (XE, -GY))]
    for a, c in runs:
        turned = a[0] == c[0]
        L = (c[1] - a[1]) if turned else (c[0] - a[0])
        for row in range(2):
            n = max(2, round(L / 1.9))
            cuts = [0] + [(i + 0.5 * (row % 2)) / n for i in range(1, n)] + [1]
            for p, q in zip(cuts, cuts[1:]):
                m, w = (p + q) / 2 * L, (q - p) * L - 0.05
                at = (XE, a[1] + m, row * 0.86) if turned else (a[0] + m, a[1], row * 0.86)
                b.use("Stone").p.box((0.66, w, 0.83) if turned else (w, 0.66, 0.83), at, color="").bevel(0.1)
                t = rng.uniform(0.62, 0.76)
                b.tone(lambda co, n, t=t: t + 0.2 * max(0, n.z))
        at = (XE, 0, SILL - 0.16) if turned else ((a[0] + c[0]) / 2, a[1], SILL - 0.16)
        b.use("Trim").board((0.92, L + 0.9, 0.24) if turned else (L + 0.1, 0.92, 0.24), at, bevel=0.06).coat()
    # frames: posts, rafters, collar beams with little braces
    for i, x in enumerate(FX):
        k = 0.42 if i in (0, N) else 0.30
        for s in (-1, 1):
            foot = 0 if s < 0 and i in (1, 3) else SILL if not (s < 0 and i == 2) else 99
            if foot < 99:
                b.use("Trim").board((k, k, EV - foot), (x, s * GY, foot), bevel=0.05).coat()
            b.beam([((x, s * (GY + 0.55), zr(GY + 0.55) + 0.08), k * 0.85, 0.30), ((x, s * 0.05, zr(0.05) + 0.08), k * 0.85, 0.30)], (1, 0, 0), (0, 0, 1), bevel=0.04).coat(0.93)
        yc = (RI - 10.8) / slope
        b.board((0.26, 2 * yc + 0.3, 0.28), (x, 0, 10.72), bevel=0.05).coat(0.92)
        b.board((0.22, 0.22, RI - 11.0), (x, 0, 10.95), bevel=0).coat(0.9)
    for s in (-1, 1):
        b.use("Trim").board((XE - XV + 0.5, 0.40, 0.38), ((XV + XE) / 2, s * GY, EV - 0.36), bevel=0.06).coat()
        b.use("Accent").board((XE - XV + 0.6, 0.26, 0.24), ((XV + XE) / 2, s * (GY + 0.52), zr(GY + 0.52) - 0.12), bevel=0.05).coat(0.86)  # gutter
        b.use("Trim").board((XE - XV, 0.16, 0.16), ((XV + XE) / 2, s * GY / 2, zr(GY / 2) - 0.04), bevel=0).coat(0.9)
        for i in range(N):
            x = (FX[i] + FX[i + 1]) / 2
            L = math.hypot(GY + 0.5, slope * (GY + 0.5)) - 0.1
            y = s * (GY + 0.5) / 2
            TILTED.append((x, y, zr(y) + 0.10, BAY - 0.18, L, 0.05, -s * math.degrees(math.atan(slope))))
            if s < 0 and i in (1, 2):
                continue
            GREEN.append((x, s * GY, (SILL + EV) / 2 + 0.02, BAY - 0.2, 0.05, EV - SILL - 0.1, 0))
            b.board((0.13, 0.13, EV - SILL - 0.2), (x, s * GY, SILL), bevel=0).coat(0.9)
            b.board((BAY, 0.14, 0.14), (x, s * GY, 5.6), bevel=0).coat(0.9)
    b.use("Trim").board((XE - XV + 0.9, 0.42, 0.42), ((XV + XE) / 2, 0, RI - 0.05), bevel=0.08).coat()
    for i in range(12):  # a crest of little petals along the ridge
        x = XV + 0.7 + (XE - XV - 1.4) * i / 11
        b.use("Trim").cutout([(-0.42, 0), (0.42, 0), (0.45, 0.25), (0.22, 0.55), (0, 0.68), (-0.22, 0.55), (-0.45, 0.25)], 0.12, at=(x, 0, RI + 0.36), bevel=0.03).coat(0.95)
    for x in (XV, XE):
        b.use("Honey").turned([(0.26, 0, 0.7), (0.30, 0.12, 0.9), (0.14, 0.3, 0.85), (0.24, 0.55, 0.95), (0.20, 0.78, 0.97), (0, 1.1, 1.0)], (x, 0, RI + 0.34), sides=12)
    # the far gable: a rising sun of bars over the beam, windows below
    b.use("Trim").board((0.42, 2 * GY, 0.40), (XE, 0, EV - 0.38), bevel=0.06).coat()
    for i in range(1, 6):
        y = -GY + GY * i / 3
        b.board((0.24, 0.24, EV - SILL - 0.3), (XE, y, SILL), bevel=0).coat(0.92)
    for i in range(6):
        GREEN.append((XE, -GY + GY * (i + 0.5) / 3, (SILL + EV) / 2 + 0.02, GY / 3 - 0.15, 0.05, EV - SILL - 0.1, 90))
    b.board((0.14, 2 * GY, 0.14), (XE, 0, 5.6), bevel=0).coat(0.9)
    for r in (2.1, 4.9):
        b.beam([((XE, r * math.cos(math.pi * i / 16), EV + r * math.sin(math.pi * i / 16)), 0.22, 0.24) for i in range(17)], (1, 0, 0), (0, 0.6, 0.8), bevel=0).coat(0.94)
    for i in range(1, 8):
        a = math.pi * i / 8
        end = 4.9 if i in (2, 3, 5, 6) else 6.0
        if i == 4:
            end = RI - EV - 0.1
        b.beam([((XE, 2.1 * math.cos(a), EV + 2.1 * math.sin(a)), 0.16, 0.16), ((XE, end * math.cos(a), EV + end * math.sin(a)), 0.16, 0.16)], (1, 0, 0), (0, math.sin(a), -math.cos(a)) if i != 4 else (0, 1, 0), bevel=0).coat(0.92)
    for s in (-1, 1):
        WEDGE.append((XE, s, 0.05))
        WEDGE.append((XV, s, 0.05))
        b.use("Trim").beam([((XE + 0.12, s * (GY + 0.6), zr(GY + 0.6) - 0.05), 0.16, 0.5), ((XE + 0.12, 0, RI - 0.05), 0.16, 0.5)], (1, 0, 0), (0, 0, 1), bevel=0.05).coat(0.95)
    # against the house: glass under the eaves, a beam that carries the first frame, and its corners
    zb = 9.42
    b.use("Trim").board((0.44, 2 * GY + 0.3, 0.42), (XV, 0, zb - 0.42), bevel=0.06).coat()
    b.board((0.26, 0.26, RI - zb), (XV, 0, zb), bevel=0).coat(0.9)
    for s in (-1, 1):
        y = s * GY
        yb = (RI - zb) / slope
        b.use("Accent").raw([(XV + 0.16, y, EV), (XV + 0.16, y, zb), (XV + 0.16, s * yb, zb)], [(0, 1, 2)], [0.8] * 3, out=(1, 0, 0))
        b.raw([(XV - 0.10, y, EV - 0.1), (XV - 0.10, y, zb - 0.1), (XV - 0.10, s * yb, zb - 0.1)], [(0, 1, 2)], [0.7] * 3, out=(-1, 0, 0))
        b.use("Trim").board((0.42, 0.42, zb - SILL), (XV, y, SILL), bevel=0.05).coat()
        b.board((0.36, 0.36, zb - SILL + 0.2), (X0 - 0.05, y, SILL), bevel=0.05).coat()
        b.board((XV - X0, 0.36, 0.34), ((XV + X0) / 2, y, zb - 0.34), bevel=0.05).coat()
        b.board((XV - X0, 0.14, 0.14), ((XV + X0) / 2, y, 5.6), bevel=0).coat(0.9)
        GREEN.append(((XV + X0) / 2, y, (SILL + zb) / 2, XV - X0 - 0.3, 0.05, zb - SILL - 0.3, 0))
    b.use("Trim").board((0.5, 2 * GY + 0.2, 0.36), (X0 + 0.1, 0, zb + 0.55), bevel=0.05).coat(0.9)
    # the garden door: frame, two open leaves with panes
    xa, xb = DOOR
    b.use("Trim").board((xb - xa, 0.46, 0.5), ((xa + xb) / 2, -GY, EV - 0.5), bevel=0.07).coat()
    for s, x in ((1, xa + 0.32), (-1, xb - 0.32)):
        L, y0 = 2.55, -GY - 0.25
        ym = y0 - L / 2
        for y in (y0 - 0.12, y0 - L + 0.12):
            b.use("Trim").board((0.16, 0.24, 6.5), (x, y, 0.12), bevel=0.04).coat()
        for z in (0.12, 2.2, 6.36):
            b.board((0.16, L, 0.26), (x, ym, z), bevel=0.04).coat()
        b.board((0.12, 0.12, 4.0), (x, ym, 2.4), bevel=0).coat(0.9)
        b.use("Accent").board((0.09, L - 0.4, 1.9), (x, ym, 0.35), bevel=0).coat(0.86)
        b.use("Honey").p.sphere(r=0.13, detail=1, at=(x - s * 0.0 + s * 0.16, y0 - L + 0.16, 3.0), color="").smooth()
        b.tone(0.9)
        GREEN.append((x, ym, 4.4, L - 0.4, 0.05, 3.9, 90))
    b.use("Stone").board((xb - xa - 0.5, 1.5, 0.16), ((xa + xb) / 2, -GY - 0.35, -0.08), bevel=0.05).coat(0.8)
    return b.finish(budget=60000)


def green_floor(look):
    """Old tiles, terracotta and cream by turns, moss in some joints; an oak sill under the arch."""
    b = arch.Build("GreenFloor", pp.pick(look, "Joint Terra Tile Leaf Timber"), seed=33)
    b.use("Joint").ground(X0 - 0.4, XE, -GY, GY, z=-0.02, tone=0.75)
    b.checker(X0 - 0.35, XE - 0.3, -GY + 0.3, GY - 0.3, ("Terra", "Tile"), cell=1.55, z=0.03)
    rng = random.Random(6)
    nx, ny = round((XE - X0 + 0.05) / 1.55), round((2 * GY - 0.6) / 1.55)
    for _ in range(34):
        i, j = rng.randrange(1, nx), rng.randrange(1, ny)
        x, y = X0 - 0.35 + (XE - X0 + 0.05) * i / nx, -GY + 0.3 + (2 * GY - 0.6) * j / ny
        if math.hypot(x - CX, y - CY) < 2.5:
            continue
        along = rng.random() < 0.5
        n, L, w = 8, rng.uniform(0.3, 0.7), rng.uniform(0.06, 0.11)
        q = [((L if along else w) * math.cos(math.tau * k / n) * rng.uniform(0.8, 1.15), (w if along else L) * math.sin(math.tau * k / n) * rng.uniform(0.8, 1.15)) for k in range(n)]
        b.use("Leaf").raw([(x + u, y + v, 0.036) for u, v in q], [tuple(range(n))], [0.62] * n, out=(0, 0, 1))
    b.use("Timber").board((W / 2 + 0.42 - IX, 2 * ARCH[0] + 0.02, 0.05), ((IX + W / 2 + 0.3) / 2, 0, 0.0), bevel=0.02, row=1)
    return b.finish()


def centre(look):
    """A table like an open flower under a chandelier of blossoms."""
    b = arch.Build("Centre", pp.pick(look, "White Awning Butter Leaf LeafDark Trim Metal Lamp Lilac Rose Curtain Honey"), seed=34)
    x, y, h, n = CX, CY, 2.75, 64
    out = lambda g, z, q=1.0: [(x + q * (1.86 + g) * (1 + 0.13 * abs(math.cos(4 * math.tau * i / n)) ** 0.7) * math.cos(math.tau * i / n), y + q * (1.86 + g) * (1 + 0.13 * abs(math.cos(4 * math.tau * i / n)) ** 0.7) * math.sin(math.tau * i / n), z) for i in range(n)]
    loops = [out(-0.12, h - 0.26), out(0, h - 0.18), out(0.02, h - 0.06), out(-0.07, h), out(-0.07, h - 0.05, 0.55), out(-0.07, h - 0.06, 0.24)]
    sugar.rings(b, "Awning", loops, [0.6, 0.82, 0.92, 0.97, 0.86, 0.78], lambda m: (m.x - x, m.y - y, 0.0) if m.z < h - 0.1 and math.hypot(m.x - x, m.y - y) > 1.6 else (0, 0, 1))
    b.raw(loops[0], [tuple(range(n))], [0.4] * n, out=(0, 0, -1))
    for i in range(8):  # veins between the petals
        a = math.tau * (i + 0.5) / 8
        b.use("White").beam([((x + 0.5 * math.cos(a), y + 0.5 * math.sin(a), h - 0.05), 0.05, 0.03), ((x + 1.74 * math.cos(a), y + 1.74 * math.sin(a), h - 0.005), 0.03, 0.03)], (-math.sin(a), math.cos(a), 0), (0, 0, 1), bevel=0).coat(0.95)
    b.use("Butter").turned([(0.46, h - 0.08, 0.8), (0.46, h + 0.02, 0.9), (0.3, h + 0.07, 0.95), (0, h + 0.09, 0.98)], (x, y, 0), sides=20)
    b.use("Leaf").turned([(0.16, 0.5, 0.6), (0.14, 1.4, 0.7), (0.22, 2.2, 0.78), (0.7, h - 0.24, 0.6)], (x, y, 0), sides=12)
    for i in range(5):  # its foot: leaves that bend to the floor
        a = math.tau * i / 5
        d, s = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        prof = ((0.05, 1.0, 0.10, 0.12), (0.45, 0.62, 0.24, 0.12), (0.95, 0.22, 0.32, 0.12), (1.30, 0.06, 0.20, 0.10), (1.5, 0.05, 0.02, 0.06))
        for up in (1, -1):
            V = [Vector((x, y, z + (t if up > 0 else 0))) + d * q + s * w * k for q, z, w, t in prof for k in (-1, 1)]
            b.use("Leaf").raw(V, [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(4)], [0.66, 0.66, 0.74, 0.74, 0.84, 0.84, 0.9, 0.9, 0.94, 0.94], out=(d.x * 0.5, d.y * 0.5, up), smooth=True)
        for k in (-1, 1):
            V = [Vector((x, y, z + t * e)) + d * q + s * w * k for q, z, w, t in prof for e in (0, 1)]
            b.raw(V, [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(4)], [0.6] * 10, out=tuple(s * k))
    b.use("White").turned([(0.24, 0, 0.7), (0.34, 0.12, 0.9), (0.30, 0.42, 0.94), (0.20, 0.55, 0.96), (0.26, 0.66, 0.98), (0.18, 0.62, 0.5), (0, 0.55, 0.4)], (x, y, h + 0.07), sides=14)
    for i in range(7):
        a = i * 2.4
        q = 0.1 * (i > 0)
        pp.rose(b, (x + 2.6 * q * math.cos(a), y + 2.6 * q * math.sin(a) - 0.05, h + 0.98 + 0.12 * (i % 3)), 0.2, ("Rose", "White", "Curtain")[i % 3])
    b.foliage((x, y + 0.05, h + 0.82), (0.42, 0.40, 0.25), 12, 0.32)
    # the chandelier
    zt, z0 = 10.75, 8.3
    b.use("Honey").p.cylinder(r=0.05, h=zt - z0, sides=6, at=(x, y - CY, z0), color="")
    b.tone(0.85)
    y = 0.0  # it hangs under the ridge
    ring = [((x + 1.45 * math.cos(math.tau * i / 24), y + 1.45 * math.sin(math.tau * i / 24), z0), 0.11, 0.11) for i in range(25)]
    b.use("Honey").beam(ring, (0, 0, 1), (1, 0.01, 0), bevel=0).coat(0.9)
    for i in range(3):
        a = math.tau * i / 3 + 0.3
        b.beam([((x, y, z0 + 1.3), 0.06, 0.06), ((x + 1.45 * math.cos(a), y + 1.45 * math.sin(a), z0), 0.06, 0.06)], (-math.sin(a), math.cos(a), 0), (0, 0, 1), bevel=0).coat(0.85)
        b.beam([((x, y, z0), 0.06, 0.06), ((x + 1.45 * math.cos(a), y + 1.45 * math.sin(a), z0), 0.06, 0.06)], (-math.sin(a), math.cos(a), 0), (0, 0, 1), bevel=0).coat(0.85)
    for i in range(6):  # six blossoms that look down, lit inside
        a = math.tau * i / 6
        c = (x + 1.45 * math.cos(a), y + 1.45 * math.sin(a), z0 - 0.05)
        for skin in (0, 1):
            V, U = [], []
            for j in range(5):
                t = j / 4
                for k in range(20):
                    g = math.tau * k / 20
                    tip = abs(math.cos(2.5 * g))
                    rr = 0.10 + 0.34 * t ** 1.2 * (1 + 0.12 * tip * t) - 0.03 * skin
                    V.append((c[0] + rr * math.cos(g), c[1] + rr * math.sin(g), c[2] - (0.50 + 0.14 * tip) * t))
                    U.append(0.78 + 0.18 * t)
            b.use("Lamp" if skin else ("Curtain", "White")[i % 2])
            pp.grid(b, V, 20, 4, U, (lambda q, s=1 - 2 * skin, c=c: (s * (q.x - c[0]), s * (q.y - c[1]), 0)), closed=True)
        b.use("Lamp").p.sphere(r=0.13, detail=1, at=(c[0], c[1], c[2] - 0.38), color="").smooth()
        b.tone(0.97)
        g = a + math.pi / 6
        b.foliage((x + 1.45 * math.cos(g), y + 1.45 * math.sin(g), z0 + 0.06), (0.36, 0.36, 0.2), 8, 0.32)
        pp.rose(b, (x + 1.52 * math.cos(g), y + 1.52 * math.sin(g) - 0.2, z0 + 0.14), 0.2, ("Awning", "Lilac")[i % 2])
        vine(b, [(x + 1.45 * math.cos(g), y + 1.45 * math.sin(g), z0), (x + 1.5 * math.cos(g), y + 1.5 * math.sin(g), z0 - 0.75 - 0.25 * (i % 2))], 0.24, 0.2, seed=60 + i)
    return b.finish(budget=30000)


def garden_room(look):
    """Benches, the potting table and the wicker chair."""
    b = arch.Build("GardenRoom", pp.pick(look, "Timber Accent Panel Trim White Straw Clay Soil Leaf LeafDark Awning Rose Lilac Butter Metal Honey Curtain Sky"), seed=35)
    # the long bench behind: a table and a step above it
    x0, x1 = 16.9, 27.0
    for y, d, z in ((8.0, 1.5, 2.62), (9.1, 0.9, 3.72)):
        for k in range(3):
            b.use("Timber").board((x1 - x0, d / 3 - 0.05, 0.16), ((x0 + x1) / 2, y - d / 2 + d * (k + 0.5) / 3, z - 0.16), bevel=0.04, row=k)
    for x in (x0 + 0.4, (x0 + x1) / 2, x1 - 0.4):
        b.use("Accent").board((0.24, 0.24, 2.46), (x, 7.45, 0.04), bevel=0.04).coat(0.84)
        b.board((0.24, 0.24, 3.52), (x, 9.25, 0.04), bevel=0.04).coat(0.84)
        b.board((0.18, 1.9, 0.22), (x, 8.3, 2.24), bevel=0).coat(0.8)
        b.board((0.18, 1.9, 0.18), (x, 8.3, 0.62), bevel=0).coat(0.8)
    b.use("Timber").board((x1 - x0 - 0.3, 1.5, 0.12), ((x0 + x1) / 2, 8.3, 0.80), bevel=0.03, row=1)
    for i, x in enumerate((17.8, 18.35, 20.4, 23.4, 24.0, 25.8)):  # empty pots and baskets below
        if i in (2, 5):
            market.basket(b, (x, 8.2, 0.92), 0.62, 0.7)
        else:
            for k in range(3 - i % 2):
                b.use("Clay").turned([(0.36, 0, 0.62), (0.44, 0.40, 0.84), (0.52, 0.42, 0.8), (0.52, 0.60, 0.97), (0.42, 0.60, 0.7), (0.36, 0.2, 0.4), (0, 0.15, 0.3)], (x, 8.2 - 0.1 * (i % 2), 0.92 + 0.24 * k), sides=12)
    # the potting table at the far end, looking into the room (to -X)
    m = mark(b)
    b.use("Timber")
    for k in range(3):
        b.board((4.8, 0.62, 0.16), (0, -0.65 + 0.65 * k, 2.55), bevel=0.04, row=k)
    for sx in (-1, 1):
        for sy in (-0.78, 0.78):
            b.board((0.26, 0.26, 2.55 if sy < 0 else 5.4), (sx * 2.2, sy, 0), bevel=0.05, row=1)
    b.board((4.6, 1.5, 0.12), (0, 0, 0.7), bevel=0.03, row=1)
    for z in (3.4, 3.95, 4.5):
        b.board((4.5, 0.10, 0.42), (0, 0.80, z), bevel=0.03, row=int(z * 2) % 3)
    b.board((4.9, 0.7, 0.14), (0, 0.62, 5.3), bevel=0.04, row=2)
    for i, x in enumerate((-1.6, -0.9, -0.2)):  # tools on pegs: trowel, fork, shears
        b.use("Honey").p.cylinder(r=0.07, h=0.55, sides=8, at=(x, 0.66, 4.15), color="").bevel(0.02)
        b.tone(0.85)
        if i == 1:
            for q in (-0.13, 0, 0.13):
                b.use("Metal").board((0.05, 0.04, 0.55), (x + q, 0.66, 3.5), bevel=0).coat(0.75)
            b.board((0.34, 0.05, 0.07), (x, 0.66, 4.03), bevel=0).coat(0.75)
        else:
            b.use("Metal").cutout([(-0.05, 0.62), (0.05, 0.62), (0.15, 0.42), (0.13, 0.12), (0, 0), (-0.13, 0.12), (-0.15, 0.42)], 0.05, at=(x, 0.66, 3.52), bevel=0.015).coat(0.78)
    for i, c in enumerate(("Rose", "Butter", "Lilac", "Sky", "Awning")):  # seed packets in a tray, and on the board
        t = -0.35 + 0.17 * i
        b.use(c).board((0.42, 0.04, 0.58), (1.0 + 0.30 * i - 0.2, 0.70, 3.5 + 0.55 * (i % 2)), bevel=0).coat(0.88)
        b.use("White").p.sphere(r=0.09, detail=0, at=(0.8 + 0.30 * i, 0.66, 3.85 + 0.55 * (i % 2)), scale=(1, 0.3, 1), color="")
        b.tone(0.95)
    b.use("Soil").p.sphere(r=0.75, detail=2, at=(-1.2, -0.15, 2.66), scale=(1, 0.7, 0.28), color="").smooth()
    b.tone(lambda co, n: 0.5 + 0.3 * n.z)
    pp.pot(b, (-0.1, -0.35, 2.71), 0.42, 0.6)
    b.tuft((-0.1, -0.35, 3.24), h=0.5, blades=6)
    # watering can
    x, y, z = 1.35, -0.2, 2.71
    b.use("Accent").turned([(0.48, 0, 0.7), (0.50, 0.08, 0.86), (0.44, 0.78, 0.95), (0.24, 0.86, 0.85)], (x, y, z), sides=16)
    b.beam([((x + 0.42, y, z + 0.2), 0.13, 0.13), ((x + 0.98, y, z + 0.85), 0.10, 0.10)], (0, 1, 0), (0, 0, 1), bevel=0.02).coat()
    b.turned([(0.09, 0, 0.8), (0.22, 0.15, 0.95), (0, 0.17, 0.6)], (x + 0.94, y, z + 0.80), sides=12, rot=(0, 42, 0))
    b.beam([((x - 0.3, y, z + 0.80), 0.09, 0.09), ((x - 0.72, y, z + 0.86), 0.09, 0.09), ((x - 0.82, y, z + 0.46), 0.09, 0.09), ((x - 0.44, y, z + 0.16), 0.09, 0.09)], (0, 1, 0), (0, 0, 1), bevel=0.02).coat()
    for i, c in enumerate(("Lilac", "Rose", "Panel")):  # gardening books on the top board
        b.use(c).board((0.16, 0.5, 0.72 - 0.06 * i), (-1.9 + 0.19 * i, 0.62, 5.44), bevel=0.02).coat(0.85)
    for i in range(2):  # sacks of earth below
        b.use("Straw").p.sphere(r=0.62, detail=2, at=(-1.2 + 1.5 * i, 0.0, 1.25), scale=(1, 0.8, 0.75), color="").smooth()
        b.tone(lambda co, n: 0.66 + 0.2 * n.z)
    place(b, m, Matrix.Translation((30.55, -2.2, 0.04)) @ Matrix.Rotation(math.radians(-90), 4, "Z"))
    # a wicker chair in the quiet corner
    m = mark(b)
    n = 26
    seat = 1.55
    P = lambda i, z, q: (q * 1.35 * math.cos(math.pi * (0.0 + 1.0 * i / n) * 1.28 - 0.44), q * 1.25 * math.sin(math.pi * (1.0 * i / n) * 1.28 - 0.44), z)
    top = lambda i: seat + 0.85 + 1.75 * max(0.0, math.sin(math.pi * i / n)) ** 1.5
    for skin in (0, 1):
        V, U, W2, F = [], [], [], []
        rows = 5
        for j in range(rows):
            for i in range(n):
                k = len(V)
                for a, c in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                    z = 0.25 + (top(a) - 0.25) * c / rows
                    V.append(P(a, z, (0.90 + 0.10 * c / rows) - 0.07 * skin))
                U += [(i % 3) / 3, (i % 3) / 3 + 1 / 3, (i % 3) / 3 + 1 / 3, (i % 3) / 3]
                W2 += [0, 0, 1, 1]
                F.append((k, k + 1, k + 2, k + 3))
        b.use("Straw").raw(V, F, U, W2, out=(lambda q, s=1 - 2 * skin: (s * q.x, s * q.y, 0)), tile="wicker")
    b.use("Straw").beam([(P(i, top(i), 0.97), 0.17, 0.17) for i in range(n + 1)], (0, 0, 1), (0.1, 0.1, 1), bevel=0.04).coat(0.88)
    for i in (0, n):
        b.beam([(P(i, 0.2, 0.88), 0.16, 0.16), (P(i, top(i), 0.97), 0.16, 0.16)], (1, 0, 0), (0, 1, 0), bevel=0.04).coat(0.82)
    for x, y in ((-0.95, -0.55), (0.95, -0.55), (-0.85, 0.75), (0.85, 0.75)):
        b.use("Timber").turned([(0.12, 0, 0.6), (0.15, 0.1, 0.85), (0.13, 0.5, 0.8)], (x, y, 0), sides=8)
    b.use("Straw").p.cylinder(r=1.12, h=1.0, sides=22, at=(0, 0.02, 0.38), color="").bevel(0.05)
    b.tone(lambda co, nn: 0.70 + 0.15 * nn.z)
    b.use("Curtain").p.lathe([(0, 0), (1.0, 0.02), (1.14, 0.16), (1.10, 0.32), (0.8, 0.42), (0, 0.46)], sides=24, at=(0, -0.02, seat - 0.22), color="").smooth()
    b.tone(lambda co, nn: 0.80 + 0.14 * nn.z)
    for i in range(8):  # a printed daisy on the cushion
        a = math.tau * i / 8
        c, s = math.cos(a), math.sin(a)
        b.use("Rose").raw([(q * c - v * s, q * s + v * c - 0.02, seat + 0.255 - 0.045 * q * q) for q, v in ((0.12, -0.04), (0.42, -0.14), (0.62, 0), (0.42, 0.14), (0.12, 0.04))], [(0, 1, 2, 3, 4)], [0.92] * 5, out=(0, 0, 1))
    b.use("Butter").p.cylinder(r=0.15, h=0.05, sides=12, at=(0, -0.02, seat + 0.23), color="")
    b.tone(0.9)
    b.use("Lilac").p.sphere(r=0.55, detail=2, at=(0, 0.62, seat + 0.80), scale=(1.15, 0.42, 1), color="").smooth()
    b.tone(lambda co, nn: 0.80 + 0.12 * nn.z)
    place(b, m, Matrix.Translation((29.5, 7.4, 0.04)) @ Matrix.Rotation(math.radians(-42), 4, "Z"))
    # climbing vines on the frame
    for i, (x, s, up) in enumerate(((FX[0] + 0.3, 1, 0.75), (FX[4], 1, 0.55), (FX[5] - 0.3, -1, 0.6), (FX[3] + 0.25, -1, 0.5), (FX[1] - 0.25, -1, 0.35))):
        y = s * (GY - 0.28)
        path = [(x + 0.12 * math.sin(1.7 * k), y, 0.4 + (EV - 0.6) * k / 6) for k in range(7)] + [(x + 0.12 * math.cos(k), s * (GY - 0.35 - GY * up * k / 5), zr(GY - 0.35 - GY * up * k / 5) - 0.18) for k in range(1, 6)]
        vine(b, path, 0.44, 0.24, (("Lilac", "White"), ("Awning", "White"), ("Rose", "Butter"))[i % 3], seed=70 + i)
    return b.finish(budget=60000)


def outside(b):
    """Stepping stones from the garden door to the shop's path. Part of the Garden group."""
    pts = [(CX, -13.4), (CX - 0.7, -15.6), (CX - 2.6, -17.4), (CX - 5.2, -18.4), (CX - 8.0, -18.8), (CX - 10.8, -18.8), (CX - 13.6, -18.7), (CX - 16.2, -18.6)]
    rng = random.Random(3)
    for x, y in pts:
        r = rng.uniform(1.0, 1.25)
        b.use("Stone").p.cylinder(r=r, h=0.16, sides=9, at=(x, y, -0.06), color="").bevel(0.05)
        t = rng.uniform(0.74, 0.86)
        b.tone(t)


def collision():
    """Boxes: middle, size; in this file's axes."""
    a, z0, z1 = ARCH
    x, y, w, d, h = COUNTER
    side = D / 2 - a
    out = [((IX + T / 2, s * (a + side / 2), H / 2), (T, side, H)) for s in (-1, 1)] + [((IX + T / 2, 0, (z1 + H) / 2 - 0.2), (T, 2 * a, H - z1 + 0.4))]
    out += [((IX + T / 2, s * (a - 0.45), z1 - 1.0), (T, 0.9, 2.0)) for s in (-1, 1)]
    out += [((x, y, h / 2), (w + 0.1, d, h)), ((KEEPER[0], KEEPER[1], 2.2), (2.6, 1.5, 4.4)), ((0, IY - 0.6, 3.0), (6.9, 1.2, 6.0))]
    out += [((-2.2, -1.0, 1.25), (3.2, 3.2, 2.5)), ((5.45, -10.1, 1.2), (1.5, 1.5, 2.4)), ((-6.6, -10.2, 2.5), (0.9, 0.9, 5.0)), ((IX - 0.75, -a - 0.65, 0.6), (1.1, 1.1, 1.2))]
    # conservatory walls, open at the garden door
    out += [((XE, 0, 4.6), (0.7, 2 * GY + 0.6, 9.2)), (((X0 + XE) / 2, GY, 4.6), (XE - X0, 0.7, 9.2))]
    out += [(((X0 + DOOR[0]) / 2, -GY, 4.6), (DOOR[0] - X0, 0.7, 9.2)), (((DOOR[1] + XE) / 2, -GY, 4.6), (XE - DOOR[1], 0.7, 9.2)), ((CX, -GY, 8.2), (DOOR[1] - DOOR[0], 0.7, 2.0))]
    out += [((q, -GY - 1.5, 3.3), (0.3, 2.6, 6.6)) for q in (DOOR[0] + 0.32, DOOR[1] - 0.32)]
    out += [((CX, CY, 1.4), (3.0, 3.0, 2.8)), ((21.95, 8.4, 1.9), (10.2, 2.4, 3.8)), ((30.55, -2.2, 2.7), (1.9, 4.9, 5.4)), ((29.6, 7.5, 1.4), (2.6, 2.6, 2.8))]
    for g, k in (("Citrus", 1.9), ("PotHydrangea", 1.4), ("PotFern", 1.3), ("PotLavender", 1.0), ("PotTulip", 1.1)):
        out += [((q[0], q[1], 1.2), (k, k, 2.4)) for q in KIT.get(g, []) if q[2] < 0.5]
    return out


ROUTES = {"arch": [(1.6, -9.5), (2.6, -2.8), (8.0, 0.0), (15.0, 0.0)], "round front": [(15.2, 0.0), (17.0, -4.6), (22.6, -6.0), (27.0, -5.2)], "round back": [(15.2, 0.6), (17.6, 5.2), (22.6, 5.9), (27.2, 5.0)], "garden": [(CX, -6.2), (CX, -13.0)], "nook": [(1.0, -4.0), (-5.2, 0.8), (-6.0, 4.0)], "till": [(2.6, -2.8), (2.0, 3.2)]}
