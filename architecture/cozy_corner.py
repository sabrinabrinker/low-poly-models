"""The Cozy Corner: the furniture shop at the west end of the village street.

Landmarks: a steep gable turned to the street, whose left side sweeps down over a veranda; a round
plaque with a couch above a blank name board (the game writes on it); a chimney shaped like a
standing lamp with its shade. Original design, in the toy shop's materials and with its helpers:
walls, corner posts, windows, curtains, floor and lamps are the approved ones in another size.

Floor 30 x 28 with its top at 0, walls 0.8 thick and 11 high, open doorway 9.2 wide, front to -Y
(Roblox -Z). Everything the game needs to know is in the lists at the end; scripts/cozy_corner.py
writes them into exports/glb/cozy_bakery/CozyCorner.json and tools/cozy_corner_config.py in the
game's folder makes Config/CozyCorner.luau of it.

Groups: WallFront, WallBack, WallPlusX, WallMinusX, Roof, Sign, Veranda, Fittings (counter, lamps,
shelf, carpets), InsidePlanks, Garden (path to the street, beds, lamps).
"""
import importlib.util
import math
import os
import random

from mathutils import Matrix, Vector

from lowpoly import architecture as arch

spec = importlib.util.spec_from_file_location("toy_shop_for_cozy", os.path.join(os.path.dirname(os.path.abspath(__file__)), "toy_shop.py"))
ts = importlib.util.module_from_spec(spec)  # a copy of its own: other measures, the same hands
spec.loader.exec_module(ts)

W, D, H, T, DOOR = 30.0, 28.0, 11.0, 0.8, 9.2
FRONT = -D / 2
ts.W, ts.D, ts.H, ts.T, ts.DOOR, ts.FRONT = W, D, H, T, DOOR, FRONT
ts.SIDEWIN = (-3.6, 3.6, 3.5, 8.5)
P, Q = 0.80, 0.36  # rise per stud of the roof, and of its lower part over the veranda
BREAK, EAVE, WING = 15.6, 16.7, 21.7  # where the slope changes; the eaves at the right and at the left
YF, YB = 16.3, 15.5  # roof edges in front and behind
DOORWAY = (-DOOR / 2, DOOR / 2, -1, 9.5)
FLAT = (-13.1, -6.3, 2.7, 8.6)
BAY, OUT = (6.3, 13.1, 2.5, 8.6), 1.75
ATTIC = (-1.5, 1.5, 14.6, 17.6)
COUNTER = (0.0, 7.6, 8.4, 2.0, 3.3)  # middle x, y, then width, depth, height
KEEPER = (0.0, 10.4, 1.1)  # the shopkeeper stands on a stool, or one saw only ears
SPOTS = [(-9.4, -7.6), (9.4, -7.6), (-9.4, 8.4), (9.4, 8.4)]  # middles of the room's four corners
SPOT = (8.6, 8.8)  # and their size
POSTS = [(-20.7, y) for y in (-13.4, -4.6, 4.6, 13.4)]
LAMPS = [(-5.9, -21.5), (5.9, -21.5)]
PATH = (4.1, FRONT - 0.02, -28.4)  # half width, from the door to the round place of the street
YS = FRONT - 0.5  # face of the name board
SIGN = {"at": (0.0, YS - 0.42, 12.75), "size": (8.0, 1.75)}

LOOKS = {"cozy": {"Wall": "#F8EAD2", "Inner": "#FAF0DC", "Ceiling": "#E3BB88", "Panel": "#D99A9C", "Accent": "#C97F86", "Timber": "#D9A76C", "Roof": "#7F96AB", "Awning": "#DE979B", "Curtain": "#F2C9B8", "Floor": "#D8AC7A", "Patio": "#D9CBB4"}}
ts.LOOKS.update(LOOKS)
tints = ts.tints
pick = ts.pick


def line(x):  # upper side of the roof
    z = lambda q: H + 0.45 + P * (W / 2 - abs(q))
    return z(x) if x > -BREAK else z(BREAK) - Q * (-x - BREAK)


TOP = line(0)
PROFILE = [(-WING, line(-WING)), (-BREAK, line(-BREAK)), (0.0, TOP), (EAVE, line(EAVE))]


