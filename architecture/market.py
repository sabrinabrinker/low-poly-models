"""The four market stands and the goods they show. Look approved by the user on 2026-12-22;
the refinements asked for with it are built in: keep the designs, targeted fixes only.

One kit (deck, posts, counter, shelf, goods, name board), four outlines:
  cotton     Stuffing Central  a classic striped stall with open stuffing sacks on its ridge
  rainbow    Rainbow Threads   an arch of seven cloth bands on giant cotton reels
  specialty  Specialty Stitch  an opened sewing box under a gingham lid with a pincushion
  dreamy     Dreamy Goods      a round canopy with a star on top and a moon behind its name
Original designs. Front to -Y, ground at 0, each about 14 x 9 studs. TEXT: words are drawn live.
"""
import math

from mathutils import Matrix, Vector

from lowpoly import architecture as arch
from lowpoly import furnish

TINT = {"Timber": "#D9A76C", "Dark": "#A9744F", "Trim": "#FCF5E6", "Cream": "#F6E8CC", "Sage": "#91B79B", "Pink": "#E8A5AE", "Honey": "#EABF72", "Stone": "#CFC2AE", "Metal": "#5C5550", "Lamp": "#FFE9AE",
        "Leaf": "#86B45F", "LeafDark": "#55813F", "Cotton": "#FFFBF2", "Red": "#E08A80", "Orange": "#EFB181", "Yellow": "#F4D991", "Green": "#A4C79B", "Blue": "#9CBEDA", "Purple": "#BCABD9", "Rose": "#F0B4C3", "Linen": "#F1E6D3", "Pellet": "#B8AFA4",
        "Black": "#4B4450", "Berry": "#E08A90", "Lilac": "#CFC0E7", "Night": "#918EC6", "Velvet": "#A8789F", "Straw": "#EBCF9C", "Cloth": "#F0B4C3", "Path": "#D9CBB4"}
RAINBOW = ("Red", "Orange", "Yellow", "Green", "Blue", "Purple", "Rose")
STANDS = ("cotton", "rainbow", "specialty", "dreamy")
NAMES = {"cotton": "Stuffing Central", "rainbow": "Rainbow Threads", "specialty": "Specialty Stitch", "dreamy": "Dreamy Goods"}
LOCK = {"rainbow": 3, "specialty": 8, "dreamy": 16}


# ---- the shared kit

def deck(b, w, d):
    b.use("Stone")
    for x0, x1, y0, y1 in ((-w, w, -d, -d + 0.5), (-w, w, d - 0.5, d), (-w, -w + 0.5, -d + 0.5, d - 0.5), (w - 0.5, w, -d + 0.5, d - 0.5)):
        b.board((x1 - x0, y1 - y0, 0.34), ((x0 + x1) / 2, (y0 + y1) / 2, 0), bevel=0.08).coat(0.78)
    b.use("Timber").planks(-w + 0.45, w - 0.45, -d + 0.45, d - 0.45, wide=1.7, along="x", z=0.24)


def post(b, x, y, h, r=0.27, ch="Timber"):
    b.use("Stone").board((0.95, 0.95, 0.5), (x, y, 0.1), bevel=0.1).coat(0.74)
    b.use(ch).board((2 * r, 2 * r, h - 0.5), (x, y, 0.55), bevel=0.09, row=1)


def counter(b, x0, x1, y, h=2.9, deep=1.5, panel="Sage", top="Timber"):
    n = max(2, round((x1 - x0) / 1.15))
    b.use(panel)
    for i in range(n):
        a, c = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        b.board((c - a - 0.05, 0.22, h - 0.75), ((a + c) / 2, y - deep / 2 + 0.12, 0.5), bevel=0.06).coat(0.80)
    b.use(panel)
    for x in (x0 + 0.12, x1 - 0.12):
        b.board((0.22, deep - 0.1, h - 0.75), (x, y, 0.5), bevel=0.05).coat(0.74)
    b.use("Timber")
    b.board((x1 - x0 + 0.1, 0.34, 0.34), ((x0 + x1) / 2, y - deep / 2 + 0.1, 0.26), bevel=0.06, row=0)
    b.use(top).board((x1 - x0 + 0.7, deep + 0.6, 0.34), ((x0 + x1) / 2, y, h - 0.32), bevel=0.1, row=2)


def wall(b, x0, x1, z0, z1, y, tone=0.86):
    """Boarded back wall, finished inside and out, in a timber frame."""
    for look, at in ((-1, y - 0.09), (1, y + 0.09)):
        b.use("Cream").sheet_wall(x0, x1, z0, z1, at, tile="beadboard", tone=tone, look=look)
    b.use("Timber")
    for x in (x0, x1):
        b.board((0.3, 0.36, z1 - z0), (x, y, z0), bevel=0.06, row=1)
    for z in (z0, z1 - 0.28):
        b.board((x1 - x0, 0.34, 0.28), ((x0 + x1) / 2, y, z), bevel=0.06, row=0)


def gable(b, put, a0, a1, z0, top, out, tone=1.0, step=3.16):
    """A boarded gable: put(a, z) gives the point, top(a) the height of its upper edge."""
    cuts = sorted({a0, a1, *(a0 + step * i for i in range(1, math.ceil((a1 - a0) / step - 1e-6)))})
    high = max(top(a0 + (a1 - a0) * i / 40) for i in range(41)) - z0
    for lo, hi in zip(cuts, cuts[1:]):
        n = max(1, round((hi - lo) / 0.55))
        for i in range(n):
            a, c = lo + (hi - lo) * i / n, lo + (hi - lo) * (i + 1) / n
            V = [(a, z0), (c, z0), (c, top(c)), (a, top(a))]
            V = [q for k, q in enumerate(V) if k < 2 or q[1] - z0 > 0.01]
            if len(V) > 2:
                b.raw([put(*q) for q in V], [tuple(range(len(V)))], [(q[0] - lo) / step * tone for q in V], [0.26 + 0.46 * (q[1] - z0) / high for q in V], out=out, tile="beadboard")


def soffit(b, x0, x1, y0, y1, z, wide=0.95):
    """Boards seen from below, joints staggered, on two cross beams."""
    n = round((y1 - y0) / wide)
    for i in range(n):
        a, c = y0 + (y1 - y0) * i / n + 0.03, y0 + (y1 - y0) * (i + 1) / n - 0.03
        cut = x0 + (x1 - x0) * (0.38 if i % 2 else 0.64)
        for k, (lo, hi) in enumerate(((x0, cut - 0.03), (cut + 0.03, x1))):
            t = b.rng.random() * 0.2
            b.raw([(lo, a, z), (hi, a, z), (hi, c, z), (lo, c, z)], [(0, 1, 2, 3)], [t, t + (hi - lo) / 12, t + (hi - lo) / 12, t], [0.16, 0.16, 0.84, 0.84], out=(0, 0, -1), tile=f"board{(i + k) % 2}")


def tie(b, at, w, d, h, ch):
    """A ribbon round a pile of folded cloth."""
    x, y, z = at
    b.use(ch)
    b.board((0.2, d + 0.08, 0.05), (x, y, z + h), bevel=0).coat(0.86)
    b.board((0.2, 0.05, h), (x, y - d / 2 - 0.02, z), bevel=0).coat(0.8)
    for s in (-1, 1):
        b.p.sphere(r=0.17, detail=1, at=(x + s * 0.17, y - d / 2 - 0.05, z + h + 0.03), scale=(1.25, 0.6, 0.8), color="").smooth()
        b.tone(lambda co, n: 0.8 + 0.12 * n.z)


def shelf(b, x0, x1, y, zs, deep=1.1, h=6.4, ch="Timber"):
    b.use(ch)
    for x in (x0, x1):
        b.board((0.26, deep, h - 0.3), (x, y, 0.3), bevel=0.05, row=1)
    for i, z in enumerate(zs):
        b.board((x1 - x0 + 0.1, deep, 0.2), ((x0 + x1) / 2, y, z), bevel=0.05, row=i % 3)


def name_board(b, at, half, ch, rim="Trim", high=0.72, back=None, wide=0.62):
    """The board with the live name; back: the y its two arms reach, into the roof behind."""
    x, y, z = at
    if back is not None:
        b.use("Timber")
        for s in (-1, 1):
            b.board((0.24, back - y - 0.05, 0.24), (x + s * half * wide, (back + y + 0.05) / 2, z - 0.12), bevel=0.04, row=0)
    b.use(rim).cutout(furnish.rounded(half + 0.2, high + 0.2, 28, 3.6), 0.3, at=(x, y + 0.12, z), bevel=0.08).coat(0.9)
    b.use(ch).cutout(furnish.rounded(half, high, 28, 3.6), 0.3, at=(x, y, z), bevel=0.07).coat(0.74, 0.9)


def bolt(b, at, L, r, ch, along="x", tail=0.0, core="Straw", sides=14):
    """A roll of cloth: a card core that stands out, layers wound at both ends, and a loose
    end. along x: at is its left end; z: it stands on at. tail: length of the loose end."""
    ax, u, v = {"x": ((1, 0, 0), (0, -1, 0), (0, 0, 1)), "z": ((0, 0, 1), (1, 0, 0), (0, -1, 0)), "y": ((0, -1, 0), (-1, 0, 0), (0, 0, 1))}[along]
    ax, u, v, at = Vector(ax), Vector(u), Vector(v), Vector(at)
    P = lambda q, a, h: tuple(at + ax * h + (u * math.cos(a) + v * math.sin(a)) * q)
    n = sides
    ring = lambda q, h: [P(q, math.tau * i / n, h) for i in range(n)]
    rows = [(0.30, 0.06, 0.40), (0.52, 0.015, 0.90), (0.55, 0.05, 0.60), (0.78, 0.0, 0.92), (0.81, 0.04, 0.62), (1.0, 0.03, 0.97)]
    V, U = [], []
    for q, h, t in rows + [(q, L - h, t) for q, h, t in rows[::-1]]:
        V += ring(r * q, h)
        U += [t - (0.10 if q == 1 else 0) * (0.5 + 0.5 * math.sin(math.tau * i / n * 3)) * 0.6 for i in range(n)]
    F = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(2 * len(rows) - 1) for i in range(n)]
    mid = at + ax * L / 2
    def out(m):
        d = m - mid
        side = d - ax * d.dot(ax)
        end = d.dot(ax)
        return tuple(ax * end if abs(end) > L / 2 - 0.075 and side.length < r * 0.97 else side)
    b.use(ch).raw(V, F, U, out=out, smooth=True)
    b.use(core)
    if along != "z":  # a standing roll rests on its cloth
        b.p.cylinder(r=r * 0.30, h=0.16, sides=8, at=P(0, 0, -0.10), rot={"x": (0, 90, 0), "y": (90, 0, 0)}[along], color="")
        b.tone(0.62)
    b.p.cylinder(r=r * 0.30, h=0.16, sides=8, at=P(0, 0, L - 0.06), rot={"x": (0, 90, 0), "z": (0, 0, 0), "y": (90, 0, 0)}[along], color="")
    b.tone(0.62)
    if tail:  # the loose end leaves the roll along its tangent and falls (lying) or curls (standing)
        if along == "z":
            path = [(r * 1.0, 1.25), (r * 1.05, 0.95), (r * 1.14, 0.65), (r * 1.32, 0.40)]
            pts = [Vector((math.cos(a) * q, 0, 0)) + Vector((0, -math.sin(a) * q, 0)) for q, a in path]
            pts = [at + q for q in pts]
        else:
            pts = [at + u * r * 0.80 + v * r * 0.66, at + u * r * 1.05 + v * r * 0.10, at + u * r * 1.09 - v * tail * 0.55, at + u * r * 1.05 - v * tail]
        w = (0.05, L - 0.05)
        V = [tuple(q + ax * h) for q in pts for h in w]
        o = tuple(u if along != "z" else u - v * -0.3)
        F = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(pts) - 1)]
        U = [0.90, 0.90, 0.96, 0.96, 0.82, 0.82, 0.98, 0.98]
        b.use(ch).raw(V, F, U, out=o, smooth=True)
        b.raw([tuple(Vector(q) - Vector(o).normalized() * 0.03) for q in V], F, [0.5] * 8, out=tuple(-Vector(o)), smooth=True)


