"""Stuffing Central's new crest: three plump open stuffing sacks on a wooden cradle over the ridge,
the middle one with a sewn heart and a scoop. It takes the place of the cotton bolls of the approved
stall (market.cotton) and changes nothing else.

market.cotton calls crest(b); scripts/stuffing.py draws it, scripts/stuffing_export.py exports the stall alone.
"""
import math

from lowpoly import furnish
from mathutils import Matrix, Vector

RIDGE = (0.7, 12.0)  # y and height of the ridge pole


def sack(b, r, h, cloth, fluff_ch="Cotton", heart=None, band=None, seed=0, n=22):
    """An open sack standing on (0, 0, 0): heavy at the foot, soft folds, a thick rolled rim, and
    one soft heap of stuffing swelling out of it."""
    prof = [(0.70, 0.0, 0.42), (0.95, 0.03, 0.55), (1.10, 0.16, 0.74), (1.13, 0.34, 0.86), (1.05, 0.55, 0.90), (0.92, 0.74, 0.84), (0.86, 0.84, 0.64),
            (0.97, 0.88, 0.86), (1.03, 0.94, 0.98), (0.98, 1.00, 1.00), (0.86, 0.99, 0.80), (0.80, 0.90, 0.40)]
    fold = lambda a, t: 1 + 0.045 * math.cos(6 * a + seed) * math.sin(math.pi * min(1.0, t * 1.1)) + 0.02 * math.cos(11 * a + 2 * seed) * t
    V, U = [], []
    for q, t, u in prof:
        for i in range(n):
            a = math.tau * i / n
            V.append((r * q * fold(a, t) * math.cos(a), r * q * fold(a, t) * math.sin(a), h * t))
            U.append(max(0.0, min(1.0, u + 0.07 * math.cos(6 * a + seed))))
    F = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(prof) - 1) for i in range(n)]
    b.use(cloth).raw(V, F, U, out=lambda m: (-m.x, -m.y, 0.3 * r) if m.z > h * 0.92 and math.hypot(m.x, m.y) < r * 0.89 else (m.x, m.y, r if m.z > h * 0.96 else 0), smooth=True)

    def belly(x, z):
        """How far forward the cloth is at x, z."""
        t = z / h
        k = next(i for i in range(len(prof) - 1) if prof[i + 1][1] >= t)
        (q0, t0, _), (q1, t1, _) = prof[k], prof[k + 1]
        R = r * (q0 + (q1 - q0) * (t - t0) / (t1 - t0))
        a = -math.acos(max(-1.0, min(1.0, x / R)))
        return R * fold(a, t) * math.sin(a)

    # Stuffing: one heap, its tufts are swellings of the same skin.
    m, rows = 20, 6
    V, U = [], []
    for j in range(rows):
        e = math.radians(-14 + 88 * j / (rows - 1))
        for i in range(m):
            a = math.tau * i / m
            tuft = 1 + 0.09 * math.cos(4 * a + 0.9 * j + seed) * math.cos(e) + 0.03 * math.sin(7 * a - j)
            R = r * 0.83 * tuft
            V.append((R * math.cos(e) * math.cos(a), R * math.cos(e) * math.sin(a), h * 0.95 + r * 0.66 * tuft * math.sin(e)))
            U.append(0.70 + 0.05 * j + 0.8 * (tuft - 1))
    V.append((0.04 * r, 0, h * 0.95 + r * 0.72))
    U.append(1.0)
    F = [(k * m + i, k * m + (i + 1) % m, (k + 1) * m + (i + 1) % m, (k + 1) * m + i) for k in range(rows - 1) for i in range(m)]
    F += [((rows - 1) * m + i, (rows - 1) * m + (i + 1) % m, rows * m) for i in range(m)]
    b.use(fluff_ch).raw(V, F, U, out=lambda q: (q.x, q.y, q.z - h * 0.75), smooth=True)
    if heart:  # a padded patch that follows the belly, its rim a stitch darker
        zc = h * 0.43
        for ch, w, out_, tone in (("Trim", 1.18, 0.02, 0.92), (heart, 0.98, 0.09, None)):
            P = furnish.heart(r * w, 0, 0, 20)
            V, U = [], []
            for s, lift, u in ((1.0, -0.06, 0.5), (1.0, 0.0, 0.72), (0.90, 0.045, 0.9), (0.55, 0.075, 0.96)):
                for x, z in P:
                    V.append((x * s, belly(x * s, zc + z * s) - out_ - lift, zc + z * s))
                    U.append(tone or u)
            V.append((0, belly(0, zc) - out_ - 0.085, zc))
            U.append(tone or 0.98)
            k = len(P)
            F = [(q * k + i, q * k + (i + 1) % k, (q + 1) * k + (i + 1) % k, (q + 1) * k + i) for q in range(3) for i in range(k)] + [(3 * k + i, 3 * k + (i + 1) % k, 4 * k) for i in range(k)]
            b.use(ch).raw(V, F, U, out=(0, -1, 0), smooth=True)
    if band:  # two painted stripes round the belly
        for z0, z1 in ((0.36, 0.46), (0.53, 0.58)):
            V = []
            for z in (z0, z1):
                for i in range(n):
                    a = math.tau * i / n
                    k = next(q for q in range(len(prof) - 1) if prof[q + 1][1] >= z)
                    (q0, t0, _), (q1, t1, _) = prof[k], prof[k + 1]
                    R = r * (q0 + (q1 - q0) * (z - t0) / (t1 - t0)) * fold(a, z) + 0.025
                    V.append((R * math.cos(a), R * math.sin(a), h * z))
            b.use(band).raw(V, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], [0.86] * (2 * n), out=lambda q: (q.x, q.y, 0), smooth=True)