def bay(b, glass):
    x0, x1, z0, z1 = BAY
    yf, mid, wide = FRONT - OUT, (x0 + x1) / 2, x1 - x0
    b.use("Accent").p.box((wide + 0.5, OUT + 0.3, z0 - 0.45), (mid, FRONT - OUT / 2 + 0.1, 0.4), color="")
    b.tone(lambda co, n: 0.70 + 0.03 * co.z)
    for i in range(3):
        b.board((wide / 3 - 0.42, 0.16, z0 - 1.15), (x0 + wide * (i + 0.5) / 3, yf - 0.06, 0.78), bevel=0.07).coat(0.82, thin=0.12)
        b.use("Stone").p.box(((wide + 0.8) / 3 - 0.06, OUT + 0.62, 0.62), (x0 - 0.4 + (wide + 0.8) * (i + 0.5) / 3, FRONT - OUT / 2 + 0.02, 0), color="").bevel(0.12)
        b.tone(lambda co, q: 0.66 + 0.22 * max(0, q.z))
        b.use("Accent")
    b.use("Timber").board((wide + 1.0, OUT + 0.95, 0.34), (mid, FRONT - OUT / 2 + 0.22, z0 - 0.32), bevel=0.09, row=1)
    b.use("Trim")
    for xx in (x0 + 0.02, x1 - 0.02):
        b.board((0.42, 0.42, z1 - z0 + 0.1), (xx, yf + 0.12, z0), bevel=0.08).coat()
        b.board((0.42, 0.88, z1 - z0 + 0.1), (xx, FRONT + 0.26, z0), bevel=0.07).coat()
        b.board((0.16, OUT, 0.2), (xx, FRONT - OUT / 2, 6.9), bevel=0).coat(0.86)
        glass.append((xx, FRONT - OUT / 2, (z0 + z1) / 2, OUT, 0.05, z1 - z0, 90))
    b.board((0.17, 0.2, z1 - z0), (mid, yf + 0.12, z0), bevel=0).coat(0.86)
    b.board((wide, 0.28, 0.26), (mid, yf + 0.12, 6.8), bevel=0.05).coat(0.88)
    b.board((wide + 0.6, OUT + 0.5, 0.32), (mid, FRONT - OUT / 2 + 0.06, z1), bevel=0.09).coat()  # low enough to stay under the awning
    glass.append((mid, yf + 0.12, (z0 + z1) / 2, wide, 0.05, z1 - z0, 0))
    b.use("Panel").board((wide, 0.08, 0.5), (mid, FRONT + T - 0.13, z0 - 0.05), bevel=0).coat(0.8)


def wall_front(look, glass):
    b = arch.Build("WallFront", pick(look, "Wall Inner Panel Trim Accent Timber Stone Awning Curtain White Leaf Rose Butter Lilac Soil"), seed=4)
    ts.wall(b, W, D / 2, [DOORWAY, FLAT, BAY], DOORWAY)
    ts.posts(b, -1)
    b.use("Stone").ground(-DOOR / 2, DOOR / 2, FRONT - 0.02, FRONT + T + 0.05, 0.004, tone=0.8)
    b.use("Timber")
    for s in (-1, 1):
        b.board((1.0, 1.3, 9.8), (s * (DOOR / 2 + 0.5), FRONT + 0.3, 0), bevel=0.12, row=1 + s)
    b.board((DOOR + 2.6, 1.4, 1.15), (0, FRONT + 0.3, 9.4), bevel=0.13, row=2)
    bay(b, glass)
    b.window(*FLAT, FRONT, 2, 1, glass=glass, transom=6.9)
    # flower box under the flat window
    fx, fw = (FLAT[0] + FLAT[1]) / 2, FLAT[1] - FLAT[0]
    z = FLAT[2] - 1.2
    b.use("Timber").board((fw + 0.3, 0.2, 0.9), (fx, FRONT - 1.3, z), bevel=0.07, row=0)
    b.board((fw + 0.1, 1.2, 0.2), (fx, FRONT - 0.72, z), bevel=0, row=1)
    for s in (-1, 1):
        b.board((0.2, 1.2, 0.9), (fx + s * (fw / 2 + 0.05), FRONT - 0.72, z), bevel=0.06, row=2)
    b.use("Soil").p.box((fw, 1.1, 0.1), (fx, FRONT - 0.7, z + 0.66), color="")
    b.tone(0.6)
    rng = random.Random(8)
    for i in range(8):
        b.tuft((fx - fw / 2 + 0.4 + (fw - 0.8) * i / 7, FRONT - 0.72 + rng.uniform(-0.2, 0.2), z + 0.72), h=0.6, blades=5)
    for i in range(10):
        c = ("Rose", "White", "Lilac", "Butter", "White")[i % 5]
        b.flower((fx - fw / 2 + 0.4 + (fw - 0.8) * i / 9, FRONT - 0.9 + 0.4 * (i % 2), z + 0.72), 0.33, c, "Butter" if c != "Butter" else "Timber", lean=(rng.uniform(-0.3, 0.3), -0.25), stem=0.5 + 0.22 * (i % 2))
    for q in (FLAT, BAY):
        b.curtain(q[0], q[1], FLAT[2], FLAT[3], FRONT + T, look=1, part=0.24, drop=1.3)
        b.awning(q[0] - 0.7, q[1] + 0.7, FRONT - 0.1, 9.9, 3.5 if q is BAY else 2.5, 1.45 if q is BAY else 1.15, 7, ("Awning", "White"))
    return b.finish()


