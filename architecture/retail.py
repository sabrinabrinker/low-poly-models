"""The two starter shop pieces of Build a Plushie Factory (order of 2026-12-24): checkout and shelf.

  Checkout   a wooden counter with a painted slatted front and round corners; on it a plump retro
             cash register that looks at the cashier, a felt-lined tray where the money lies in
             plain sight, and a cushion on which the plushie changes hands
  Drawer, Key   the register's moving parts, each on its own origin so the game moves it
  CashCoin, CashNote, CashStack   the money, in the sizes of the game's Rules/Till
  Shelf      two tiers for four plushies: painted boards between two curved wooden sides

Original designs, made of the same joinery, paint and scallops, so the two read as one set and match
the workbench and the sewing station (architecture/machinery.py). The front is -Y: customers stand
there, the cashier at +Y. Floor at 0. SPOT says where the game puts things and people; ROOM what a
place on the shelf holds. Two groups can be recoloured: Timber (wood) and Accent (paint and cloth).
"""
import math

import machinery
import market
from furnish_shapes import tube
from mathutils import Matrix, Vector

from lowpoly import architecture as arch
from lowpoly import furnish

TINT = {**machinery.TINT, "Accent": "#E3A2A9", "Paper": "#B4CFA6", "Print": "#7FA982", "Kraft": "#D9B48A", "Glass": "#4B4450", "Coin": "#F0C567"}
ACCENT = {"Checkout": "#E3A2A9", "Shelf": "#91BC9B"}  # the colours they come in: dusty pink, sage
PIECES = ("Checkout", "Drawer", "Key", "CashCoin", "CashNote", "CashStack", "Shelf")
BUDGET = {"Checkout": 9500, "Drawer": 1500, "Key": 160, "CashCoin": 200, "CashNote": 160, "CashStack": 260, "Shelf": 6500}
FOOTPRINT = {"Checkout": (6.4, 2.6), "Shelf": (5.6, 3.0)}

TOP = 3.0  # the counter, as high as the workbench
W, D = FOOTPRINT["Checkout"]
REG = (-1.92, 0.02)  # the register's middle; it looks at the cashier
SLOPE = math.atan2(0.36, 0.68)  # of the keys
TRAY, TRAY_HALF = (0.14, 0.06), (0.93, 0.72)
HAND = (1.98, -0.06)
OUT = 0.78  # how far the drawer opens