def scoop(b, L):
    """A wooden scoop along +x from its handle's end: a turned handle and a deep round bowl."""
    b.use("Timber").turned([(0.0, 0.0, 0.9), (0.13, 0.03, 0.95), (0.16, 0.12, 0.98), (0.10, 0.26, 0.75), (0.12, 0.55, 0.92), (0.09, 0.42 * L, 0.70), (0.14, 0.50 * L, 0.80), (0.0, 0.54 * L, 0.6)], (0, 0, 0), sides=10, rot=(0, 90, 0))
    n, V, U, F = 9, [], [], []
    rows = [(0.44, 0.10), (0.50, 0.30), (0.62, 0.40), (0.86, 0.42), (1.0, 0.36)]
    for skin, d in ((0, 0.0), (1, 0.055)):
        for t, R in rows:
            for i in range(n):
                a = math.pi + math.pi * i / (n - 1)
                V.append((L * t + (0.05 if skin and t < 0.5 else 0), (R - d) * math.cos(a), (R - d) * 1.05 * math.sin(a) + 0.10))
                U.append(0.92 if not skin else 0.45 + 0.3 * t)
    k = len(rows)
    for s in (0, 1):
        F.append([(s * k * n + j * n + i, s * k * n + j * n + i + 1, s * k * n + (j + 1) * n + i + 1, s * k * n + (j + 1) * n + i) for j in range(k - 1) for i in range(n - 1)])
    b.use("Timber").raw(V, F[0], U, out=lambda m: (0, m.y, m.z - 0.10), smooth=True)
    b.raw(V, F[1], U, out=lambda m: (0, -m.y, 0.10 - m.z + 0.01), smooth=True)
    lip = lambda j, i: ((j * n + i), (j * n + i + k * n))
    rim = [(*lip(j, i), *lip(j + 1, i)[::-1]) for i in (0, n - 1) for j in range(k - 1)]
    b.raw(V, rim, [1.0] * len(V), out=(0, 0, 1))
    b.raw(V, [(*lip(k - 1, i), *lip(k - 1, i + 1)[::-1]) for i in range(n - 1)], [1.0] * len(V), out=(1, 0, 0))


def crest(b):
    y, z = RIDGE
    # Cradle: a thick tray with a rim on three saddles that sit astride the ridge.
    W, D, zt = 8.4, 2.9, z + 0.62
    for x in (-3.0, 0.0, 3.0):
        b.use("Timber").cutout([(-1.12, 0.60), (-1.12, 0.36), (-0.92, -0.62), (-0.66, -0.62), (-0.16, 0.16), (0.16, 0.16), (0.66, -0.62), (0.92, -0.62), (1.12, 0.36), (1.12, 0.60)], 0.34, at=(0, 0, 0), bevel=0.05)
        b.p.rotate((0, 0, 90)).move((x, y, z))
    for i in range(3):
        b.board((W, D / 3 - 0.03, 0.18), (0, y + (i - 1) * D / 3, zt - 0.06), bevel=0.05, row=i)
    for s in (-1, 1):
        b.board((W + 0.2, 0.18, 0.36), (0, y + s * (D / 2 + 0.05), zt - 0.12), bevel=0.06, row=1 + s)
        b.board((0.18, D + 0.1, 0.36), (s * (W / 2 + 0.05), y, zt - 0.12), bevel=0.06, row=1)
    top = zt + 0.10

    def put(at, lean, turn, fn):
        mark = b.mark()
        fn()
        b.place(mark, Matrix.Translation(at) @ Matrix.Rotation(math.radians(lean), 4, "Y") @ Matrix.Rotation(math.radians(turn), 4, "Z"))

    put((0, y, top), 0, 0, lambda: sack(b, 1.45, 2.45, "Straw", heart="Pink", seed=1))
    put((-2.85, y, top), -4, 0, lambda: sack(b, 1.12, 1.75, "Linen", band="Sage", seed=2.2, n=18))
    put((2.85, y, top), 4, 0, lambda: sack(b, 1.12, 1.75, "Linen", band="Pink", seed=4.1, n=18))
    # Scoop: stands in the middle heap, its handle over the rim.
    mark = b.mark()
    scoop(b, 2.3)
    b.place(mark, Matrix.Translation((1.80, y - 0.98, top + 4.12)) @ Matrix.Rotation(math.radians(158), 4, "Z") @ Matrix.Rotation(math.radians(48), 4, "Y"))
