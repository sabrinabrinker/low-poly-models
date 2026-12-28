"""Small wooden bookcase: narrow and tall, its two sides sawn in one long wave that is deep at the
floor and slim at the top, under an arched crown. Two boards of books, some leaning, some lying;
the lowest board and the end of the others stay free for the player's small things.

PrimaryColor: all timber and a few books bound in the same colour. AccentColor: painted back and the
other books. Trim: cream books and all pages. 3 x 1.5 studs, back flush with the wall side.
"""
import math

from lowpoly import cozy


def build(lp, p, seed, primary="honey", accent="sage"):
    k = cozy.Kit(p, "storage", primary, accent)
    W, D = 2.96, 1.44
    side, board = 0.20, 0.17
    rear = 0.75
    zs = [0.52, 1.92, 3.22]  # tops of the boards
    zt = 4.38
    x = W / 2 - side / 2 - 0.04
    inner = 2 * (x - side / 2)

    # Sides: own x is depth (front is -y), a wave down the front, a bootjack foot.
    front = lambda z: -D + 0.02 + 0.40 * (0.5 - 0.5 * math.cos(math.pi * min(1.0, max(0.0, (z - 1.1) / 2.6)))) - 0.05 * math.sin(math.pi * min(1.0, z / 1.1))
    foot = [(-0.36 + 0.30 * math.cos(math.pi * i / 5) - D / 2 + 0.38, 0.22 * math.sin(math.pi * i / 5)) for i in range(6)]
    fr = [(front(z), z) for z in (0.0, 0.35, 0.75, 1.1, 1.6, 2.1, 2.6, 3.1, 3.6, 4.0)]
    lid = [(front(4) + 0.03, 4.26), (front(4) + 0.13, 4.42), (front(4) + 0.32, 4.50), (-0.06, 4.50), (0.0, 4.44)]
    outline = [(-0.0, 0.0)] + foot + fr + lid
    for sx in (-1, 1):
        k.cutout(outline, side, bevel=0.05, row=1 + sx, flip=0.5 + 0.3 * sx, rot=(0, 0, 90), at=(sx * x, rear, 0))
    # Boards, each as deep as the side is there.
    for i, z in enumerate(zs + [zt]):
        deep = -front(z) - 0.12
        k.board((inner + 0.08, deep, board), (0, rear - 0.08 - deep / 2, z - board), bevel=0.045, housed=True, row=i)
    L = inner / 2 + 0.02
    k.beam([((a, rear + front(0.4) + 0.14, zs[0] - board + 0.02 - h / 2), 0.06, h / 2) for a, h in ((-L, 0.27), (-L * 0.6, 0.17), (0, 0.13), (L * 0.6, 0.17), (L, 0.27))], (0, 1, 0), (0, 0, 1), bevel=0, housed=True, row=1)
    # Crown: an arched board between the sides, with a heart.
    m = 10
    arch = [(L * math.cos(math.pi * i / m), zt - 0.02 + 0.16 + 0.42 * math.sin(math.pi * i / m) ** 0.8) for i in range(m + 1)]
    k.cutout([(-L, zt - 0.06), (L, zt - 0.06)] + arch, 0.16, bevel=0.045, row=2, upright=False, at=(0, rear - 0.10, 0), holes=[cozy.heart(0.26, 0, zt + 0.27, 10)])
    # Painted back.
    ya, yz = rear - 0.13, rear - 0.04
    levels = [zs[0] - board + 0.02, zs[0], zs[1] - board, zs[1], zs[2] - board, zs[2], zt - 0.02]
    p.loft([[(-L, ya, z), (L, ya, z), (L, yz, z), (-L, yz, z)] for z in levels], color="accent").smooth()

    def panel(f, v):
        c = f.calc_center_median().z
        lo, hi = levels[0], levels[-1]
        if f.normal.y < -0.5:
            for a, b in ((zs[0], zs[1] - board), (zs[1], zs[2] - board), (zs[2], zt)):
                if a - board <= c <= b:
                    lo, hi = a, b
        return 0.5 + v.co.x / (2 * L) * 0.98, min(1.0, max(0.0, (v.co.z - lo) / (hi - lo)))

    k._uv(p.last, "beadboard", panel)

    # Books. (thickness, height, colour, lean); spines a little behind the board's edge.
    tone = {"a": ("accent", None), "w": ("primary", None), "t": ("accent", "Trim")}

    def row(z, start, books, deep=0.62):
        at = start
        y = rear + front(z) + 0.10 + deep / 2 + 0.05
        for i, (th, hi, ch, lean) in enumerate(books):
            cover, chan = tone[ch]
            r = math.radians(lean)
            x0 = at + th / 2 * math.cos(r) + (hi * math.sin(-r) if lean < 0 else 0)
            k.book((x0, y - 0.03 * (i % 2), z + th / 2 * abs(math.sin(r)) - 0.004), th, hi, deep, cover, chan, lean=lean)
            at += th * math.cos(r) + (hi * math.sin(-r) if lean < 0 else 0) + 0.012
        return at, y

    e = -inner / 2 + 0.03
    end, y = row(zs[1], e, [(0.25, 0.92, "a", 0), (0.20, 0.80, "t", 0), (0.27, 0.98, "w", 0), (0.22, 0.84, "a", 0), (0.18, 0.90, "t", 0), (0.24, 0.80, "a", -13)])
    _, y = row(zs[2], e, [(0.22, 0.76, "t", 0), (0.27, 0.86, "a", 0), (0.20, 0.72, "w", 0), (0.23, 0.80, "a", 0)], 0.58)
    k.book((-e - 0.46, y + 0.02, zs[2] - 0.004), 0.24, 0.84, 0.62, "accent", None, flat=True, turn=4)
    k.book((-e - 0.44, y + 0.03, zs[2] + 0.232), 0.19, 0.74, 0.56, "accent", "Trim", flat=True, turn=-7)

    k.attach("WallBack", (0, rear, 0))
    deep = lambda z: -front(z) - 0.25
    mid = lambda z: rear - 0.13 - deep(z) / 2
    k.done((3, 1.5), [((0, rear - 0.72, 1.1), (W - 0.08, 1.44, 2.2)), ((0, rear - 0.52, 3.35), (W - 0.08, 1.04, 2.3))], wall=True,
           surfaces=[("Lower", (0, mid(zs[0]), zs[0]), (inner - 0.1, deep(zs[0])), zs[1] - board - zs[0]),
                     ("Middle", ((end + inner / 2) / 2 + 0.03, mid(zs[1]), zs[1]), (inner / 2 - end - 0.10, deep(zs[1])), zs[2] - board - zs[1])])