SW, SD = FOOTPRINT["Shelf"]
LOW, HIGH = 0.62, 3.56  # the tops of the two tiers
UNDER = HIGH - 0.22  # below the upper tier
SIDE = 0.22
MAT = 0.07
SPOT = {
    "Checkout": {
        "Money": (*TRAY, TOP + 0.075), "HandOver": (*HAND, TOP + 0.17),
        "Drawer": (REG[0], REG[1], TOP), "Key": (REG[0] - 0.60, REG[1] + 0.4667, TOP + 0.8934),  # on_slope(*KEY, 0.015), turned
        "ScreenCashier": (REG[0], REG[1] - 0.033, TOP + 1.62), "ScreenCustomer": (REG[0], REG[1] - 0.587, TOP + 1.62),
        "Customer": (HAND[0], -2.9, 0), "Cashier": (0.5, 2.7, 0),
    },
    "Shelf": {f"Slot{i + 1}": ((-1.29, 1.29)[i % 2], (-0.06, -0.03)[i // 2], (LOW, HIGH)[i // 2] + MAT) for i in range(4)},
}
# In the shop the first place to be filled should be the best seen: eye height first.
SPOT["Shelf"] = {f"Slot{n}": SPOT["Shelf"][f"Slot{m}"] for n, m in ((1, 4), (2, 3), (3, 2), (4, 1))}
SIZE = {"Shelf": (2.46, 2.40, 2.58)}  # room at a place: width, depth, height
SCREEN = (0.80, 0.27)
SOLID = {
    "Checkout": [((0, 0, TOP / 2), (W, D, TOP)), ((REG[0], REG[1], TOP + 0.95), (2.0, 1.7, 1.9))],
    "Shelf": [((0, 0, HIGH / 2), (SW, SD, HIGH)), ((0, 1.36, 4.1), (SW, 0.24, 1.2))],
}


# ---- shapes both pieces share

def rrect(a, c, r, k=5, x=0.0, y=0.0):
    """A rectangle of half sizes a, c with true round corners of radius r."""
    out = []
    for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(k + 1):
            t = math.radians(a0 + 90 * i / k)
            out.append((x + sx * (a - r) + r * math.cos(t), y + sy * (c - r) + r * math.sin(t)))
    return out


def slab(b, outline, z, h, bevel, ch, coat=None, row=0):
    """A flat board of any plan, lying on z. (An outline in x, y becomes one in x, z and is laid down.)"""
    b.use(ch).cutout([(x, y) for x, y in outline], h, at=(0, 0, z + h / 2), rot=(-90, 0, 0), bevel=bevel, row=row, upright=False)
    # laid down by -90 degrees, the drawing's up is +Y again
    if coat:
        b.coat(*coat)
    return b


def way(points):
    """A line with its length: at(s) gives the point there and the direction out of the body, left of
    the way when it runs from +x to -x at the back ... front ... back."""
    P = [Vector((*p, 0)) for p in points]
    L = [0.0]
    for p, q in zip(P, P[1:]):
        L.append(L[-1] + (q - p).length)

    def at(s):
        s = min(max(s, 0.0), L[-1])
        i = max(j for j in range(len(P) - 1) if L[j] <= s + 1e-9)
        d = P[i + 1] - P[i]
        p = P[i] + d * ((s - L[i]) / d.length)
        # smooth direction: mix with the neighbours near a corner of the line
        a, c = P[max(0, i - 1)], P[min(len(P) - 1, i + 2)]
        u = (s - L[i]) / d.length
        t = ((P[i + 1] - a).normalized() * (1 - u) + (c - P[i]).normalized() * u).normalized()
        return p, Vector((t.y, -t.x, 0))

    return at, L[-1]


def slats(b, points, z0, z1, width, ch, deep=0.05):
    """Painted boards side by side along a way, one skin: flat faces, light edges and a dark, narrow
    joint between two, so it stays carpentry and never looks like a pleated cloth."""
    at, length = way(points)
    n = width if isinstance(width, int) else round(length / width)
    V, U = [], []
    marks = [(0.0, 0.0, 0.30), (0.055, 0.0, 0.34), (0.10, 0.85, 0.99), (0.17, 1.0, 0.86), (0.88, 1.0, 0.86), (0.955, 0.85, 0.99)]
    for i in range(n):
        for t, o, u in marks:
            p, out = at((i + t) * length / n)
            V.append((p + out * deep * o, u))
    V.append((at(length)[0], 0.3))
    m = len(V)
    zs = ((z0, -0.16), (z0 + 0.22, 0.0), (z1 - 0.30, 0.0), (z1, -0.22))
    pts = [(p.x, p.y, z) for z, _ in zs for p, _ in V]
    U = [u + k for _, k in zs for _, u in V]
    F = [(j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i) for j in range(len(zs) - 1) for i in range(m - 1)]
    outs = [at((i + 0.5) / (m - 1) * length)[1] for i in range(m - 1)]
    b.use(ch).raw(pts, F, U, out=None)
    for k, f in enumerate(b.p.last):
        f.normal_update()
        if f.normal.dot(outs[k % (m - 1)]) < 0:
            f.normal_flip()
    return b


def scallops(b, points, z, drop, width, ch="Trim", off=0.05, band=0.07):
    """A cut wooden trim along a way: a straight band and a row of round tongues, with its thickness."""
    at, length = way(points)
    n, k = width if isinstance(width, int) else round(length / width), 6
    for i in range(n):
        top, low, inn = [], [], []
        for j in range(k + 1):
            t = j / k
            p, out = at((i + 0.02 + 0.96 * t) * length / n)
            h = band + drop * math.sqrt(max(0.0, 1 - (2 * t - 1) ** 2))
            q, r = p + out * off, p + out * (off - 0.07)
            top.append((q.x, q.y, z))
            low.append((q.x, q.y, z - h))
            inn.append((r.x, r.y, z - h))
        o = at((i + 0.5) * length / n)[1]
        m = k + 1
        F = [(j, j + 1, m + j + 1, m + j) for j in range(k)]
        b.use(ch).raw(top + low, F, [0.80] * m + [0.97] * m, out=tuple(o))
        mid = Vector(top[k // 2])
        b.raw(low + inn, F, [0.99] * m + [0.74] * m, out=lambda c, q=mid: (0.6 * (c.x - q.x), 0.6 * (c.y - q.y), c.z - z))
        b.raw([(x - 0.07 * o.x, y - 0.07 * o.y, zz) for x, y, zz in top] + inn, F, [0.45] * (2 * m), out=tuple(-o))
    return b


def soft(points, k=4):
    """A closed outline whose corners are rounded: (y, z, radius) each."""
    out = []
    n = len(points)
    for i, (y, z, r) in enumerate(points):
        p, a, c = Vector((y, z)), Vector(points[i - 1][:2]), Vector(points[(i + 1) % n][:2])
        u, v = (a - p), (c - p)
        d = min(r, u.length * 0.48, v.length * 0.48)
        s, e = p + u.normalized() * d, p + v.normalized() * d
        for j in range(k + 1):
            t = j / k
            q = s * (1 - t) ** 2 + p * 2 * t * (1 - t) + e * t * t
            out.append((q.x, q.y))
    return out


def inset(outline, d):
    """The outline drawn in by d (it runs counter-clockwise or clockwise, both work)."""
    n = len(outline)
    area = sum(x0 * z1 - x1 * z0 for (x0, z0), (x1, z1) in zip(outline, outline[1:] + outline[:1]))
    g = 1 if area > 0 else -1
    out = []
    for i in range(n):
        a, p, c = Vector(outline[i - 1]), Vector(outline[i]), Vector(outline[(i + 1) % n])
        t = ((p - a).normalized() + (c - p).normalized()).normalized()
        out.append((p.x - t.y * d * g, p.y + t.x * d * g))
    return out


def loaf(b, outline, half, ch, round_=0.12, tone=None):
    """A plump painted body: one side view (y, z) drawn along x, its ends rounded over."""
    rings = []
    for x, d in ((-half, round_), (-half + round_ * 0.30, round_ * 0.36), (-half + round_, 0.0), (half - round_, 0.0), (half - round_ * 0.30, round_ * 0.36), (half, round_)):
        low = min(z for _, z in outline) + 0.06  # it goes straight down into what it stands on
        rings.append([(x, y, z0 if z0 < low else z) for (y, z), (_, z0) in zip(inset(outline, d) if d else outline, outline)])
    b.use(ch).p.loft(rings, color="").smooth()
    b.tone(tone or (lambda co, n: 0.80 + 0.15 * max(0, n.z) - 0.10 * max(0, -n.z) + 0.03 * -n.y))
    return b


def bear(b, at, s, ch, look=-1, eyes="Timber"):
    """The shop's own mark: a bear's head cut from thin wood, looking to -Y (look -1) or +Y."""
    x, y, z = at
    arc = lambda cx, cz, r, a0, a1, k: [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / k)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / k))) for i in range(k + 1)]
    outline = [(p * s, q * s) for p, q in arc(0.105, 0.125, 0.07, -30, 145, 5) + arc(-0.105, 0.125, 0.07, 35, 210, 5) + arc(0, 0, 0.165, 165, 375, 9)]
    b.use(ch).cutout(outline, 0.05, at=at, bevel=0.014).tone(lambda co, n: 0.95 if abs(n.y) > 0.9 else 0.84)
    for px, pz, r in ((-0.06, 0.035, 0.02), (0.06, 0.035, 0.02), (0, -0.03, 0.028)):
        b.use(eyes).raw([(x + s * (px + r * math.cos(t)), y + look * 0.027, z + s * (pz + r * math.sin(t))) for t in [math.tau * k / 8 for k in range(8)]], [tuple(range(8))], [0.12] * 8, out=(0, look, 0))


# ---- the checkout

BODY = (W / 2 - 0.20, D / 2 - 0.18, 0.62)  # half sizes and corner of the counter's body


def around(a, c, r, k=7):
    """The way round the front: from the back left over the front to the back right."""
    left = [(-a + r - r * math.cos(t), -c + r - r * math.sin(t)) for t in [math.pi / 2 * i / k for i in range(k + 1)]]
    return [(-a, c)] + left + [(-x, y) for x, y in reversed(left)] + [(a, c)]


def counter(b):
    a, c, r = BODY
    # plinth: stands back, so the counter seems to rest lightly
    foot = lambda q: [(-a + q, c - q)] + around(a - q, c - q, r - q)[1:-1] + [(a - q, c - q)]
    slab(b, foot(0.12), 0.0, 0.26, 0.04, "Timber", row=1)
    slab(b, foot(-0.03), 0.24, 0.12, 0.035, "Timber", row=0)
    slats(b, around(a - 0.05, c - 0.04, r - 0.05), 0.35, TOP - 0.36, 24, "Accent")
    slab(b, foot(-0.04), TOP - 0.40, 0.13, 0.035, "Timber", row=2)
    scallops(b, around(a, c, r), TOP - 0.40, 0.17, 24, band=0.10)  # one for every board
    front = [(-W / 2, D / 2 - 0.10), *[(x, y) for x, y in around(W / 2, D / 2, 0.74)[1:-1]], (W / 2, D / 2 - 0.10), (W / 2 - 0.10, D / 2), (-W / 2 + 0.10, D / 2)]
    slab(b, front, TOP - 0.27, 0.27, 0.07, "Timber", row=0)
    # the mark in the middle of the front, on a wooden shield that lies on the slats
    b.use("Timber").cutout(furnish.rounded(0.52, 0.46, 24, 2.6), 0.10, at=(0, -c - 0.05, 1.46), bevel=0.035)
    bear(b, (0, -c - 0.12, 1.44), 1.75, "Trim")
    # the cashier's side: posts, a chest of drawers under the register, open shelves beside it
    b.use("Timber")
    for s in (-1, 1):
        b.board((0.30, 0.30, TOP - 0.62), (s * (a - 0.14), c - 0.12, 0.35), bevel=0.05, row=1)
        for x in (a - 0.34,):  # inner side walls
            b.board((0.10, 1.75, TOP - 0.62), (s * x, 0.14, 0.35), bevel=0, row=2)
    b.board((2 * a - 0.5, 0.14, 0.20), (0, c - 0.06, TOP - 0.56), bevel=0.04, row=0)
    b.board((2 * a - 0.7, 0.10, TOP - 0.7), (0, -0.70, 0.36), bevel=0, row=2)  # the back of the shelves
    b.board((0.16, 1.80, TOP - 0.62), (-0.30, 0.12, 0.35), bevel=0.04, row=1)
    for z in (0.36, 1.42):
        b.board((2.78, 1.72, 0.12), (1.17, 0.14, z), bevel=0.035, row=0)
    mark = b.mark()
    for i in range(3):
        z, h = 0.40 + i * 0.68, 0.62
        b.use("Accent").board((2.18, 0.16, h), (1.495, -c + 0.10, z), bevel=0.055).coat(0.80, 0.97)
        b.use("Timber").board((2.10, 1.5, h - 0.12), (1.495, -c + 0.94, z + 0.03), bevel=0).tone(0.42)
        b.use("Trim").turned([(0.06, 0, 0.6), (0.06, 0.08, 0.7), (0.13, 0.11, 0.95), (0.12, 0.17, 0.99), (0.0, 0.20, 0.95)], (1.495, -c + 0.03, z + h / 2), sides=10, rot=(90, 0, 0))
    b.place(mark, Matrix.Rotation(math.pi, 4, "Z"))
    # wrapping things on the shelves: paper bags, tissue, ribbon
    mark = b.mark()
    market.folded(b, (-0.62, -0.20, 0.48), 1.10, 1.20, 3, ("Rose", "Trim", "Honey"), h=0.20)
    for i, (x, h) in enumerate(((-1.62, 0.70), (-2.16, 0.64))):
        bag(b, (x, -0.42 + 0.10 * i, 0.48), 0.44, 0.62, h, 4 - 9 * i)
    for i, ch in enumerate(("Rose", "Trim", "Honey")):
        market.spool(b, (-0.40 - 0.52 * i, -0.42, 1.54), 0.21, 0.50, ch, 10, 3)
    market.folded(b, (-2.02, -0.22, 1.54), 0.90, 1.10, 2, ("Kraft", "Trim"), h=0.20)
    b.place(mark, Matrix.Rotation(math.pi, 4, "Z"))
    # what stands on the counter
    register(b)
    tray(b)
    b.use("Accent").cushion(0.84, 0.76, 0.14, (HAND[0], HAND[1], TOP - 0.005), tile="gingham", n=24, e=4.2, dome=0.10)
    bell(b, (1.12, -0.92, TOP))


def bag(b, at, w, d, h, turn):
    """A folded paper bag that stands open, with two twisted handles."""
    mark = b.mark()
    x0, y0 = w / 2, d / 2
    rows = [(0.0, 0.97, 0.62), (0.05, 1.0, 0.80), (h * 0.55, 0.985, 0.90), (h, 1.02, 0.98)]
    V, U = [], []
    for z, k, u in rows:
        for px, py in ((-1, -1), (1, -1), (1, 0), (1, 1), (-1, 1), (-1, 0)):
            tuck = 0.86 if py == 0 and z > 0.06 else 1.0  # the side fold goes in
            V.append((px * x0 * k * tuck, py * y0 * k, z))
            U.append(u - (0.18 if py == 0 else 0))
    n = 6
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(rows) - 1) for i in range(n)]
    b.use("Kraft").raw(V, F, U, out=lambda c: (c.x, c.y, 0))
    b.raw([(p * 0.985, q * 0.985, z) for p, q, z in V[-n:]] + [(p * 0.93, q * 0.93, z - h * 0.45) for p, q, z in V[-n:]], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], [0.75] * n + [0.35] * n, out=lambda c: (-c.x, -c.y, 0))
    b.raw([(p * 0.93, q * 0.93, z - h * 0.45) for p, q, z in V[-n:]], [tuple(range(n))], [0.32] * n, out=(0, 0, 1))
    for s in (-1, 1):
        tube(b, [(-0.11, s * y0 * 0.98, h - 0.03), (-0.09, s * y0 * 0.98, h + 0.12), (0.0, s * y0 * 0.98, h + 0.17), (0.09, s * y0 * 0.98, h + 0.12), (0.11, s * y0 * 0.98, h - 0.03)], 0.016, "Trim", sides=5)
    b.place(mark, Matrix.Translation(at) @ Matrix.Rotation(math.radians(turn), 4, "Z"))


