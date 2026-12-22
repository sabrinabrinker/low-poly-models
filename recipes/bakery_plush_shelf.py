"""Open plush display shelf: a two-by-two honey-wood hutch with thick boards,
curved side panels with a heart cut in each, a sage beadboard back, ivory
scalloped edging, ivory bun feet and an arched crest with a heart.

Each cubby is 1.95 wide, 1.75 high and 1.7 deep inside (the edging dips 0.08
over the opening), so every decorative plush fits with its horn or tuft.
Slots sit on the boards: SlotLowerLeft, SlotLowerRight, SlotUpperLeft,
SlotUpperRight (left as seen from the front) and SlotTop.
"""
import math

SHEET = "plush"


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
    """Edging L long and h high; its lower edge is n scallops, `dip` deep."""
    low = []
    for i in range(n * sub + 1):
        s = (i % sub) / sub if i < n * sub else 1.0
        low.append((L / 2 - L * i / (n * sub), dip * (1 - math.sin(math.pi * s))))
    return [(-L / 2, h), (L / 2, h)] + low


def build(lp, p, seed, cubby=(1.95, 1.75), frame="honey", accent="honey_dark", trim="ivory", back="beadboard_sage"):
    p.category = "display_shelf"
    cw, ch = cubby
    side, mid, D = 0.25, 0.2, 1.9
    W = 2 * cw + 2 * side + mid
    foot, base, shelf, lid = 0.3, 0.22, 0.19, 0.22
    z1 = foot + base  # lower cubby floor
    z2 = z1 + ch + shelf  # upper cubby floor
    top = z2 + ch + lid
    inner = W - 2 * side
    front, rear = -D / 2, D / 2

    for sx in (-1, 1):
        for y in (front + 0.27, rear - 0.27):
            p.lathe([(0.15, 0.0), (0.225, 0.05), (0.24, 0.15), (0.15, 0.25), (0.19, 0.34)], sides=8,
                    at=(sx * (W / 2 - 0.27), y, 0), color=trim)
            p.smooth().shade(0.4)
    # Side panels: a shoulder that sweeps up to the back, a heart to peek through.
    prof = [(front, foot), (rear, foot), (rear, top + 0.26), (rear - 0.32, top + 0.26)]
    prof += [(rear - 0.32 - 0.5 * t, top + 0.26 - 0.17 * math.sin(math.pi / 2 * t) ** 1.5) for t in (0.35, 0.7, 1.0)]
    prof += [(front + 0.22, top + 0.08), (front + 0.07, top + 0.02), (front, top - 0.14)]
    for sx in (-1, 1):
        p.prism(prof, depth=side, holes=[heart(0.62, -0.02, z2 + ch * 0.52)], at=(sx * (W / 2 - side / 2), 0, 0), rot=(0, 0, 90), color=frame)
        p.shade(0.35)
        p.paint("walnut", where=lambda c, n: abs(n.x) < 0.5 and math.dist(c[1:], (-0.02, z2 + ch * 0.52)) < 0.5)  # the cut edge
        rim = [f for f in p.last if abs(f.normal.x) < 0.5 and math.dist(f.calc_center_median()[1:], (-0.02, z2 + ch * 0.52)) > 0.5]
        p.bevel(0.04, piece=rim)  # soften the outline, leave the heart crisp
        p.lathe([(0.1, 0), (0.16, 0.1), (0.1, 0.2), (0.0, 0.225)], sides=8, at=(sx * (W / 2 - side / 2), rear - 0.17, top + 0.24), color=accent)
        p.smooth().shade(0.3)
    # Boards, housed in the side panels; the back stands behind them.
    reach, y0, depth = inner + 0.06, -0.02, D - 0.14
    for z, t in ((foot, base), (z2 - shelf, shelf), (top - lid, lid)):
        p.box(size=(reach, depth, t), at=(0, y0, z), color=frame).shade(0.25)
    p.box(size=(mid, depth - 0.02, top - lid - z1 + 0.04), at=(0, y0 + 0.01, z1 - 0.02), color=frame).shade(0.25)
    p.box(size=(reach, 0.1, top - foot - 0.04), at=(0, rear - 0.1, foot + 0.02), color="sage")
    p.pattern(back, axis="y", cell=0.14)
    # Ivory edging along each board, and a deeper scalloped apron below.
    y = front + 0.03  # it stops just under each board's top, so nothing shares a plane
    for z, t, n in ((z2 - shelf, shelf, 10), (top - lid, lid, 10)):
        p.prism(scallops(inner + 0.04, t + 0.06, 0.1, n), depth=0.07, at=(0, y, z - 0.08), color=trim).shade(0.35)
    p.prism(scallops(inner + 0.04, base + 0.15, 0.16, 6, sub=4), depth=0.07, at=(0, y, foot - 0.17), color=trim).shade(0.35)
    # Crest: a low arch between the shoulders with a heart cut out.
    half, lift = inner / 2 + 0.03, 0.34
    crest = [(-half, top - 0.05), (half, top - 0.05), (half, top + 0.16)]
    crest += [(half * u, top + 0.16 + lift * math.cos(math.pi / 2 * u) ** 1.3 - 0.05 * math.sin(math.pi * abs(u)) ** 2) for u in (0.75, 0.5, 0.3, 0.1, -0.1, -0.3, -0.5, -0.75)]
    crest += [(-half, top + 0.16)]
    p.prism(crest, depth=0.17, holes=[heart(0.33, 0, top + 0.25)], at=(0, rear - 0.15, 0), color=frame).shade(0.35)
    p.paint("walnut", where=lambda c, n: abs(n.y) < 0.5 and math.dist((c.x, c.z), (0, top + 0.25)) < 0.2)

    x, ys = (cw + mid) / 2, y0 - 0.06
    for name, sx, z in (("SlotLowerLeft", -1, z1), ("SlotLowerRight", 1, z1), ("SlotUpperLeft", -1, z2), ("SlotUpperRight", 1, z2)):
        p.attach(name, (sx * x, ys, z))
    p.attach("SlotTop", (0, ys - 0.05, top))