def folded(b, at, w, d, layers, chans, h=0.36, closed=False):
    """A pile of folded cloth: each piece shows its round fold in front and the edges of its
    layers at the sides. closed: a wall behind those edges, for a pile seen from close by, where the
    gaps between them would show right through it."""
    x, y, z = at
    for i in range(layers):
        q = 1 - 0.03 * (i % 2)
        W, D, z0 = w * q / 2, d * q / 2, z + i * h
        prof = [(D, 0.02 * h, 0.55), (-D + 0.16, 0.0, 0.55), (-D + 0.03, 0.24 * h, 0.76), (-D, 0.5 * h, 0.88), (-D + 0.03, 0.78 * h, 0.95), (-D + 0.16, 0.99 * h, 0.97), (0, 1.04 * h, 0.95), (D, 0.97 * h, 0.90)]
        V = [(x + s * W, y + a, z0 + c) for a, c, _ in prof for s in (-1, 1)]
        U = [t for _, _, t in prof for _ in (0, 1)]
        n = len(prof)
        b.use(chans[i % len(chans)]).raw(V, [(2 * k, 2 * k + 1, 2 * ((k + 1) % n) + 1, 2 * ((k + 1) % n)) for k in range(n)], U, out=lambda m, c=Vector((x, y, z0 + h / 2)): Vector((0, (m.y - c.y) / D, 2 * (m.z - c.z) / h)), smooth=True)
        if closed:
            for s in (-1, 1):
                b.raw([(x + s * W, y + a, z0 + c) for a, c, _ in prof], [tuple(range(n))], [0.56] * n, out=(s, 0, 0))
        for s in (-1, 1):  # three layers seen from the side
            for k in range(3):
                a0, a1 = z0 + h * (0.03 + k * 0.32), z0 + h * (0.31 + k * 0.32)
                X = x + s * (W + (0.01 if closed else 0))
                ys = (-D + 0.08, -D / 2, 0, D / 2, D) if closed else (-D + 0.08, D)  # closed: bends along with the wall behind
                m = len(ys)
                b.raw([(X, y + a, c) for c in (a0, a1) for a in ys], [(i, i + 1, m + i + 1, m + i) for i in range(m - 1)], [0.62] * m + [0.92] * m, out=(s, 0, 0))


def basket(b, at, r, h, ch="Straw", handles=True):
    """A woven basket: willow over and under, a rolled rim and two handles."""
    x, y, z = at
    turns = max(4, round(math.tau * r / 0.92))
    n = turns * 3
    rows = 0.75 if h > 1.2 else 0.5  # share of the tile (four strands) on each half: strands of one size
    prof = [(0.74, 0.0), (0.90, 0.45), (0.98, 0.88)]
    P = lambda q, i, t: (x + r * q * math.cos(math.tau * i / n), y + r * q * math.sin(math.tau * i / n), z + h * t)
    V, F, U, W = [], [], [], []
    for i in range(n):
        for k in range(2):
            j, a = len(V), (i % 3) / 3
            V += [P(prof[k][0], i, prof[k][1]), P(prof[k][0], i + 1, prof[k][1]), P(prof[k + 1][0], i + 1, prof[k + 1][1]), P(prof[k + 1][0], i, prof[k + 1][1])]
            F.append((j, j + 1, j + 2, j + 3))
            U += [a, a + 1 / 3, a + 1 / 3, a]
            W += [k * (1 - rows), k * (1 - rows), k * (1 - rows) + rows, k * (1 - rows) + rows]
    b.use(ch).raw(V, F, U, W, out=lambda m: (m.x - x, m.y - y, 0), tile="wicker")
    b.p.lathe([(r * 0.86, h * 0.80), (r * 1.08, h * 0.86), (r * 1.10, h * 0.94), (r * 1.02, h), (r * 0.90, h * 0.97), (r * 0.84, h * 0.80), (0, h * 0.78)], sides=n, at=at, color="").smooth()
    b.tone(lambda co, no: 0.70 + 0.20 * max(0, no.z) + 0.10 * math.sin(math.atan2(co.y - y, co.x - x) * n * 0.5 + (co.z - z) * 12))
    if handles:
        for s in (-1, 1):
            arc = [(x + s * r * (1.04 + 0.16 * math.sin(math.pi * k / 5)), y - r * 0.32 * math.cos(math.pi * k / 5), z + h * 0.92 + r * 0.36 * math.sin(math.pi * k / 5)) for k in range(6)]
            b.beam([(q, 0.055, 0.055) for q in arc], (s, 0, 0), (0, 0, 1), bevel=0.02).coat(0.72)


def puff(b, at, r, ch="Cotton", n=5, turn=0.0):
    """Loose cotton: one soft clump."""
    x, y, z = at
    for i in range(n):
        a = math.tau * i / (n - 1) + turn if i else 0
        q = 0.0 if not i else 0.58
        k = 0.78 if i else 1.0
        b.use(ch).p.sphere(r=r * k, detail=2 if r > 0.8 else 1, at=(x + q * r * math.cos(a), y + q * r * math.sin(a), z + (0.22 * r if not i else 0)), scale=(1, 1, 0.86), color="").smooth()
        b.tone(lambda co, n: 0.86 + 0.12 * n.z)


def spool(b, at, r, h, ch, sides=16, wind=0):
    b.use("Timber").turned([(r * 0.94, 0, 0.6), (r, 0.04 * h, 0.95), (r, 0.13 * h, 0.95), (r * 0.62, 0.18 * h, 0.5)], at, sides=sides)
    n = wind or max(3, min(6, round(h / r * 2.2)))
    prof = [(r * 0.62, 0.17 * h)]
    for i in range(n):
        a, s = 0.18 * h + 0.64 * h * i / n, 0.64 * h / n
        prof += [(r * 0.72, a + 0.08 * s), (r * 0.81, a + 0.5 * s)]
    b.use(ch).p.lathe(prof + [(r * 0.72, 0.815 * h), (r * 0.62, 0.83 * h)], sides=sides, at=at, color="").smooth()
    b.tone(lambda co, n: 0.74 + 0.20 * max(0, n.z) + 0.05 * n.x)
    b.use("Timber").turned([(r * 0.62, 0.82 * h, 0.4), (r, 0.87 * h, 0.9), (r, 0.96 * h, 0.95), (r * 0.94, h, 0.98), (r * 0.26, h, 0.9), (0, 0.95 * h, 0.1)], at, sides=sides)


def sack(b, at, r, h, ch="Linen", fill=None, tag="Metal", seed=1):
    """A slumped sack: broad and heavy at the foot, a rolled neck, open with its filling
    in sight (fill: channel of the pellets) or tied. The tag is a scale weight."""
    x, y, z = at
    n = 14
    prof = [(0.92, 0.0, 0.5), (1.12, 0.10, 0.66), (1.16, 0.30, 0.80), (1.02, 0.60, 0.86), (0.84, 0.84, 0.78)]
    prof += [(0.98, 0.94, 0.97), (0.92, 1.02, 0.97), (0.74, 0.92, 0.55)] if fill else [(0.34, 0.98, 0.55), (0.52, 1.14, 0.92), (0.40, 1.20, 0.95), (0.0, 1.10, 0.6)]
    V, U = [], []
    for q, t, u in prof:
        for i in range(n):
            a = math.tau * i / n
            fold = 1 + 0.05 * math.cos(5 * a + seed) * (1 - abs(2 * t - 1) * 0.5)
            V.append((x + r * q * fold * math.cos(a), y + r * q * fold * math.sin(a), z + h * t))
            U.append(u + 0.05 * math.cos(5 * a + seed))
    F = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(prof) - 1) for i in range(n)]
    top = z + h * 0.93
    b.use(ch).raw(V, F, U, out=lambda m: (m.x - x, m.y - y, 0.6 if m.z > top else 0) if not (fill and math.hypot(m.x - x, m.y - y) < r * 0.90 and m.z > top) else (x - m.x, y - m.y, 0.8), smooth=True)
    if fill:
        rng = b.rng
        b.use(fill).p.sphere(r=r * 0.80, detail=1, at=(x, y, z + h * 0.86), scale=(1, 1, 0.34), color="").smooth()
        b.tone(0.62)
        for i in range(26):  # heavy round pellets
            q, a = r * 0.72 * math.sqrt((i + 0.5) / 26), i * 2.4
            b.p.sphere(r=r * rng.uniform(0.105, 0.135), detail=0, at=(x + q * math.cos(a), y + q * math.sin(a), z + h * 0.86 + r * 0.27 * math.sqrt(max(0, 1 - (q / r / 0.8) ** 2)) + 0.02), color="").smooth()
            b.tone(lambda co, no: 0.76 + 0.2 * no.z)
    else:
        b.use("Honey").p.lathe([(r * 0.36, h * 0.93), (r * 0.42, h * 0.95), (r * 0.42, h * 1.01), (r * 0.36, h * 1.03)], sides=10, at=at, color="").smooth()
        b.tone(0.84)
    if tag:  # a little scale weight stitched on the front: this filling is heavy
        k = r * 0.30
        fy = y - r * 1.17
        b.use(tag).cutout([(-k, 0), (k, 0), (k * 0.72, k * 1.35), (-k * 0.72, k * 1.35)], 0.10, at=(x, fy, z + h * 0.26), bevel=0.03).coat(0.95)
        b.use(tag).p.lathe([(k * 0.20, -0.05), (k * 0.46, -0.05), (k * 0.46, 0.05), (k * 0.20, 0.05)], sides=10, at=(x, fy, z + h * 0.26 + k * 1.62), rot=(90, 0, 0), color="")
        b.tone(0.9)


def bead_bin(b, at, w, d, h):
    """A wooden trough of foam beads, light as air: big soft pastel balls heaped high, one
    more on the counter, and a scoop."""
    x, y, z = at
    b.use("Timber")
    for s in (-1, 1):
        b.board((w, 0.14, h), (x, y + s * (d / 2 - 0.07), z), bevel=0.04, row=1)
        b.board((0.14, d - 0.26, h), (x + s * (w / 2 - 0.07), y, z), bevel=0.04, row=2)
    b.use("Cotton").ground(x - w / 2 + 0.1, x + w / 2 - 0.1, y - d / 2 + 0.1, y + d / 2 - 0.1, z=z + h * 0.72, tone=0.7)
    mix = ("Cotton", "Rose", "Cotton", "Blue", "Cotton", "Yellow", "Cotton", "Green")
    k = 0
    r = 0.165
    for layer, inset in ((0, 0.24), (1, 0.42), (2, 0.66)):
        W, D = w / 2 - inset, d / 2 - inset
        if D < 0.02:
            D = 0
        for i in range(max(1, round(2 * W / 0.33)) + 1):
            for j in range(round(2 * D / 0.32) + 1):
                px = x - W + 2 * W * i / max(1, round(2 * W / 0.33)) + 0.05 * math.sin(k * 2.1)
                py = y - D + (2 * D * j / round(2 * D / 0.32) if round(2 * D / 0.32) else D) + 0.05 * math.cos(k * 1.7)
                b.use(mix[k % 8]).p.sphere(r=r, detail=0 if layer == 0 else 1, at=(px, py, z + h * 0.80 + layer * 0.23), color="").smooth()
                b.tone(lambda co, no: 0.84 + 0.14 * no.z)
                k += 1


SHOW_H, SHOW_R = 0.44, 0.74  # the display stand: every stand has two, all alike