def bell(b, at):
    x, y, z = at
    b.use("Timber").turned([(0.22, 0, 0.6), (0.24, 0.03, 0.95), (0.22, 0.09, 0.95), (0.19, 0.10, 0.6)], at, sides=16)
    b.use("Honey").p.lathe([(0.20, 0.09), (0.205, 0.12), (0.18, 0.20), (0.115, 0.27), (0.04, 0.295), (0, 0.295)], sides=16, at=at, color="").smooth()
    b.tone(lambda co, n: 0.80 + 0.18 * max(0, n.z) + 0.03 * -n.y)
    b.use("Metal").turned([(0.022, 0.28, 0.7), (0.022, 0.34, 0.9), (0.045, 0.355, 0.98), (0.04, 0.39, 0.98), (0, 0.405, 0.95)], at, sides=8)


def tray(b):
    """A shallow wooden tray lined with cream felt: the place for the money, seen from both sides."""
    (x, y), (a, c) = TRAY, TRAY_HALF
    slab(b, rrect(a - 0.03, c - 0.03, 0.17, 5, x, y), TOP, 0.05, 0.012, "Trim", coat=(0.84, 0.90))
    tube(b, [(px, py, TOP + 0.075) for px, py in rrect(a, c, 0.20, 5, x, y)], (0.055, 0.075), "Timber", closed=True, sides=8, up=(0, 0, 1), square=3.2, tone=lambda co, n: 0.70 + 0.26 * max(0, n.z) - 0.1 * max(0, -n.z))


