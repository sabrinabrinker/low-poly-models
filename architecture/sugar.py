"""Sugar Stitch, the market's fifth stand: a toffee-tin kiosk. Not approved yet (2026-12-26).

A striped sweet tin is the counter, candy-cane posts carry the tin's lid, strawberry icing runs over
the lid and a wrapped peppermint sits on top. Wafer shutters, jars of buttons that look like sweets.
Same kit, colours and measures as the four approved stands in market.py, which stay untouched:
register(market) only adds this one to its tables. Original design. Front to -Y, ground at 0.

    scripts/blender_queue.sh --python scripts/market.py -- --out PREFIX --what sugar [--view front,left,...]
    scripts/blender_queue.sh --python scripts/market.py -- --inspect --what sugar | --export --only sugar
"""
import math

import bmesh
import market
from mathutils import Matrix, Vector

TINT = {"Mint": "#A9D3BF", "Cocoa": "#8A6252", "Candy": "#DE7F80", "Toffee": "#D79E62", "Icing": "#F0AFC0", "Sky": "#A9CFE6"}
LID = (6.35, 4.95, 2.2)  # half width, half depth, corner
YC = 0.0


def mark(b):
    """Before a group of pieces. By piece number: a bevel makes new vertices, which Build.mark() cannot tell from old ones."""
    return b.p.pieces


def place(b, since, matrix):
    b.p.bm.verts.index_update()
    new = {v.index: v for f in b.p.bm.faces if f[b.p.piece_layer] > since for v in f.verts}
    bmesh.ops.transform(b.p.bm, matrix=matrix, verts=list(new.values()))


def oval(hx, hy, r, k=5, long=6, deep=4):
    """Points round a rounded oblong, evenly enough to carry stripes; counter-clockwise from the front left."""
    r = min(r, hx - 0.01, hy - 0.01)
    pts = []
    for (cx, cy, a0), n, step in (((-hx + r, -hy + r, 180), long, (1, 0)), ((hx - r, -hy + r, 270), deep, (0, 1)), ((hx - r, hy - r, 0), long, (-1, 0)), ((-hx + r, hy - r, 90), deep, (0, -1))):
        arc = [(cx + r * math.cos(math.radians(a0 + 90 * i / k)), cy + r * math.sin(math.radians(a0 + 90 * i / k))) for i in range(k + 1)]
        pts += arc
        run = 2 * ((hx if step[0] else hy) - r)
        pts += [(arc[-1][0] + step[0] * run * i / n, arc[-1][1] + step[1] * run * i / n) for i in range(1, n)]
    return pts


def rings(b, ch, loops, shade, out, smooth=True):
    """Quads between loops of equal length."""
    n = len(loops[0])
    b.use(ch).raw([p for q in loops for p in q], [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(loops) - 1) for i in range(n)],
                  [s for s in shade for _ in range(n)], out=out, smooth=smooth)