def showpiece(b, spot, base):
    """The display stand for one ingredient that is for sale now: a cream drum with honey rims,
    a flat felt top and a name card in front (the name is drawn live). spot: x, y, z of the top,
    turn; base: the counter below. Dreamy Goods lifts it on a turned foot."""
    x, y, z, turn = spot
    m = b.mark()
    h, R = SHOW_H, SHOW_R
    if z - base > h + 0.02:
        f = z - base - h
        b.use("Trim").turned([(0.46, 0, 0.75), (0.50, 0.07, 0.95), (0.20, 0.16, 0.7), (0.17, f * 0.6, 0.86), (0.30, f - 0.05, 0.8), (0.42, f + 0.03, 0.9)], (0, 0, -z + base), sides=14)
    b.use("Trim").turned([(R - 0.06, -h, 0.66), (R - 0.06, -0.05, 0.92)], (0, 0, 0), sides=20)
    for z0, z1 in ((-h, -h + 0.09), (-0.09, 0.0)):
        b.use("Honey").turned([(R - 0.03, z0, 0.62), (R, z0 + 0.025, 0.84), (R, z1 - 0.025, 0.92), (R - 0.035, z1, 0.98)], (0, 0, 0), sides=20)
    n = 20  # felt, set into the rim and level with it
    ring = [((R - 0.09) * math.cos(math.tau * i / n), (R - 0.09) * math.sin(math.tau * i / n), 0.004) for i in range(n)]
    b.use("Pink").raw(ring, [tuple(range(n))], [0.86] * n, out=(0, 0, 1))
    b.use("Honey").cutout(plate(CARD_W + 0.05, 0.36, 0.11), 0.07, at=(0, -R - 0.005, -h / 2 - 0.18), bevel=0.02).coat(0.86)
    b.use("Trim").cutout(plate(CARD_W - 0.05, 0.27, 0.08), 0.05, at=(0, -R - 0.045, -h / 2 - 0.135), bevel=0.015).coat(0.95)
    b.place(m, Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z"))


CARD_W = 1.42


def plate(w, h, r, k=4):
    """A rounded oblong standing on 0."""
    pts = []
    for cx, cz, a0 in ((w / 2 - r, r, -90), (w / 2 - r, h - r, 0), (-w / 2 + r, h - r, 90), (-w / 2 + r, r, 180)):
        pts += [(cx + r * math.cos(math.radians(a0 + 90 * i / k)), cz + r * math.sin(math.radians(a0 + 90 * i / k))) for i in range(k + 1)]
    return pts


def ribbon_roll(b, x, y, z, ch, length, sway, r=0.44, w=0.40):
    """A wound ribbon on a rod along X, and its loose end: one band that lies on the last
    winding, leaves the roll where it turns downwards and hangs in a slight curve."""
    n, t = 14, 0.017  # half the thickness of the band
    prof = [(0.12, 0.0, 0.60), (0.26, 0.0, 0.92), (0.29, 0.016, 0.62), (r - 0.035, 0.0, 0.94), (r, 0.035, 0.80)]
    rows = prof + [(q, w - h, u) for q, h, u in prof[::-1]]
    P = lambda q, a, h: (x - w / 2 + h, y - q * math.cos(a), z + q * math.sin(a))  # a 0 is the front, 90 the top
    V, U = [], []
    for q, h, u in rows:
        V += [P(q, math.tau * i / n, h) for i in range(n)]
        U += [u] * n
    F = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(rows) - 1) for i in range(n)]
    mid = Vector((x, y, z))
    def out(m):
        d = m - mid
        return (d.x, 0, 0) if abs(d.x) > w / 2 - 0.025 else (0, d.y, d.z)
    b.use(ch).raw(V, F, U, out=out, smooth=True)
    b.use("Timber").p.cylinder(r=0.13, h=w + 0.05, sides=8, at=(x - w / 2 - 0.025, y, z), rot=(0, 90, 0), color="")
    b.tone(0.70)
    R = r + t - 0.004  # the band rests on the winding
    path = [(y - R * math.cos(math.radians(a)), z + R * math.sin(math.radians(a))) for a in (103, 77, 51, 26, 0)]
    steps = 5
    for i in range(1, steps + 1):  # leaves along the tangent, swings out a little, ends turning in
        s = i / steps
        path.append((y - R - sway * math.sin(math.pi * 0.85 * s) * s ** 0.6, z - length * s))
    half, e = w / 2 - 0.012, 0.028
    cut = [(-half, 0), (-half + e, t), (half - e, t), (half, 0), (half - e, -t), (-half + e, -t)]
    V, U = [], []
    for i, (py, pz) in enumerate(path):
        a, c = path[max(0, i - 1)], path[min(len(path) - 1, i + 1)]
        d = Vector((0, c[0] - a[0], c[1] - a[1])).normalized()
        nrm = Vector((0, d.z, -d.y))  # to the outside of the roll: the street
        for dx, dn in cut:
            slant = 0.10 * (dx / half) * (i == len(path) - 1)  # cut off at an angle
            q = Vector((x + dx, py, pz)) + nrm * dn + d * slant
            V.append(tuple(q))
            U.append((0.97 if dn > 0 else 0.86 if dn == 0 else 0.62) - 0.07 * math.sin(1.3 * i))
    m = len(cut)
    F = [(i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k) for i in range(len(path) - 1) for k in range(m)] + [tuple(range(m)), tuple(range((len(path) - 1) * m, len(path) * m))]
    centers = [Vector((x, *q)) for q in path]
    def away(c):
        near = min(centers, key=lambda q: (q - c).length)
        j = centers.index(near)
        i0 = max(0, min(len(path) - 2, j if j + 1 < len(path) and (c - near).dot(centers[j + 1] - near) > 0 else j - 1))
        a, e_ = centers[i0], centers[i0 + 1]
        k = (c - a).dot(e_ - a) / (e_ - a).length_squared
        flat = c - (a + (e_ - a) * k)
        if k < 0.02 and i0 == 0 or k > 0.98 and i0 == len(path) - 2:
            return (e_ - a) * (1 if k > 0.5 else -1)
        return Vector((flat.x * 0.15, flat.y, flat.z)) if abs(abs(c.x - x) - half) > e * 0.6 else Vector((flat.x, flat.y * 4, flat.z * 4))
    b.use(ch).raw(V, F, U, out=away, smooth=True)


def rod(b, p, q, r, sides=8):
    """A straight round pin from p to q."""
    p, q = Vector(p), Vector(q)
    d = (q - p).normalized()
    u = d.orthogonal().normalized()
    v = d.cross(u)
    V = [tuple(c + (u * math.cos(math.tau * i / sides) + v * math.sin(math.tau * i / sides)) * r) for c in (p, q) for i in range(sides)]
    line = lambda m: m - (p + d * (m - p).dot(d))
    b.raw(V, [(i, (i + 1) % sides, sides + (i + 1) % sides, sides + i) for i in range(sides)], [0.72] * sides + [0.95] * sides, out=line, smooth=True)


def tomato(b, y0, z0):
    """The pincushion: a plump cushion drawn in by six threads, a felt crown sewn on along its
    surface, four pins stuck into its shoulders, and a piped collar that seats it on the lid."""
    lobes = 6
    prof = [(1.30, 0.0), (1.74, 0.16), (2.06, 0.46), (2.24, 0.86), (2.27, 1.26), (2.13, 1.66), (1.83, 1.98), (1.40, 2.19), (0.92, 2.26), (0.48, 2.21), (0.16, 2.10)]
    def P(t, a, lift=0.0):
        """The surface: t runs 0..10 up the profile, lift stands off it."""
        t = min(len(prof) - 1.001, max(0.0, t))
        k = int(t)
        f = t - k
        q = [prof[min(len(prof) - 1, max(0, k + d))] for d in (-1, 0, 1, 2)]
        cr = lambda c: 0.5 * (2 * q[1][c] + (q[2][c] - q[0][c]) * f + (2 * q[0][c] - 5 * q[1][c] + 4 * q[2][c] - q[3][c]) * f * f + (3 * q[1][c] - q[0][c] - 3 * q[2][c] + q[3][c]) * f ** 3)
        r, z = cr(0), cr(1)
        seam = (0.5 + 0.5 * math.cos(lobes * a)) ** 2.2
        deep = 0.085 * min(1.0, r / 1.2)
        base = Vector((r * (1 - deep * seam) * math.cos(a), y0 + r * (1 - deep * seam) * math.sin(a), z0 + z - 0.13 * seam * max(0.0, (z - 1.4) / 0.86) * min(1.0, r / 0.9)))
        if lift:
            e = 0.05
            du = P(t + e, a) - P(t - e, a)
            dv = P(t, a + 0.03) - P(t, a - 0.03)
            nrm = dv.cross(du).normalized()
            if nrm.dot(base - Vector((0, y0, z0 + 1.0))) < 0:
                nrm = -nrm
            base += nrm * lift
        return base
    seg, up = 36, [0, 1, 2, 3, 4, 5, 5.5, 6, 6.5, 7, 7.5, 8, 9, 10]
    V, U = [], []
    for t in up:
        for i in range(seg):
            a = math.tau * i / seg
            V.append(tuple(P(t, a)))
            seam = (0.5 + 0.5 * math.cos(lobes * a)) ** 2.2
            U.append(0.72 + 0.022 * t - 0.17 * seam)
    F = [(k * seg + i, k * seg + (i + 1) % seg, (k + 1) * seg + (i + 1) % seg, (k + 1) * seg + i) for k in range(len(up) - 1) for i in range(seg)]
    F.append(tuple(range((len(up) - 1) * seg, len(up) * seg)))
    b.use("Berry").raw(V, F, U, out=lambda m: (m.x, m.y - y0, 1.6 * (m.z - z0 - 1.05)) if m.z < z0 + 2.0 else (0.2 * m.x, 0.2 * (m.y - y0), 1), smooth=True)
    # The collar: a turned ring sunk into the lid, a white piping like the lid's own round it.
    b.use("Timber").p.lathe([(2.02, z0 - 0.26), (2.16, z0 - 0.10), (2.17, z0 + 0.10), (2.08, z0 + 0.24), (1.90, z0 + 0.28), (1.60, z0 + 0.20)], sides=28, at=(0, y0, 0), color="").smooth()
    b.tone(lambda co, n: 0.72 + 0.2 * n.z)
    m, k, V = 32, 6, []
    for i in range(m):
        a = math.tau * i / m
        x, y = 2.24 * math.cos(a), y0 + 2.24 * math.sin(a)
        for j in range(k):
            g = math.tau * j / k
            V.append((x + 0.12 * math.cos(g) * math.cos(a), y + 0.12 * math.cos(g) * math.sin(a), lid_top(x, y - y0) + 0.05 + 0.12 * math.sin(g)))
    F = [(i * k + j, i * k + (j + 1) % k, (i + 1) % m * k + (j + 1) % k, (i + 1) % m * k + j) for i in range(m) for j in range(k)]
    def ring(c):
        a = math.atan2(c.y - y0, c.x)
        x, y = 2.24 * math.cos(a), y0 + 2.24 * math.sin(a)
        return c - Vector((x, y, lid_top(x, y - y0) + 0.05))
    b.use("Cotton").raw(V, F, [0.92] * len(V), out=ring, smooth=True)
    # Felt leaves: each lies on a lobe, its rim sunk into the cushion, its middle padded.
    rows, cols = 9, 5
    for i in range(lobes):
        a0 = math.tau * (i + 0.5) / lobes
        V, U = [], []
        for j in range(rows):
            s = j / (rows - 1)
            t = 9.75 - 4.3 * s  # from the hollow on top down over the shoulder
            r = max(0.18, (P(t, a0) - Vector((0, y0, P(t, a0).z))).length)
            wide = 0.10 + 0.46 * math.sin(math.pi * min(1.0, 0.16 + 0.84 * s)) ** 0.6 if s < 1 else 0.10
            for c in range(cols):
                q = 2 * c / (cols - 1) - 1
                da = min(wide / r, math.pi / lobes * 0.96) * q
                pad = (1 - q * q) * (0.15 if j < rows - 1 else 0.01)  # the tip closes on the cushion
                V.append(tuple(P(t, a0 + da, -0.02 + pad)))
                U.append(0.64 + 0.26 * (1 - abs(q)) + 0.06 * s - 0.10 * (c == 2))
        F = [(j * cols + c, j * cols + c + 1, (j + 1) * cols + c + 1, (j + 1) * cols + c) for j in range(rows - 1) for c in range(cols - 1)]
        b.use("Leaf").raw(V, F, U, out=lambda m: (0.6 * m.x, 0.6 * (m.y - y0), m.z - z0 - 0.6), smooth=True)
    top = P(9.9, 0)
    b.use("Leaf").p.lathe([(0.30, -0.10), (0.33, 0.02), (0.27, 0.12), (0.13, 0.17), (0, 0.18)], sides=12, at=(0, y0, top.z), color="").smooth()
    b.tone(lambda co, n: 0.70 + 0.2 * n.z)
    # Pins: from inside the cushion straight out through the shoulder, a round head on each.
    for a, t, L, lean, ch in ((math.radians(238), 6.05, 1.45, 0.55, "Blue"), (math.radians(300), 6.25, 1.75, 0.75, "Honey"), (math.radians(0), 6.0, 1.35, 0.5, "Pink"), (math.radians(62), 6.2, 1.6, 0.7, "Lilac")):
        p = P(t, a)
        d = ((P(t, a, 0.2) - p).normalized() + Vector((0, 0, lean))).normalized()
        b.use("Stone")
        rod(b, p - d * 0.45, p + d * L, 0.045)
        b.use(ch).p.sphere(r=0.25, detail=2, at=tuple(p + d * (L + 0.17)), color="").smooth()
        b.tone(lambda co, n: 0.80 + 0.15 * n.z)