# the register is drawn with the cashier at -Y, then turned round to them
TURN = Matrix.Translation((REG[0], REG[1], TOP)) @ Matrix.Rotation(math.pi, 4, "Z")
CASE = (1.0, 0.85)  # half sizes of the drawer case
KEY = (0.60, 0.385)  # the big key: x, way up the slope


def on_slope(x, t, lift=0.0):
    """A point on the register's key field: t studs up the slope, lifted off it."""
    d, n = (0.68 / 0.7694, 0.36 / 0.7694), (-0.36 / 0.7694, 0.68 / 0.7694)
    return (x, -0.80 + d[0] * t + n[0] * lift, 0.70 + d[1] * t + n[1] * lift)


def register(b):
    mark = b.mark()
    a, c = CASE
    # the drawer's case: round corners, open to the cashier, in the counter's wood
    for x in (-a + 0.22, a - 0.22):
        for y in (-c + 0.24, c - 0.24):
            b.use("Glass").turned([(0.10, 0, 0.3), (0.11, 0.05, 0.4)], (x, y, 0), sides=10)
    gap = 0.80  # half the opening
    slab(b, rrect(a, c, 0.26), 0.04, 0.05, 0.015, "Timber", row=1)
    back = [(gap, -c + 0.02), (gap, c - 0.22), (-gap, c - 0.22), (-gap, -c + 0.02)]
    outer = rrect(a, c, 0.26)
    ring = [p for p in outer if not (p[1] < -c + 0.01 and abs(p[0]) < gap)]
    # start right of the opening, run round the back, end left of it, then along the hollow
    right = [p for p in ring if p[0] > 0 and p[1] < 0]
    rest = [p for p in ring if not (p[0] > 0 and p[1] < 0)]
    slab(b, right + rest + list(reversed(back)), 0.085, 0.36, 0.035, "Timber", row=0)
    b.use("Glass").board((2 * gap + 0.1, 0.04, 0.36), (0, c - 0.24, 0.085), bevel=0).tone(0.25)
    slab(b, rrect(a, c, 0.26), 0.44, 0.07, 0.03, "Timber", row=2)
    # one plump painted body: key field, shoulder and back in one line
    side = soft([(-0.80, 0.49, 0.03), (-0.80, 0.70, 0.12), (-0.12, 1.06, 0.12), (0.00, 1.30, 0.14), (0.62, 1.30, 0.34), (0.80, 0.49, 0.03)])
    loaf(b, side, 0.92, "Accent", 0.13)
    # key field: chunky round keys in rows, a tall one to finish a sale (its own moving part)
    tilt = (math.degrees(SLOPE), 0, 0)
    b.use("Timber").cutout(rrect(0.80, 0.335, 0.12, 4), 0.03, at=on_slope(0, 0.385, 0.004), rot=(math.degrees(SLOPE) - 90, 0, 0), bevel=0.01, upright=False).coat(0.72, 0.92)
    for i in range(4):
        for j in range(3):
            key(b, on_slope(-0.60 + 0.265 * i, 0.165 + 0.22 * j, 0.015), tilt, "Honey" if i == 3 else "Trim")
    # display: an arched hood with a window to both sides
    hood = [(0.66, 1.24), (0.66, 1.66)] + [(0.66 - 0.26 + 0.26 * math.cos(t), 1.66 + 0.26 * math.sin(t)) for t in [math.pi / 2 * i / 5 for i in range(1, 6)]]
    hood = hood + [(-x, z) for x, z in reversed(hood)]
    y = 0.31
    b.use("Accent").cutout(hood, 0.46, at=(0, y, 0), bevel=0.09)
    b.tone(lambda co, n: 0.80 + 0.15 * max(0, n.z) + (0.08 if 0.25 < abs(n.y) < 0.95 else 0.02 * abs(n.y)))
    for look in (-1, 1):
        face = y + look * 0.23
        b.use("Trim").cutout(rrect(0.53, 0.235, 0.12, 4, 0, 1.62), 0.06, at=(0, face, 0), bevel=0.022).coat(0.92, 0.99)
        b.use("Glass").cutout(rrect(0.44, 0.155, 0.07, 3, 0, 1.62), 0.03, at=(0, face + look * 0.024, 0), bevel=0.008).coat(0.62, 0.8)
    # a slip of paper curls out beside the display
    x, w = 0.79, 0.085
    b.use("Glass").board((0.24, 0.07, 0.03), (x, 0.36, 1.285), bevel=0).tone(0.2)
    line = [(0.36, 1.30), (0.355, 1.46), (0.32, 1.60), (0.25, 1.69), (0.17, 1.70), (0.12, 1.64)]
    for look in (-1, 1):
        V = [(x + s * w, y0 - look * 0.004, z) for y0, z in line for s in (-1, 1)]
        F = [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(len(line) - 1)]
        b.use("Trim").raw(V, F, [u for j in range(len(line)) for u in (0.98 - 0.05 * j,) * 2], out=lambda q, g=look: Vector((0, -g, 0.35 * g if q.z > 1.62 else 0)), smooth=True)
    # the customers' side: a cream plate with the shop's bear
    b.use("Trim").cutout(furnish.rounded(0.34, 0.26, 24, 2.4), 0.05, at=(0, 0.728, 0.92), rot=(12.5, 0, 0), bevel=0.02).coat(0.92, 0.99)
    m2 = b.mark()
    bear(b, (0, 0, 0), 1.15, "Honey", look=1)
    b.place(m2, Matrix.Translation((0, 0.780, 0.93)) @ Matrix.Rotation(math.radians(12.5), 4, "X"))
    b.place(mark, TURN)