def gable(b, yaw, glass):
    """The boards of one gable end, outside and inside, looking to -Y before it is turned."""
    m, back = b.mark(), yaw != 0
    hole = [ATTIC] if back else []
    b.use("Wall").siding(-W / 2, W / 2, H, TOP - 0.5, -D / 2, hole, top=lambda z: max(0.0, (TOP - 0.5 - z) / P))
    plain = lambda x: line(abs(x))
    ts.rake(b, "Trim", lambda x, z: (x, -D / 2 - 0.13, z), W / 2 + 0.1, 0.17, -0.50, -1.02, 0.04, plain)
    y, end = -D / 2 + 0.3, W / 2 - 0.2
    n = 10
    cuts = sorted({-end + 2 * end * i / n for i in range(n + 1)} | {0.0, *(ATTIC[:2] if back else ())})
    lid = lambda x: plain(x) - 0.58
    for a, c in zip(cuts, cuts[1:]):
        u0 = (a + end) / (2 * end / n) % 1
        u1 = u0 + (c - a) / (2 * end / n)
        inside = back and ATTIC[0] < (a + c) / 2 < ATTIC[1]
        for low, high in ([(H, ATTIC[2]), (ATTIC[3], None)] if inside else [(H, None)]):
            V = [(a, y, low), (c, y, low), (c, y, high or lid(c)), (a, y, high or lid(a))]
            b.use("Inner").raw(V, [(0, 1, 2, 3)], [u0, min(u1, 1), min(u1, 1), u0], [0.24 + 0.5 * (q[2] - H) / (TOP - H) for q in V], out=(0, 1, 0), tile="beadboard")
    ts.rake(b, "Trim", lambda x, z: (x, y + 0.07, z), end, 0.09, -0.55, -0.98, 0.04, plain)
    panes = []
    if back:
        b.window(*ATTIC, -D / 2, 2, 2, deep=0.7, glass=panes)
    ts.turn(b, m, yaw, glass, panes)


def roof(look, glass):
    b = arch.Build("Roof", pick(look, "Roof Timber Ceiling Wall Inner Trim Accent Stone Metal Lamp Curtain White"), seed=6)
    p = b.p
    long, mid = YF + YB, (YB - YF) / 2

    def slab(th, z, y0, y1, trim=0.0):
        xs = [x + (trim if i == 0 else -trim if i == 3 else 0) for i, (x, _) in enumerate(PROFILE)]
        c = [(x, line(x) + z) for x in xs]  # on the roof's own slope, also where it is trimmed
        p.loft([[(x, y, q) for x, q in c] + [(x, y, q - th) for x, q in reversed(c)] for y in (y0, y1)], color="")

    b.use("Roof")
    slab(0.34, 0.0, -YF, YB)
    b.tone(0.30)
    b.use("Timber")
    slab(0.22, -0.34, 0.12 - YF, YB - 0.12, 0.12)
    b.tone(lambda co, n: 0.62, lambda co: 0.24)
    b.use("Trim")
    for x, z in ((EAVE + 0.04, line(EAVE)), (-WING - 0.04, line(-WING))):
        b.board((0.24, long, 0.72), (x, mid, z - 0.62), bevel=0.07).coat()
    for y in (-YF - 0.02, YB + 0.02):  # barge boards, and in front a second, coloured one behind them
        pts = [(PROFILE[0][0] - 0.12, PROFILE[0][1]), PROFILE[1], PROFILE[2], (PROFILE[3][0] + 0.12, PROFILE[3][1])]
        b.use("Trim").beam([((x, y, z - 0.06), 0.17, 0.56) for x, z in pts], (0, 1, 0), (0, 0, 1), bevel=0.08).coat()
        if y < 0:
            b.use("Accent").beam([((x, y + 0.2, z - 0.72), 0.12, 0.36) for x, z in pts], (0, 1, 0), (0, 0, 1), bevel=0.05).coat()
    up = lambda s, k: Vector((s, 0, k)).normalized()
    hyp = lambda run, k: run * math.hypot(1, k)
    b.use("Roof")
    b.shingles((-WING - 0.18, YB + 0.1, line(-WING) - 0.11), (0, -1, 0), up(1, Q), long + 0.2, hyp(WING - BREAK + 0.5, Q), k=4)
    b.shingles((-BREAK - 0.12, YB + 0.1, line(-BREAK) + 0.04), (0, -1, 0), up(1, P), long + 0.2, hyp(BREAK, P), k=4)
    b.shingles((EAVE + 0.18, -YF - 0.1, line(EAVE) - 0.13), (0, 1, 0), up(-1, P), long + 0.2, hyp(EAVE, P) + 0.1, k=4)
    b.ridge((0, 0.25 - YF, TOP - 0.28), (0, YB - 0.12, TOP - 0.28), r=0.85, pitch=P, rest=0.28)
    for s, y in ((-1, YF), (1, YB)):
        b.ridge((0, s * (y + 0.2), TOP - 0.28), (0, s * (y - 0.25), TOP - 0.28), r=0.85, pitch=P, rest=0.78, sink=0.12)
    gable(b, 0, glass)
    gable(b, 180, glass)
    # the ends of the veranda's roof, outside the walls
    # Soffits: under the overhang in front, behind and at the right; the veranda has boards of its own.
    under = lambda x, y: line(x) - 0.58
    for y0, y1 in ((-YF + 0.12, FRONT - 0.05), (D / 2 + 0.05, YB - 0.12)):
        for x0, x1 in ((0.0, EAVE - 0.1), (-BREAK, 0.0), (-WING + 0.1, -BREAK)):
            ts.soffit(b, under, x0, x1, y0, y1, "x", 2)
    ts.soffit(b, under, W / 2 + 0.05, EAVE - 0.12, FRONT, D / 2, "y", 4)
    ts.soffit(b, under, -WING + 0.12, -W / 2 - 0.05, FRONT, D / 2, "y", 10)
    # Ceiling: broad boards along the ridge on both slopes.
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
    b.use("Timber").board((0.56, 2 * y1 - 0.2, 0.36), (0, 0, TOP - 0.80), bevel=0.07)
    for s in (-1, 1):
        b.board((0.3, D - 2 * T + 0.1, 0.9), (s * (W / 2 - T - 0.25), 0, H - 0.02), bevel=0.06, row=1 + s)
    for y in (-6.6, 5.6):  # two open trusses; the lamps hang from them
        b.board((W - 1.0, 0.5, 0.6), (0, y, H - 0.1), bevel=0, row=1)
        b.board((0.5, 0.5, TOP - H - 1.0), (0, y, H + 0.4), bevel=0, row=0)
    lampshade(b)
    return b.finish()


