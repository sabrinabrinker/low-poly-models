"""Keepsake display cabinet (Little Treasures): a small theatre for plushies. A low cupboard with two
painted doors that open by carved hearts, over it an open stage in one rounded wooden frame, and over the
stage a striped market canopy: one piece of cloth, gathered by its own weight, with a round tongue for
each stripe. A bow sits where the canopy is nailed on. Two plushies for sale stand on scalloped mats
in front of painted boards.

PrimaryColor: all timber. AccentColor: canopy stripes, doors, back, mats, hearts, bow. Cream stripes and lace (Trim)
are fixed. Two places for sale (2.46 x 2.58 x 2.4 each, free). Footprint 5.5 x 3, back to the wall.
"""
import math

from mathutils import Matrix

from lowpoly import treasures
from lowpoly.treasures import heart, lobes, rounded

SLOTS = [(-1.23, -0.06), (1.23, -0.06)]
COUNTER, MAT = 1.56, 0.05


def build(lp, p, seed, primary="honey", accent="dustyPink"):
    k = treasures.Kit(p, "display", primary, accent)
    k.ceiling = 5600
    rear, front, foot = 1.48, -1.26, 0.32
    back = rear - 0.05
    zt = COUNTER + MAT + 2.58 + 0.22  # underside of the lid

    # Feet, cupboard.
    for sx in (-1, 1):
        for y in (-1.0, 1.12):
            k.turned([(0.15, 0.0, 0.42), (0.26, 0.07, 0.76), (0.28, 0.18, 0.96), (0.18, 0.28, 0.58), (0.23, foot + 0.04, 0.45)], (sx * 2.28, y, 0), sides=9)
    k.slab(rounded(2.66, 1.38, 28, 9.0), 0.18, (0, 0.07, foot), bevel=0.07, row=1)
    k.slab(rounded(2.56, 1.31, 28, 9.0), COUNTER - 0.2 - foot - 0.10, (0, 0.09, foot + 0.15), bevel=0.03, row=0)
    for f in p.last:  # the sides of a deep board are boards themselves
        if abs(f.normal.z) < 0.4:
            k._uv([f], "wide", lambda f, v: ((v.co.x * abs(f.normal.y) + v.co.y * abs(f.normal.x) + 5) / 10.0, min(1.0, max(0.0, (v.co.z - foot) / 1.15))))
    k.slab(rounded(2.73, 1.46, 28, 9.0), 0.22, (0, 0.02, COUNTER - 0.22), bevel=0.08, row=2)

    # Doors: rounded frames with a raised painted panel, a scalloped lace edge and a heart to pull.
    zc = (foot + 0.18 + COUNTER - 0.22) / 2
    for sx in (-1, 1):
        cx = sx * 1.20
        k.slab(rounded(1.13, 0.40, 24, 6.0), 0.12, bevel=0.045, row=1)
        p.rotate((90, 0, 0)).move((cx, front + 0.09, zc))
        with k.on("Accent"):
            k.slab(rounded(0.97, 0.27, 24, 5.0), 0.12, bevel=0.05)
            k.coat(0.84, 0.99, 0.10)
        p.rotate((90, 0, 0)).move((cx, front + 0.045, zc))
        k.plump(heart(0.30, 0, 0, 18), 0.085, 0.0, Matrix.Translation((sx * 0.42, front - 0.075, zc)) @ k.face((0, -1, 0)), "Trim", steps=((0.55, 0.95), (0.88, 0.62)), shade=0.88, edge=0.07)

    # Frame of the stage: two posts with a round front and one crown rail with round corners between them.
    for sx in (-1, 1):
        prof = [(0.105, COUNTER - 0.03, 0.42), (0.135, COUNTER + 0.06, 0.90), (0.105, COUNTER + 0.15, 0.55), (0.12, COUNTER + 0.32, 0.86), (0.13, COUNTER + 1.30, 0.95), (0.115, zt - 0.36, 0.84), (0.095, zt - 0.22, 0.52), (0.135, zt - 0.13, 0.92), (0.12, zt + 0.02, 0.45)]
        k.turned(prof, (sx * 2.61, -1.17, 0), sides=9)
        # side: a sawn board behind the post, open like a window with a round head
        yf, yb = -0.30, back
        k.cutout([(yf, COUNTER - 0.02), (yb, COUNTER - 0.02), (yb, zt + 0.02), (yf - 0.55, zt + 0.02), (yf - 0.52, zt - 0.20), (yf - 0.32, zt - 0.42), (yf - 0.10, zt - 0.78), (yf, zt - 1.25)], 0.18, bevel=0.05, row=1 + sx, rot=(0, 0, 90), at=(sx * 2.58, 0, 0),
                 holes=[[(0.62 + q[0], q[1]) for q in heart(0.42, 0, COUNTER + 1.62, 14)]])
    # Painted back, seen from both sides, a rail where cupboard and stage meet.
    L, ya, yb = 2.50, back - 0.13, back - 0.03
    p.loft([[(-L, ya, z), (L, ya, z), (L, yb, z), (-L, yb, z)] for z in (COUNTER - 0.12, zt + 0.02)], color="accent").smooth()
    k._uv(p.last, "beadboard", lambda f, v: (0.5 + v.co.x / (2 * L) * 0.98, min(1.0, max(0.0, (v.co.z - COUNTER) / (zt - COUNTER)))))
    k.slab(rounded(2.70, 1.38, 28, 9.0), 0.17, (0, 0.10, zt), bevel=0.06, row=0)
    # A pelmet with round corners under the lid ties the two posts together: the frame of the stage. It
    # stands before the places for sale, not over them.
    n = 18
    arch = [(2.50 * math.cos(math.pi * i / n), zt - 0.80 + 0.62 * math.sin(math.pi * i / n) ** 0.55) for i in range(n + 1)]
    k.cutout([(2.71, zt - 0.80), (2.71, zt + 0.02), (-2.71, zt + 0.02), (-2.71, zt - 0.80)] + arch[::-1], 0.10, at=(0, -1.32, 0), bevel=0.03, row=1, upright=False)

    canopy(k, zt + 0.17, back)

    # Mats: scalloped cloth with a stitched line.
    for sx, sy in SLOTS:
        with k.on("Accent"):
            k.slab(lobes(0.92, 12, 0.10, 4, 0.75), MAT, (sx, sy, COUNTER - 0.005), bevel=0.02)
            k.tone(lambda co, nn: 0.87)
        k.running([(sx + 0.80 * math.cos(math.tau * i / 24), sy + 0.80 * math.sin(math.tau * i / 24)) for i in range(24)], lambda x, y: k.cast((x, y, COUNTER + 1), (0, 0, -1)), long=0.17, gap=0.14, r=0.013, closed=True)

    k.attach("WallBack", (0, rear, 0))
    for i, (sx, sy) in enumerate(SLOTS):
        k.attach(f"Slot{i + 1}", (sx, sy, COUNTER + MAT))
    k.done((5.5, 3), [((0, 0.05, COUNTER / 2), (5.4, 2.84, COUNTER)), ((0, rear - 0.12, (COUNTER + zt) / 2), (5.2, 0.24, zt - COUNTER)), ((0, 0.04, zt + 0.35), (5.4, 2.84, 0.70))]
           + [((sx * 2.60, 0.10, (COUNTER + zt) / 2), (0.24, 2.6, zt - COUNTER)) for sx in (-1, 1)], wall=True)


