"""Bench for two, without a back, so guests can sit down from either side and it can stand at a
table: a thick shaped seat board on two sawn plank ends with a waist, an arched foot
and one heart each, arched aprons, and a stretcher that runs through both ends and is held by
pegs. On top one long stuffed pad, drawn in at the middle into two places.

PrimaryColor: all timber. AccentColor: the pad; the cream in the gingham is fixed.
Seat top 0.34 H, footprint 5 x 2 studs.
"""
import math

from lowpoly import furnish


def build(lp, p, seed, primary="honey", accent="rose"):
    k = furnish.Kit(p, "furn_bench", primary, accent)
    H = p.palette.cfg.get("avatar_height", 5)
    top = 0.34 * H
    W, D = 4.92, 1.92
    seat_z, seat_t = 1.08, 0.28
    X = 1.72  # the plank ends

    # Seat board, corners rounded in plan.
    half = W / 2
    plan = [(-half, 0.70), (-half + 0.13, 0.92), (-half + 0.42, 1.0), (half - 0.42, 1.0), (half - 0.13, 0.92), (half, 0.70)]
    k.beam([((x, 0, seat_z + seat_t / 2), D / 2 * s, seat_t / 2) for x, s in plan], (0, 1, 0), (0, 0, 1), bevel=0.07, row=1)

    # Ends: broad feet, an arch between them, a waist, and shoulders under the seat.
    side = [(0.80, 0.0), (0.82, 0.16), (0.72, 0.34), (0.60, 0.52), (0.58, 0.70), (0.66, 0.90), (0.78, seat_z + 0.02)]
    arch = [(0.42, 0.0), (0.36, 0.13), (0.20, 0.23), (0.0, 0.265), (-0.20, 0.23), (-0.36, 0.13), (-0.42, 0.0)]
    outline = [(-x, z) for x, z in side] + [(x, z) for x, z in reversed(side)] + arch
    for sx in (-1, 1):
        k.cutout(outline, 0.32, holes=[furnish.heart(0.37, 0, 0.83, 12)], bevel=0.05, row=0 if sx < 0 else 2, rot=(0, 0, 90), at=(sx * X, 0, 0))

    # Aprons between the ends, front and back alike.
    L = X - 0.12
    curve = [(-L, 0.15), (-L * 0.6, 0.105), (0, 0.085), (L * 0.6, 0.105), (L, 0.15)]
    for sy in (-1, 1):
        k.beam([((x, sy * 0.60, seat_z + 0.02 - h), 0.075, h) for x, h in curve], (0, -1, 0), (0, 0, 1), bevel=0, housed=True, row=1 + sy)

    # Stretcher through both ends, a peg outside each.
    z = 0.40
    k.board((2 * X + 0.86, 0.20, 0.21), (0, 0, z - 0.105), bevel=0.05, row=1)
    for sx in (-1, 1):
        k.turned([(0.055, -0.18, 0.45), (0.065, -0.15, 0.7), (0.075, 0.115, 0.75), (0.10, 0.135, 0.95), (0.085, 0.19, 0.95), (0.0, 0.205, 0.95)],
                 (sx * (X + 0.255), 0, z), sides=8)

    # Pad: sections from end to end; one skin, two puffs.
    a, b, h = 2.31, 0.84, top - 0.03 - (seat_z + seat_t)
    base = seat_z + seat_t - 0.004

    def section(x, s):
        """s: how full the section is, 1 along the pad."""
        pinch = math.exp(-((x / 0.17) ** 2))
        d = b * (0.80 + 0.20 * s) * (1 - 0.055 * pinch)
        hh = h * (0.45 + 0.55 * s) * (1 - 0.36 * pinch)
        crown = 0.055 * s * (1 - pinch) * math.sin(math.pi * min(1.0, abs(x) / a))
        prof = [(0.90, 0.0), (0.985, 0.20), (1.0, 0.48), (0.965, 0.76), (0.86, 0.94), (0.48, 1.0)]
        right = [(d * w, base + hh * t + crown * (t if w < 0.9 else 0)) for w, t in prof]
        return [(x, y, zz) for y, zz in right] + [(x, 0.0, base + hh + crown * 1.35)] + [(x, -y, zz) for y, zz in reversed(right)]

    rightx = [(0.0, 1.0), (0.09, 1.0), (0.21, 1.0), (0.48, 1.0), (1.15, 1.0), (1.80, 1.0), (2.08, 0.96), (2.22, 0.80), (2.29, 0.45), (a, 0.12)]
    st = [(-x, s) for x, s in reversed(rightx[1:])] + rightx
    k.stuffed([section(x, s) for x, s in st], paint=None)
    span = a + 0.40  # one painted tile for each puff; its dark rim falls into the pinch

    def lay(f, v):
        co, n = v.co, v.normal
        low = max(0.0, base + h - co.z)
        wx, wy = abs(n.x), abs(n.y)
        t = wx + wy + 1e-6
        x, y = abs(co.x) + low * wx / t * 0.9, co.y + math.copysign(low * wy / t, co.y)
        right_half = f.calc_center_median().x > 0
        x = x if (co.x > 0) == right_half or abs(co.x) < 1e-6 else -x
        u = min(0.999, max(0.001, x / span))
        return (u if right_half else 1 - u), min(0.999, max(0.001, 0.5 + y / span))

    p.bm.normal_update()
    k._uv(p.last, "gingham", lay)

    for i, sx in enumerate((-1, 1)):
        k.attach(f"SeatAnchor{i + 1}", (sx * 1.17, 0, top))
    k.done((5, 2), [((0, 0, (seat_z + top) / 2), (W, D, top - seat_z))]
           + [((sx * X, 0, seat_z / 2), (0.34, 1.6, seat_z)) for sx in (-1, 1)],
           surfaces=[("Seat", (0, 0, top), (4.4, 1.5), None)])