LID = [(6.0, 4.55, 8.20), (6.25, 4.80, 8.32), (6.25, 4.80, 8.62), (5.95, 4.50, 9.05), (5.15, 3.75, 9.95), (4.35, 3.0, 10.65), (3.55, 2.3, 11.05), (2.9, 1.7, 11.2)]


def lid_top(x, y):
    """Height of the gingham lid above a point near its middle."""
    x, y = abs(x), abs(y)
    if x <= LID[-1][0] and y <= LID[-1][1]:
        return LID[-1][2]
    for (x0, y0, z0), (x1, y1, z1) in zip(LID[::-1], LID[-2::-1]):
        if x <= x1 and y <= y1:
            k = max((x - x0) / (x1 - x0), (y - y0) / (y1 - y0))
            return z0 + (z1 - z0) * k
    return LID[0][2]


def sachet(b, at, s, cloth, ribbon="Trim", charm=None):
    """A scent bag tied with ribbon; the charm tells the scent."""
    x, y, z = at
    n = 12
    V, U = [], []
    for q, t, u in ((0.26, 0, 0.55), (0.46, 0.07, 0.74), (0.50, 0.30, 0.86), (0.36, 0.60, 0.82), (0.15, 0.74, 0.55), (0.30, 0.96, 0.96), (0.24, 1.0, 0.9), (0.04, 0.80, 0.4)):
        for i in range(n):
            a = math.tau * i / n
            f = 1 + 0.10 * math.cos(4 * a) * (t > 0.5)
            V.append((x + s * q * f * math.cos(a), y + s * q * f * math.sin(a), z + s * t))
            U.append(u)
    F = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(7) for i in range(n)]
    b.use(cloth).raw(V, F, U, out=lambda m: (m.x - x, m.y - y, 1.5 if m.z > z + 0.88 * s else 0), smooth=True)
    b.use(ribbon).p.lathe([(0.15 * s, 0.68 * s), (0.20 * s, 0.70 * s), (0.20 * s, 0.79 * s), (0.15 * s, 0.81 * s)], sides=10, at=at, color="").smooth()
    b.tone(0.92)
    for k in (-1, 1):
        b.p.sphere(r=0.13 * s, detail=1, at=(x + k * 0.15 * s, y - 0.21 * s, z + 0.76 * s), scale=(1.3, 0.55, 0.8), color="").smooth()
        b.tone(lambda co, no: 0.82 + 0.14 * no.z)
    def f(dx, dz, o=0.0):  # on the bag's own surface
        q = 0.50 - 0.47 * max(0.0, dz - 0.30) if dz < 0.60 else 0.36 - 1.5 * (min(dz, 0.74) - 0.60)
        return (x + dx * s, y - (math.sqrt(max(0.01, q * q - dx * dx)) + o) * s, z + dz * s)
    if charm == "berry":
        b.use("Red").p.lathe([(0, -0.17 * s), (0.10 * s, -0.08 * s), (0.15 * s, 0.05 * s), (0.10 * s, 0.13 * s), (0, 0.14 * s)], sides=8, at=f(0, 0.34), color="").smooth()
        b.tone(lambda co, no: 0.8 + 0.15 * no.z)
        b.use("Leaf").p.cone(r=0.13 * s, h=0.09 * s, sides=5, at=f(0, 0.45), color="")
        b.tone(0.8)
    elif charm == "lavender":
        for k in range(3):
            b.use("Leaf").beam([(f(0.10 * (k - 1), 0.16, 0.01), 0.012, 0.012), (f(0.17 * (k - 1), 0.40, 0.03), 0.012, 0.012)], (1, 0, 0), (0, 1, 0), bevel=0).coat(0.7)
            b.use("Purple").p.sphere(r=0.075 * s, detail=0, at=f(0.18 * (k - 1), 0.48, 0.0), scale=(0.9, 0.9, 1.9), color="").smooth()
            b.tone(lambda co, no: 0.72 + 0.2 * no.z)
    elif charm == "honey":
        for k in range(4):
            b.use("Timber").p.sphere(r=(0.09, 0.12, 0.12, 0.09)[k] * s, detail=0, at=f(0, 0.22 + 0.075 * k), scale=(1, 1, 0.42), color="").smooth()
            b.tone(0.7)
        b.beam([(f(0, 0.46), 0.022, 0.022), (f(0.05, 0.66, 0.13), 0.022, 0.022)], (1, 0, 0), (0, 1, 0), bevel=0).coat(0.8)
    elif charm == "vanilla":
        for k in range(5):
            a = math.tau * k / 5
            b.use("Trim").p.sphere(r=0.075 * s, detail=0, at=f(0.10 * math.cos(a), 0.34 + 0.10 * math.sin(a)), scale=(1, 0.5, 1), color="").smooth()
            b.tone(0.96)
        b.use("Yellow").p.sphere(r=0.055 * s, detail=0, at=f(0, 0.34, 0.04), color="").smooth()
        b.tone(0.9)


def lamp(b, at, s=0.8):
    from importlib import import_module  # the shop's own lantern, so the street matches
    x, y, z = at
    b.use("Metal").p.cylinder(r=0.03, h=0.4, sides=5, at=(x, y, z + 1.5 * s), color="")
    b.tone(0.5)
    import_module("toy_shop").lantern(b, at, s)


def blooms(b, x0, x1, y, z):
    """A flower box."""
    b.use("Timber").board((x1 - x0, 0.75, 0.62), ((x0 + x1) / 2, y, z), bevel=0.08, row=0)
    n = round((x1 - x0) / 0.42)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        b.use("Leaf").p.sphere(r=0.24, detail=1, at=(x, y + 0.05, z + 0.66), scale=(1.1, 1, 0.7), color="").smooth()
        b.tone(lambda co, n: 0.55 + 0.3 * n.z)
        b.flower((x, y - 0.12 + 0.18 * (i % 2), z + 0.62), 0.24, ("Rose", "Cotton", "Yellow", "Lilac")[i % 4], "Yellow" if i % 4 != 2 else "Orange", lean=(0.1 * (-1) ** i, -0.2), stem=0.34)


def tongues(b, edge, drop, chans, out, k=5):
    """A row of round cloth tongues along the points of edge, front and back."""
    for i, (p, q) in enumerate(zip(edge, edge[1:])):
        p, q = Vector(p), Vector(q)
        V = [p, q] + [q + (p - q) * j / k + Vector((0, 0, -drop * (0.45 + 0.55 * math.sin(math.pi * j / k)))) for j in range(k + 1)]
        o = Vector(out(((p + q) / 2)))
        o.normalize()
        f = [tuple(range(len(V)))]
        b.use(chans[i % len(chans)]).raw([v + o * 0.02 for v in V], [(1, 0, *range(len(V) - 1, 1, -1))], [0.95, 0.95] + [0.78] * (k + 1), out=o)
        b.raw([v - o * 0.02 for v in V], f, [0.45] * len(V), out=-o)


def star(r, inner=0.5, n=5):
    return [(q * math.sin(math.pi * i / n), q * math.cos(math.pi * i / n)) for i in range(2 * n) for q in ((r if i % 2 == 0 else r * inner),)]


# ---- goods that follow the market's rotation: each stands on its own origin

GOOD_H, GOOD_R = 1.75, 0.50


def patch(b, ch, a, h, outline, tone=0.9, lift=0.012):
    """A flat print on an upright roll: outline in studs round the point at angle a, height h.
    It is cut along the roll's own edges, so it lies on every face and none shows through."""
    step, R = math.tau / 14, GOOD_R + lift  # bolt() has 14 sides
    def on(t, z, k):
        t0 = (k + 0.5) * step
        f = (t - t0) / step
        p, q = ((R * math.sin(g), -R * math.cos(g)) for g in (t0, t0 + step))
        return (p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f, z)
    def cut(pts, edge, side):
        out = []
        for p, q in zip(pts, pts[1:] + pts[:1]):
            dp, dq = (p[0] - edge) * side, (q[0] - edge) * side
            if dp >= 0:
                out.append(p)
            if dp * dq < 0:
                out.append((edge, p[1] + (q[1] - p[1]) * dp / (dp - dq)))
        return out
    pts = [(a + x / GOOD_R, h + z) for x, z in outline]
    lo, hi = min(p[0] for p in pts), max(p[0] for p in pts)
    for k in range(math.floor(lo / step - 0.5), math.floor(hi / step - 0.5) + 1):
        t0 = (k + 0.5) * step
        part = cut(cut(pts, t0, 1), t0 + step, -1)
        if len(part) > 2 and max(p[0] for p in part) - min(p[0] for p in part) > 0.004:
            m = t0 + step / 2
            b.use(ch).raw([on(t, z, k) for t, z in part], [tuple(range(len(part)))], [tone] * len(part), out=(math.sin(m), -math.cos(m), 0))


def blob(r, n=8, wob=0.0, seed=0, flat=1.0):
    return [(r * (1 + wob * math.sin(3 * t + seed)) * math.cos(t), flat * r * (1 + wob * math.cos(2 * t + seed)) * math.sin(t)) for t in [math.tau * i / n for i in range(n)]]


def good(b, name):
    plain = dict(at=(0, 0, 0), L=GOOD_H, r=GOOD_R, along="z", tail=1.0)
    if name == "Roll":
        bolt(b, ch="Cloth", **plain)
    elif name == "RollStrawberry":
        bolt(b, ch="Rose", **plain)
        for j in range(4):
            for i in range(7):
                a, h = math.tau * (i + 0.5 * (j % 2)) / 7, 0.28 + 0.40 * j
                patch(b, "Red", a, h, [(0, -0.12), (0.08, -0.04), (0.10, 0.04), (0.05, 0.08), (-0.05, 0.08), (-0.10, 0.04), (-0.08, -0.04)], 0.86)
                patch(b, "Leaf", a, h, [(0.09, 0.07), (0.03, 0.10), (0, 0.14), (-0.03, 0.10), (-0.09, 0.07), (0, 0.05)], 0.86, 0.018)
    elif name == "RollCow":
        bolt(b, ch="Cotton", **plain)
        for i, (a, h, r) in enumerate(((0.0, 0.45, 0.20), (1.0, 1.0, 0.23), (-0.9, 1.25, 0.18), (0.2, 1.42, 0.14), (-1.3, 0.55, 0.22), (1.6, 0.38, 0.16), (2.3, 1.25, 0.22), (-2.3, 1.05, 0.21), (3.1, 0.5, 0.22), (0.55, 0.78, 0.10), (-0.42, 0.88, 0.13), (2.4, 0.66, 0.12))):
            patch(b, "Black", a, h, blob(r, 9, 0.20, i), 0.80)
    elif name == "RollGingham":
        bolt(b, ch="Red", **plain)
        n, R = 14, GOOD_R + 0.012
        for i in range(n):  # the painted checks, wrapped round
            a0, a1 = math.tau * i / n, math.tau * (i + 1) / n
            u = lambda q: 0.12 + 0.76 * ((q % 7) / 7)
            V = [(R * math.sin(t), -R * math.cos(t), h) for t, h in ((a0, 0.05), (a1, 0.05), (a1, GOOD_H - 0.05), (a0, GOOD_H - 0.05))]
            b.raw(V, [(0, 1, 2, 3)], [u(i), u(i) + 0.76 / 7, u(i) + 0.76 / 7, u(i)], [0.12, 0.12, 0.70, 0.70], out=(math.sin(a0), -math.cos(a0), 0), tile="gingham")
    elif name == "RollFloral":
        bolt(b, ch="Lilac", **plain)
        for j in range(4):
            for i in range(6):
                a, h = math.tau * (i + 0.5 * (j % 2)) / 6, 0.28 + 0.40 * j
                f = [(q * math.cos(t), q * math.sin(t)) for k in range(10) for t in (math.tau * k / 10,) for q in ((0.13, 0.065)[k % 2],)]
                patch(b, "Cotton", a, h, f, 0.95)
                patch(b, "Yellow", a, h, blob(0.045, 6), 0.9, 0.018)
    elif name == "RollStar":
        bolt(b, ch="Night", **plain)
        for j in range(4):
            for i in range(5):
                patch(b, "Lamp", math.tau * (i + 0.5 * (j % 2)) / 5, 0.28 + 0.40 * j, star(0.12 if (i + j) % 2 else 0.085), 0.96)
    elif name == "RollFleece":
        bolt(b, ch="Cotton", **plain)
        for j in range(5):
            for i in range(9):
                a = math.tau * (i + 0.5 * (j % 2)) / 9
                b.use("Cotton").p.sphere(r=0.21, detail=0, at=((GOOD_R - 0.05) * math.sin(a), -(GOOD_R - 0.05) * math.cos(a), 0.20 + 0.34 * j), color="").smooth()
                b.tone(lambda co, no: 0.86 + 0.12 * no.z)
    elif name == "Fluff":
        basket(b, (0, 0, 0), 0.68, 0.85, handles=False)
        puff(b, (0, 0, 0.80), 0.50)
    elif name == "Pellets":
        sack(b, (0, 0, 0), 0.58, 1.15, fill="Pellet", seed=2)
    elif name == "Beads":
        rim = [(0.50, 0.0, 0.55), (0.60, 0.04, 0.8), (0.64, 0.60, 0.95), (0.60, 0.64, 1.0), (0.56, 0.58, 0.7)]
        b.use("Timber").turned(rim, (0, 0, 0), sides=16)
        for i in range(19):  # one in the middle, six round it, twelve outside
            q, a = (0, 0) if i == 0 else (0.24, math.tau * i / 6) if i < 7 else (0.44, math.tau * i / 12)
            b.use(("Cotton", "Rose", "Cotton", "Blue", "Cotton", "Yellow")[i % 6]).p.sphere(r=0.15, detail=1, at=(q * math.cos(a), q * math.sin(a), 0.92 - 0.9 * q * q), color="").smooth()
            b.tone(lambda co, no: 0.84 + 0.14 * no.z)
    elif name == "Ribbon":
        spool(b, (0, 0, 0), 0.62, 1.05, "Cloth", 18, 5)
    else:
        cloth, charm = {"Sachet": ("Cream", "vanilla"), "SachetStrawberry": ("Rose", "berry"), "SachetLavender": ("Lilac", "lavender"), "SachetHoney": ("Yellow", "honey")}[name]
        sachet(b, (0, 0, 0), 1.45, cloth, charm=charm)