def cloth_shade(b, at, r0, r1, h, sides, low, high):
    """A cloth lampshade: bands (low and high tall), cloth and the lit lids share one slope, so nothing
    cuts through anything; the lids are set back behind the bands."""
    wide = lambda q: r0 + (r1 - r0) * q / h
    k, e = r0 / 2.25, 0.02 * h
    b.use("Curtain").p.lathe([(wide(e), e), (wide(h / 2), h / 2), (wide(h - e), h - e)], sides=sides, at=at, color="").smooth()
    b.tone(lambda co, n: 0.74 + 0.2 * (co.z - at[2]) / h)
    b.use("White")
    for lo, hi in ((0.0, low), (h - high, h)):
        d = min(0.05, (hi - lo) * 0.18)
        b.p.lathe([(wide(lo) - 0.10 * k, lo), (wide(lo) + 0.05 * k, lo), (wide(lo + 0.8 * d) + 0.09 * k, lo + d), (wide(hi - 0.8 * d) + 0.09 * k, hi - d), (wide(hi) + 0.05 * k, hi), (wide(hi) - 0.10 * k, hi), (wide(lo) - 0.10 * k, lo + 0.0005)], sides=sides, at=at, color="").smooth()
        b.tone(0.9)
    b.use("Lamp").p.cylinder(r=wide(0.048 * h) - 0.04 * k, h=e, sides=sides, at=(at[0], at[1], at[2] + 0.048 * h), color="")  # the lit inside
    b.tone(0.95)
    b.p.cylinder(r=wide(0.952 * h) - 0.04 * k, h=e, sides=sides, at=(at[0], at[1], at[2] + 0.944 * h), color="")
    b.tone(0.95)


def shade(b, at, r, h):
    """The shade of the pendants and of the counter's lamp."""
    cloth_shade(b, at, r, 0.60 * r, h, 16, 0.13 * h, 0.115 * h)


