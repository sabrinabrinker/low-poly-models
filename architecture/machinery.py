"""The two machines of Build a Plushie Factory: sewing workbench and sewing station.
Requirements: references/machinery-standards.md (user, 2026-12-24). The mint look of the machine is
approved in general; basket, mat and the larger sewing area wait for the user's yes.

  Workbench  drawers, open shelf and pegboard; a big lined basket for everything loose, a large
             cutting mat where cloth unrolls and the raw kit is put together
  Sewing     one long table, seen from the front: input tray right (next to the bench), sewing
             machine, output shelf left with room for four plushies on two levels
  Needle, Lever, Wheel, Spool, Cloth   the working parts, each on its own origin so the game moves it
  Bundle     the raw kit: a soft parcel of the recipe's cloth, tied with ribbon
  Sheet      a length of cloth rolled out on the mat; Print... is what a patterned cloth has on it

Original designs. Front to -Y, floor at 0. SPOT says where the game puts things; the sidecar carries
it to Roblox, so model, game and stand-ins agree. Two colours can be changed: Timber and Accent.
"""
import math

import market
from furnish_shapes import parcel, tube
from mathutils import Matrix, Vector

from lowpoly import architecture as arch
from lowpoly import furnish

TINT = {"Timber": "#D9A76C", "Accent": "#8FBC9F", "Trim": "#FCF5E6", "Rose": "#E8A5AE", "Honey": "#EABF72", "Metal": "#8E8A88", "Straw": "#DDB06F", "Cloth": "#F0B4C3", "Thread": "#F0B4C3",
        "Berry": "#D9666B", "Leaf": "#8FB57C", "Ink": "#4B4450", "Lamp": "#FFE9AE", "Half": "#EFC4BA"}
TOP = 3.0  # both work surfaces
PRINTS = ("PrintStrawberry", "PrintCow", "PrintGingham", "PrintFloral", "PrintStar", "PrintFleece")  # named after the rolls of architecture/market.py
PIECES = ("Workbench", "Sewing", "Needle", "Lever", "Wheel", "Spool", "Cloth", "Bundle", "Sheet") + PRINTS
BUDGET = {"Workbench": 7000, "Sewing": 6500, "Needle": 200, "Lever": 120, "Wheel": 700, "Spool": 600, "Cloth": 900, "Bundle": 1200, "Sheet": 300, **{n: 500 for n in PRINTS}}
FOOTPRINT = {"Workbench": (6.0, 3.0), "Sewing": (11.5, 3.0)}