GOODS = ("Fluff", "Pellets", "Beads", "Ribbon", "Sachet", "Roll", "RollStrawberry", "RollCow", "RollGingham", "RollFloral", "RollStar", "RollFleece", "SachetStrawberry", "SachetLavender", "SachetHoney")
# where everything for sale stands: x, y, z, turn, scale; left to right for the customer
DISPLAY = {  # one showpiece for each ingredient a stand sells at once: four colours, elsewhere two
    "cotton": [(-2.85, -2.75, 2.92 + SHOW_H, -6, 1.0), (0.45, -2.75, 2.92 + SHOW_H, 6, 1.0)],
    "rainbow": [(x, -2.60, 2.92 + SHOW_H, t, 1.0) for x, t in ((-3.66, -8), (-1.76, -4), (1.76, 4), (3.66, 8))],
    "specialty": [(-0.72, -2.55, 3.06 + SHOW_H, -6, 1.0), (1.12, -2.55, 3.06 + SHOW_H, 6, 1.0)],
    "dreamy": [(4.36 * math.cos(math.radians(g)), 4.36 * math.sin(math.radians(g)), 2.92 + SHOW_H + 0.42, g - 270, 1.0) for g in (247, 293)],
}
BASE = {"cotton": 2.92, "rainbow": 2.92, "specialty": 3.06, "dreamy": 2.92}  # the counters' tops
# who minds the stand: x, y, height of the step behind the counter, animal, size
ATTEND = {"cotton": (-1.15, -0.55, 1.45, "Bear", 1.3), "rainbow": (0.0, -0.45, 1.75, "Rabbit", 1.2), "specialty": (-2.9, -0.35, 2.10, "Fox", 1.3), "dreamy": (0.0, -2.05, 1.45, "Bear", 1.3)}
# boxes that stop a player: middle, size
SOLID = {
    "cotton": [((0, 0, 0.12), (14, 8.8, 0.24)), ((-2.0, -2.7, 1.45), (7.5, 2.1, 2.9)), ((-1.9, -2.75, 3.6), (6.6, 1.5, 1.6)), ((0, 3.1, 3.7), (12.4, 1.5, 7.4)), ((3.9, -2.2, 1.1), (3.9, 3.6, 2.2)), ((3.4, 0.4, 1.1), (2.1, 2.1, 2.2)), ((-2.0, -4.72, 0.5), (6.2, 0.9, 1.0)), ((-7.6, -4.6, 1.3), (2.0, 2.0, 2.6))]
    + [((x, y, 3.8), (0.8, 0.8, 7.6)) for x in (-6.1, 6.1) for y in (-3.5, 3.5)],
    "rainbow": [((0, 0, 0.12), (14, 8.8, 0.24)), ((0, -2.6, 1.45), (9.9, 2.1, 2.9)), ((-0.2, -2.6, 3.8), (8.8, 1.6, 1.8)), ((0, 3.3, 3.4), (10.6, 1.7, 6.8)), ((-3.3, -4.75, 0.95), (4.2, 2.1, 1.9)), ((-7.9, -4.3, 0.8), (1.9, 1.9, 1.6)), ((7.8, -4.4, 0.8), (1.9, 1.9, 1.6))]
    + [((x, y, 3.5), (1.7, 1.7, 7.0)) for x in (-5.9, 5.9) for y in (-3.4, 3.3)],
    "specialty": [((0, 0, 0.12), (14, 8.4, 0.24)), ((0, -2.2, 1.5), (10.0, 3.6, 3.0)), ((0, -2.35, 3.95), (7.0, 1.9, 1.8)), ((0, 2.95, 4.2), (9.4, 1.3, 8.4))]
    + [((s * 6.2, -2.2, 3.6), (3.8, 2.8, 5.0)) for s in (-1, 1)] + [((x, -0.35, 4.2), (0.8, 0.8, 8.4)) for x in (-4.6, 4.6)],
    "dreamy": [((0, 0, 0.17), (12.6, 12.6, 0.34)), ((0, -4.35, 1.45), (4.4, 1.9, 2.9)), ((2.95, -3.05, 1.45), (2.6, 2.6, 2.9)), ((-2.95, -3.05, 1.45), (2.6, 2.6, 2.9)), ((4.2, -1.9, 1.45), (1.5, 1.4, 2.9)), ((-4.2, -1.9, 1.45), (1.5, 1.4, 2.9)), ((0, -3.95, 4.1), (6.6, 1.8, 2.4)), ((0, 4.0, 3.5), (7.2, 1.3, 7.0))]
    + [((5.75 * math.cos(math.tau * i / 16), 5.75 * math.sin(math.tau * i / 16), 3.8), (1.4, 1.4, 7.6)) for i in (9.5, 14.5, 1.5, 6.5, 4.0)],
}
for _n, (_x, _y, _h, _, _) in ATTEND.items():  # the attendant on its step
    SOLID[_n].append(((_x, _y, (_h + 3.4) / 2), (2.0, 1.6, _h + 3.4)))
SIGN = {"cotton": ((0, -5.80, 8.85), 4.1), "rainbow": ((0, -4.63, 8.15), 4.35), "specialty": ((0, -5.73, 8.75), 4.3), "dreamy": ((0.25, -7.98, 8.45), 3.75)}  # where the name goes, half its board
COUNTER = 6.0  # a customer stands this far in front of the stand's middle
# a picture needs some rotation: what the concepts show
SAMPLE = {"cotton": (("Fluff", None), ("Roll", "Linen")), "rainbow": (("Roll", "Red"), ("Roll", "Yellow"), ("Roll", "Blue"), ("Roll", "Purple")), "specialty": (("Pellets", None), ("RollStrawberry", None)), "dreamy": (("SachetLavender", None), ("RollStar", None))}


# ---- the stands

def cotton(b, text):
    deck(b, 7.0, 4.4)
    for x in (-6.1, 6.1):
        post(b, x, -3.5, 7.7)
        post(b, x, 3.5, 7.7)
    b.use("Timber").board((12.8, 0.45, 0.5), (0, -3.5, 7.4), bevel=0.08, row=0)
    b.board((12.8, 0.45, 0.5), (0, 3.5, 7.4), bevel=0.08, row=1)
    for s in (-1, 1):
        b.board((0.45, 7.2, 0.45), (s * 6.1, 0, 7.42), bevel=0.06, row=2)
        b.beam([((s * 5.9, -3.5, 5.9), 0.16, 0.18), ((s * 5.4, -3.5, 6.9), 0.16, 0.18), ((s * 4.5, -3.5, 7.5), 0.16, 0.18)], (0, 1, 0), (0, 0, 1), bevel=0.05, row=0)
    wall(b, -5.85, 5.85, 0.3, 7.4, 3.6)
    # Striped cloth over a ridge; the front slope is the broad one.
    zr, yr, ze, yf, yb = 12.0, 0.7, 7.75, -5.3, 4.8
    n = 9
    for s0, s1, y1, out in ((0, 1, yf, -1), (0, 1, yb, 1)):
        for i in range(n):
            a, c = -7.3 + 14.6 * i / n, -7.3 + 14.6 * (i + 1) / n
            V, U = [], []
            for t in (0, 0.25, 0.5, 0.75, 1):
                sag = -0.42 * math.sin(math.pi * t)
                for x, lift in ((a, 0), ((a + c) / 2, 0.13), (c, 0)):
                    V.append((x, yr + (y1 - yr) * t, zr + (ze - zr) * t + sag + lift * (t < 1)))
                    U.append(0.80 + 0.16 * (lift > 0) - 0.05 * (1 - t))
            F = [(3 * r + q, 3 * r + q + 1, 3 * r + q + 4, 3 * r + q + 3) for r in range(4) for q in range(2)]
            b.use(("Cotton", "Sage")[i % 2]).raw(V, F, U, out=(0, out, 1), smooth=True)
            b.raw([(x, y, z - 0.07) for x, y, z in V], F, [0.42] * len(V), out=(0, -out, -1))
        tongues(b, [(-7.3 + 14.6 * i / n, y1, ze) for i in range(n + 1)], 0.95, ("Cotton", "Sage"), lambda m, o=out: (0, o, 0))
    for s in (-1, 1):
        rake = [((s * 7.32, yf, ze), 0.1, 0.18), ((s * 7.32, (yf + yr) / 2, (ze + zr) / 2 - 0.42), 0.1, 0.18), ((s * 7.32, yr, zr), 0.1, 0.18), ((s * 7.32, (yb + yr) / 2, (ze + zr) / 2 - 0.42), 0.1, 0.18), ((s * 7.32, yb, ze), 0.1, 0.18)]
        b.use("Timber").beam(rake, (1, 0, 0), (0, 0, 1), bevel=0.04)
        def rise(y):  # the underside of the cloth
            t = (yr - y) / (yr - (yf if y < yr else yb))
            return zr + (ze - zr) * t - 0.42 * math.sin(math.pi * t) - 0.07
        b.use("Timber").beam([((s * 6.16, y, rise(y) - 0.10), 0.13, 0.12) for y in (yf + 0.1, -4.2, -2.9, -1.6, -0.4, yr, 1.7, 2.8, 3.8, yb - 0.1)], (1, 0, 0), (0, 0, 1), bevel=0.03)
        b.use("Cream")
        for x, look in ((6.2, s), (6.12, -s)):
            gable(b, lambda y, z, x=x: (s * x, y, z), -3.5, 3.5, 7.8, rise, (look, 0, 0))
    b.use("Timber").p.cylinder(r=0.2, h=15.2, sides=10, at=(-7.6, yr, zr), rot=(0, 90, 0), color="")
    b.tone(0.86)
    # Three open stuffing sacks on a cradle over the ridge (approved 2026-12-24).
    import stuffing_crest

    stuffing_crest.crest(b)
    name_board(b, (0, -5.62, 8.85), 4.1, "Sage", back=-3.2)
    text.append((NAMES["cotton"], (0, -5.80, 8.85), 1.12, "Trim"))
    counter(b, -5.4, 1.4, -2.7, panel="Cream")
    folded(b, (-4.55, -2.8, 2.92), 1.5, 1.2, 4, ("Linen",))
    tie(b, (-4.55, -2.8, 2.92), 1.5, 1.2, 1.44, "Sage")
    shelf(b, -5.5, 5.5, 2.9, (0.5, 2.7, 4.7), h=6.7)
    for i in range(8):
        bolt(b, (-5.0 + 1.28 * i, 2.75, 2.92), 1.55, 0.48, "Linen", "z", tail=1.0)
        b.use(("Sage", "Pink", "Honey")[i % 3]).p.lathe([(0.47, -0.1), (0.51, -0.09), (0.51, 0.09), (0.47, 0.1)], sides=16, at=(-5.0 + 1.28 * i, 2.75, 3.68), color="").smooth()
        b.tone(0.84)
    for i in range(4):
        folded(b, (-4.2 + 2.8 * i, 2.8, 4.92), 1.7, 0.95, 3, ("Linen",))
        tie(b, (-4.2 + 2.8 * i, 2.8, 4.92), 1.7, 0.95, 1.08, ("Honey", "Sage", "Pink")[i % 3])
    for x, y, r, h in ((3.2, -2.9, 1.15, 1.7), (5.0, -1.4, 0.95, 1.4), (3.4, 0.4, 1.0, 1.5)):
        basket(b, (x, y, 0.25), r, h)
        puff(b, (x, y, 0.25 + h * 0.90), r * 0.72, n=6, turn=x)
    # A sack of stuffing at the corner.
    b.use("Cream").p.lathe([(0.7, 0), (0.98, 0.25), (1.05, 1.0), (0.86, 1.7), (0.70, 1.86), (0.96, 2.05), (0.88, 2.1), (0.6, 1.9), (0, 1.8)], sides=16, at=(-7.6, -4.6, 0), color="").smooth()
    b.tone(lambda co, n: 0.72 + 0.2 * n.z)
    puff(b, (-7.6, -4.6, 2.05), 0.62, n=6)
    blooms(b, -5.0, 1.0, -4.72, 0.0)
    lamp(b, (-6.1, -4.1, 5.0))
    lamp(b, (6.1, -4.1, 5.0))