def lampshade(b):
    """The chimney: a stone stack with a cap and lead flashing, on it a table lamp whose foot stands
    whole on the cap. Shade, bands and lids share one slope, so nothing cuts through anything."""
    cx, cy, more = -7.6, -8.6, 1.15  # near the front and high, so that one sees it from the street
    base = line(cx)
    m = b.mark()
    for i in range(-1, 4):
        for dx, w in ((-0.62, 1.2), (0.62, 1.2)) if i % 2 else ((-0.89, 0.66), (0.35, 1.74)):
            b.use("Stone").p.box((w, 2.4, 1.12), (cx + dx, cy, base - 2.3 + i * 1.15), color="").bevel(0.1)
            t = b.rng.uniform(0.6, 0.74)
            b.tone(lambda co, n, t=t: t + 0.2 * max(0, n.z))
    b.p.box((2.2, 2.2, 5.4), (cx, cy, base - 3.3), color="")  # mortar: no daylight through the joints
    b.tone(0.4)
    b.cut_below(m, (0, 0, TOP - 0.25), (-P, 0, 1))
    b.use("Trim")  # a painted skirt close round the stack, higher than the shingles so that none comes through
    up, e = Vector((0, 0, 1)), 1.23
    on = lambda x, y: (x, y, line(x) + 0.36)
    for s in (-1, 1):
        b.beam([(on(cx - e - 0.36, cy + s * 1.29), 0.10, 0.36), (on(cx + e + 0.20, cy + s * 1.29), 0.10, 0.36)], (0, 1, 0), up, bevel=0.05).coat(0.9)
        w = 0.17 if s < 0 else 0.10
        b.beam([(on(cx + s * (e + w - 0.01), cy - 1.21), w, 0.34), (on(cx + s * (e + w - 0.01), cy + 1.21), w, 0.34)], (1, 0, 0), up, bevel=0.05).coat(0.9)
    top = base + 1.1 + more
    b.use("Stone").p.box((2.9, 2.84, 0.36), (cx, cy, top - 0.02), color="").bevel(0.1)
    b.tone(lambda co, n: 0.72 + 0.2 * max(0, n.z))
    z = top + 0.33
    b.use("Timber").turned([(1.16, 0, 0.6), (1.22, 0.10, 0.9), (1.14, 0.26, 0.95), (0.52, 0.46, 0.8), (0.34, 0.68, 0.75), (0.50, 0.96, 0.9), (0.46, 1.10, 0.92), (0.26, 1.28, 0.78), (0.26, 1.92, 0.6)], (cx, cy, z), sides=16)
    at, r0, r1, h = (cx, cy, top + 1.95), 2.25, 1.35, 2.5
    cloth_shade(b, at, r0, r1, h, 20, 0.32, 0.28)
    b.use("Timber").turned([(0.42, 0, 0.7), (0.42, 0.10, 0.92), (0.16, 0.16, 0.7), (0.15, 0.24, 0.8), (0.33, 0.42, 0.92), (0.31, 0.60, 0.96), (0.17, 0.74, 0.98), (0.0, 0.78, 1.0)], (cx, cy, at[2] + h - 0.09), sides=12)


def rounded(w, h, r, k=4):
    out = []
    for cx, cz, a0 in ((w / 2 - r, h / 2 - r, 0), (r - w / 2, h / 2 - r, 90), (r - w / 2, r - h / 2, 180), (w / 2 - r, r - h / 2, 270)):
        out += [(cx + r * math.cos(math.radians(a0 + 90 * i / k)), cz + r * math.sin(math.radians(a0 + 90 * i / k))) for i in range(k + 1)]
    return out


def sign(look, glass):
    b = arch.Build("Sign", pick(look, "Trim Accent Timber White"), seed=7)
    x, y, z = SIGN["at"]
    for s in (-1, 1):
        b.use("Timber").board((0.34, 0.5, 2.7), (s * 3.2, FRONT - 0.2, 10.6), bevel=0.05, row=1)
    b.use("Trim").cutout(rounded(9.9, 2.75, 1.1), 0.3, at=(0, YS + 0.12, z), bevel=0.07).coat(0.9)
    b.use("Accent").cutout(rounded(9.2, 2.1, 0.9), 0.3, at=(0, YS - 0.12, z), bevel=0.05).coat(0.84, 0.9)
    # round plaque with a couch
    zc, yf = 17.0, FRONT - 0.2
    turned = lambda prof, u: b.p.lathe(prof, sides=28, at=(0, yf, zc), rot=(90, 0, 0), color="").smooth() and b.tone(u)
    b.use("Trim")
    turned([(1.9, 0), (2.4, 0), (2.4, 0.4), (2.25, 0.5), (2.0, 0.5), (1.9, 0.36), (1.9, 0.001)], lambda co, n: 0.84 - 0.14 * n.y)
    b.use("White").p.cylinder(r=1.95, h=0.24, sides=28, at=(0, yf, zc), rot=(90, 0, 0), color="")
    b.tone(0.88)
    m = b.mark()
    couch(b)
    b.place(m, Matrix.Translation((0, yf - 0.20, zc - 1.16)))
    return b.finish()