def key(b, at, rot, ch, r=0.098):
    b.use(ch).p.lathe([(r * 0.92, 0), (r * 1.08, 0.025), (r, 0.085), (r * 0.72, 0.105), (0, 0.098)], sides=10, at=at, rot=rot, color="").smooth()
    b.tone(lambda co, n: 0.84 + 0.14 * max(0, n.z))


def sale_key(b):
    """The tall key; its origin is SPOT Key, on the slope. It moves into the slope."""
    b.use("Berry").cutout(rrect(0.125, 0.275, 0.09, 4), 0.13, at=(0, 0, 0), rot=(-90, 0, 0), bevel=0.035)
    b.tone(lambda co, n: 0.80 + 0.16 * max(0, n.z))
    b.place(set(), Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Rotation(SLOPE, 4, "X") @ Matrix.Translation((0, 0, 0.055)))


def drawer(b):
    """The cash drawer, closed, round the register's own foot (SPOT Drawer): front, tray and cups."""
    f = -CASE[1]
    b.use("Accent").cutout(rrect(0.785, 0.155, 0.06, 3), 0.11, at=(0, f + 0.02, 0.265), bevel=0.03).coat(0.84, 0.97)
    b.use("Honey").turned([(0.05, 0, 0.6), (0.05, 0.06, 0.8), (0.10, 0.08, 0.95), (0.095, 0.13, 0.99), (0, 0.15, 0.95)], (0, f - 0.03, 0.265), sides=12, rot=(90, 0, 0))
    b.use("Timber").board((1.52, 1.18, 0.05), (0, f + 0.66, 0.11), bevel=0, row=0)
    for x in (-0.76, 0.76):
        b.board((0.05, 1.18, 0.24), (x, f + 0.66, 0.11), bevel=0.012, row=1)
    b.board((1.52, 0.05, 0.24), (0, f + 1.24, 0.11), bevel=0.012, row=1)
    for x in (-0.26, 0.26):
        b.board((0.04, 1.14, 0.19), (x, f + 0.66, 0.13), bevel=0.01, row=2)
    b.board((1.50, 0.04, 0.17), (0, f + 0.50, 0.13), bevel=0.01, row=2)
    for x, ch in ((-0.51, "Coin"), (0.0, "Coin"), (0.51, "Coin")):  # change in the cups, notes behind
        for i in range(3):
            t = 2.1 * i + x
            b.use(ch).p.lathe([(0.10, 0), (0.105, 0.03), (0.09, 0.05), (0, 0.045)], sides=9, at=(x + 0.09 * math.cos(t), f + 0.29 + 0.07 * math.sin(t), 0.15 + 0.035 * i), color="").smooth()
            b.tone(lambda co, n: 0.80 + 0.18 * max(0, n.z))
        b.use("Paper").board((0.40, 0.62, 0.09), (x, f + 0.86, 0.15), bevel=0.012).coat(0.86, 0.97)
        b.use("Trim").board((0.41, 0.14, 0.094), (x, f + 0.86, 0.15), bevel=0.008).coat(0.94, 0.99)
    b.place(set(), Matrix.Rotation(math.pi, 4, "Z"))