def canopy(k, z0, back):
    """One cloth over a low bowed roof: it rises from the front edge to a ridge at the wall, sags a little
    between its ribs and ends in a tongue for each stripe. Closed underneath, stripes are channels."""
    m, per = 11, 4  # stripes, divisions of each
    W, y0, rise = 2.70, -1.41, 0.84
    cols = m * per
    rows = []
    for i in range(cols + 1):
        u = i / cols
        x = -W + 2 * W * u
        q = abs(math.sin(math.pi * i / per))
        bow = 1 - 0.10 * abs(2 * u - 1) ** 2.4
        sag = 0.035 * q
        end = min(1.0, min(u, 1 - u) * 14) ** 0.5  # round shoulders at both ends
        top = lambda t: z0 + 0.10 + (rise * bow - 0.10) * math.sin(math.pi / 2 * t) ** 0.85 * (0.80 + 0.20 * end) - sag * (1 - 0.4 * t)
        y = lambda t: y0 + 0.05 * (1 - end) + (back - 0.02 - y0) * t
        hang = z0 - 0.10 - 0.25 * q ** 0.7
        rows.append([(x, y(0) - 0.045, hang), (x, y(0) - 0.065, (hang + z0) / 2 + 0.05), (x, y(0) - 0.03, z0 + 0.07), (x, y(0.05), top(0.05) + 0.02), (x, y(0.22), top(0.22)), (x, y(0.48), top(0.48)), (x, y(0.78), top(0.78)), (x, y(1.0), top(1.0)),
                     (x, y(1.0), z0 - 0.01), (x, y(0.05), z0 - 0.01), (x, y(0) + 0.015, hang + 0.015)])
    k.skin(rows)
    g, val = k.p.grid, [0.72, 0.84, 0.95, 1.0, 0.95, 0.90, 0.84, 0.76, 0.4, 0.4, 0.45]
    for f in k.p.last:
        i = min(g[v][2] for v in f.verts)
        end = len({g[v][2] for v in f.verts}) == 1
        s = 0 if end else i // per
        f[k.p.color_layer] = k.sheet.index["Accent" if s % 2 == 0 else "Trim"]
    k._uv(k.p.last, "cloth", lambda f, v: (max(0.05, val[g[v][3]] - (0.14 if g[v][2] % per == 0 else 0.0)), 0.5))
    k.ribbon((0, y0 + 0.05, z0 + 0.20), 0.62, droop=0.14)