def couch(b):
    """The emblem: our own couch (recipes/furn_couch.py) as a small sculpture. Same marks: a back in two
    soft humps with one padded panel each, rolled arms with a wooden rosette, two ticking cushions,
    bun feet. Fuller than the real one, to be read from the street. It stands on a little ledge;
    its back is let into the plaque. Front to -Y, ledge from z = 0, plaque's face at y = 0."""
    b.use("Timber").board((2.62, 0.70, 0.14), (0, -0.29, 0), bevel=0.05, row=1)
    for sx in (-1, 1):
        b.turned([(0.11, 0.0, 0.5), (0.17, 0.05, 0.8), (0.17, 0.14, 0.92), (0.12, 0.24, 0.5)], (sx * 1.12, -0.45, 0.13), sides=10)
    deck, seat, mid = 0.34, 1.02, 0.56
    b.use("Accent")
    crest = lambda x: 2.12 - 0.09 * math.exp(-((x / 0.24) ** 2)) - 0.05 * (max(0.0, abs(x) - mid) / 0.6) ** 2
    pad = lambda x, z: ((abs(abs(x) - mid) / 0.50) ** 3.4 + (abs(z - 1.28) / 0.66) ** 3.4) ** (1 / 3)  # 1 in the valley round a panel

    def section(x):
        s = math.sqrt(max(0.0, 1 - (max(0.0, abs(x) - 1.02) / 0.33) ** 2.6)) if abs(x) < 1.35 else 0.0
        zt, d, r = deck + (crest(x) - deck) * (0.70 + 0.30 * s), 0.46 * (0.55 + 0.45 * s), 0.22
        pts = [(0.06, deck), (0.06, zt - r)] + [(0.06 - d / 2 + d / 2 * math.cos(t), zt - r + r * math.sin(t)) for t in (0.8, 1.57, 2.34)]
        for z in (zt - r, 1.80, 1.66, 1.42, 1.15, 0.9):
            z = min(z, zt - r)
            q = pad(x, z)
            pts.append((0.06 - d - (0.13 * (1 - min(1, q) ** 2.4) - 0.05 * math.exp(-(((q - 1) / 0.2) ** 2))) * s, z))
        return [(x, y, z) for y, z in pts + [(0.06 - d, deck)]]

    half = [0.0, 0.09, 0.20, 0.34, mid, 0.78, 0.93, 1.05, 1.18, 1.28, 1.34]
    def cloth(co, n):
        v = 0.82 + 0.10 * n.z - (0.13 * math.exp(-(((pad(co.x, co.z) - 1) / 0.2) ** 2)) if n.y < 0 else 0)
        return max(0.1, v - 0.25 * max(0.0, 1 - (co.z - seat) / 0.35))
    b.stuffed([section(x) for x in [-q for q in reversed(half[1:])] + half], paint=cloth)
    # arms: a narrow side that rolls over outwards; the front face swells a little
    sec = [(-0.17, deck), (-0.19, 0.95), (-0.21, 1.20), (-0.13, 1.40), (0.03, 1.47), (0.20, 1.39), (0.27, 1.22), (0.21, 1.03), (0.15, 0.92), (0.14, deck)]
    for sx in (-1, 1):
        arm = lambda y, s: [(sx * (1.34 + 0.03 + (q - 0.03) * s), y, max(deck, 1.2 + (z - 1.2) * s)) for q, z in sec]
        b.use("Accent").stuffed([arm(y, s) for y, s in ((-0.98, 0.78), (-0.95, 0.93), (-0.88, 1.0), (0.04, 1.0))], paint=lambda co, n: max(0.1, 0.80 + 0.12 * n.z - 0.05 * n.y - 0.2 * max(0.0, 1 - (co.z - deck) / 0.3)))
        b.use("Timber").turned([(0.15, 0.0, 0.4), (0.155, 0.05, 0.85), (0.11, 0.075, 0.97), (0.0, 0.085, 0.98)], (sx * 1.37, -0.965, 1.21), sides=12, rot=(90, 0, 0))
    b.use("Accent").board((2.44, 0.92, 0.40), (0, -0.42, deck - 0.02), bevel=0.06)
    b.tone(lambda co, n: 0.70 - 0.2 * max(0.0, (co.z - 0.58) / 0.14) + 0.05 * n.z)
    for sx in (-1, 1):
        b.cushion(mid + 0.02, 0.38, 0.30, (sx * (mid + 0.005), -0.62, seat - 0.32), tile="stripes", n=20, e=7.0, dome=0.10, span=2.7)


def veranda(look, glass):
    b = arch.Build("Veranda", pick(look, "Timber Accent Stone Joint Leaf LeafDark Rose White Butter Soil"), seed=9)
    b.use("Joint").ground(-21.5, -W / 2 - 0.3, FRONT, D / 2, z=-0.03)
    b.use("Timber").planks(-21.5, -W / 2 - 0.3, FRONT, D / 2, z=0.02)
    beam = line(-20.7) - 0.6 - 0.62
    b.board((0.6, D + 0.8, 0.62), (-20.7, 0, beam), bevel=0.09, row=2)
    for x, y in POSTS:
        b.use("Stone").p.box((1.1, 1.1, 0.7), (x, y, 0), color="").bevel(0.12)
        b.tone(lambda co, q: 0.66 + 0.22 * max(0, q.z))
        b.use("Timber").board((0.62, 0.62, beam - 0.5), (x, y, 0.55), bevel=0.1, row=1)
        for s in (-1, 1):
            if abs(y + s * 1.6) < D / 2:
                b.beam([((x, y + s * 0.2, beam - 1.5), 0.16, 0.2), ((x, y + s * 0.7, beam - 0.6), 0.16, 0.2), ((x, y + s * 1.6, beam + 0.05), 0.16, 0.2)], (1, 0, 0), (0, 0.6 * s, 0.8), bevel=0.04)
    m = b.mark()
    ts.bench(b, (0, 0, -0.08))
    b.place(m, Matrix.Translation((-17.2, 8.0, 0)) @ Matrix.Rotation(math.radians(-90), 4, "Z"))
    for y in (-11.6, 12.2):  # a tub with a bush
        b.use("Accent").turned([(0.8, 0, 0.6), (1.0, 0.7, 0.8), (1.05, 1.15, 0.95), (0.9, 1.2, 0.9)], (-16.6, y, 0.02), sides=12)
        b.foliage((-16.6, y, 1.75), (1.05, 1.05, 0.95), 20, 0.66)
    return b.finish()