def cane(b, x, y, z0, z1, r=0.36):
    """A candy-cane post: cream with two red bands that wind up it."""
    n, m = 12, round((z1 - z0) / 0.5)
    P = lambda i, j: (x + r * math.cos(math.tau * i / n + j * 0.42), y + r * math.sin(math.tau * i / n + j * 0.42), z0 + (z1 - z0) * j / m)
    for part, ch in ((0, "Cotton"), (1, "Candy")):
        for band in range(part, n // 3, 2):  # one band is one skin, so light runs over it without steps
            V = [P(3 * band + i, j) for j in range(m + 1) for i in range(4)]
            F = [(4 * j + i, 4 * j + i + 1, 4 * j + i + 5, 4 * j + i + 4) for j in range(m) for i in range(3)]
            b.use(ch).raw(V, F, [0.90] * len(V), out=lambda q: (q.x - x, q.y - y, 0), smooth=True)


def swirl(b, at, R, thick, chans, arms=12, twist=1.5):
    """A round sweet that stands upright and looks to the front and the back, arms winding to its middle."""
    x, y, z = at
    steps, sub = 6, 2
    P = lambda q, a, s: (x + q * R * math.sin(a), y + s * (thick / 2 + 0.16 * R * (1 - q * q)), z + q * R * math.cos(a))
    for k, ch in enumerate(chans):
        V, F, U = [], [], []
        for s in (-1, 1):
            for arm in range(k, arms, len(chans)):
                for j in range(steps):
                    for g in range(sub):
                        a = len(V)
                        for q, e in ((j, g), (j, g + 1), (j + 1, g + 1), (j + 1, g)):
                            q = 0.06 + 0.94 * q / steps
                            V.append(P(q, math.tau * (arm + e / sub) / arms + twist * (1 - q), s))
                            U.append(0.93 - 0.10 * q ** 4)
                        F.append((a, a + 1, a + 2, a + 3))
        b.use(ch).raw(V, F, U, out=lambda m: (0, m.y - y, 0), smooth=True)
        V, F, U = [], [], []
        for arm in range(k, arms, len(chans)):  # the same colours run over its edge
            for g in range(sub):
                a0, a1 = (math.tau * (arm + (g + e) / sub) / arms for e in (0, 1))
                for (r0, y0), (r1, y1) in (((1, -0.5), (1.06, -0.2)), ((1.06, -0.2), (1.06, 0.2)), ((1.06, 0.2), (1, 0.5))):
                    a = len(V)
                    V += [(x + r * R * math.sin(t), y + d * thick, z + r * R * math.cos(t)) for r, d, t in ((r0, y0, a0), (r0, y0, a1), (r1, y1, a1), (r1, y1, a0))]
                    F.append((a, a + 1, a + 2, a + 3))
                    U += [0.86] * 4
        b.use(ch).raw(V, F, U, out=lambda m: (m.x - x, 0, m.z - z), smooth=True)
    b.use(chans[0])
    for s in (-1, 1):
        b.p.cylinder(r=0.10 * R, h=0.06, sides=10, at=(x, y + s * (thick / 2 + 0.155 * R) + (0.03 if s > 0 else 0.03), z), rot=(90, 0, 0), color="")
        b.tone(0.95)


def twist(b, at, s, ch="Icing", length=1.35, wide=1.0):
    """The pleated end of a sweet's wrapper: gathered at the sweet, open outside."""
    x, y, z = at
    n = 16
    loops, shade = [], []
    for t, q, deep in ((0.0, 0.42, 0.1), (0.16, 0.27, 0.1), (0.55, 0.62, 0.13), (1.0, 1.0, 0.17)):
        loops.append([(x + s * length * (t + (0.05 if i % 2 else 0) * t), y + q * wide * 0.62 * math.cos(math.tau * i / n) * (1 + (deep if i % 2 else -deep)), z + q * wide * math.sin(math.tau * i / n) * (1 + (deep if i % 2 else -deep))) for i in range(n)])
        shade.append(0.78 + 0.18 * t)
    rings(b, ch, loops, shade, lambda m: (0, m.y - y, m.z - z), smooth=False)
    inner = [[(px - s * 0.02, y + (py - y) * 0.95, z + (pz - z) * 0.95) for px, py, pz in q] for q in loops[1:]]
    rings(b, ch, inner, [0.45, 0.62, 0.80], lambda m: (0, y - m.y, z - m.z), smooth=False)


def candy(b, at, ch, r=0.17, turn=0.0):
    """A small wrapped sweet that lies on something."""
    m = mark(b)
    b.use(ch).p.sphere(r=r, detail=1, at=(0, 0, r * 0.85), scale=(1.15, 1, 0.85), color="").smooth()
    b.tone(lambda co, n: 0.80 + 0.16 * n.z)
    for s in (-1, 1):
        b.use(ch).p.cone(r=r * 0.75, h=r * 1.35, sides=6, at=(s * r * 2.1, 0, r * 0.85), rot=(0, -s * 90, 0), color="")
        b.tone(0.88)
    place(b, m, Matrix.Translation(at) @ Matrix.Rotation(turn, 4, "Z"))


def jar(b, at, chans, r=0.50, h=1.25):
    """A jar full to the brim: buttons lie against its wall like sweets; wooden foot, cloth lid with a string."""
    x, y, z = at
    b.use("Timber").turned([(r * 0.9, 0, 0.6), (r * 1.04, 0.03, 0.9), (r * 1.04, 0.13, 0.95), (r * 0.8, 0.15, 0.6)], at, sides=14)
    b.use("Cotton").p.cylinder(r=r * 0.90, h=h - 0.12, sides=14, at=(x, y, z + 0.12), color="")
    b.tone(0.74)
    rows, n = 3, 7
    q = (h - 0.16) / rows
    for j in range(rows):
        for i in range(n):  # only where somebody can look: the front half and the sides
            a = math.pi * (i + 0.5 * (j % 2) + 0.25) / n
            c = (x - r * 0.93 * math.cos(a), y - r * 0.93 * math.sin(a), z + 0.15 + q * (j + 0.5))
            m = mark(b)
            b.use(chans[(i + 2 * j) % len(chans)]).p.cylinder(r=q * 0.50, h=0.11, sides=9, at=(0, 0, -0.055), color="").bevel(0.03)
            b.tone(0.90)
            for d in (-0.055, 0.055):
                b.use("Cocoa").p.cylinder(r=0.026, h=0.015, sides=5, at=(d, 0, 0.052), color="")
                b.tone(0.6)
            place(b, m, Matrix.Translation(c) @ Matrix.Rotation(math.atan2(-math.sin(a), -math.cos(a)), 4, "Z") @ Matrix.Rotation(math.radians(90), 4, "Y"))
    b.use(chans[0]).p.lathe([(r * 1.10, h - 0.10), (r * 1.14, h - 0.02), (r * 1.0, h + 0.03), (r * 1.02, h + 0.08), (r * 0.7, h + 0.19), (0, h + 0.23)], sides=16, at=at, color="").smooth()
    b.tone(lambda co, no: 0.78 + 0.16 * max(0, no.z))


def shutter(b, s, hinge, turn):
    """A wafer for a shutter: crossed ridges on both sides."""
    m = mark(b)
    W, H, z0 = 2.0, 4.15, 3.05
    b.use("Straw").board((W, 0.20, H), (0.22 + W / 2, 0, z0), bevel=0.06).coat(0.80)
    for side in (-1, 1):
        for i in range(5):
            b.board((0.11, 0.09, H - 0.02), (0.29 + (W - 0.14) * i / 4, side * 0.125, z0 + 0.01), bevel=0.03).coat(0.92)
        for j in range(9):
            b.board((W - 0.02, 0.08, 0.11), (0.22 + W / 2, side * 0.12, z0 + 0.03 + (H - 0.17) * j / 8), bevel=0.03).coat(0.90)
    for z in (3.6, 6.4):
        b.use("Honey").p.cylinder(r=0.13, h=0.5, sides=8, at=(0.26, 0, z), color="").bevel(0.03)
        b.tone(0.88)
    M = Matrix.Translation((hinge[0], hinge[1], 0)) @ Matrix.Rotation(math.radians(turn if s > 0 else 180 - turn), 4, "Z")
    place(b, m, M)


def lollipop(b, x, y, h, R, chans):
    """Stands in a pot: a striped stick and a round sweet."""
    b.use("Mint").turned([(0.52, 0, 0.6), (0.60, 0.05, 0.85), (0.70, 0.62, 0.92), (0.78, 0.66, 0.96), (0.78, 0.84, 0.98), (0.66, 0.84, 0.8), (0.62, 0.70, 0.5), (0.0, 0.70, 0.5)], (x, y, 0), sides=16)
    for i in range(9):  # gumdrops for earth
        q, a = (0, 0) if i == 0 else (0.40, math.tau * i / 8)
        b.use(("Icing", "Yellow", "Sky", "Candy")[i % 4]).p.sphere(r=0.21, detail=1, at=(x + q * math.cos(a), y + q * math.sin(a), 0.78 + 0.05 * (i % 2)), color="").smooth()
        b.tone(lambda co, n: 0.76 + 0.2 * n.z)
    cane(b, x, y, 0.72, h - R * 0.8, r=0.13)
    swirl(b, (x, y, h), R, 0.36, chans, arms=len(chans) * 3, twist=2.6)


def sugar(b, text):
    market.deck(b, 7.0, 4.4)
    for x in (-5.0, 5.0):
        for y in (-3.35, 3.35):
            b.use("Stone").p.cylinder(r=0.62, h=0.5, sides=12, at=(x, y, 0.2), color="").bevel(0.08)
            b.tone(0.78)
            cane(b, x, y, 0.62, 7.92)
            b.use("Honey").turned([(0.44, 7.3, 0.7), (0.50, 7.36, 0.9), (0.50, 7.52, 0.95), (0.42, 7.58, 0.8)], (x, y, 0), sides=12)
    b.use("Timber")
    for y, row in ((-3.35, 0), (3.35, 1)):
        b.board((10.9, 0.42, 0.46), (0, y, 7.55), bevel=0.08, row=row)
    for x in (-5.0, 5.0):
        b.board((0.40, 6.6, 0.42), (x, 0, 7.56), bevel=0.06, row=2)
    market.wall(b, -4.72, 4.72, 0.3, 7.6, 3.45)
    # The counter: a sweet tin with stripes, two brass rims and a button for a badge.
    pts = oval(4.7, 1.28, 1.0, k=4, long=14, deep=1)
    n, cy = len(pts), -2.45
    for part, ch in ((0, "Cotton"), (1, "Mint")):
        V, F, U = [], [], []
        for i in range(n):
            if i % 2 != part:
                continue
            (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
            k = len(V)
            V += [(x0, y0 + cy, 0.28), (x1, y1 + cy, 0.28), (x1, y1 + cy, 2.70), (x0, y0 + cy, 2.70)]
            F.append((k, k + 1, k + 2, k + 3))
            U += [0.74, 0.74, 0.92, 0.92]
        b.use(ch).raw(V, F, U, out=lambda m: (m.x * 0.05, m.y - cy, 0) if abs(m.x) < 3.7 else (m.x - math.copysign(3.7, m.x), m.y - cy, 0), smooth=True)
    for z0, z1 in ((0.24, 0.52), (2.36, 2.64)):
        rim = lambda g, z: [(*q, z) for q in [(x, y + cy) for x, y in oval(4.7 + g, 1.28 + g, 1.0 + g, k=4, long=14, deep=1)]]
        rings(b, "Honey", [rim(0.0, z0), rim(0.10, z0 + 0.06), rim(0.10, z1 - 0.06), rim(0.0, z1)], [0.6, 0.84, 0.92, 0.95], lambda m: (m.x * 0.05, m.y - cy, 0) if abs(m.x) < 3.7 else (m.x - math.copysign(3.7, m.x), m.y - cy, 0))
    b.use("Timber").board((9.9, 3.05, 0.32), (0, cy, 2.60), bevel=0.12, row=2)
    b.use("Trim").p.cylinder(r=0.86, h=0.16, sides=24, at=(0, cy - 1.24, 1.46), rot=(90, 0, 0), color="").bevel(0.05)
    b.tone(0.92)
    b.use("Icing").p.cylinder(r=0.66, h=0.16, sides=22, at=(0, cy - 1.36, 1.46), rot=(90, 0, 0), color="").bevel(0.06)
    b.tone(0.86)
    for dx, dz in ((-0.17, -0.17), (0.17, -0.17), (-0.17, 0.17), (0.17, 0.17)):
        b.use("Cocoa").p.cylinder(r=0.085, h=0.03, sides=8, at=(dx, cy - 1.50, 1.46 + dz), rot=(90, 0, 0), color="")
        b.tone(0.6)
    # Shelves with jars of buttons above, folded cloth in the shop's flavours below.
    market.shelf(b, -4.5, 4.5, 2.75, (0.5, 2.55, 4.55), h=6.4)
    mixes = (("Candy", "Cotton"), ("Mint", "Sky"), ("Yellow", "Toffee"), ("Icing", "Lilac"), ("Sky", "Cotton", "Icing"))
    for i in range(5):
        jar(b, (-3.6 + 1.8 * i, 2.70, 4.75), mixes[i], h=1.3)
    flavours = (("Candy", "Cotton"), ("Cocoa", "Icing", "Cream"), ("Icing", "Sky"), ("Mint", "Cocoa"), ("Toffee", "Cream"))
    for i, chans in enumerate(flavours):
        market.folded(b, (-3.6 + 1.8 * i, 2.70, 2.75), 1.35, 0.95, 4, chans, 0.33)
    # A dish of sweets at the end of the counter.
    b.use("Trim").turned([(0.34, 0, 0.7), (0.38, 0.05, 0.92), (0.16, 0.14, 0.7), (0.16, 0.24, 0.8), (0.62, 0.42, 0.90), (0.80, 0.62, 0.97), (0.72, 0.62, 0.8), (0.0, 0.46, 0.55)], (3.70, -2.55, 2.92), sides=18)
    for i in range(11):
        q, a = (0, 0) if i > 8 else (0.42, math.tau * i / 9)
        candy(b, (3.70 + q * math.cos(a) + 0.2 * (i > 8) * (1 if i == 9 else -1), -2.55 + q * math.sin(a), 2.92 + (0.50 if i < 9 else 0.70)), ("Candy", "Mint", "Yellow", "Icing", "Sky")[i % 5], turn=a + 1.2 * i)
    for s in (-1, 1):
        shutter(b, s, (s * 5.0, -3.62), -26)
        market.lamp(b, (s * 3.9, -3.42, 5.55), 0.72)
        b.use("Metal").p.cylinder(r=0.035, h=0.75, sides=5, at=(s * 3.9, -3.42, 6.9), color="")
        b.tone(0.5)
    # The lid: a toffee-coloured tin rim, scallops under it, icing that runs over its edge.
    hx, hy, r = LID
    at = lambda g, z, k=6, long=22, deep=17: [(x, y + YC, z) for x, y in oval(hx + g, hy + g, max(0.3, r + g * (1 if g > 0 else 0.42)), k, long, deep)]
    away = lambda m: (m.x if abs(m.x) > hx - r else 0.02 * m.x, m.y if abs(m.y) > hy - r else 0.02 * m.y, 0)
    rings(b, "Toffee", [at(0, 7.92), at(0, 9.05)], [0.80, 0.90], away)
    rings(b, "Honey", [at(-0.02, 7.86), at(0.11, 7.93), at(0.11, 8.10), at(0, 8.17)], [0.6, 0.86, 0.94, 0.97], away)
    foot = at(-0.02, 7.90)
    b.use("Timber").raw(foot, [tuple(range(len(foot)))], [0.24] * len(foot), out=(0, 0, -1))
    market.soffit(b, -hx + 0.75, hx - 0.75, YC - hy + 0.75, YC + hy - 0.75, 7.86)
    edge = at(0.03, 7.96, 5, 10, 8)
    market.tongues(b, [*edge, edge[0]], 0.78, ("Cotton", "Icing"), away)
    m = len(at(0, 0))
    drop = [0.34 + 0.22 * math.sin(i * 0.93 + 0.7) + 0.12 * math.sin(i * 0.41 + 1.9) for i in range(m)]
    skirt = [[(x, y, z - drop[i] + (0.06 if j else 0)) for i, (x, y, z) in enumerate(at(g, 8.98))] for j, g in enumerate((0.05, 0.20))]
    prof = [(0.27, 8.98), (0.16, 9.28), (-0.45, 9.78), (-1.5, 10.38), (-2.8, 10.86), (-4.05, 11.08)]
    icing = [at(g, z) for g, z in prof]
    rings(b, "Icing", skirt + icing, [0.66, 0.80, 0.88, 0.92, 0.92, 0.90, 0.92, 0.94], lambda q: (*away(q)[:2], 0.2 + 2.5 * max(0, q.z - 9.0)))
    b.raw(icing[-1], [tuple(range(m))], [0.94] * m, out=(0, 0, 1))
    for k in range(46):  # sprinkles, sunk a little into the icing
        j = 2 + k % 3
        i, t = (k * 37) % m, 0.25 + 0.5 * ((k * 7) % 5) / 4
        p, q = Vector(icing[j - 1][i]), Vector(icing[j][i])
        c = p.lerp(q, t)
        g = mark(b)
        b.use(("Yellow", "Sky", "Cotton", "Mint", "Candy")[k % 5]).p.cylinder(r=0.075, h=0.40, sides=6, at=(0, 0, -0.20), color="").bevel(0.03)
        b.tone(0.92)
        side = Vector(icing[j][(i + 1) % m]) - Vector(icing[j][i - 1])
        up = side.normalized().cross((q - p).normalized())
        up = up if up.z > 0 else -up
        lie = (Matrix.Rotation(k * 1.9, 4, up) @ side.normalized().to_4d()).to_3d()
        place(b, g, Matrix.Translation(c + up * 0.045) @ lie.to_track_quat("Z", "Y").to_matrix().to_4x4())
    # On top: a peppermint in its wrapper, with gumdrops round its foot.
    swirl(b, (0, YC, 12.42), 1.5, 0.95, ("Cotton", "Candy"))
    for s in (-1, 1):
        twist(b, (s * 1.42, YC, 12.42), s)
    for i in range(8):
        a = math.tau * (i + 0.5) / 8
        b.use(("Mint", "Yellow", "Sky", "Lilac")[i % 4]).p.lathe([(0.40, -0.1), (0.42, 0.10), (0.34, 0.42), (0.20, 0.56), (0, 0.60)], sides=12, at=(1.65 * math.cos(a), YC + 1.05 * math.sin(a), 11.0), color="").smooth()
        b.tone(lambda co, no: 0.76 + 0.18 * max(0, no.z))
    y = YC - hy - 0.52
    market.name_board(b, (0, y, 8.62), 3.45, "Cocoa", high=0.72, back=YC - hy + 0.1, wide=0.8)
    text.append(("Sugar Stitch", (0, y - 0.18, 8.62), 1.08, "Trim"))
    lollipop(b, -6.55, -5.75, 4.5, 1.02, ("Icing", "Cotton", "Sky"))
    lollipop(b, -5.05, -6.05, 3.1, 0.74, ("Yellow", "Cotton", "Mint"))
    market.basket(b, (5.9, -5.75, 0), 0.98, 1.3)
    for i, ch in enumerate(("Candy", "Mint", "Toffee")):
        a = math.tau * i / 3 + 0.9
        market.bolt(b, (5.9 + 0.43 * math.cos(a), -5.75 + 0.43 * math.sin(a), 0.98), 1.0 + 0.16 * i, 0.37, ch, along="z")


# ---- what it sells

def band(b, ch, z0, z1, tone=0.92):
    """A flat band of colour round a standing roll."""
    n, R = 14, market.GOOD_R + 0.012
    V, F = [], []
    for i in range(n):
        a0, a1 = math.tau * (i + 0.5) / n, math.tau * (i + 1.5) / n  # on the roll's own faces
        k = len(V)
        V += [(R * math.sin(t), -R * math.cos(t), h) for t, h in ((a0, z0), (a1, z0), (a1, z1), (a0, z1))]
        F.append((k, k + 1, k + 2, k + 3))
    b.use(ch).raw(V, F, [tone] * len(V), out=lambda m: (m.x, m.y, 0), smooth=True)


def spiral(r, turns=1.6, w=0.035, n=16):
    line = [((r * (0.12 + 0.88 * i / n)) * math.cos(math.tau * turns * i / n), (r * (0.12 + 0.88 * i / n)) * math.sin(math.tau * turns * i / n)) for i in range(n + 1)]
    return [[line[i], line[i + 1], tuple(q * (1 + w / r * 2.2) for q in line[i + 1]), tuple(q * (1 + w / r * 2.2) for q in line[i])] for i in range(n)]


def good(b, name, before):
    H, R = market.GOOD_H, market.GOOD_R
    plain = dict(at=(0, 0, 0), L=H, r=R, along="z")  # no loose end: it would hide the pattern
    if name == "RollCandy":
        market.bolt(b, ch="Cotton", **plain)
        for i in range(9):
            w = math.tau * R / 9
            market.patch(b, "Candy", math.tau * i / 9, H / 2, [(-0.32, -0.80), (-0.32 + w * 0.42, -0.80), (0.32 + w * 0.42, 0.80), (0.32, 0.80)], 0.88)
    elif name == "RollNeapolitan":
        market.bolt(b, ch="Cream", **plain)
        band(b, "Cocoa", 0.05, 0.60, 0.88)
        band(b, "Icing", 0.60, 1.15, 0.92)
    elif name == "RollCottonCandy":
        market.bolt(b, ch="Icing", **plain)
        for j in range(5):
            for i in range(9):
                a = math.tau * (i + 0.5 * (j % 2)) / 9
                b.use(("Sky", "Sky", "Lilac", "Icing", "Icing")[j]).p.sphere(r=0.21, detail=0, at=((R - 0.05) * math.sin(a), -(R - 0.05) * math.cos(a), 0.20 + 0.34 * j), color="").smooth()
                b.tone(lambda co, no: 0.84 + 0.13 * no.z)
    elif name == "RollMintChip":
        market.bolt(b, ch="Mint", **plain)
        for j in range(6):
            for i in range(8):
                k = i + 8 * j
                t = k * 1.3
                q = 0.05 + 0.02 * (k % 3)
                market.patch(b, "Cocoa", math.tau * (i + 0.5 * (j % 2) + 0.2 * math.sin(k * 2.2)) / 8, 0.20 + 0.27 * j + 0.05 * math.sin(k * 1.7), [(q * math.cos(t + g), q * math.sin(t + g)) for g in (0, 1.7, 3.0, 4.6)], 0.80)
    elif name == "RollToffee":
        market.bolt(b, ch="Toffee", **plain)
        for j in range(3):
            for i in range(5):
                for quad in spiral(0.20):
                    market.patch(b, "Cream", math.tau * (i + 0.5 * (j % 2)) / 5, 0.36 + 0.51 * j, quad, 0.95)
    elif name == "Gumdrops":
        b.use("Mint").turned([(0.50, 0.0, 0.55), (0.60, 0.04, 0.8), (0.64, 0.60, 0.95), (0.60, 0.64, 1.0), (0.56, 0.58, 0.7)], (0, 0, 0), sides=16)
        for i in range(19):
            q, a = (0, 0) if i == 0 else (0.24, math.tau * i / 6) if i < 7 else (0.44, math.tau * i / 12)
            b.use(("Icing", "Yellow", "Sky", "Lilac", "Mint", "Candy")[i % 6]).p.lathe([(0.13, -0.12), (0.145, 0.0), (0.115, 0.12), (0.06, 0.17), (0, 0.18)], sides=8, at=(q * math.cos(a), q * math.sin(a), 0.86 - 0.9 * q * q), color="").smooth()
            b.tone(lambda co, no: 0.78 + 0.18 * max(0, no.z))
    else:
        before(b, name)


GOODS = ("RollCandy", "RollNeapolitan", "RollCottonCandy", "RollMintChip", "RollToffee", "Gumdrops")


def register(m):
    m.TINT.update(TINT)
    m.STANDS += ("sugar",)
    m.NAMES["sugar"] = "Sugar Stitch"
    m.LOCK["sugar"] = 12
    m.BASE["sugar"] = 2.92
    m.DISPLAY["sugar"] = [(x, -2.70, 2.92 + m.SHOW_H, t, 1.0) for x, t in ((-3.55, -8), (-1.72, -4), (1.72, 4))]
    m.ATTEND["sugar"] = (0.0, -0.45, 1.75, "Rabbit", 1.2)
    m.SIGN["sugar"] = ((0, YC - LID[1] - 0.70, 8.62), 3.45)
    m.SAMPLE["sugar"] = (("RollCandy", None), ("RollNeapolitan", None), ("Gumdrops", None))
    m.SOLID["sugar"] = [((0, 0, 0.12), (14, 8.8, 0.24)), ((0, -2.45, 1.45), (9.9, 3.0, 2.9)), ((0, -2.65, 3.8), (8.8, 1.7, 1.8)), ((0, 2.95, 3.8), (10.0, 1.6, 7.6)), ((-5.8, -5.9, 1.9), (3.0, 1.9, 3.8)), ((5.9, -5.75, 1.1), (2.0, 2.0, 2.2)), ((0, -0.45, 2.6), (2.0, 1.6, 5.2))]
    m.SOLID["sugar"] += [((x, y, 3.8), (0.8, 0.8, 7.6)) for x in (-5.0, 5.0) for y in (-3.35, 3.35)] + [((s * 6.05, -4.15, 5.1), (2.2, 1.4, 4.3)) for s in (-1, 1)]
    before = m.good
    m.good = lambda b, name: good(b, name, before)
    m.sugar = sugar