# ---- money: middle at the origin, as the game lays it (Rules/Till)

COIN, NOTE, STACK = (0.15, 0.07), (0.70, 0.045, 0.36), (0.72, 0.20, 0.38)


def coin(b):
    r, h = COIN
    prof = [(r * 0.92, -h / 2), (r, -h / 2 + 0.014), (r, h / 2 - 0.014), (r * 0.92, h / 2), (r * 0.80, h / 2), (r * 0.76, h / 2 - 0.012), (0, h / 2 - 0.012)]
    b.use("Coin").p.lathe(prof, sides=14, color="").smooth()
    b.tone(lambda co, n: 0.74 + 0.22 * max(0, n.z) + (0.06 if math.hypot(co.x, co.y) > r * 0.78 else 0))
    b.use("Coin").raw([(x, y, h / 2 - 0.004) for x, y in market.star(r * 0.52)], [tuple(range(10))], [0.99] * 10, out=(0, 0, 1))
    b.use("Coin").raw([(r * 0.92 * math.cos(t), r * 0.92 * math.sin(t), -h / 2) for t in [math.tau * i / 14 for i in range(14)]], [tuple(range(14))], [0.6] * 14, out=(0, 0, -1))


def note(b):
    """One banknote, a little curled: paper, a printed frame and an oval with a heart."""
    w, h, d = NOTE
    xs = [-w / 2 + w * i / 6 for i in range(7)]
    curl = lambda x: 0.022 * (abs(x) / (w / 2)) ** 2 - 0.008
    for z, look, u in ((0.004, 1, 0.94), (-0.004, -1, 0.62)):
        V = [(x, s * d / 2, curl(x) + z) for x in xs for s in (-1, 1)]
        b.use("Paper").raw(V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(6)], [u] * 14, out=(0, 0, look), smooth=True)
    e = lambda x, y: (x, y, curl(x) + 0.008)
    for s in (-1, 1):
        V = [e(x, s * (d / 2 - g)) for x in xs[1:-1] for g in (0.045, 0.075)]
        b.use("Print").raw(V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(4)], [0.88] * 10, out=(0, 0, 1))
        b.raw([e(s * (w / 2 - g), y) for g in (0.09, 0.05) for y in (-d / 2 + 0.045, d / 2 - 0.045)], [(0, 1, 3, 2)], [0.88] * 4, out=(0, 0, 1))
    b.use("Trim").raw([(0.115 * math.cos(t), 0.115 * math.sin(t), 0.006) for t in [math.tau * i / 14 for i in range(14)]], [tuple(range(14))], [0.97] * 14, out=(0, 0, 1))
    b.use("Print").raw([(x, y, 0.010) for x, y in furnish.heart(0.13, 0, 0, 12)], [tuple(range(12))], [0.86] * 12, out=(0, 0, 1))