def fittings(look, glass):
    b = arch.Build("Fittings", pick(look, "Timber Panel Trim Accent Awning Curtain White Lamp Metal Lilac Butter Rose Leaf LeafDark"), seed=12)
    # a carpet under every arrangement
    for (x, y), c in zip(SPOTS, ("Awning", "Panel", "Butter", "Lilac")):
        w, d = SPOT[0] / 2, SPOT[1] / 2
        for q, ch, u, z in ((0.0, c, 0.80, 0.012), (0.42, "White", 0.92, 0.020), (0.72, c, 0.88, 0.028)):
            b.use(ch).ground(x - w + q, x + w - q, y - d + q, y + d - q, z=z, tone=u)
    # counter: panels under a thick top; an open catalog, a bell and a small lamp on it
    x, y, w, d, h = COUNTER
    b.use("Panel").board((w - 0.5, d - 0.4, h - 0.3), (x, y, 0.1), bevel=0.05).coat(0.78)
    for i in range(4):
        b.board((w / 4 - 0.45, 0.14, h - 1.15), (x - w / 2 + 0.25 + (w - 0.5) * (i + 0.5) / 4, y - d / 2 + 0.16, 0.55), bevel=0.06).coat(0.86, thin=0.1)
    b.use("Timber").board((w - 0.3, d - 0.2, 0.3), (x, y, 0), bevel=0.05, row=1)
    b.board((w, d, 0.34), (x, y, h - 0.34), bevel=0.1, row=2)
    b.use("Accent").board((1.7, 1.15, 0.08), (x, y - 0.25, h), bevel=0.02).coat(0.8)
    for s in (-1, 1):
        b.use("White").beam([((x + s * 0.02, y - 0.25, h + 0.12), 0.5, 0.05), ((x + s * 0.4, y - 0.25, h + 0.22), 0.5, 0.05), ((x + s * 0.78, y - 0.25, h + 0.13), 0.5, 0.05)], (0, 1, 0), (0, 0, 1), bevel=0).coat(0.92)
        b.use("Rose" if s < 0 else "Butter").board((0.42, 0.42, 0.03), (x + s * 0.4, y - 0.15, h + 0.265), bevel=0)
        b.tone(0.85)
    b.use("Metal").turned([(0.3, 0, 0.6), (0.3, 0.06, 0.8), (0.24, 0.2, 0.95), (0.07, 0.3, 0.9), (0, 0.38, 0.95)], (x + 1.9, y - 0.3, h), sides=10)
    b.use("Timber").turned([(0.42, 0, 0.6), (0.42, 0.1, 0.9), (0.14, 0.24, 0.8), (0.2, 0.6, 0.9), (0.1, 1.0, 0.8)], (x - 3.2, y + 0.1, h), sides=10)
    shade(b, (x - 3.2, y + 0.1, h + 0.85), 0.72, 0.85)
    x, y, z = KEEPER
    b.use("Timber").board((2.8, 1.9, 0.26), (x, y, z - 0.26), bevel=0.07, row=0)
    for sx in (-1, 1):
        b.board((0.26, 1.6, z - 0.26), (x + sx * 1.1, y, 0), bevel=0.04, row=1)
    # pendant lamps under both trusses, over the arrangements
    for yy in (-6.6, 5.6):
        for xx in (-9.4, 9.4):
            b.use("Metal").board((0.07, 0.07, 1.0), (xx, yy, H - 1.05), bevel=0).coat(0.6)
            shade(b, (xx, yy, H - 2.1), 1.15, 1.15)
    # shelf on the wall behind the counter: books and two plants
    yw = D / 2 - T - 0.55
    b.use("Timber").board((9.0, 0.95, 0.24), (0, yw + 0.05, 5.6), bevel=0.06, row=1)
    for q in (-3.6, 3.6):
        b.cutout([(0, 0), (0.75, 0.75), (0.75, 0.9), (0, 0.9)], 0.24, rot=(0, 0, -90), at=(q, D / 2 - T - 0.02, 4.7), bevel=0.03)
    q, rng = -2.7, random.Random(3)
    for i in range(12):
        t, hh = rng.uniform(0.24, 0.40), rng.uniform(0.85, 1.25)
        b.use(("Accent", "Butter", "Panel", "Lilac", "White")[i % 5]).board((t - 0.02, 0.7, hh), (q + t / 2, yw, 5.84), bevel=0.03).coat(0.84)
        q += t + (1.0 if i == 6 else 0)
    for q in (-3.7, 3.6):
        b.use("Rose").turned([(0.32, 0, 0.6), (0.44, 0.55, 0.85), (0.46, 0.62, 0.95), (0.36, 0.62, 0.7)], (q, yw, 5.84), sides=10)
        b.foliage((q, yw, 6.85), (0.55, 0.42, 0.5), 14, 0.42)
    return b.finish()


