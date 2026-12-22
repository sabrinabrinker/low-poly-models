"""Cottage bakery table: a thick honey plank top with a rounded edge on four
chunky turned legs and a scalloped apron, painted cream, under a rose gingham
cloth laid on the diagonal so its corners drape over each side.

Guide 4.2 and 4.4 (surface 0.54 H, readable underside, cloth keeps the top
flat and drops in simple shapes), made about 35% heavier for the user's
2026-12-21 brief. Knees: the apron's lowest point stays over 0.4 studs above
a seated chair's cushion. A TableTop attachment marks where props sit.
"""
import math


def build(lp, p, seed, H=None, width=None, top="honey", base="ivory", cloth="gingham_rose"):
    p.category = "table"
    H = H or p.palette.cfg.get("avatar_height", 5)
    surface = 0.54 * H
    w = width or 0.8 * H
    t = max(0.068 * w, 0.24)
    inset = 0.08 * w
    rl = 0.065 * w  # turned leg radius
    top_z = surface - t
    legs_h = top_z
    block = 0.16 * legs_h
    turn = [(0.62, 0.0), (0.8, 0.04), (0.6, 0.1), (0.48, 0.3), (0.78, 0.5), (0.8, 0.57), (0.52, 0.68), (0.66, 0.8),
            (0.9, 0.84), (0.9, 1.0)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            at = (sx * (w / 2 - inset), sy * (w / 2 - inset), 0)
            p.lathe([(r * rl, z * (legs_h - block)) for r, z in turn], sides=8, at=at, color=base)
            p.smooth().shade(0.4)
            p.box(size=(rl * 1.8, rl * 1.8, block), at=(at[0], at[1], legs_h - block), color=base).bevel(0.03).shade(0.4)
    # Scalloped apron on all four sides.
    ap_h = 0.085 * H
    L = w - 2 * inset - rl * 1.6
    n, sub = 4, 3
    bottom = []
    for i in range(n * sub + 1):
        s = (i % sub) / sub if i < n * sub else 1.0
        bottom.append((L / 2 - L * i / (n * sub), ap_h * 0.45 * (1 - math.sin(math.pi * s))))
    outline = [(-L / 2, ap_h), (L / 2, ap_h)] + bottom
    for k in range(4):
        a = math.radians(90 * k)
        off = w / 2 - inset
        p.prism(outline, depth=rl * 0.5, at=(math.sin(a) * off, -math.cos(a) * off, top_z - ap_h),
                rot=(0, 0, 90 * k), color=base).shade(0.4)
    # Thick plank top with a soft rounded edge.
    p.box(size=(w, w, t), at=(0, 0, top_z), color=top).bevel(t * 0.32, segments=2)
    p.pattern("planks_honey", axis="auto", cell=w / 5 * 1.04)
    if cloth:
        ct = 0.035
        o = 0.09 * H  # how far each corner hangs past the edge
        # The diagonal square's corners would stick out past the table; clip
        # them at the edge (an octagon) and let the drops below carry them.
        hw, r = w / 2, w / 2 + o
        octo = [(hw, -(r - hw)), (hw, r - hw), (r - hw, hw), (-(r - hw), hw),
                (-hw, r - hw), (-hw, -(r - hw)), (-(r - hw), -hw), (r - hw, -hw)]
        p.prism(octo, depth=ct, at=(0, 0, surface + ct / 2), rot=(90, 0, 0), color="rose_textile")
        p.pattern(cloth, axis="z", cell=0.22, angle=45)
        for k in range(4):
            a = math.radians(90 * k)
            p.prism([(-o, 0.0), (o, 0.0), (0.0, -o * 1.25)], depth=ct, rot=(0, 0, 90 * k),
                    at=(math.sin(a) * (w / 2 + ct / 2), -math.cos(a) * (w / 2 + ct / 2), surface + ct), color="rose_textile")
            p.pattern(cloth, axis="auto", cell=0.22)
    p.attach("TableTop", (0, 0, surface + (0.035 if cloth else 0)))