def stack(b):
    """A bundle of notes held by a paper band; the cut edges show its layers."""
    w, h, d = STACK
    n = 4
    for i in range(n):
        q = 1 - 0.02 * (i % 2)
        z0, z1 = -h / 2 + h * i / n, -h / 2 + h * (i + 1) / n - 0.008
        P = [(x, y) for x, y in rrect(w / 2 * q, d / 2 * q, 0.03, 1)]
        m = len(P)
        V = [(x, y, z) for z in (z0, z1) for x, y in P]
        b.use("Paper").raw(V, [(j, (j + 1) % m, m + (j + 1) % m, m + j) for j in range(m)], [0.66 + 0.05 * i] * m + [0.92] * m, out=lambda c: (c.x, 2 * c.y, 0))
        if i in (0, n - 1):
            b.raw(V[m:] if i else V[:m], [tuple(range(m))], [0.93 if i else 0.6] * m, out=(0, 0, 1 if i else -1))
        else:
            b.raw(V[m:], [tuple(range(m))], [0.5] * m, out=(0, 0, 1))
    top = h / 2 - 0.008 + 0.004
    for s in (-1, 1):
        x = s * w * 0.31
        b.use("Print").raw([(x - 0.07, -d * 0.36, top), (x + 0.07, -d * 0.36, top), (x + 0.07, d * 0.36, top), (x - 0.07, d * 0.36, top)], [(0, 1, 2, 3)], [0.88] * 4, out=(0, 0, 1))
    b.use("Trim").board((w * 0.24, d + 0.02, h + 0.012), (0, 0, -h / 2 - 0.004), bevel=0.012).coat(0.93, 0.99)
    b.use("Berry").raw([(x, y, h / 2 + 0.012) for x, y in furnish.heart(0.10, 0, 0, 12)], [tuple(range(12))], [0.88] * 12, out=(0, 0, 1))


# ---- the shelf

def curve(points, k=5):
    """A smooth line through (y, z) points."""
    P = [Vector(q) for q in points]
    P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    out = []
    for a, p, q, d in zip(P, P[1:], P[2:], P[3:]):
        for i in range(k):
            t = i / k
            v = 0.5 * (2 * p + (q - a) * t + (2 * a - 5 * p + 4 * q - d) * t * t + (3 * p - a - 3 * q + d) * t ** 3)
            out.append((v.x, v.y))
    return out + [tuple(P[-2])]


def crest(x):
    """Height of the painted back above the floor: a low wave, highest in the middle."""
    q = abs(x) / (SW / 2 - SIDE)
    return 4.30 + 0.42 * math.cos(math.pi * min(1, q)) if q < 1 else 3.88