def garden(look, glass):
    b = arch.Build("Garden", pick(look, "Path Grout Stone Leaf LeafDark Soil Rose Butter White Lilac Metal Lamp Accent"), seed=11)
    w, y1, y0 = PATH
    b.use("Grout").ground(-w, w, y0, y1, z=0.0, tone=0.55)
    b.use("Path").paving(-w + 0.1, w - 0.1, y0, y1, z=0.04, seed=3)
    for x, y in LAMPS:
        ts.lamp(b, (x, y, 0))
    rng = random.Random(5)
    for x0, x1 in ((-14.4, -5.4), (5.4, 14.4)):  # beds along the front, low before the windows
        y0b, y1b = (FRONT - 3.2, FRONT - 0.6) if x0 < 0 else (FRONT - 4.2, FRONT - 2.2)
        ts.kerb(b, [(x0, y1b), (x0, y0b), (x1, y0b), (x1, y1b)])
        b.use("Soil").ground(x0, x1, y0b, y1b, z=0.16, tone=0.6)
        yy = (y0b + y1b) / 2
        for x, r in ((x0 + 1.2, 1.05), (x1 - 1.2, 0.95)):
            b.foliage((x, yy, 0.85), (r, r * 0.95, r * 0.85), 18, 0.68)
        for i in range(9):
            c = ("Rose", "White", "Butter", "Lilac")[i % 4]
            b.flower((x0 + 2.7 + (x1 - x0 - 5.4) * i / 8, yy + 0.45 * (-1) ** i, 0.2), 0.36, c, "Butter" if c != "Butter" else "Accent", lean=(rng.uniform(-0.2, 0.2), -0.2), stem=0.6)
        for i in range(5):
            b.tuft((x0 + 2.7 + (x1 - x0 - 5.4) * i / 4, yy, 0.18), h=0.55, blades=5)
    return b.finish()


def build(look, glass, want=None):
    a, c = "WallPlusX", "WallMinusX"  # named after Roblox's axes, which turn x round
    made = {"WallFront": wall_front(look, glass), "WallBack": ts.wall_back(look, glass), a: ts.wall_side(a, -90, look, glass), c: ts.wall_side(c, 90, look, glass),
            "Roof": roof(look, glass), "Sign": sign(look, glass), "Veranda": veranda(look, glass), "Fittings": fittings(look, glass), "InsidePlanks": ts.inside_floor("Planks", look, glass), "Garden": garden(look, glass)}
    return made


BUILDING = ("WallFront", "WallBack", "WallMinusX", "WallPlusX", "Roof", "Sign")


# ---- for the game: Blender's axes here, turned into Roblox's by the export ----

def collision():
    side = (W - DOOR) / 2
    out = [((0, D / 2 - T / 2, H / 2), (W, T, H)), ((0, FRONT + T / 2, 10.25), (DOOR, T, 1.5))]
    for s in (-1, 1):
        out += [((s * (W / 2 - T / 2), 0, H / 2), (T, D, H)), ((s * (DOOR / 2 + side / 2), FRONT + T / 2, H / 2), (side, T, H))]
    out.append((((BAY[0] + BAY[1]) / 2, FRONT - 0.95, 4.4), (7.8, 1.9, 8.8)))
    x, y, w, d, h = COUNTER
    out.append(((x, y, h / 2), (w, d, h)))
    out.append(((KEEPER[0], KEEPER[1], 2.4), (3.0, 1.9, 4.8)))
    out += [((x, y, 4), (0.9, 0.9, 8)) for x, y in POSTS] + [((x, y, 4), (1.4, 1.4, 8)) for x, y in LAMPS]
    out += [((-17.2, 8.0, 1.0), (2.0, 5.4, 2.0)), ((-16.6, -11.6, 1.3), (2.0, 2.0, 2.6)), ((-16.6, 12.2, 1.3), (2.0, 2.0, 2.6))]
    return out


def solid_roof(steps=7, thick=0.5):
    """What is solid of the roof: a slab under each slope and both gables as stacks of boxes. In
    Roblox's axes already, as Rules/Roof has them: name, size, at, roll."""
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


ROUTES = {"in": [(0, -27), (0, -13), (0, 4.6)], "corners": [(0, 0), (-4, -0.6), (-13, -0.6)], "right": [(0, 0), (4, -0.6), (13, -0.6)]}
