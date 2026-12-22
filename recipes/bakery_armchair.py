"""Upholstered armchair: a honey-wood frame on ivory turned legs, a shell back
of three plump rose channels under an arched crest with a heart cut out, fat
rolled arms with wooden faces, and a deep rose-striped seat cushion.

Seat top 0.34 H like the dining chair, 2.4 studs clear between the arms.
SeatAnchor sits on the cushion.
"""
import math

SHEET = "plush"
UP = (0.0, -0.22, 0.975)


def heart(w, cx, cz, n=12):
    """Heart outline of width w centred on (cx, cz), point down."""
    pts = []
    for i in range(n):
        t = math.tau * i / n
        x = 16 * math.sin(t) ** 3
        z = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((cx + x / 32 * w, cz + (z + 2) / 32 * w))
    return pts


def scallops(L, h, dip, n, sub=3):
    low = []
    for i in range(n * sub + 1):
        s = (i % sub) / sub if i < n * sub else 1.0
        low.append((L / 2 - L * i / (n * sub), dip * (1 - math.sin(math.pi * s))))
    return [(-L / 2, h), (L / 2, h)] + low


def cloth(p, ramp, tucks=()):
    """Matte cloth lit from above, darker where it is tucked in: (point, radius, strength)."""
    p.smooth()

    def u(co, n):
        v = 0.27 + 0.42 * (0.5 + 0.5 * sum(a * b for a, b in zip(n, UP)))
        for c, r, k in tucks:
            v -= k * max(0.0, 1 - math.dist(co, c) / r)
        return max(0.03, v)

    return p.ramp(ramp, u)


