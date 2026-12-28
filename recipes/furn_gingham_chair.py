"""Gingham dining chair (Picnic): a round-backed chair dressed for a picnic. A thick bent hoop of
wood holds a plump gingham pad with a button, seen from both sides; a round seat on four splayed,
turned legs carries a stuffed cushion whose gathered frill falls over the seat's edge and is tied
to the hoop with two bows.

PrimaryColor: hoop, seat, legs. AccentColor: pad, cushion, frill, bows; the cream in the checks
is fixed. Seat top 0.34 H, footprint 3 x 2.5 like the approved dining chair, which it stands beside.
"""
import math

from lowpoly import cozy
from mathutils import Matrix, Vector


def build(lp, p, seed, primary="honey", accent="sage"):
    k = cozy.Kit(p, "seating", primary, accent)
    H = p.palette.cfg.get("avatar_height", 5)
    top = 0.34 * H
    y0, seat_z, seat_t = -0.12, 1.06, 0.26
    a, b = 1.12, 1.02  # half sizes of the seat
    under = seat_z + 0.03

    # Legs: full and round, their feet a little further out than their shoulders.
    prof = [(0.14, 0.0, 0.42), (0.20, 0.09, 0.80), (0.125, 0.24, 0.52), (0.215, 0.68, 0.95), (0.16, 0.86, 0.55), (0.215, 0.94, 0.88), (0.20, under, 0.45)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.turned(prof, (sx * 0.72, y0 + sy * 0.60, 0), sides=8)
            p.warp(lambda co, sx=sx, sy=sy: co + Vector((sx * 0.13, sy * 0.12, 0)) * (1 - co.z / under))
    # Rails between the legs, just under the seat, and the seat itself.
    k.slab(cozy.rounded(a - 0.20, b - 0.20, 12, 3.0), 0.16, (0, y0, seat_z - 0.13), bevel=0.03, row=1)
    k.slab(cozy.rounded(a, b, 20, 3.0), seat_t, (0, y0, seat_z), bevel=0.07, row=2)

    # Hoop: one bent timber, straight at the foot, broad at the shoulders, leaning back.
    foot = seat_z + 0.12
    yb = y0 + b - 0.20
    lean = lambda z: yb + 0.30 * max(0.0, (z - 1.3) / 2.8) ** 1.25
    half = [(0.80, foot), (0.82, 1.62), (0.95, 2.15), (1.05, 2.72), (1.00, 3.26), (0.76, 3.72), (0.40, 3.97), (0.0, 4.04)]
    line = [(x, 0, z) for x, z in half] + [(-x, 0, z) for x, z in reversed(half[:-1])]
    P = [Vector((q.x, lean(q.z), q.z)) for q in cozy.curve(line, 21)]
    T = [(P[min(i + 1, 20)] - P[max(i - 1, 0)]).normalized() for i in range(21)]
    ahead = Vector((0, -1, 0))
    k.beam([(q, 0.155, 0.15) for q in P], lambda i: ahead - T[i] * T[i].dot(ahead), lambda i: T[i].cross(ahead), bevel=0.055, row=0)
    # Rail that carries the pad.
    rz = 1.98
    k.beam([((-0.90, lean(rz), rz), 0.10, 0.11), ((0, lean(rz) + 0.02, rz - 0.03), 0.10, 0.12), ((0.90, lean(rz), rz), 0.10, 0.11)], (0, 1, 0), (0, 0, 1), bevel=0.04, housed=True, row=1)

    # Pad: fills the hoop, a button in its middle, full on both sides.
    zc = 2.98
    inner = [(0.0, 2.04), (0.45, 2.05), (0.74, 2.12), (0.88, 2.42), (0.925, 2.78), (0.86, 3.24), (0.64, 3.62), (0.34, 3.83), (0.0, 3.89)]
    inner = [(q.x, q.y) for q in cozy.curve([(x, z, 0) for x, z in inner], 10)]
    outline = [(x, z - zc) for x, z in inner] + [(-x, z - zc) for x, z in reversed(inner[1:-1])]
    tilt = math.atan2(lean(3.7) - lean(2.1), 1.6)
    M = Matrix.Translation((0, lean(zc), zc)) @ Matrix.Rotation(math.pi / 2 - tilt, 4, "X")
    k.pad(outline, 0.27, 0.22, M, piping=False, button=0.085, steps=((0.58, 0.86), (0.94, 0.38)))

    # Cushion and its frill.
    base = seat_z + seat_t - 0.004
    ca, cb, cy = a - 0.10, b - 0.21, y0 - 0.12
    ring = cozy.rounded(ca * 0.985, cb * 0.985, 28, 3.2)
    n = len(ring)
    path = [ring[i % n] for i in range(9, 9 + 24)]  # from one hoop foot round the front to the other
    path = [((x, cy + y, base + 0.15), (x / ca ** 2, y / cb ** 2, 0)) for x, y in path if cy + y < yb - 0.16]
    k.frill(path, 0.36, wave=0.045, per=3, folds=15, lean=0.09, scallop=0.18)
    k.cushion(ca, cb, top - base, (0, cy, base), tile="gingham", n=18, e=3.2, dome=0.17, tuft=0.05)
    for sx in (-1, 1):
        k.bow((sx * 0.98, yb - 0.02, base + 0.13), 0.24, way=(sx, 0.35, 0))

    k.attach("SeatAnchor", (0, y0 - 0.05, top))
    k.done((3, 2.5), [((0, y0, top / 2), (2 * a, 2 * b, top)), ((0, lean(3.0), 2.85), (2.2, 0.42, 2.3))],
           surfaces=[("Seat", (0, cy, top), (1.8, 1.4), None)])