def rainbow(b, text):
    deck(b, 7.0, 4.4)
    for x in (-5.9, 5.9):  # giant reels for posts
        for y, chans in ((-3.4, ("Rose", "Yellow", "Blue")), (3.3, ("Purple", "Green", "Orange"))):
            for i, ch in enumerate(chans):
                spool(b, (x, y, 0.25 + i * 2.2), 0.86, 2.2, ch)
    zc, W0 = 6.85, 7.35
    # Seven cloth bands, one arch: each a padded half ring.
    k, step = 22, 0.50
    for i, ch in enumerate(RAINBOW):
        ro, ri = W0 - step * i, W0 - step * (i + 1)
        for face, way in ((-3.3, -1), (4.26, 1)):  # the street and the back
            rings = []
            for j in range(k + 1):
                c, s = math.cos(math.pi * j / k), math.sin(math.pi * j / k)
                P = lambda r, d: (r * c, face + way * d, zc + r * s * 0.80)
                rings.append([P(ro, 0.25), P(ro - 0.10, 0.7), P((ro + ri) / 2, 0.82), P(ri + 0.10, 0.7), P(ri, 0.25), P(ri, 0), P(ro, 0)][::-way])
            b.use(ch).p.loft(rings, color="").smooth()
            b.tone(lambda co, n: 0.82 + 0.10 * n.z + 0.06 * way * n.y)
    # Cream vault behind it.
    V, U, F = [], [], []
    for j in range(k + 1):
        a = math.pi * j / k
        for y in (-3.4, 0.6, 4.4):
            V.append((7.2 * math.cos(a), y, zc + 7.2 * 0.80 * math.sin(a)))
            U.append(0.84 + 0.10 * math.sin(a))
    F = [(3 * j + q, 3 * j + q + 1, 3 * j + q + 4, 3 * j + q + 3) for j in range(k) for q in range(2)]
    mid = Vector((0, 0, zc))
    for i in range(k):  # broad quiet stripes over the vault
        b.use("Honey" if i // 2 % 2 else "Trim").raw(V[3 * i:3 * i + 6], [(q, q + 1, q + 4, q + 3) for q in (0, 1)], U[3 * i:3 * i + 6], out=lambda m: (m.x, 0, m.z - zc), smooth=True)
    low = [(x * 0.985, y, zc + (z - zc) * 0.985) for x, y, z in V]
    for i in range(k):  # the same cloth from below: its stripes show through, paler folds between
        fold = [0.74 if (3 * i + q) // 3 % 2 else 0.58 for q in range(6)]
        b.use("Honey" if i // 2 % 2 else "Trim").raw(low[3 * i:3 * i + 6], [(q, q + 1, q + 4, q + 3) for q in (0, 1)], fold, out=lambda m: (-m.x, 0, zc - m.z), smooth=True)
    b.use("Timber")
    for y in (-1.1, 1.6):  # hoops carry the cloth
        b.beam([((7.0 * math.cos(math.pi * j / k), y, zc + 7.0 * 0.80 * math.sin(math.pi * j / k)), 0.09, 0.13) for j in range(k + 1)], (0, 1, 0), (0, 0, 1), bevel=0, row=1)
    b.use("Cream")
    arch_ = lambda x: zc + 7.1 * 0.80 * math.sqrt(max(0.0, 1 - (x / 7.1) ** 2))
    for y, look in ((4.2, -1), (4.32, 1)):
        gable(b, lambda x, z, y=y: (x, y, z), -7.1, 7.1, zc, arch_, (0, look, 0))
    wall(b, -5.1, 5.1, 0.3, 6.75, 3.95)
    b.use("Timber")
    for y in (-3.4, 3.3):
        b.board((13.4, 0.6, 0.45), (0, y, 6.72), bevel=0.08, row=0)
    for x in (-6.92, 6.92):  # the hoops stand on a plate along each side
        b.board((0.42, 7.6, 0.32), (x, 0.45, 6.66), bevel=0.06, row=1)
    # Bands of thread hang from the beam inside, cloth lengths on the back wall.
    for i, ch in enumerate(RAINBOW):
        x = -4.5 + 1.5 * i
        V = [(x + dx, 3.55 - 0.18 * math.cos(dx * 9), z) for z in (6.7, 5.4, 4.3) for dx in (-0.62, -0.31, 0, 0.31, 0.62)]
        b.use(ch).raw(V, [(5 * r + q, 5 * r + q + 1, 5 * r + q + 6, 5 * r + q + 5) for r in range(2) for q in range(4)], [0.92 if q % 2 else 0.74 for q in range(15)], out=(0, -1, 0), smooth=True)
    name_board(b, (0, -4.45, 8.15), 4.35, "Honey", high=0.70, back=-3.9, wide=0.90)
    text.append((NAMES["rainbow"], (0, -4.63, 8.15), 1.02, "Dark"))
    counter(b, -4.6, 4.6, -2.6, panel="Cream")
    # The counter holds today's four colours and nothing else, two on each side of the attendant (DISPLAY).
    basket(b, (-4.15, -4.75, 0.0), 0.95, 1.30)
    for i, ch in enumerate(("Rose", "Blue", "Yellow")):  # short rolls stand in a basket
        a = math.tau * i / 3 + 0.9
        bolt(b, (-4.15 + 0.42 * math.cos(a), -4.75 + 0.42 * math.sin(a), 0.98), 0.95 + 0.14 * i, 0.36, ch, along="z")
    sack(b, (-2.15, -4.80, 0.0), 0.86, 1.30, tag=None, seed=3)
    shelf(b, -5.0, 5.0, 3.1, (0.5, 2.5), h=4.0)
    for i in range(7):
        folded(b, (-4.2 + 1.4 * i, 3.0, 2.7), 1.15, 0.9, 3, (RAINBOW[i], RAINBOW[(i + 1) % 7]))
    for (x, y, r), chans in zip(((-7.9, -4.3, 0.95), (7.8, -4.4, 0.95)), (("Red", "Yellow", "Blue"), ("Green", "Rose", "Purple"))):
        basket(b, (x, y, 0), r, 1.35)
        for i, ch in enumerate(chans):  # balls of yarn
            a = math.tau * i / 3 + 0.5
            c = (x + 0.42 * math.cos(a), y + 0.42 * math.sin(a), 1.45)
            b.use(ch).p.sphere(r=0.47, detail=2, at=c, color="").smooth()
            b.tone(lambda co, n: 0.80 + 0.12 * math.sin((n.x + 0.8 * n.z) * 13))


def specialty(b, text):
    deck(b, 7.0, 4.2)
    for x in (-4.6, 4.6):
        post(b, x, 3.2, 8.4)
        post(b, x, -0.35, 8.4)
        b.use("Timber").beam([((x, -0.6, 6.5), 0.16, 0.2), ((x, -1.5, 7.6), 0.16, 0.2), ((x, -2.6, 8.3), 0.16, 0.2)], (1, 0, 0), (0, 0, 1), bevel=0.05, row=0)
    # The sewing box itself is the counter.
    b.use("Sage").board((9.6, 3.2, 2.5), (0, -2.2, 0.3), bevel=0.2).coat(0.78)
    b.use("Timber")
    b.board((10.0, 3.6, 0.36), (0, -2.2, 0.24), bevel=0.1, row=0)
    b.board((10.0, 3.6, 0.34), (0, -2.2, 2.72), bevel=0.1, row=2)
    b.use("Trim")
    for x in (-3.15, 0, 3.15):  # drawers with button knobs
        b.board((2.8, 0.16, 1.5), (x, -3.84, 0.92), bevel=0.06).coat(0.88)
        b.use("Pink").p.cylinder(r=0.40, h=0.16, sides=16, at=(x, -3.90, 1.67), rot=(90, 0, 0), color="").bevel(0.05)
        b.tone(0.82)
        for dx, dz in ((-0.11, -0.11), (0.11, -0.11), (-0.11, 0.11), (0.11, 0.11)):
            b.use("Dark").p.cylinder(r=0.055, h=0.03, sides=6, at=(x + dx, -4.05, 1.67 + dz), rot=(90, 0, 0), color="")
            b.tone(0.4)
        b.use("Trim")
    # Two trays a side. The lower one rests on brackets from the box, the upper one on four
    # turned legs; the brass arms that folded them out are pinned to both.
    for s in (-1, 1):
        x0, x1 = 5.9, 6.75
        b.use("Sage").board((2.6, 2.5, 0.72), (s * x0, -2.2, 3.52), bevel=0.12).coat(0.8)
        b.use("Pink").board((2.6, 2.5, 0.72), (s * x1, -2.2, 5.22), bevel=0.12).coat(0.8)
        b.use("Timber").board((2.8, 2.7, 0.18), (s * x0, -2.2, 4.23), bevel=0.06, row=0)
        b.board((2.8, 2.7, 0.18), (s * x1, -2.2, 5.93), bevel=0.06, row=1)
        b.board((0.2, 2.6, 0.34), (s * 4.88, -2.2, 1.15), bevel=0.05, row=2)
        for y in (-3.15, -1.25):
            b.beam([((s * 4.86, y, 1.35), 0.13, 0.15), ((s * 5.55, y, 2.15), 0.13, 0.15), ((s * 6.75, y, 3.58), 0.13, 0.15)], (0, 1, 0), (-s, 0, 1), bevel=0.04, row=0)
            for x in (5.85, 6.85):
                b.turned([(0.13, 0, 0.8), (0.17, 0.08, 0.95), (0.09, 0.2, 0.7), (0.12, 0.42, 0.9), (0.09, 0.64, 0.7), (0.16, 0.76, 0.95), (0.12, 0.84, 0.8)], (s * x, y, 4.40), sides=8)
        for y, o in ((-3.52, -1), (-0.88, 1)):
            p, q = Vector((s * 5.15, y, 4.0)), Vector((s * 6.5, y, 5.62))
            b.use("Honey").beam([(p, 0.04, 0.12), (q, 0.04, 0.12)], (0, 1, 0), (-s * 0.8, 0, 1), bevel=0.03).coat(0.78)
            for c in (p, q):
                b.p.cylinder(r=0.15, h=0.14, sides=10, at=(c.x, c.y + (0.07 if o < 0 else -0.07), c.z), rot=(90, 0, 0), color="").bevel(0.03)
                b.tone(0.92)
        for i, ch in enumerate(("Pink", "Blue", "Honey")):
            spool(b, (s * x1 + 0.75 * (i - 1), -2.75 + 0.8 * (i % 2), 6.11), 0.34, 0.80, ch, 12, 3)
        for i in range(3):
            b.use(("Black", "Honey", "Rose")[i]).p.cylinder(r=0.32, h=0.10, sides=12, at=(s * (x1 + 0.75), -1.35, 6.11 + 0.10 * i), color="").bevel(0.03)
            b.tone(0.8)
    wall(b, -4.35, 4.35, 0.3, 8.2, 3.3)
    for r, z in enumerate((7.35, 5.75)):
        for x in (-4.2, 0, 4.2):  # the rods hang in brackets on the wall
            b.use("Timber").board((0.16, 0.75, 0.2), (x, 2.85, z - 0.24), bevel=0.04, row=2)
        b.use("Timber").p.cylinder(r=0.09, h=8.6, sides=8, at=(-4.3, 2.6, z), rot=(0, 90, 0), color="")
        b.tone(0.7)
        for i in range(8):
            ch = ("Pink", "Honey", "Blue", "Red", "Lilac", "Green", "Black", "Cotton")[(i + 3 * r) % 8]
            x = -3.75 + 1.07 * i
            ribbon_roll(b, x, 2.6, z, ch, 0.86 + 0.16 * math.sin(2.3 * i + 1.7 * r), 0.09 + 0.04 * math.cos(1.9 * i + r))
    # The box top: foam beads left, two of today's prints in the middle (DISPLAY), black cloth right.
    bead_bin(b, (-3.05, -2.3, 3.06), 2.7, 1.8, 0.85)
    for y, z in ((-2.75, 3.42), (-1.95, 3.42), (-2.35, 4.005)):
        bolt(b, (2.35, y, z), 1.9, 0.36, "Black", tail=0.26 if y == -2.75 else 0.0, sides=12)
    # Samples of all four prints lie in the lower trays, whatever is for sale.
    for x, y, ch, ch2 in ((-5.0, -2.75, "Rose", "Red"), (-5.0, -1.65, "Cotton", "Black"), (5.0, -2.75, "Red", None), (5.0, -1.65, "Lilac", "Yellow")):
        if ch2:
            folded(b, (x, y, 4.41), 0.62, 0.8, 2, (ch,), 0.24)
            for i in range(6):
                b.use(ch2).p.cylinder(r=0.05 if ch2 != "Black" else 0.075, h=0.02, sides=7, at=(x - 0.2 + 0.2 * (i % 3), y - 0.2 + 0.36 * (i // 3) + 0.08 * (i % 2), 4.885), color="")
                b.tone(0.85)
        else:
            b.use(ch).cushion(0.31, 0.40, 0.46, (x, y, 4.41), tile="gingham", n=12)
    # Its lid: a padded gingham hip with piped corners and a pincushion on top.
    yc = -0.35
    prof = LID
    length = [0.0]
    for p, q in zip(prof[2:], prof[3:]):
        length.append(length[-1] + math.hypot(q[1] - p[1], q[2] - p[2]))
    length = [0.0, 0.0] + length
    for turn in range(4):
        ax = turn % 2  # which half size runs along this side
        for c in range(8):
            V, U, W = [], [], []
            for k, (hx, hy, z) in enumerate(prof):
                run, off = (hx, hy) if not ax else (hy, hx)
                for q in (c / 8, (c + 1) / 8):
                    along = run * (2 * q - 1)
                    x, y = (along, -off) if turn == 0 else (off, along) if turn == 1 else (-along, off) if turn == 2 else (-off, -along)
                    V.append((x, y + yc, z))
                    U.append(0.5 + 0.40 * along / 6.25)
                    W.append(0.30 + 0.40 * length[k] / 6.25)
            out = ((0, -1, 0.8), (1, 0, 0.8), (0, 1, 0.8), (-1, 0, 0.8))[turn]
            b.use("Pink").raw(V, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(prof) - 1)], U, W, out=lambda m, o=out: o if m.z > 8.31 else (o[0], o[1], -3), smooth=True, tile="gingham")
    top = prof[-1]
    b.raw([(sx * top[0], sy * top[1] + yc, top[2]) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], [0.35, 0.65, 0.65, 0.35], [0.4, 0.4, 0.6, 0.6], out=(0, 0, 1), tile="gingham")
    b.use("Timber").raw([(sx * 6.0, sy * 4.55 + yc, 8.24) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], [0.2] * 4, out=(0, 0, -1))
    soffit(b, -6.0, 6.0, yc - 4.55, yc + 4.55, 8.20)
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.use("Cotton").beam([((sx * hx, sy * hy + yc, z + 0.02), 0.13, 0.11) for hx, hy, z in prof[1:]], (sx, -sy, 0), (sx, sy, 1), bevel=0.05).coat(0.92)
    edge = [(-6.27 + 12.54 * i / 12, -4.82 + yc, 8.34) for i in range(13)] + [(6.27, -4.82 + yc + 9.64 * i / 9, 8.34) for i in range(1, 10)]
    edge += [(-x, 2 * yc - y, z) for x, y, z in edge[1:]]
    tongues(b, edge, 0.75, ("Cotton", "Pink"), lambda m: (0, m.y - yc, 0) if abs(abs(m.y - yc) - 4.82) < 0.05 else (m.x, 0, 0))
    tomato(b, yc, 11.18)
    name_board(b, (0, -5.55, 8.75), 4.3, "Sage", high=0.70, back=-4.8)
    text.append((NAMES["specialty"], (0, -5.73, 8.75), 1.02, "Trim"))


def dreamy(b, text):
    seg = 16
    at = lambda r, i, z: (r * math.cos(math.tau * i / seg), r * math.sin(math.tau * i / seg), z)
    disc = [at(6.6, i, 0.30) for i in range(seg)]
    b.use("Stone").p.cylinder(r=6.9, h=0.34, sides=seg, at=(0, 0, 0), color="").bevel(0.08)
    b.tone(0.76)
    b.use("Timber").p.cylinder(r=6.45, h=0.12, sides=seg, at=(0, 0, 0.27), color="")
    b.tone(0.66)
    posts = [i + 0.5 for i in (9, 14, 1, 6, 3.5)]
    for i in posts:
        x, y, _ = at(5.75, i, 0)
        b.use("Stone").p.cylinder(r=0.6, h=0.5, sides=10, at=(x, y, 0.3), color="").bevel(0.08)
        b.tone(0.8)
        b.use("Trim").turned([(0.30, 0.7, 0.8), (0.36, 0.85, 0.95), (0.27, 1.1, 0.8), (0.24, 4.6, 0.86), (0.24, 8.62 if i % 1 else 8.50, 0.86)], (x, y, 0), sides=12)
        # a drape at each post, gathered by a band
        a = math.tau * i / seg
        t, o = Vector((-math.sin(a), math.cos(a), 0)), Vector((math.cos(a), math.sin(a), 0))
        rings = []
        for z, w, d in ((8.34, 0.98, 0.40), (7.7, 0.95, 0.42), (6.2, 0.80, 0.42), (4.6, 0.42, 0.32), (4.1, 0.34, 0.28), (3.5, 0.44, 0.32), (1.6, 0.72, 0.42), (0.7, 0.80, 0.46)):
            rings.append([tuple(Vector((x, y, z)) + o * (d * math.sin(g) * (1 + 0.16 * math.cos(6 * g))) + t * (w * math.cos(g) * (1 + 0.10 * math.cos(6 * g)))) for g in [math.tau * q / 24 for q in range(24)]])
        # its top ends in the slope of the canopy, between the cloth and its lining
        rings.insert(0, [(px, py, 8.56 + (6.0 - math.hypot(px, py)) * 0.845) for px, py, _ in rings[0]])
        b.use("Lilac").p.loft(rings, color="").smooth()
        b.tone(lambda co, n, o=o, c=Vector((x, y, 0)): 0.70 + 0.20 * n.dot(o) + 0.06 * n.z)
        b.use("Honey").p.lathe([(0.36, -0.16), (0.50, -0.12), (0.50, 0.12), (0.36, 0.16)], sides=14, at=(x, y, 4.12), color="").smooth()
        b.tone(0.84)
    # Canopy: heavy soft cloth in two colours. Broad folds hang from the gathered top, swell
    # between the seams and end in one gathered valance.
    prof = [(7.35, 7.60), (6.85, 7.92), (6.0, 8.62), (4.9, 9.55), (3.7, 10.70), (2.55, 12.10), (1.55, 13.65), (0.80, 15.05), (0.42, 15.75)]
    k = 4
    def soft(r, q, z, flat=0.0):  # q 0..1 over one strip
        swell = math.sin(math.pi * q)
        deep = (0.16 + 0.10 * (1 - r / 7.35)) * min(1.0, r / 2.0) * (1 - flat)
        return r + deep * swell, z + deep * 0.55 * swell
    for i in range(seg):
        V, U = [], []
        for n_, (r, z) in enumerate(prof):
            for c in range(k + 1):
                q = c / k
                R, Z = soft(r, q, z)
                V.append((*at(R, i + q, 0)[:2], Z))
                U.append(0.70 + 0.24 * math.sin(math.pi * q) ** 0.8 + 0.03 * math.sin(3 * z + i))
        w = k + 1
        F = [(w * a + q, w * a + q + 1, w * a + w + q + 1, w * a + w + q) for a in range(len(prof) - 1) for q in range(k)]
        ch = ("Night", "Lilac")[i % 2]
        b.use(ch).raw(V, F, U, out=lambda m: (m.x, m.y, 4), smooth=True)
        lo = [w * a + q for a in (0, 2, 4, 6, 8) for q in (0, 2, 4)]
        b.raw([(V[n_][0] * 0.985, V[n_][1] * 0.985, V[n_][2] - 0.1) for n_ in lo], [(3 * a + q, 3 * a + q + 1, 3 * a + q + 4, 3 * a + q + 3) for a in range(4) for q in (0, 1)], [0.56, 0.74, 0.56] * 5, out=lambda m: (-m.x, -m.y, -4), smooth=True)
        # its length of the valance: three round folds, longest in the middle, closed at the back
        m, V, U = 12, [], []
        for c in range(m + 1):
            q = c / m
            fold = 0.5 - 0.5 * math.cos(math.tau * 3 * q)
            low = 0.72 + 0.42 * math.sin(math.pi * q)
            for d, dz, u in ((0.02, 0.06, 0.80), (0.10 + 0.10 * fold, -0.30, 0.66 + 0.24 * fold), (0.14 + 0.22 * fold, -low + 0.05, 0.70 + 0.26 * fold), (0.10 + 0.18 * fold, -low, 0.62), (0.02 + 0.16 * fold, -low + 0.06, 0.45), (-0.04, 0.0, 0.45)):
                V.append((*at(7.35 + d, i + q, 0)[:2], 7.58 + dz))
                U.append(u)
        F = [(6 * a + q, 6 * a + (q + 1) % 6, 6 * a + 6 + (q + 1) % 6, 6 * a + 6 + q) for a in range(m) for q in range(6)]
        c0 = Vector((*at(7.42, i + 0.5, 0)[:2], 7.1))
        back = {6 * a + q for a in range(m) for q in (3, 4)}
        b.raw(V, [f for n_, f in enumerate(F) if n_ not in back], U, out=lambda m: (m.x, m.y, 0), smooth=True)
        b.raw(V, [f for n_, f in enumerate(F) if n_ in back], U, out=lambda m: (-m.x, -m.y, 0), smooth=True)
    # An open cord round the edge: a lathe would close its ends and hide the canopy from below.
    # It follows the swell of every strip, or the cloth cuts through it.
    cord, n = ((7.32, 7.50), (7.46, 7.54), (7.48, 7.62), (7.44, 7.70), (7.30, 7.74), (7.22, 7.63)), k * seg
    V, U = [], []
    for (r, z), u in zip(cord, (0.70, 0.84, 0.92, 0.92, 0.80, 0.62)):
        for c in range(n):
            R, Z = soft(7.35, c % k / k, 0)
            V.append((*at(r + R - 7.35, c / k, 0)[:2], z + Z))
            U.append(u)
    F = [(a * n + c, a * n + (c + 1) % n, (a + 1) % 6 * n + (c + 1) % n, (a + 1) % 6 * n + c) for a in range(6) for c in range(n)]
    def off(m):  # away from the middle of the cord
        R, Z = soft(7.35, math.atan2(m.y, m.x) / math.tau * seg % 1, 7.61)
        d = 1 - (R + 0.02) / math.hypot(m.x, m.y)
        return m.x * d, m.y * d, m.z - Z
    b.use("Honey").raw(V, F, U, out=off, smooth=True)
    # The gathered top: a cord round it and a ruff above.
    n, V, U = 32, [], []
    for r, z, u in ((0.44, 15.70, 0.6), (0.40, 15.85, 0.55), (0.72, 16.12, 0.94), (0.60, 16.14, 0.85), (0.2, 15.95, 0.5)):
        for c in range(n):
            a = math.tau * c / n
            q = r * (1 + 0.14 * math.cos(8 * a) * (z > 16))
            V.append((q * math.cos(a), q * math.sin(a), z))
            U.append(u)
    b.use("Lilac").raw(V, [(a * n + c, a * n + (c + 1) % n, (a + 1) * n + (c + 1) % n, (a + 1) * n + c) for a in range(4) for c in range(n)], U, out=lambda m: (m.x, m.y, 0) if m.z < 16.05 and math.hypot(m.x, m.y) > 0.42 else (-m.x, -m.y, 1), smooth=True)
    b.use("Honey").p.lathe([(0.40, 15.68), (0.54, 15.72), (0.54, 15.86), (0.40, 15.90)], sides=16, color="").smooth()
    b.tone(0.88)
    b.p.cylinder(r=0.09, h=1.0, sides=8, at=(0, 0, 15.8), color="")
    b.tone(0.8)
    def cloth(i, q, t):
        """A point of the canopy: strip i, q 0..1 across it, t along the profile."""
        n_ = min(len(prof) - 2, max(0, int(t)))
        rows = [soft(prof[k_][0], q, prof[k_][1]) for k_ in (n_, n_ + 1)]
        R, Z = (rows[0][c] + (rows[1][c] - rows[0][c]) * (t - n_) for c in (0, 1))
        return Vector((*at(R, i + q, 0)[:2], Z))
    for i in range(0, seg, 2):  # stars sewn on the dark strips, lying on their curve
        for t0, size in ((2.25, 0.42), (4.30, 0.27)):
            c, side, up = cloth(i, 0.5, t0), cloth(i, 0.6, t0) - cloth(i, 0.4, t0), cloth(i, 0.5, t0 + 0.2) - cloth(i, 0.5, t0 - 0.2)
            nrm = side.cross(up).normalized()
            nrm = nrm if nrm.z > 0 else -nrm
            pts = [cloth(i, 0.5 + 0.2 * x / side.length, t0 + 0.4 * y / up.length) + nrm * 0.03 for x, y in [(0, 0)] + star(size)]
            b.use("Lamp").raw([tuple(q) for q in pts], [(0, k_ + 1, (k_ + 1) % 10 + 1) for k_ in range(10)], [0.95] * 11, out=nrm)
    def hem(m, r):
        """Height of the canopy above a point r from the middle, m strips round."""
        best = min((k_ / 40 for k_ in range(120)), key=lambda t: abs(math.hypot(*cloth(int(m), m % 1, t)[:2]) - r))
        return cloth(int(m), m % 1, best).z
    b.use("Honey").cutout(star(1.25, 0.52), 0.42, at=(0, 0, 16.6), bevel=0.12, upright=True).coat(0.86)
    # Hanging stars and moons under the edge.
    for i, m in enumerate((9.2, 10.3, 11.2, 12.8, 13.7, 14.8)):
        x, y, _ = at(6.6, m, 0)
        L = (0.9, 1.5, 1.0, 1.0, 1.5, 0.9)[i]
        b.use("Trim").p.cylinder(r=0.025, h=hem(m, 6.6) - 7.35 + L, sides=5, at=(x, y, 7.3 - L), color="")
        b.tone(0.8)
        b.use("Lamp" if i % 2 else "Honey").cutout(star(0.36, 0.52), 0.14, at=(x, y, 7.1 - L), bevel=0.04).coat(0.92)
    # Curved counter.
    n, a0, a1 = 12, math.radians(202), math.radians(338)
    arc = [a0 + (a1 - a0) * i / n for i in range(n + 1)]
    P = lambda r, a, z: (r * math.cos(a), r * math.sin(a), z)
    b.use("Trim")
    for i in range(n):
        g0, g1 = arc[i] + 0.012, arc[i + 1] - 0.012
        V = [P(r, g, z) for z in (0.45, 2.55) for r, g in ((4.75, g0), (4.75, g1), (4.5, g1), (4.5, g0))]
        b.use("Trim" if i % 2 else "Pink").raw(V, [(0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)], [0.70] * 4 + [0.86] * 4, out=lambda m, c=Vector(P(4.62, (g0 + g1) / 2, 1.5)): m - c)
    for q, look in ((4.60, 1), (4.56, -1)):  # one lining behind the panels closes their joints
        b.use("Trim").raw([P(q, g, z) for g in arc for z in (0.40, 2.60)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], [0.55] * (2 * n + 2), out=lambda m, k=look: (k * m.x, k * m.y, 0))
    b.use("Timber").p.loft([[P(3.35, g, 2.55), P(5.15, g, 2.55), P(5.25, g, 2.62), P(5.25, g, 2.84), P(5.15, g, 2.92), P(3.35, g, 2.92)] for g in arc], color="")
    b.tone(lambda co, n: 0.66 + 0.22 * n.z)
    # Two display stands on turned feet carry today's goods (DISPLAY); dishes of vanilla beside them.
    for g in (217, 323):
        x, y, _ = P(4.30, math.radians(g), 0)
        b.use("Trim").p.lathe([(0.35, 0), (0.62, 0.05), (0.86, 0.32), (0.90, 0.36), (0.78, 0.36), (0.5, 0.15), (0, 0.13)], sides=16, at=(x, y, 2.92), color="").smooth()
        b.tone(lambda co, n: 0.82 + 0.12 * n.z)
        for q in range(3):
            h = math.tau * q / 3 + 0.5
            sachet(b, (x + 0.36 * math.cos(h), y + 0.36 * math.sin(h), 3.06), 0.74, "Cream", ribbon="Honey", charm="vanilla" if q == 2 else None)
    # A tall shelf behind: cloth in cradles below, one rolled out over the edge, scent above.
    shelf(b, -3.4, 3.4, 4.0, (0.6, 2.7, 4.8), h=7.0, ch="Trim")
    b.use("Honey").board((7.0, 0.12, 0.16), (0, 3.44, 2.74), bevel=0.04).coat(0.88)
    b.board((7.0, 0.12, 0.16), (0, 3.44, 4.84), bevel=0.04).coat(0.88)
    for i, ch in enumerate(("Velvet", "Night", "Cotton", "Lilac", "Velvet", "Night")):
        bolt(b, (-2.8 + 1.12 * i, 3.95, 2.9), 1.6, 0.44, ch, "z", tail=1.0, core="Honey", sides=12)
        b.use("Honey").p.lathe([(0.43, -0.07), (0.47, -0.06), (0.47, 0.06), (0.43, 0.07)], sides=12, at=(-2.8 + 1.12 * i, 3.95, 3.7), color="").smooth()
        b.tone(0.86)
    for i, (ch, charm) in enumerate((("Rose", "berry"), ("Cream", "vanilla"), ("Lilac", "lavender"), ("Yellow", "honey"))):
        sachet(b, (-2.55 + 1.7 * i, 3.85, 5.0), 1.15, ch, charm=charm)
    for i in range(3):
        bolt(b, (-2.6 + 1.9 * i, 4.0, 1.18), 1.5, 0.38, ("Night", "Velvet", "Lilac")[i], tail=0.0, core="Honey", sides=12)
    b.use("Honey").p.cylinder(r=0.05, h=7.05, sides=6, at=(0, 0, 8.7), color="")  # the lamp hangs from the gathered top
    b.tone(0.7)
    b.p.lathe([(0.0, 0.0), (0.34, 0.0), (0.26, 0.18), (0.08, 0.28)], sides=12, at=(0, 0, 8.68), color="").smooth()
    b.tone(0.86)
    b.use("Lamp").p.sphere(r=0.55, detail=2, at=(0, 0, 8.3), color="").smooth()
    b.tone(0.95)
    # A crescent behind the name.
    R = 2.35
    out = [(R * math.cos(g), R * math.sin(g)) for g in [math.radians(q) for q in range(50, 311, 13)]]
    x1, z1 = out[-1]
    inner = [(0.62 + 1.95 * math.cos(g), 1.95 * math.sin(g)) for g in [math.radians(q) for q in range(292, 67, -14)]]
    b.use("Lamp").cutout(out + inner, 0.34, at=(-3.9, -7.55, 9.0), bevel=0.09).coat(0.90)
    b.use("Honey")  # two arms hold it to the canopy
    b.beam([((-3.55, -7.5, 6.92), 0.07, 0.07), ((-3.42, -6.52, 7.62), 0.07, 0.07)], (1, 0, 0), (0, 0, 1), bevel=0).coat(0.8)
    b.beam([((-5.95, -7.5, 8.35), 0.07, 0.07), ((-4.12, -5.16, 8.25), 0.07, 0.07)], (0.78, -0.62, 0), (0, 0, 1), bevel=0).coat(0.8)
    name_board(b, (0.25, -7.80, 8.45), 3.75, "Night", high=0.72)
    text.append((NAMES["dreamy"], (0.25, -7.98, 8.45), 1.05, "Trim"))
    b.use("Honey")
    for x in (-2.6, 2.6):
        b.beam([((x, -7.72, 8.45), 0.07, 0.07), ((x, -5.2, 8.6), 0.07, 0.07)], (1, 0, 0), (0, 0, 1), bevel=0).coat(0.8)


def locked(b, text, count, y=-6.4):
    """In front of a stand somebody has not opened yet: the wares stay in sight."""
    for x in (-5.4, 5.4):
        b.use("Trim").turned([(0.55, 0, 0.7), (0.58, 0.12, 0.9), (0.26, 0.3, 0.8), (0.22, 2.3, 0.9), (0.36, 2.45, 0.95), (0.36, 2.7, 0.95), (0.0, 2.95, 0.98)], (x, y, 0), sides=12)
    for s in (-1, 1):
        pts = [(s * (5.3 - 2.0 * i / 6), 2.42 - 0.75 * math.sin(math.pi * i / 6 * 0.62)) for i in range(7)]
        b.use("Pink").beam([((x, y, z), 0.11, 0.11) for x, z in pts], (0, 1, 0), (0, 0, 1), bevel=0.04).coat(0.84)
    for x in (-2.6, 2.6):
        b.use("Timber").board((0.32, 0.32, 3.9), (x, y + 0.1, 0), bevel=0.07, row=1)
    name_board(b, (0, y - 0.12, 2.75), 3.25, "Cream", rim="Timber", high=1.15)
    text.append(("Discover", (0, y - 0.31, 3.36), 0.62, "Dark"))
    text.append((f"{count} Plushies", (0, y - 0.31, 2.74), 0.80, "Dark"))
    text.append(("to Unlock", (0, y - 0.31, 2.12), 0.62, "Dark"))


def build(name, shut=False):
    text = []
    b = arch.Build(name.capitalize(), TINT, seed=9)
    globals()[name](b, text)
    x, y, h, _, k = ATTEND[name]  # the attendant's step, a little chest with a cushion
    b.use("Timber").board((1.9, 1.5, h - 0.24), (x, y, 0.26), bevel=0.08, row=1)
    b.use("Pink").board((1.7, 1.3, 0.14), (x, y, h - 0.06), bevel=0.06).coat(0.84)
    for dx, dy, dz, turn, _ in DISPLAY[name]:
        showpiece(b, (dx, dy, dz, turn), BASE[name])
    if shut:
        locked(b, text, LOCK[name], {"dreamy": -8.6}.get(name, -6.6))
    obj, report = b.finish(60000)
    return obj, report, text