# ---- where the game puts things: x, y, z
BASKET = (-1.42, -0.24)  # middle; half sizes at the rim, height
OVAL = (1.30, 0.96, 0.84)
MAT = (1.44, -0.28)
MAT_HALF = (1.42, 1.00)
NEEDLE, FORE = 0.62, -0.16  # the needle comes out of the front of the head, so nobody loses sight of it
SPOT = {
    "Workbench": {"Basket": (*BASKET, TOP + 0.36), "Mat": (*MAT, TOP + 0.06), "Bundle": (*MAT, TOP + 0.06)},
    "Sewing": {
        "Bundle": (4.62, -0.76, 3.10),
        **{f"Material{i + 1}": (3.98 + 0.64 * (i % 3), 0.30 + 0.70 * (i // 3), 3.24 + 0.34 * (i // 3)) for i in range(6)},
        "Needle": (NEEDLE, FORE, 3.76), "Lever": (NEEDLE, -0.45, 4.74), "Wheel": (3.35, 0.05, 4.62), "Spool": (2.10, 0.05, 5.56), "Cloth": (NEEDLE, FORE, 3.455),
        # nearest the needle first, table before the shelf below it
        "Output1": (-1.525, 0.0, 3.05), "Output2": (-4.225, 0.0, 3.05), "Output3": (-1.525, 0.0, 0.47), "Output4": (-4.225, 0.0, 0.47),
        "Progress": (NEEDLE, 0.0, 6.55),
    },
}
# What lies in the basket and on the mat, for one to six things: x, y from the spot, and the width of
# each. Loose things lie round the basket's middle; cloth lies side by side, never one on another.
LAYOUT = {
    "Basket": [
        [(0.0, 0.0, 1.36)],
        [(-0.50, 0.02, 1.00), (0.50, 0.02, 1.00)],
        [(-0.55, 0.20, 0.84), (0.55, 0.20, 0.84), (0.0, -0.28, 0.84)],
        [(-0.64, 0.02, 0.74), (0.64, 0.02, 0.74), (0.0, 0.34, 0.74), (0.0, -0.34, 0.74)],
        [(-0.70, 0.12, 0.66), (0.70, 0.12, 0.66), (0.0, 0.38, 0.66), (-0.36, -0.36, 0.66), (0.36, -0.36, 0.66)],
        [(-0.66, 0.26, 0.62), (0.0, 0.34, 0.62), (0.66, 0.26, 0.62), (-0.66, -0.26, 0.62), (0.0, -0.36, 0.62), (0.66, -0.26, 0.62)],
    ],
    "Mat": [
        [(0.0, 0.0, 1.40)],
        [(-0.68, 0.0, 1.27), (0.68, 0.0, 1.27)],
        [(-0.92, 0.0, 0.88), (0.0, 0.0, 0.88), (0.92, 0.0, 0.88)],
        *[[(-0.92 + 0.92 * (i % 3), 0.49 - 0.98 * (i // 3), 0.70) for i in range(n)] for n in (4, 5, 6)],
    ],
}
SHEET = (1.2, 0.80, 0.55, 0.62)  # a length of cloth: width, front edge, back edge, middle of what is left on the roll
SIZE = {"Material": (0.58, 0.60, 0.92), "Bundle": (1.30, 1.10, 0.80), "Output": (2.70, 2.70, 2.24)}  # room at a place: width, depth, height
FEED = (0.70, -0.70)  # the cloth's way under the needle, from right to left
SEAM = (0.09, 2.2)  # the seam's line on the cloth: y = high * sin(wave * x); the needle follows it
STITCHES = (-0.52, 0.0, 0.52)  # where on it the stitch check stops
SWAY = 0.18  # how far the cloth slides to both sides of a stitch point during the check
VIEW = {  # what the close-up camera frames
    "Workbench": {"at": (0.0, -0.22, 3.50), "size": (6.0, 2.45), "pitch": 35},
    "Sewing": {"at": (2.55, 0.0, 4.62), "size": (6.7, 3.45), "pitch": 18},
    "Stitch": {"at": (0.55, -0.45, 3.80), "size": (3.9, 1.8), "pitch": 24},
}
SOLID = {
    "Workbench": [((0, 0, 1.5), (6.0, 3.0, 3.0)), ((0, 1.36, 4.35), (6.0, 0.28, 2.7))],
    "Sewing": [((0, 0, 1.5), (11.5, 3.0, 3.0)), ((1.8, 0.05, 4.3), (3.8, 1.9, 2.6))],
}


# ---- shared joinery

def drawers(b, x0, x1, y, z0, z1, n):
    """A chest: timber carcass, painted fronts with a light edge, one turned knob each."""
    w, m = x1 - x0, (x0 + x1) / 2
    b.use("Timber")
    for x in (x0 + 0.09, x1 - 0.09):
        b.board((0.18, 2.5, z1 - z0), (x, 0.05, z0), bevel=0.04, row=1)
    b.board((w - 0.3, 2.3, 0.14), (m, 0.1, z0 + 0.02), bevel=0, row=0)
    b.board((w - 0.3, 0.12, z1 - z0 - 0.1), (m, 1.18, z0 + 0.1), bevel=0, row=2)
    gap, h = 0.06, (z1 - z0 - 0.16) / n
    for i in range(n):
        z = z0 + 0.12 + i * h
        b.use("Accent").board((w - 0.40, 0.16, h - gap), (m, y, z), bevel=0.05).coat(0.80, 0.97)
        b.board((w - 0.34, 2.0, h - gap - 0.1), (m, y + 1.06, z + 0.02), bevel=0).tone(0.42)
        b.use("Trim").turned([(0.06, 0, 0.6), (0.06, 0.08, 0.7), (0.13, 0.11, 0.95), (0.12, 0.17, 0.99), (0.0, 0.20, 0.95)], (m, y - 0.07, z + (h - gap) / 2), sides=10, rot=(90, 0, 0))


def tabletop(b, w, deep=3.0, thick=0.28):
    """Three broad boards in a frame of one more board at each end."""
    b.use("Timber")
    for i in range(3):
        b.board((w - 0.9, deep / 3 - 0.015, thick), (0, (i - 1) * deep / 3, TOP - thick), bevel=0.045, row=i)
    for s in (-1, 1):
        b.board((0.46, deep, thick), (s * (w / 2 - 0.23), 0, TOP - thick), bevel=0.06, row=1)


def disc(b, at, r, h, ch, tone=0.84, sides=16):
    b.use(ch).p.lathe([(r, 0), (r, h * 0.55), (r - 0.04, h), (r - 0.10, h - 0.012), (0, h - 0.012)], sides=sides, at=at, color="").smooth()
    b.tone(lambda co, n: tone + (0.13 if math.hypot(co.x - at[0], co.y - at[1]) > r - 0.09 and co.z > at[2] + h * 0.4 else 0) - (0.2 if co.z < at[2] + 0.01 else 0))


def ring(b, at, r, thick, ch, axis="y", sides=12, turn=0.0, squash=1.0):
    """A closed round handle: a tube round a circle."""
    x, y, z = at
    pts = []
    for i in range(sides):
        a = math.tau * i / sides + turn
        q = (r * math.cos(a), r * squash * math.sin(a))
        pts.append((x + q[0], y, z + q[1]) if axis == "y" else (x + q[0], y + q[1], z) if axis == "z" else (x, y + q[0], z + q[1]))
    tube(b, pts, thick, ch, closed=True, sides=6)


def shears(b, at, s, turn=0.0, hang=True):
    """Fabric shears, hanging points down (hang) or lying flat."""
    mark = b.mark()
    for g in (-1, 1):
        blade = [(g * -0.02, -0.95), (g * 0.13, -0.10), (g * 0.10, 0.16), (g * -0.10, 0.12), (g * -0.08, -0.10)]
        b.use("Metal").cutout([(x, z) for x, z in blade], 0.05, at=(0, 0.03 * g, 0), bevel=0.015).coat(0.94, 0.99)
        ring(b, (g * 0.20, 0.03 * g, 0.42), 0.17, 0.052, "Rose", squash=1.35, sides=10)
        tube(b, [(g * 0.03, 0.03 * g, 0.10), (g * 0.10, 0.03 * g, 0.22)], 0.06, "Rose", sides=6)
    b.use("Honey").turned([(0.06, 0, 0.8), (0.05, 0.03, 0.98), (0, 0.035, 0.9)], (0, -0.055, -0.02), sides=8, rot=(90, 0, 0))
    M = Matrix.Translation(at) @ Matrix.Rotation(math.radians(turn), 4, "Z" if not hang else "Y")
    if not hang:
        M = M @ Matrix.Rotation(math.radians(-90), 4, "X")
    b.place(mark, M @ Matrix.Scale(s, 4))


# ---- the workbench

def workbench(b):
    b.use("Timber")
    for x0, x1 in ((-2.85, -0.95), (0.95, 2.85)):  # feet, so a shadow line separates the bench from the floor
        for x in (x0 + 0.2, x1 - 0.2):
            for y in (-1.0, 1.1):
                b.board((0.34, 0.34, 0.24), (x, y, 0), bevel=0.05, row=1)
    drawers(b, -2.85, -0.95, -1.22, 0.24, TOP - 0.28, 3)
    # open shelf on the other side: folded cloth and a basket of offcuts
    for x in (1.04, 2.76):
        b.use("Timber").board((0.18, 2.5, TOP - 0.52), (x, 0.05, 0.24), bevel=0.04, row=1)
    b.board((1.6, 0.12, TOP - 0.6), (1.9, 1.18, 0.30), bevel=0, row=2)
    for z in (0.30, 1.50):
        b.use("Timber").board((1.62, 2.3, 0.16), (1.9, 0.02, z), bevel=0.04, row=0)
    market.folded(b, (1.9, -0.05, 0.46), 1.30, 1.70, 2, ("Rose", "Trim"), h=0.30)
    market.folded(b, (1.9, -0.05, 1.66), 1.30, 1.70, 3, ("Accent", "Trim", "Honey"), h=0.26)
    # knee space: a back board and a foot rail tie the two sides together
    b.use("Timber").board((1.96, 0.14, 1.5), (0, 1.12, 1.15), bevel=0.04, row=2)
    b.board((1.96, 0.26, 0.22), (0, 0.55, 0.42), bevel=0.05, row=0)
    tabletop(b, 6.0)
    basket(b, (*BASKET, TOP), *OVAL)
    # cutting mat with its grid: cloth unrolls here, and here everything becomes one bundle
    (mx, my), (mw, md) = MAT, MAT_HALF
    b.use("Accent").cutout(furnish.rounded(mw, md, 28, 8), 0.06, at=(mx, my, TOP + 0.02), rot=(-90, 0, 0), bevel=0.02).coat(0.72, 0.9)
    z = TOP + 0.054
    for i in range(-3, 4):
        x = mx + i * 0.40
        b.use("Trim").raw([(x - 0.012, my - md + 0.12, z), (x + 0.012, my - md + 0.12, z), (x + 0.012, my + md - 0.12, z), (x - 0.012, my + md - 0.12, z)], [(0, 1, 2, 3)], [0.86] * 4, out=(0, 0, 1))
    for j in range(-2, 3):
        y = my + j * 0.40
        b.raw([(mx - mw + 0.12, y - 0.012, z), (mx + mw - 0.12, y - 0.012, z), (mx + mw - 0.12, y + 0.012, z), (mx - mw + 0.12, y + 0.012, z)], [(0, 1, 2, 3)], [0.86] * 4, out=(0, 0, 1))
    # pegboard, quiet behind the ingredients; tools hang above them
    b.use("Timber")
    for s in (-1, 1):
        b.board((0.26, 0.26, 2.42), (s * 2.86, 1.36, TOP), bevel=0.05, row=1)
    b.board((5.5, 0.22, 0.2), (0, 1.36, TOP), bevel=0.04, row=0)
    crest = [(-3.0, 0), (3.0, 0), (3.0, 0.24), (2.6, 0.30), (1.5, 0.42), (0, 0.50), (-1.5, 0.42), (-2.6, 0.30), (-3.0, 0.24)]
    b.cutout(crest, 0.30, at=(0, 1.35, TOP + 2.36), bevel=0.05, row=2)
    b.use("Trim").board((5.5, 0.12, 2.2), (0, 1.40, TOP + 0.18), bevel=0).coat(0.90)
    for i in range(9):
        for j in range(3):
            x, zz = -2.48 + 0.62 * i, TOP + 0.98 + 0.55 * j
            b.use("Timber").raw([(x + 0.045 * math.cos(t), 1.335, zz + 0.045 * math.sin(t)) for t in [math.tau * k / 6 for k in range(6)]], [tuple(range(6))], [0.18] * 6, out=(0, -1, 0))
    shears(b, (1.74, 1.22, TOP + 1.90), 0.78, 8)
    # a rail of thread reels
    b.use("Timber").board((2.3, 0.42, 0.12), (-1.25, 1.12, TOP + 1.42), bevel=0.03, row=0)
    for i, ch in enumerate(("Rose", "Honey", "Accent", "Trim")):
        market.spool(b, (-2.05 + 0.53 * i, 1.12, TOP + 1.54), 0.20, 0.50, ch, 10, 3)
    # wooden rule and a loop of measuring tape
    b.use("Honey").board((0.24, 0.05, 1.45), (0.72, 1.29, TOP + 0.80), bevel=0.02).coat(0.88, 0.98)
    for k in range(9):
        b.use("Timber").raw([(0.61, 1.262, TOP + 0.90 + 0.155 * k), (0.61 + (0.14 if k % 2 == 0 else 0.09), 1.262, TOP + 0.90 + 0.155 * k), (0.61 + (0.14 if k % 2 == 0 else 0.09), 1.262, TOP + 0.925 + 0.155 * k), (0.61, 1.262, TOP + 0.925 + 0.155 * k)], [(0, 1, 2, 3)], [0.15] * 4, out=(0, -1, 0))
    for x, zz in ((0.72, TOP + 2.32), (1.74, TOP + 2.30)):
        b.use("Timber").turned([(0.05, 0, 0.6), (0.05, 0.16, 0.8), (0.08, 0.18, 0.95), (0, 0.22, 0.9)], (x, 1.34, zz), sides=8, rot=(90, 0, 0))
    # small helpers behind basket and mat, out of the hands' way
    pincushion(b, (-2.56, 0.84, TOP))
    x, y, z = 2.58, 0.98, TOP
    b.use("Trim").p.lathe([(0.19, 0), (0.22, 0.03), (0.24, 0.42), (0.26, 0.46), (0.23, 0.47), (0.20, 0.40), (0, 0.38)], sides=14, at=(x, y, z), color="").smooth()
    b.tone(lambda co, n: 0.80 + 0.16 * max(0, n.z) + 0.03 * n.x)
    for dx, dy, lean, ch, h in ((-0.08, 0.03, -7, "Honey", 0.92), (0.09, 0.02, 9, "Rose", 0.80), (0.0, -0.09, 3, "Accent", 0.72)):
        a = math.radians(lean)
        top = (x + dx + h * math.sin(a), y + dy, z + h * math.cos(a))
        tube(b, [(x + dx, y + dy, z + 0.30), top], 0.045, ch, sides=6)
        tube(b, [top, (top[0] + 0.10 * math.sin(a), top[1], top[2] + 0.10 * math.cos(a))], [(0.045, 0.045), (0.012, 0.012)], "Timber", sides=6)
    x, y = 1.96, 0.98  # measuring tape: a roll with its loose end
    b.use("Honey").turned([(0.22, 0, 0.7), (0.24, 0.03, 0.9), (0.24, 0.22, 0.95), (0.21, 0.25, 0.98), (0.10, 0.25, 0.8), (0.08, 0.21, 0.4), (0, 0.21, 0.3)], (x, y, TOP), sides=16)
    b.board((0.40, 0.03, 0.20), (x - 0.30, y - 0.225, TOP + 0.01), bevel=0.01).coat(0.90, 0.98)


def oval(a, c, n, at=(0, 0, 0), k=1.0):
    return [(at[0] + a * k * math.cos(math.tau * i / n), at[1] + c * k * math.sin(math.tau * i / n), at[2]) for i in range(n)]


def weave(b, at, a, c, h):
    """The basket's wall: willow over and under, a little narrower at the foot."""
    x, y, z = at
    n, prof, rows = 30, [(0.86, 0.0), (0.95, 0.45), (1.0, 0.95)], 0.5
    V, F, U, W = [], [], [], []
    for i in range(n):
        for k in range(2):
            j, t = len(V), (i % 3) / 3
            lo, hi = oval(a, c, n, (x, y, z + h * prof[k][1]), prof[k][0]), oval(a, c, n, (x, y, z + h * prof[k + 1][1]), prof[k + 1][0])
            V += [lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]]
            F.append((j, j + 1, j + 2, j + 3))
            U += [t, t + 1 / 3, t + 1 / 3, t]
            W += [k * (1 - rows), k * (1 - rows), k * (1 - rows) + rows, k * (1 - rows) + rows]
    b.use("Straw").raw(V, F, U, W, out=lambda m: (m.x - x, m.y - y, 0), tile="wicker")


def basket(b, at, a, c, h):
    """A big open basket, lined with cloth that folds over the rim and is tied in front. The
    lining's floor lies high, so what falls in stays in sight over the rim."""
    x, y, z = at
    n = 30
    tube(b, oval(a * 0.86, c * 0.86, 20, (x, y, z + 0.05)), 0.06, "Straw", closed=True, sides=6)
    weave(b, (x, y, z + 0.04), a - 0.03, c - 0.03, h - 0.10)
    floor = 0.33  # below SPOT Basket by the cushion's crown
    rings = [(1.0, h - 0.04), (0.90, h - 0.16), (0.84, floor + 0.10), (0.70, floor), (0.35, floor + 0.03)]
    V = [q for k, t in rings for q in oval(a, c, n, (x, y, z + t), k)] + [(x, y, z + floor + 0.03)]
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(rings) - 1) for i in range(n)]
    F += [((len(rings) - 1) * n + i, (len(rings) - 1) * n + (i + 1) % n, len(V) - 1) for i in range(n)]
    shade = [0.92, 0.80, 0.70, 0.78, 0.86]
    U = [shade[j] + 0.03 * math.sin(i * 2.1) for j in range(len(rings)) for i in range(n)] + [0.87]
    b.use("Trim").raw(V, F, U, out=lambda m: (x - m.x, y - m.y, 0.9), smooth=True)
    # the lining rolled over the rim, soft and a little uneven
    rim = [(px, py, pz + 0.012 * math.sin(i * 1.7)) for i, (px, py, pz) in enumerate(oval(a, c, n, (x, y, z + h - 0.06)))]
    tube(b, rim, [(0.085 + 0.012 * math.sin(i * 2.3), 0.155 + 0.02 * math.sin(i * 1.3 + 1)) for i in range(n)], "Trim", closed=True, sides=8, up=(0, 0, 1), tone=lambda co, nn: 0.80 + 0.18 * max(0, nn.z) - 0.12 * max(0, -nn.z) + 0.05 * math.sin(9 * math.atan2(co.y - y, co.x - x)))
    bow(b, (x, y - c - 0.13, z + h - 0.10), 1.0)


def bow(b, at, s):
    """Two full loops, a knot and two ends that hang down the front."""
    x, y, z = at
    for g in (-1, 1):
        b.use("Trim").p.sphere(r=0.21 * s, detail=1, at=(x + g * 0.21 * s, y - 0.02, z + 0.02), rot=(0, g * -12, 0), scale=(1.15, 0.42, 0.74), color="").smooth()
        b.tone(lambda co, n: 0.82 + 0.14 * n.z + 0.03 * -n.y)
        end = [(x + g * 0.05 * s, y - 0.02, z - 0.05 * s), (x + g * 0.15 * s, y + 0.02, z - 0.24 * s), (x + g * 0.27 * s, y + 0.045, z - 0.42 * s)]
        tube(b, end, [(0.05 * s, 0.025), (0.075 * s, 0.025), (0.095 * s, 0.02)], "Trim", sides=6, up=(0, -1, 0.2))
    b.use("Trim").p.sphere(r=0.085 * s, detail=1, at=(x, y - 0.05, z), scale=(1, 0.8, 1.05), color="").smooth()
    b.tone(lambda co, n: 0.86 + 0.12 * n.z)


def pincushion(b, at):
    x, y, z = at
    b.use("Timber").turned([(0.34, 0, 0.6), (0.40, 0.05, 0.95), (0.38, 0.14, 0.9), (0.30, 0.16, 0.5)], at, sides=14)
    b.use("Rose").p.lathe([(0.26, 0.12), (0.37, 0.24), (0.36, 0.38), (0.24, 0.48), (0.08, 0.50), (0, 0.46)], sides=14, at=at, color="").smooth()
    b.tone(lambda co, n: 0.66 + 0.26 * max(0, n.z) + 0.06 * abs(math.sin(3 * math.atan2(co.y - y, co.x - x))))
    for i, ch in enumerate(("Honey", "Trim", "Accent")):
        a, q = 0.7 + 2.1 * i, 0.17
        p = Vector((x + q * math.cos(a), y + q * math.sin(a), z + 0.40))
        t = p + Vector((0.10 * math.cos(a), 0.10 * math.sin(a), 0.26))
        tube(b, [tuple(p), tuple(t)], 0.014, "Metal", sides=4)
        b.use(ch).p.sphere(r=0.055, detail=1, at=tuple(t), color="").smooth()
        b.tone(lambda co, n: 0.8 + 0.18 * n.z)


# ---- the sewing station

def station(b):
    # output shelf, left: two levels, four places, nothing between neighbours
    b.use("Timber")
    for x in (-5.67, -0.08):
        b.board((0.14, 2.80, TOP - 0.28), (x, 0, 0), bevel=0.05, row=1)
    b.board((5.48, 2.76, 0.16), (-2.875, 0, 0.26), bevel=0.04, row=0)
    b.use("Accent").board((5.48, 0.12, TOP - 0.42), (-2.875, 1.36, 0.16), bevel=0).coat(0.80)
    for i in range(1, 6):  # joints of the back boards
        x = -5.60 + 5.45 * i / 6
        b.raw([(x - 0.02, 1.296, 0.42), (x + 0.02, 1.296, 0.42), (x + 0.02, 1.296, 2.72), (x - 0.02, 1.296, 2.72)], [(0, 1, 2, 3)], [0.45] * 4, out=(0, -1, 0))
    b.use("Timber").board((5.48, 0.14, 0.30), (-2.875, -1.32, 0.0), bevel=0.04, row=2)
    tabletop(b, 11.5)
    for n in range(1, 5):  # a soft mat for every plushie
        x, y, z = SPOT["Sewing"][f"Output{n}"]
        b.use("Rose" if n in (1, 4) else "Trim").cutout(furnish.rounded(1.24, 1.20, 24, 6), 0.05, at=(x, y, z - 0.025), rot=(-90, 0, 0), bevel=0.02).coat(0.88, 0.98)
    # a low gallery keeps the upper pair on the table
    b.use("Trim")
    b.board((5.44, 0.12, 0.34), (-2.92, 1.42, TOP - 0.01), bevel=0.04).coat(0.9)
    b.board((0.12, 2.84, 0.34), (-5.68, 0.06, TOP - 0.01), bevel=0.04).coat(0.9)

    # knee space with a foot pedal, drawers under the input tray
    b.use("Timber").board((3.5, 0.14, 1.7), (1.75, 1.30, 1.0), bevel=0.04, row=2)
    b.board((3.5, 0.24, 0.24), (1.75, 1.10, 0.30), bevel=0.05, row=0)
    b.use("Accent").beam([((1.9, -0.55, 0.10), 0.62, 0.10), ((1.9, 0.35, 0.34), 0.62, 0.10)], (1, 0, 0), (0, -0.25, 1), bevel=0.05).coat(0.80, 0.97)
    for k in range(4):
        b.use("Trim").board((0.9, 0.06, 0.04), (1.9, -0.40 + 0.2 * k, 0.225 + 0.0535 * k), bevel=0).coat(0.9)
    tube(b, [(1.9, 0.33, 0.30), (1.9, 0.75, 0.10), (1.9, 1.15, 0.10)], 0.05, "Metal", sides=6)
    for x in (3.72, 5.5):
        for y in (-1.0, 1.1):
            b.use("Timber").board((0.34, 0.34, 0.24), (x, y, 0), bevel=0.05, row=1)
    drawers(b, 3.52, 5.70, -1.22, 0.24, TOP - 0.28, 3)

    # input tray, right: a mat for the bundle, six pads for what is in it
    b.use("Trim").board((2.14, 2.76, 0.08), (4.62, 0, TOP - 0.01), bevel=0.03).coat(0.86, 0.99)
    for x, y, w, d in ((4.62, 1.36, 2.14, 0.10), (4.62, -1.36, 2.14, 0.10), (5.64, 0, 0.10, 2.62), (3.60, 0, 0.10, 2.62)):
        b.board((w, d, 0.20), (x, y, TOP - 0.01), bevel=0.03).coat(0.92, 0.99)
    b.use("Rose").cutout(furnish.rounded(0.80, 0.54, 20, 5), 0.03, at=(4.62, -0.76, TOP + 0.085), rot=(-90, 0, 0), bevel=0.012).coat(0.86, 0.97)
    for y, h in ((0.30, 0.13), (1.00, 0.47)):  # two steps, so the bundle hides nothing
        b.use("Trim").board((2.02, 0.68, h), (4.62, y, TOP + 0.05), bevel=0.03).coat(0.90, 0.99)
    for i in range(6):
        x, y, z = SPOT["Sewing"][f"Material{i + 1}"]
        disc(b, (x, y, z - 0.05), 0.28, 0.05, "Accent", sides=12)
    machine(b)


def curve(points, k):
    """k steps between neighbours on a smooth line through the points: ((x, z), half size, half depth)."""
    P = [Vector(q) for q in points]
    P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    out = []
    for a, p, q, d in zip(P, P[1:], P[2:], P[3:]):
        for i in range(k):
            t = i / k
            out.append(0.5 * (2 * p + (q - a) * t + (2 * a - 5 * p + 4 * q - d) * t * t + (3 * p - a - 3 * q + d) * t ** 3))
    return [((v[0], v[1]), v[2], v[3]) for v in out + [P[-2]]]


def machine(b):
    """The machine itself: a broad bed to work on, and one continuous painted body from foot to needle head."""
    q = NEEDLE
    b.use("Accent").cutout(furnish.rounded(1.72, 0.95, 32, 5), 0.42, at=(1.74, 0.05, TOP + 0.21), rot=(-90, 0, 0), bevel=0.11)
    b.tone(lambda co, n: 0.80 + 0.14 * max(0, n.z) - 0.16 * max(0, TOP + 0.12 - co.z) / 0.12 + (0.10 if 0.3 < abs(n.z) < 0.95 else 0))
    b.use("Timber").cutout(furnish.rounded(1.80, 1.03, 28, 5), 0.10, at=(1.74, 0.05, TOP + 0.05), rot=(-90, 0, 0), bevel=0.03)
    # centre line and half sizes: along the line's plane, across it
    line = [((2.74, 3.36), 0.59, 0.60), ((2.74, 3.46), 0.52, 0.53)] + curve([(2.74, 3.62, 0.46, 0.48), (2.74, 4.14, 0.44, 0.46), (2.64, 4.72, 0.45, 0.45), (2.24, 5.07, 0.44, 0.44), (1.62, 5.14, 0.41, 0.43), (1.02, 5.02, 0.41, 0.42), (0.67, 4.68, 0.41, 0.42), (q, 4.17, 0.38, 0.41)], 3)
    tube(b, [(x, 0.05, z) for (x, z), _, _ in line], [(t, d) for _, t, d in line], "Accent", sides=16, up=(0, 1, 0), square=3.4, dome=0.07, tone=lambda co, n: 0.81 + 0.15 * max(0, n.z) - 0.16 * max(0, -n.z) + 0.03 * n.y)
    # a band of cream along the arm, on both sides
    for s in (-1, 1):
        b.use("Trim").cutout(furnish.rounded(0.52, 0.15, 20, 3), 0.05, at=(1.66, 0.05 + s * 0.43, 5.13), bevel=0.02).coat(0.90, 0.99)
        b.use("Rose").cutout(furnish.heart(0.19, 0, 0), 0.03, at=(1.66, 0.05 + s * 0.46, 5.13), bevel=0.01).coat(0.86, 0.95)
    # needle plate, presser foot right behind the needle (so the stitch stays in sight) and its bar
    b.use("Metal").cutout(furnish.rounded(0.44, 0.36, 16, 5), 0.03, at=(q, FORE + 0.03, TOP + 0.425), rot=(-90, 0, 0), bevel=0.012).coat(0.95, 0.99)
    tube(b, [(q, FORE + 0.21, 4.18), (q, FORE + 0.21, 3.64)], 0.05, "Metal", sides=6)
    for s in (-1, 1):
        b.use("Metal").board((0.10, 0.34, 0.045), (q + s * 0.115, FORE + 0.13, 3.575), bevel=0.012).coat(0.92, 0.99)
    b.board((0.33, 0.12, 0.11), (q, FORE + 0.21, 3.595), bevel=0.02).coat(0.90, 0.99)
    # slot the take-up lever moves in
    b.use("Metal").cutout(furnish.rounded(0.06, 0.30, 12, 4), 0.03, at=(q, -0.375, 4.68), bevel=0.01).coat(0.30, 0.5)
    # controls: a stitch dial shaped like a button, a small lever below
    dial = (2.74, -0.405, 4.40)
    b.use("Honey").p.lathe([(0.30, 0), (0.31, 0.05), (0.29, 0.10), (0.22, 0.085), (0, 0.08)], sides=18, at=dial, rot=(90, 0, 0), color="").smooth()
    b.tone(lambda co, n: 0.97 if math.hypot(co.x - dial[0], co.z - dial[2]) > 0.24 else 0.84)
    for i in range(4):
        a = math.tau * (i + 0.5) / 4
        cx, cz = dial[0] + 0.085 * math.cos(a), dial[2] + 0.085 * math.sin(a)
        b.use("Timber").raw([(cx + 0.032 * math.cos(t), dial[1] - 0.091, cz + 0.032 * math.sin(t)) for t in [math.tau * k / 6 for k in range(6)]], [tuple(range(6))], [0.1] * 6, out=(0, -1, 0))
    tube(b, [(2.74, -0.38, 3.82), (2.74, -0.56, 3.78)], 0.035, "Metal", sides=6)
    b.use("Rose").p.sphere(r=0.085, detail=1, at=(2.74, -0.59, 3.775), color="").smooth()
    b.tone(lambda co, n: 0.82 + 0.16 * n.z)
    # reel pin, thread guide, and the thread itself down to the needle
    x, y, z = SPOT["Sewing"]["Spool"]
    b.use("Metal").turned([(0.20, 0, 0.8), (0.20, 0.03, 0.98), (0.04, 0.035, 0.9), (0.04, 0.72, 0.9), (0.055, 0.76, 0.98), (0, 0.80, 0.9)], (x, y, z - 0.05), sides=10)
    ring(b, (1.0, 0.05, 5.62), 0.07, 0.018, "Metal", axis="x", sides=8)
    tube(b, [(1.0, 0.05, 5.38), (1.0, 0.05, 5.56)], 0.022, "Metal", sides=6)
    tube(b, [(x - 0.17, y - 0.10, z + 0.36), (1.0, 0.05, 5.62), (0.62, -0.36, 5.28), (q, -0.47, 5.0)], 0.014, "Thread", sides=4)
    tube(b, [(q, -0.40, 4.44), (q, -0.385, 4.14), (q, FORE - 0.10, 4.06)], 0.014, "Thread", sides=3)
    # wheel hub
    b.use("Metal").turned([(0.18, 0, 0.7), (0.18, 0.14, 0.9)], (3.13, 0.05, SPOT["Sewing"]["Wheel"][2]), sides=10, rot=(0, 90, 0))


# ---- the parts that move, each round its own origin

def needle(b):
    """Origin at the needle bar's rest height; it only goes up from there. Point just over the plate."""
    tube(b, [(0, 0, 0.50), (0, 0, 0.02)], 0.055, "Metal", sides=8)
    b.use("Metal").turned([(0.085, 0, 0.8), (0.085, 0.10, 0.98)], (0, 0, -0.02), sides=8)
    tube(b, [(0, 0, 0.0), (0, 0, -0.26), (0, 0, -0.32)], [(0.026, 0.026), (0.022, 0.022), (0.004, 0.004)], "Metal", sides=6)
    tube(b, [(0, -0.075, 0.30), (0, -0.10, 0.02), (0, -0.026, -0.20)], 0.013, "Thread", sides=4)


def lever(b):
    tube(b, [(0, 0.10, 0), (0, -0.02, 0.02)], 0.03, "Metal", sides=6)
    ring(b, (0, -0.045, 0.02), 0.055, 0.018, "Metal", sides=8)


def wheel(b):
    """Handwheel, axis along X: a rim, three spokes, a hub and the knob a hand turns it by."""
    ring(b, (0.0, 0, 0), 0.47, 0.095, "Accent", axis="x", sides=20)
    b.use("Metal").turned([(0.13, -0.10, 0.8), (0.14, 0.08, 0.98), (0.09, 0.12, 0.95), (0, 0.13, 0.9)], (0, 0, 0), sides=10, rot=(0, 90, 0))
    for i in range(3):
        a = math.tau * i / 3
        tube(b, [(0, 0.09 * math.cos(a), 0.09 * math.sin(a)), (0, 0.44 * math.cos(a), 0.44 * math.sin(a))], (0.045, 0.06), "Metal", sides=6, up=(1, 0, 0))
    b.use("Trim").turned([(0.05, 0, 0.6), (0.05, 0.05, 0.8), (0.085, 0.10, 0.97), (0.08, 0.22, 0.99), (0, 0.26, 0.95)], (0.07, 0, 0.47), sides=8, rot=(0, 90, 0))


def spool(b):
    market.spool(b, (0, 0, 0), 0.29, 0.62, "Thread", 14, 4)
    # one lighter winding runs up the reel, so its turning can be seen
    b.use("Trim").raw([(0.243 * math.sin(a), -0.243 * math.cos(a), z) for a, z in ((-0.35, 0.13), (-0.15, 0.13), (0.35, 0.48), (0.15, 0.48))], [(0, 1, 2, 3)], [0.98] * 4, out=(0, -1, 0))


def seam(x):
    return SEAM[0] * math.sin(SEAM[1] * x)


# the cloth's edges round the needle, and how low the table lies under the bed
LEFT, RIGHT, FRONT, BACK, LOW = -1.40, 0.74, -0.92 - FORE, 0.70, -0.385


def drape(x, y):
    """How far the cloth has sunk at a point: flat on the bed, down over its left and front edges, flat on the table."""
    def fall(d):  # d: studs past an edge of the bed
        t = min(1, max(0, d / 0.26))
        return t * t * (3 - 2 * t)
    return LOW * max(fall(LEFT - x), fall(FRONT - y))


def cloth(b):
    """A big piece of cloth on the machine: flat under the foot, falling over the bed's left and front
    edges onto the table. It keeps its shape along x, so it can slide from right to left."""
    xs = [LEFT - 0.72, LEFT - 0.46, LEFT - 0.26, LEFT - 0.17, LEFT - 0.09, LEFT, -0.95, -0.5, 0.0, 0.4, RIGHT]
    ys = [FRONT - 0.42, FRONT - 0.26, FRONT - 0.17, FRONT - 0.09, FRONT, -0.55, -0.15, 0.25, BACK]
    n, m = len(xs), len(ys)
    def P(i, k, d):
        x, y = xs[i], ys[k]
        z = drape(x, y)
        edge = 0.02 * math.sin(3.1 * x + 1.7 * y) if i in (0, n - 1) or k in (0, m - 1) else 0  # an edge cut by hand
        lift = 0.018 * math.sin(2.3 * x) * math.sin(2.9 * y + 1) if z < -0.36 or z == 0 and y < -0.4 else 0  # soft ripples, none near the needle
        return (x + (edge if i in (0, n - 1) else 0), y + (edge if k in (0, m - 1) else 0), z + max(0, lift) + d)
    V = [P(i, k, d) for d in (0.045, 0.0) for k in range(m) for i in range(n)]
    q = n * m
    F = [(k * n + i, k * n + i + 1, (k + 1) * n + i + 1, (k + 1) * n + i) for k in range(m - 1) for i in range(n - 1)]
    shade = [0.90 + 0.05 * math.sin(i * 1.9 + k) - (0.08 if -0.36 < V[k * n + i][2] - 0.045 < -0.02 else 0) for k in range(m) for i in range(n)]
    b.use("Cloth").raw(V[:q], F, shade, out=(-0.5, -0.6, 1), smooth=True)
    b.raw(V[q:], F, [0.45] * q, out=(0.5, 0.6, -1), smooth=True)
    edge = list(range(n)) + [k * n + n - 1 for k in range(1, m)] + [(m - 1) * n + i for i in range(n - 2, -1, -1)] + [k * n for k in range(m - 2, 0, -1)]
    e = len(edge)
    b.raw([V[i] for i in edge] + [V[i + q] for i in edge], [(i, (i + 1) % e, e + (i + 1) % e, e + i) for i in range(e)], [0.97] * e + [0.7] * e, out=lambda c: (c.x + 0.4, c.y + 0.2, 0), smooth=True)
    x = LEFT + 0.10  # the seam to be sewn, in running stitches
    while x < RIGHT - 0.14:
        dash(b, x, x + 0.12)
        x += 0.20


def dash(b, x0, x1, z=0.052):
    p, q = Vector((x0, seam(x0), z)), Vector((x1, seam(x1), z))
    s = (q - p).normalized().cross(Vector((0, 0, 1))) * 0.017
    b.use("Trim").raw([tuple(p + s), tuple(q + s), tuple(q - s), tuple(p - s)], [(0, 1, 2, 3)], [0.95] * 4, out=(0, 0, 1))


def bundle(b):
    """The raw recipe: cut cloth folded into a soft pile, tied with ribbon; the tag is a paper bear."""
    parcel(b, 0.60, 0.48, "Cloth", "Accent", "Honey")


def sheet(b):
    """A length of cloth rolled out on the mat. The roll it came from is the market's own model."""
    w, front, back, _ = SHEET
    xs, ys = [-w / 2 + w * i / 5 for i in range(6)], [-front, -front + 0.05, -0.45, -0.1, 0.25, back]
    def P(i, k, d):
        x, y = xs[i], ys[k]
        z = 0.03 if k == 0 else 0.045 if k == 1 else 0.034 + 0.012 * math.sin(5 * x) * math.sin(4 * y)
        return (x * (1 - 0.012 * math.cos(6 * y)), y + (0.012 * math.sin(7 * x) if k == 0 else 0), z * d)
    V = [P(i, k, d) for d in (1, 0) for k in range(6) for i in range(6)]
    F = [(k * 6 + i, k * 6 + i + 1, k * 6 + i + 7, k * 6 + i + 6) for k in range(5) for i in range(5)]
    b.use("Cloth").raw(V[:36], F, [0.98 if k < 2 else 0.90 + 0.05 * math.sin(i + 2 * k) for k in range(6) for i in range(6)], out=(0, 0, 1), smooth=True)
    edge = list(range(6)) + [k * 6 + 5 for k in range(1, 6)] + [30 + i for i in range(4, -1, -1)] + [k * 6 for k in range(4, 0, -1)]
    e = len(edge)
    b.raw([V[i] for i in edge] + [V[i + 36] for i in edge], [(i, (i + 1) % e, e + (i + 1) % e, e + i) for i in range(e)], [0.9] * e + [0.6] * e, out=lambda c: (c.x, c.y, 0), smooth=True)


def prints(name):
    """What is printed on a sheet: channel, outline, tone. The same marks as on the market's rolls."""
    w, front, back, _ = SHEET
    out = []
    at = lambda pts, x, y: [(x + p, y + q) for p, q in pts]
    rows = [(x, y) for j, y in enumerate((-0.62, -0.34, -0.06, 0.22, 0.44)) for x in ((-0.45, -0.15, 0.15, 0.45) if j % 2 == 0 else (-0.30, 0.0, 0.30))]
    if name == "PrintStrawberry":
        for x, y in rows:
            out.append(("Berry", at([(0, -0.075), (0.05, -0.025), (0.063, 0.025), (0.03, 0.05), (-0.03, 0.05), (-0.063, 0.025), (-0.05, -0.025)], x, y), 0.88))
            out.append(("Leaf", at([(0.055, 0.043), (0.0, 0.088), (-0.055, 0.043), (0, 0.030)], x, y), 0.88))
    elif name == "PrintCow":
        for i, (x, y, r) in enumerate(((-0.40, -0.58, 0.13), (0.06, -0.64, 0.10), (0.42, -0.42, 0.15), (-0.08, -0.28, 0.14), (-0.46, -0.10, 0.10), (0.24, -0.02, 0.10), (0.50, 0.20, 0.08), (-0.22, 0.18, 0.15), (0.16, 0.36, 0.11), (-0.50, 0.42, 0.08))):
            out.append(("Ink", at(market.blob(r, 9, 0.18, i, 0.82), x, y), 0.82))
    elif name == "PrintFloral":
        for x, y in rows:
            out.append(("Trim", at([(q * math.cos(t), q * math.sin(t)) for k in range(10) for t in (math.tau * k / 10,) for q in ((0.085, 0.045)[k % 2],)], x, y), 0.97))
            out.append(("Honey", at(market.blob(0.028, 6), x, y), 0.95))
    elif name == "PrintStar":
        for i, (x, y) in enumerate(rows):
            out.append(("Lamp", at(market.star(0.085 if i % 2 else 0.06), x, y), 0.97))
    return out


def printed(name):
    def draw(b):
        if name == "PrintFleece":  # not a print: soft bumps of the cloth itself
            for j in range(6):
                for i in range(4):
                    b.use("Cloth").p.sphere(r=0.17, detail=0, at=(-0.42 + 0.28 * i + (0.05 if j % 2 else -0.05), -0.68 + 0.215 * j, 0.0), scale=(1, 1, 0.6), color="").smooth()
                    b.tone(lambda co, n: 0.86 + 0.12 * n.z)
        elif name == "PrintGingham":  # checks: light where two pale bands cross, half as light where one runs alone
            w, front, back, _ = SHEET
            c = w / 8
            for j in range(9):
                for i in range(8):
                    n = i % 2 + j % 2
                    y0, y1 = -front + c * j + 0.004, min(-front + c * (j + 1), back)
                    if n:
                        b.use("Trim" if n == 2 else "Half").raw([(-w / 2 + c * i, y0, 0.052), (-w / 2 + c * (i + 1), y0, 0.052), (-w / 2 + c * (i + 1), y1, 0.052), (-w / 2 + c * i, y1, 0.052)], [(0, 1, 2, 3)], [0.92] * 4, out=(0, 0, 1))
        else:
            for k, (ch, pts, tone) in enumerate(prints(name)):
                b.use(ch).raw([(x, y, 0.052 + 0.004 * (ch in ("Leaf", "Honey"))) for x, y in pts], [tuple(range(len(pts)))], [tone] * len(pts), out=(0, 0, 1))
    return draw


def build(name):
    b = arch.Build(name, TINT, seed=5)
    {"Workbench": workbench, "Sewing": station, "Needle": needle, "Lever": lever, "Wheel": wheel, "Spool": spool, "Cloth": cloth, "Bundle": bundle, "Sheet": sheet, **{n: printed(n) for n in PRINTS}}[name](b)
    return b.finish(BUDGET[name])
