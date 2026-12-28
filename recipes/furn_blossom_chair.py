"""Berry blossom dining chair: the back is an open strawberry flower, five stuffed petals round a
golden heart, held by two curved stems with a leaf each; a round seat on four bowed legs with a
plump cushion and a cut cream trim.

PrimaryColor: the wood. AccentColor: petals and cushion. Trim, golden heart and leaves are fixed.
Seat top 0.34 H, footprint 2.5 x 2.5.
"""
import math

from lowpoly import sweets
from mathutils import Matrix


def build(lp, p, seed, primary="whitewash", accent="dustyPink"):
    k = sweets.Kit(p, "seating", primary, accent)
    top = 1.70
    cy = -0.14
    # Legs: bowed out at the knee, in at the ankle, a rounded toe.
    for i in range(4):
        a = math.radians(45 + 90 * i)
        c, s = math.cos(a), math.sin(a)
        st = [(0.98, 0.0, 0.10), (1.00, 0.10, 0.125), (0.88, 0.34, 0.095), (0.90, 0.72, 0.115), (0.93, 1.00, 0.15), (0.80, 1.20, 0.17)]
        k.beam([((c * r, cy + s * r, z), w, w) for r, z, w in st], (-s, c, 0), (c, s, 0), bevel=0.05, row=i)
    k.turned([(0.90, 1.02, 0.45), (1.05, 1.06, 0.80), (1.08, 1.16, 0.95), (1.02, 1.26, 0.85), (0.90, 1.28, 0.70)], (0, cy, 0), sides=20)
    # Cushion and its trim.
    m = 42
    ring = [((1.00 * math.cos(math.tau * i / m), cy + 1.00 * math.sin(math.tau * i / m), 1.36), (math.cos(math.tau * i / m), math.sin(math.tau * i / m), 0)) for i in range(m)]
    with k.on("Trim"):
        k.icing([(x, y) for (x, y, _), _ in ring], 1.22, 1.40, 14, drop=0.24, out=0.07, per=3, low=1.0)
    k.cushion(1.03, 1.03, 0.42, (0, cy, 1.25), n=22, e=2.0, dome=0.09, tuft=0.05, paint=lambda co, n: 0.76 + 0.16 * n.z - 0.2 * max(0.0, 1 - (co.z - 1.25) / 0.2))
    # The flower.
    zc, yb, lean = 3.12, 0.95, 9
    face = Matrix.Translation((0, yb, zc)) @ Matrix.Rotation(math.radians(90 - lean), 4, "X")
    n, per = 5, 8
    out = []
    for i in range(n * per):
        t = (i % per) / per - 0.5
        a = math.tau * (i / per - 0.5) / n + math.pi / 2
        r = 0.985 * (1 - 0.40 * abs(2 * t) ** 2.7)
        out.append((r * math.cos(a), r * math.sin(a)))
    k.pad(out, 0.20, 0.17, face, tile=None, steps=((0.42, 0.72), (0.80, 1.0), (0.96, 0.52)))
    # soft valleys between the petals (the pad's skin is the piece before its piping)
    inv = face.inverted()
    p.bm.normal_update()
    for f in p.bm.faces:
        if f[p.color_layer] != k.sheet.index["Accent"] or f.calc_center_median().z < 2.05:
            continue
        for loop in f.loops:
            q = inv @ loop.vert.co
            a, r = math.atan2(q.y, q.x) - math.pi / 2, math.hypot(q.x, q.y)
            v = abs(((a * n / math.tau) % 1.0) - 0.5) * 2  # 1 on a petal's middle line, 0 between two
            loop[p.tu] = min(0.98, 0.50 + 0.40 * min(1.0, v * 1.5 + 0.1) + 0.06 * min(1, r) - 0.16 * max(0, 1 - r / 0.4))
    with k.on("Honey"):
        for side in (1, -1):
            mark = k.mark()
            k.spin([(0.27, 0.07, 0.45), (0.30, 0.14, 0.76), (0.24, 0.225, 0.92), (0.12, 0.262, 0.98), (0, 0.27, 1.0)] if side > 0 else [(0.24, 0.05, 0.45), (0.25, 0.12, 0.78), (0.15, 0.18, 0.92), (0, 0.20, 0.95)], sides=12)
            k.place(mark, face @ Matrix.Rotation(0 if side > 0 else math.pi, 4, "X"))
    # Stems from the seat ring into the lower petals, a leaf on each.
    for sx in (-1, 1):
        path = sweets.curve([(sx * 0.62, 0.74, 1.12), (sx * 0.60, 0.92, 1.62), (sx * 0.40, 0.97, 2.10), (sx * 0.46, 0.98, 2.52)], 6)
        k.beam([(tuple(q), 0.10, 0.10) for q in path], (1, 0, 0), (0, 1, 0), bevel=0.04, row=1)
        with k.on("Leaf"):
            k.leaf((sx * 0.50, 0.93, 1.80), (sx * 1.0, -0.10, 0.62), 0.66, 0.55, up=(0, -1, 0.3), droop=0.15, shade=0.72)
    k.attach("SeatAnchor", (0, cy - 0.06, top))
    k.done((2.5, 2.5), [((0, cy, top / 2), (2.0, 2.0, top)), ((0, 1.0, 2.05), (1.9, 0.38, 4.1))],
           surfaces=[("Seat", (0, cy - 0.05, top), (1.2, 1.2), None)])