def shelf(b):
    half, inner = SD / 2, SW - 2 * SIDE
    # sides: one curved board each, feet cut from the same plank
    foot = [(0.52 * math.cos(t), 0.17 * math.sin(t)) for t in [math.pi * i / 7 for i in range(8)]]
    front = curve([(-half, 0.72), (-half + 0.03, 1.10), (-half + 0.20, 1.95), (-half + 0.27, 2.85), (-half + 0.24, 3.52), (-half + 0.34, 3.86), (-half + 0.70, 4.02), (0.20, 4.06), (0.86, 4.20), (1.22, 4.34), (half - 0.05, 4.22), (half, 4.02)], 3)
    outline = [(half, 0.0)] + [(y, z) for y, z in foot] + [(-half, 0.0)] + front
    for s in (-1, 1):
        b.use("Timber").cutout(outline, SIDE, at=(s * (SW / 2 - SIDE / 2), 0, 0), rot=(0, 0, 90), bevel=0.065, row=1 + s, flip=0.5 + 0.4 * s)
    # tiers: thick boards with a round front edge, let into the sides
    for top, y0, row in ((LOW, -half + 0.10, 0), (HIGH, -half + 0.34, 1)):
        y1 = half - 0.16
        slab(b, [(inner / 2 + 0.03, y1), (-inner / 2 - 0.03, y1), (-inner / 2 - 0.03, y0), (inner / 2 + 0.03, y0)], top - 0.22, 0.22, 0.075, "Timber", row=row)
        scallops(b, [(-inner / 2 + 0.02, y0 + 0.10), (inner / 2 - 0.02, y0 + 0.10)], top - 0.20, 0.13, 0.43, off=0.03)
    b.use("Timber").board((inner, 0.12, 0.20), (0, -half + 0.34, 0.12), bevel=0.03, row=2)  # toe rail behind the scallops
    # painted back: boards from the lower tier to the crest, finished on both sides
    n = 12
    w = inner / n
    for i in range(n):
        x = -inner / 2 + w * (i + 0.5)
        x0, x1 = x - w / 2 + 0.006, x + w / 2 - 0.006
        b.use("Accent").cutout([(x0, 0.10), (x1, 0.10), (x1, crest(x1)), (x, crest(x)), (x0, crest(x0))], 0.12, at=(0, half - 0.18, 0), bevel=0.03)
        b.tone(lambda co, nn: (0.86 if abs(nn.y) > 0.9 else 0.99) - 0.14 * math.exp(-((co.z - LOW) / 0.22) ** 2) - 0.16 * math.exp(-((co.z - UNDER) / 0.24) ** 2) * (co.z < UNDER + 0.05) - 0.10 * math.exp(-((co.z - HIGH) / 0.22) ** 2) * (co.z > HIGH - 0.05) + 0.015 * ((i * 7) % 3 - 1))
    line = [-inner / 2 + inner * i / 16 for i in range(17)]  # a core behind the joints, so no light comes through
    b.use("Accent").cutout([(-inner / 2, 0.14), (inner / 2, 0.14)] + [(x, crest(x)) for x in reversed(line)], 0.05, at=(0, half - 0.18, 0), bevel=0.005).tone(0.34)
    # crest: a round rail that follows the wave
    pts = [(-inner / 2 - 0.02 + (inner + 0.04) * i / 24) for i in range(25)]
    tube(b, [(x, half - 0.18, crest(x) + 0.03) for x in pts], (0.085, 0.13), "Timber", sides=8, up=(0, 1, 0), square=3.0, tone=lambda co, nn: 0.72 + 0.22 * max(0, nn.z) - 0.12 * max(0, -nn.z))
    # the mark: a round wooden plate with the bear on both sides
    for look in (-1, 1):
        y = half - 0.18 + look * 0.08
        b.use("Timber").cutout(furnish.rounded(0.40, 0.40, 24, 2.0), 0.09, at=(0, y, 4.22), bevel=0.03)
    bear(b, (0, half - 0.18 - 0.14, 4.20), 1.45, "Trim")
    m2 = b.mark()
    bear(b, (0, 0, 0), 1.45, "Trim", look=1)
    b.place(m2, Matrix.Translation((0, half - 0.18 + 0.14, 4.20)))
    # one checked cushion for every plushie
    for x, y, z in SPOT["Shelf"].values():
        b.use("Accent").cushion(1.04, 0.92, 0.055, (x, y, z - MAT + 0.002), tile="gingham", n=24, e=4.6, dome=0.08)


def build(name, accent=None):
    b = arch.Build(name, {**TINT, "Accent": accent or ACCENT.get(name, ACCENT["Checkout"])}, seed=7)
    {"Checkout": counter, "Drawer": drawer, "Key": sale_key, "CashCoin": coin, "CashNote": note, "CashStack": stack, "Shelf": shelf}[name](b)
    return b.finish(BUDGET[name])
