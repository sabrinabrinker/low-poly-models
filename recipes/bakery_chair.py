"""Cottage bakery chair: chunky honey-wood frame with turned front legs, an
arched back splat with a heart cut out, ball finials, a scalloped apron and
a plump tufted gingham cushion tied on with rose bows.

Guide 4.2 proportions (ratios of the avatar height H, game.json
"avatar_height") made about 30% heavier for the user's 2026-12-21 brief:
legs 14.5% of seat width, seat board 10%, cushion 16%. Simple geometry
(boxes, 8-sided turned legs, flat cut-outs) carries the character; the
textile pattern carries the warmth.
"""
import math


def heart(w, cx, cz, n=16):
    """Heart outline of width w centred on (cx, cz), point down."""
    pts = []
    for i in range(n):
        t = math.tau * i / n
        x = 16 * math.sin(t) ** 3
        z = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((cx + x / 32 * w, cz + (z + 2) / 32 * w))
    return pts


def build(lp, p, seed, H=None, frame="honey", accent="honey_dark", cushion="gingham_sage", bows="rose_textile"):
    p.category = "chair"
    H = H or p.palette.cfg.get("avatar_height", 5)
    seat_top = 0.34 * H
    w, d, total = 0.44 * H, 0.40 * H, 0.82 * H
    leg = 0.145 * w
    pad = 0.16 * w
    plat_t = 0.10 * w
    plat_top = seat_top - pad * 0.72
    plat_z = plat_top - plat_t
    bev = leg * 0.1
    x, y = w / 2 - leg / 2, d / 2 - leg / 2

    # Turned front legs (8-sided lathe), square back posts with ball finials.
    turn = [(0.44, 0.0), (0.34, 0.14), (0.3, 0.42), (0.48, 0.6), (0.36, 0.74), (0.5, 0.86), (0.5, 1.0)]
    for sx in (-1, 1):
        p.lathe([(r * leg, z * plat_z) for r, z in turn], sides=8, at=(sx * x, -y, 0), color=frame)
        p.smooth().shade(0.35)
        p.box(size=(leg, leg, total - leg * 0.5), at=(sx * x, y, 0), color=frame).bevel(bev).shade(0.35)
        fr = leg * 0.5
        p.lathe([(fr * 0.6, 0), (fr * 0.95, fr * 0.7), (fr * 0.6, fr * 1.45), (0.0, fr * 1.6)],
                sides=6, at=(sx * x, y, total - leg * 0.5), color=accent)
        p.smooth().shade(0.3)
    # Seat board, with a scalloped apron under the front and plain side rails.
    p.box(size=(w, d, plat_t), at=(0, 0, plat_z), color=frame).bevel(plat_t * 0.2).shade(0.35)
    ap_h = plat_t * 1.6
    L = w - 2 * leg + leg * 0.2
    n, sub = 3, 4
    bottom = []
    for i in range(n * sub + 1):
        s = (i % sub) / sub if i < n * sub else 1.0
        bottom.append((L / 2 - L * i / (n * sub), ap_h * 0.45 * (1 - math.sin(math.pi * s))))
    p.prism([(-L / 2, ap_h), (L / 2, ap_h)] + bottom[::1], depth=leg * 0.5, at=(0, -y, plat_z - ap_h), color=accent)
    p.shade(0.3)
    for sx in (-1, 1):
        p.box(size=(leg * 0.5, d - 2 * leg, ap_h * 0.6), at=(sx * x, 0, plat_z - ap_h * 0.6), color=accent).shade(0.3)
    # Stretchers: a turned rail between the front legs, plain side rails.
    sz = plat_z * 0.3
    E = L / 2 + leg * 0.2  # reach into the legs, which are turned thin at this height
    p.lathe([(leg * 0.2, -E), (leg * 0.28, -L * 0.25), (leg * 0.34, 0.0), (leg * 0.28, L * 0.25), (leg * 0.2, E)],
            sides=6, at=(0, -y, sz), rot=(0, 90, 0), color=accent)
    p.smooth().shade(0.3)
    for sx in (-1, 1):
        p.box(size=(leg * 0.4, d - leg, leg * 0.4), at=(sx * x, 0, sz - leg * 0.2), color=accent).shade(0.3)

    # Back: an arched splat with a heart cut out, and a bottom rail.
    sw = w - 2 * leg + leg * 0.3
    zb, zt = plat_top + 0.1 * H, total - 0.16 * H
    arch = 0.07 * H
    outline = [(-sw / 2, zb), (sw / 2, zb), (sw / 2, zt)]
    outline += [(sw / 2 * math.cos(math.pi * k / 8), zt + arch * math.sin(math.pi * k / 8)) for k in range(1, 8)]
    outline += [(-sw / 2, zt)]
    hole = heart(sw * 0.34, 0, (zb + zt) / 2 + arch * 0.25, n=12)
    p.prism(outline, depth=leg * 0.45, holes=[hole], at=(0, y, 0), color=frame).shade(0.35)
    p.box(size=(sw, leg * 0.7, leg * 0.7), at=(0, y, zb - leg * 0.35), color=accent).shade(0.3)

    # Plump tufted cushion: a rounded-square pillow with a dimple and button.
    cw, cd = w - leg * 0.4, d - leg * 0.6
    prof = [(0.86, 0.0), (0.97, 0.2), (1.0, 0.5), (0.96, 0.8), (0.8, 0.97), (0.45, 1.03), (0.0, 0.9)]
    p.lathe([(r, z * pad) for r, z in prof], sides=12, squareness=5, scale=(cw / 2, cd / 2, 1),
            at=(0, -leg * 0.15, plat_top), color="sage")
    p.smooth()
    p.pattern(cushion, cell=0.19)
    p.lathe([(0.075, 0.0), (0.075, 0.03), (0.0, 0.05)], sides=6, at=(0, -leg * 0.15, plat_top + pad * 0.88), color="sage_dark")
    p.smooth()
    # Bows where the cushion ties round the back posts.
    bow = [(-0.17, 0.09), (0.0, 0.02), (0.17, 0.09), (0.17, -0.09), (0.0, -0.02), (-0.17, -0.09)]
    for sx in (-1, 1):
        p.prism(bow, depth=0.05, at=(sx * (w / 2 + 0.02), y, plat_top + pad * 0.5), rot=(0, 0, 90), color=bows).shade(0.3)
        p.prism([(-0.04, 0), (0.04, 0), (0.0, -0.26)], depth=0.04,
                at=(sx * (w / 2 + 0.03), y, plat_top + pad * 0.5), rot=(0, 0, 90), color=bows).shade(0.3)
    p.attach("SeatAnchor", (0, -leg * 0.15, seat_top))
