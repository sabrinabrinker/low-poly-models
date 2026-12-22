"""Dining chair: sturdy cottage frame with raked, gently curved back posts, a
bowed crest rail, a shaped splat with one heart cut in it, turned front legs
and a plump gingham cushion.

PrimaryColor: the whole frame. AccentColor: the cushion.
Seat top 0.34 H like the approved cottage chair; footprint 2.5 x 2.5 studs.
"""
import math

from lowpoly import furnish


def build(lp, p, seed, primary="honey", accent="sage", pattern="gingham"):
    k = furnish.Kit(p, "furn_chair", primary, accent)
    H = p.palette.cfg.get("avatar_height", 5)
    top = 0.34 * H  # sitting surface
    w, d = 2.24, 2.04
    y0 = -0.17  # seat centre: the raked back needs the room behind
    front, rear = y0 - d / 2, y0 + d / 2
    leg = 0.36
    seat_z, seat_t = 1.12, 0.25
    X, YF, YB = w / 2 - 0.22, front + 0.24, rear - 0.13

    # Front legs, turned: a foot, a swelling, a ring, a square-ish shoulder.
    r = leg / 2
    prof = [(0.80, 0.0, 0.42), (1.02, 0.07, 0.62), (0.72, 0.19, 0.55), (0.80, 0.42, 0.80), (1.05, 0.66, 0.92), (0.78, 0.80, 0.50),
            (1.10, 0.87, 0.90), (1.10, 1.0, 0.45)]
    for sx in (-1, 1):
        k.turned([(a * r, z * (seat_z + 0.02), s) for a, z, s in prof], (sx * X, YF, 0), sides=8, phase=22.5)

    # Back posts: one timber from floor to crest, kicked back at both ends.
    def rake(z):
        return YB + 0.05 * max(0.0, 1 - z / 0.9) ** 2 + 0.30 * max(0.0, (z - 1.25) / 2.75) ** 1.35

    for sx in (-1, 1):
        zs = [0.0, 0.8, 1.6, 2.7, 3.78]
        wide = [0.155, 0.17, 0.175, 0.16, 0.15]
        k.beam([((sx * X, rake(z), z), a, a) for z, a in zip(zs, wide)], (1, 0, 0), (0, 1, 0), bevel=0.055, row=0 if sx < 0 else 2)

    # Seat: a thick shaped board, wider in front, corners rounded in plan.
    half = w / 2
    plan = [(-half, 0.70), (-half + 0.13, 0.93), (-half + 0.42, 1.0), (half - 0.42, 1.0), (half - 0.13, 0.93), (half, 0.70)]
    k.beam([((x, y0, seat_z + seat_t / 2), d / 2 * s, seat_t / 2) for x, s in plan], (0, 1, 0), (0, 0, 1), bevel=0.06, row=1)

    # Aprons under the seat: the front one arched.
    L = X - r * 0.6
    arch = [(-L, 0.15), (-L * 0.55, 0.115), (0, 0.095), (L * 0.55, 0.115), (L, 0.15)]
    k.beam([((x, YF - 0.02, seat_z + 0.02 - h), 0.075, h) for x, h in arch], (0, -1, 0), (0, 0, 1), bevel=0, housed=True, row=0)
    for sx in (-1, 1):
        k.board((0.13, YB - YF, 0.24), (sx * X, (YF + YB) / 2, seat_z - 0.22), bevel=0, housed=True, row=sx)
    # Stretchers: an H low down, stout enough to look useful.
    for sx in (-1, 1):
        k.board((0.17, YB - YF, 0.17), (sx * X, (YF + YB) / 2, 0.36), bevel=0.035, housed=True, row=1 + sx)
    k.board((2 * X, 0.17, 0.17), (0, (YF + YB) / 2 - 0.1, 0.36), bevel=0.035, housed=True, row=3)

    # Crest: a bowed, arched rail that caps the posts.
    span, n = X + 0.235, 9
    crest = []
    for i in range(n):
        q = -1 + 2 * i / (n - 1)
        rise = 0.30 * math.cos(math.pi / 2 * q * 0.96) ** 0.9
        h = 0.15 + 0.10 * math.cos(math.pi / 2 * q) ** 1.2
        end = 0.80 if abs(q) == 1 else 1.0
        crest.append(((q * span, rake(3.7) + 0.09 * (1 - q * q), 3.62 + rise), 0.15 * (0.9 if end < 1 else 1), h * end))
    k.beam(crest, (0, 1, 0), (0, 0, 1), bevel=0.06, row=3)

    # Splat: vase outline, one heart, open air on both sides.
    zb, zt = 0.0, 1.62
    side = [(0.26, zb), (0.24, 0.17), (0.275, 0.35), (0.365, 0.55), (0.46, 0.76), (0.50, 0.98), (0.475, 1.18), (0.40, 1.37), (0.36, zt)]
    outline = [(-x, z) for x, z in side] + [(x, z) for x, z in reversed(side)]
    tilt = -math.degrees(math.atan2(rake(3.6) - rake(2.05), 1.55))
    k.cutout(outline, 0.15, holes=[furnish.heart(0.42, 0, 0.98, 12)], bevel=0.04, row=1, rot=(tilt, 0, 0), at=(0, rake(2.05) + 0.0, 2.05))
    k.beam([((-X, rake(2.05), 2.05), 0.10, 0.13), ((0, rake(2.05) + 0.03, 2.05), 0.10, 0.15), ((X, rake(2.05), 2.05), 0.10, 0.13)],
           (0, 1, 0), (0, 0, 1), bevel=0.045, housed=True, row=1)

    # Cushion: rests on the board, a soft dimple in the middle.
    pad_z = seat_z + seat_t - 0.004
    k.cushion(w / 2 - 0.10, d / 2 - 0.17, top - pad_z, (0, y0 - 0.06, pad_z), tile=pattern, n=18, dome=0.16, tuft=0.05)

    k.attach("SeatAnchor", (0, y0 - 0.05, top))
    # 3 wide, not 2.5: on a half-stud grid only whole widths share centre lines with a 4-stud table
    k.done((3, 2.5), [((0, y0, top / 2), (w, d, top)), ((0, rake(3.0), 2.85), (2 * X + 0.4, 0.42, 2.3))],
           surfaces=[("Seat", (0, y0 - 0.06, top), (w - 0.35, d - 0.55), None)])
