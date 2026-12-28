"""Classic display cabinet: a cottage dresser. A low cupboard with two painted, panelled doors on
turned bun feet, a thick counter, and over it an open hutch between two sawn sides, painted boards
behind, a scalloped valance and an arched crown with a heart. Two plushies for sale stand at eye
level on gingham mats.

PrimaryColor: all timber, knobs. AccentColor: door panels, back, valance, mats; the cream in the
checks is fixed. Two places for sale (room 2.46 x 2.58 x 2.4 each, as on the approved shelf),
the top carries small decorations. Footprint 5.5 x 3, back flush with the wall side.
"""
import math

from lowpoly import cozy

SLOTS = [(-1.24, -0.06), (1.24, -0.06)]  # x, y of the places for sale
COUNTER, MAT = 1.56, 0.05


def build(lp, p, seed, primary="honey", accent="sage"):
    k = cozy.Kit(p, "display", primary, accent)
    W, rear = 5.46, 1.48
    x = 2.58  # middle of the side boards
    side, back = 0.20, rear - 0.05
    foot, low = 0.34, 0.52
    front = -1.26  # face of the cupboard

    # Feet, bottom board, cupboard sides.
    for sx in (-1, 1):
        for y in (-1.02, 1.14):
            k.turned([(0.15, 0.0, 0.40), (0.25, 0.07, 0.72), (0.27, 0.18, 0.94), (0.17, 0.28, 0.55), (0.22, foot + 0.03, 0.45)], (sx * 2.30, y, 0), sides=8)
        k.board((side, back - front, COUNTER - 0.2 - foot), (sx * x, (back + front) / 2, foot), bevel=0.05, housed=True, row=1 + sx)
    k.board((2 * x + 0.24, back - front + 0.10, 0.20), (0, (back + front) / 2 - 0.05, foot), bevel=0.06, row=1)
    # Face: rail, middle post, two doors with sunk painted panels.
    k.board((2 * x - side + 0.04, 0.12, 0.14), (0, front + 0.10, COUNTER - 0.33), bevel=0.03, housed=True, row=0)
    k.board((0.22, 0.14, COUNTER - 0.2 - low), (0, front + 0.09, low), bevel=0.04, housed=True, row=2)
    dz0, dz1 = low + 0.03, COUNTER - 0.26
    for sx in (-1, 1):
        cx, dw = sx * 1.29, 2.30
        zc, h = (dz0 + dz1) / 2, dz1 - dz0
        for q in (-1, 1):
            k.board((0.25, 0.15, h), (cx + q * (dw / 2 - 0.125), front, dz0), bevel=0.045, row=q + 1)
            k.board((dw - 0.44, 0.13, 0.19), (cx, front + 0.005, (dz0 if q < 0 else dz1 - 0.19)), bevel=0.04, housed=True, row=1)
        with k.on("Accent"):
            k.slab(cozy.rounded((dw - 0.56) / 2, (h - 0.42) / 2, 16, 7.0), 0.14, (0, 0, 0), bevel=0.05, row=0)
            k.coat(0.84, 0.99, 0.10)
        p.rotate((90, 0, 0)).move((cx, front + 0.075, zc))
        p.box((dw - 0.40, 0.05, h - 0.30), (cx, front + 0.055, dz0 + 0.15), color="accent")
        k.tone(0.52)
        k.knob((sx * 0.28, front - 0.075, zc + 0.10), 0.085)
    # Counter.
    k.slab(cozy.rounded(W / 2, (rear + 1.47) / 2, 16, 14.0), 0.22, (0, (rear - 1.47) / 2, COUNTER - 0.22), bevel=0.075, row=2)

    # Hutch sides: own x is depth; drawn in above the counter, broad again under the lid.
    zt = COUNTER + MAT + 2.58 + 0.42  # underside of the lid
    face = lambda z: -1.16 + 0.42 * math.sin(math.pi * min(1.0, max(0.0, (z - COUNTER - 0.12) / (zt - COUNTER - 0.3)))) ** 1.4
    fr = [(face(z), z) for z in [COUNTER - 0.02 + (zt - COUNTER + 0.04) * i / 10 for i in range(11)]]
    for sx in (-1, 1):
        k.cutout([(back, COUNTER - 0.02)] + fr + [(back, zt + 0.02)], side, bevel=0.05, row=1 + sx, flip=0.4, rot=(0, 0, 90), at=(sx * x, 0, 0))
    # Painted back: one panel from the bottom board to the lid, seen from both sides.
    L, ya, yb = x - side / 2 + 0.02, back - 0.15, back - 0.05
    levels = [foot + 0.1, COUNTER - 0.1, COUNTER, zt + 0.01]
    p.loft([[(-L, ya, z), (L, ya, z), (L, yb, z), (-L, yb, z)] for z in levels], color="accent").smooth()

    def panel(f, v):
        lo, hi = (COUNTER, zt) if f.normal.y < -0.5 else (levels[0], zt)
        return 0.5 + v.co.x / (2 * L) * 0.98, min(1.0, max(0.0, (v.co.z - lo) / (hi - lo)))

    k._uv(p.last, "beadboard", panel)
    for z in (COUNTER - 0.14,):  # a rail across the back, where cupboard and hutch meet
        k.board((2 * x - side + 0.04, 0.10, 0.22), (0, back - 0.03, z), bevel=0.035, housed=True, row=0)
    # Lid, valance, crown.
    k.slab(cozy.rounded(W / 2, (rear + 1.34) / 2, 16, 14.0), 0.20, (0, (rear - 1.34) / 2, zt), bevel=0.07, row=0)
    k.scallops(2 * x - side + 0.02, 0.46, 9, (0, -1.12, zt + 0.03), thick=0.09, band=0.30, k=5)
    m, half = 10, 2.15
    arch = [(half * math.cos(math.pi * i / m), 0.16 + 0.44 * math.sin(math.pi * i / m) ** 0.9) for i in range(m + 1)]
    k.cutout([(-half, -0.03), (half, -0.03)] + arch, 0.18, bevel=0.05, row=2, upright=False, at=(0, rear - 0.16, zt + 0.20), holes=[cozy.heart(0.30, 0, 0.32, 12)])
    # Mats: gingham with soft corners.
    for sx, sy in SLOTS:
        k.slab(cozy.rounded(1.06, 0.92, 16, 4.0), MAT, (sx, sy, COUNTER - 0.005), bevel=0.02)
        for f in p.last:  # a cloth, not a board
            f[p.color_layer] = k.sheet.idx("accent")
        k.lay(lambda co: (co.x, co.y), "gingham", 0.26)

    k.attach("WallBack", (0, rear, 0))
    for i, (sx, sy) in enumerate(SLOTS):
        k.attach(f"Slot{i + 1}", (sx, sy, COUNTER + MAT))
    d = rear + 1.42
    k.done((5.5, 3), [((0, rear - d / 2, COUNTER / 2), (5.4, d, COUNTER)), ((0, rear - 0.12, (COUNTER + zt) / 2), (5.3, 0.24, zt - COUNTER)), ((0, rear - 1.40, zt + 0.10), (W, 2.8, 0.20))]
           + [((sx * x, rear - 1.2, (COUNTER + zt) / 2), (side, 2.4, zt - COUNTER)) for sx in (-1, 1)], wall=True,
           surfaces=[("Top", (0, -0.05, zt + 0.20), (5.0, 2.2), None)])