def build(lp, p, seed, H=None, frame="honey", accent="honey_dark", legs="ivory", fabric="rose", seat="stripe_rose", panel="stripe_rose"):
    p.category = "armchair"
    H = H or p.palette.cfg.get("avatar_height", 5)
    top = 0.34 * H
    gap, arm = 2.4, 0.56  # clear seat width, width of one arm
    W, D = gap + 2 * arm - 0.06, 2.7
    leg, rail = 0.55, 0.34
    deck = leg + rail

    for sx in (-1, 1):
        for sy in (-1, 1):
            p.lathe([(0.18, 0.0), (0.27, 0.13), (0.2, 0.36), (0.25, leg + 0.03)], sides=8, at=(sx * (W / 2 - 0.3), sy * (D / 2 - 0.3), 0), color=legs)
            p.smooth().shade(0.4)
    p.box(size=(W, D, rail), at=(0, 0, leg), color=frame).bevel(0.07).shade(0.35)
    p.prism(scallops(W - 0.95, 0.24, 0.14, 4, 3), depth=0.13, at=(0, -D / 2 + 0.17, leg - 0.2), color=accent).shade(0.3)
    # Deep seat: a rose deck and a striped cushion that overhangs it a little.
    sd = 2.02
    y_seat = -D / 2 + 0.02 + sd / 2
    p.box(size=(gap + 0.1, D - 0.5, 0.26), at=(0, -0.15, deck - 0.03), color="rose")
    cloth(p, fabric)
    pad = top - deck - 0.2
    prof = [(0.9, 0.0), (1.0, 0.3), (0.99, 0.68), (0.92, 0.92), (0.78, 1.0)]
    p.lathe([(r, z * pad) for r, z in prof], sides=14, squareness=5, scale=(gap / 2 - 0.01, sd / 2, 1), at=(0, y_seat, top - pad), color="rose_textile")
    p.smooth()
    p.pattern(seat, axis="y", cell=0.21)  # stripes run front to back and over the edge

    # Arms: one fat roll on a narrower wall, closed by a wooden face.
    def roll(k, grow=0.0):
        """Half-width and height round the arm's section; k scales it."""
        s = [(-0.22, deck - 0.04), (-0.23, 1.55), (-0.31, 1.8), (-0.29, 2.08), (-0.14, 2.3), (0.14, 2.3), (0.29, 2.08), (0.31, 1.8), (0.23, 1.55), (0.22, deck - 0.04)]
        return [(x * k + (grow if x > 0 else -grow if x < 0 else 0), 1.6 + (z - 1.6) * (k if z > 1.6 else 1)) for x, z in s]

    for sx in (-1, 1):
        x = sx * (gap / 2 + arm / 2)
        secs = [(-D / 2 + 0.1, 0.86), (-D / 2 + 0.22, 1.0), (D / 2 - 0.35, 1.0)]
        p.loft([[(x + a, y, z) for a, z in roll(k)] for y, k in secs], color="rose")
        cloth(p, fabric, tucks=[((x - sx * 0.25, y, 1.6), 0.4, 0.2) for y in (-0.7, 0.0, 0.7)])
        face = [(a * 0.8, 1.6 + (z - 1.6) * (0.84 if z > 1.6 else 0.98)) for a, z in roll(1.0)]
        p.prism(face, depth=0.12, holes=[heart(0.25, 0, 1.92, 8)], at=(x, -D / 2 + 0.07, 0), color=frame).shade(0.35)
        p.paint("walnut", where=lambda c, n: abs(n.y) < 0.5 and math.dist((c.x, c.z), (x, 1.92)) < 0.15)

    # Back, raked a little: posts with finials, an arched crest, three channels.
    y, start = D / 2 - 0.2, p.pieces
    post = 3.3
    for sx in (-1, 1):
        x = sx * (gap / 2 + 0.12)
        p.box(size=(0.3, 0.3, post - leg - 0.1), at=(x, y, leg + 0.1), color=frame).bevel(0.04).shade(0.35)
        p.lathe([(0.1, 0), (0.17, 0.12), (0.11, 0.25), (0.0, 0.28)], sides=6, at=(x, y, post - 0.02), color=accent)
        p.smooth().shade(0.3)
    half, z0 = gap / 2, 3.12
    crest = [(-half, deck), (half, deck), (half, z0)] + [(half * u, z0 + 0.92 * math.cos(math.pi / 2 * u) ** 0.8) for u in (0.86, 0.62, 0.36, 0.12, -0.12, -0.36, -0.62, -0.86)] + [(-half, z0)]
    p.prism(crest, depth=0.2, holes=[heart(0.4, 0, 3.8, 10)], at=(0, y + 0.02, 0), color=frame).shade(0.35)
    p.paint("walnut", where=lambda c, n: abs(n.y) < 0.5 and math.dist((c.x, c.z), (0, 3.8)) < 0.24)  # the cut edge
    # The back seen from behind: a cloth panel set into the frame.
    q = [(-half + 0.2, deck + 0.3), (half - 0.2, deck + 0.3), (half - 0.2, 2.75), (0.62, 3.15), (0.0, 3.3), (-0.62, 3.15), (-half + 0.2, 2.75)]
    p.prism(q, depth=0.08, at=(0, y + 0.13, 0), color="rose_textile")
    p.pattern(panel, axis="y", cell=0.21)
    for k in (-1, 0, 1):
        zt, rx, ry = (3.52 if k == 0 else 3.3), 0.47, 0.32
        z1, x, yc, m = top - 0.5, k * 0.75, y - 0.22, 8
        lv = [(z1, 0.9), ((z1 + zt) / 2 + 0.2, 1.06), (zt - 0.36, 1.02), (zt - 0.11, 0.74)]
        ring = lambda z, s: [(x + k * 0.05 * (z - z1) + rx * s * math.cos(math.tau * i / m), yc + ry * s * math.sin(math.tau * i / m), z) for i in range(m)]
        p.loft([ring(z, s) for z, s in lv] + [[(x + k * 0.05 * (zt - z1), yc, zt)]], color="rose")
        cloth(p, fabric, tucks=[((s * 0.39, yc - 0.2, z), 0.26, 0.3) for s in (-1, 1) for z in (1.9, 2.2, 2.5, 2.8, 3.1)] + [((x, yc - 0.3, top), 0.5, 0.25)])
    p.rotate((-6, 0, 0), piece=[f for f in p.bm.faces if f[p.piece_layer] > start], center=(0, y, deck))
    p.attach("SeatAnchor", (0, y_seat, top))
