"""Short shelf: two open levels between solid side boards whose feet are cut out
of the same plank, under a thick overhanging top with a low arched gallery.

PrimaryColor: all the timber. AccentColor: the painted beadboard back.
4 x 2 studs, back flush with the wall side. Openings take the pastries and the
shelf plushies; the top carries more.
"""
import math

from lowpoly import furnish


def build(lp, p, seed, primary="honey", accent="sage"):
    k = furnish.Kit(p, "furn_shelf", primary, accent)
    W, D = 4.0, 2.0
    side, shelf, lid = 0.22, 0.20, 0.28
    low, open1, open2 = 0.44, 1.42, 1.22  # top of the bottom board, clear heights
    z1 = low
    z2 = z1 + open1 + shelf
    zt = z2 + open2  # underside of the top
    top = zt + lid
    front, rear = -D / 2, D / 2
    inner = W - 0.10 - 2 * side
    x = inner / 2 + side / 2

    # Sides: one plank each, with a bootjack arch sawn out for the feet.
    y0, y1 = front + 0.10, rear
    arch = [(0.42 * math.cos(math.pi * i / 6), 0.24 * math.sin(math.pi * i / 6)) for i in range(7)]
    mid = (y0 + y1) / 2
    outline = [(y0, 0.0)] + [(mid - a, b) for a, b in arch] + [(y1, 0.0), (y1, zt + 0.02), (y0, zt + 0.02)]
    for sx in (-1, 1):
        k.cutout(outline, side, bevel=0.05, row=2 + sx, flip=0.6 + 0.4 * sx)
        p.rotate((0, 0, 90)).move((sx * x, 0, 0))
    # Boards housed in the sides.
    reach, depth = inner + 0.06, y1 - y0 - 0.12
    yb = y0 + 0.05 + depth / 2
    k.board((reach, depth, shelf), (0, yb, z1 - shelf), bevel=0.045, housed=True, row=0)
    k.board((reach, depth, shelf), (0, yb, z2 - shelf), bevel=0.045, housed=True, row=1)
    # Toe rail with a shallow arch under the bottom board.
    L = inner / 2 + 0.02
    rail = [(-L, 0.24), (-L * 0.7, 0.16), (0, 0.12), (L * 0.7, 0.16), (L, 0.24)]
    k.beam([((a, y0 + 0.16, z1 - shelf + 0.02 - h / 2), 0.07, h / 2) for a, h in rail], (0, 1, 0), (0, 0, 1), bevel=0, housed=True, row=1)
    # The same curve upside down under the top: corner braces that shape the opening.
    brace = [(-L, 0.30), (-L * 0.86, 0.17), (-L * 0.55, 0.09), (0, 0.07), (L * 0.55, 0.09), (L * 0.86, 0.17), (L, 0.30)]
    k.beam([((a, y0 + 0.13, zt + 0.02 - h / 2), 0.065, h / 2) for a, h in brace], (0, 1, 0), (0, 0, 1), bevel=0, housed=True, row=0)
    # Top: thick, overhanging in front and at the sides, rounded in plan.
    half = W / 2
    plan = [(-half, 0.0, 0.16), (-half + 0.10, 0.0, 0.05), (-half + 0.30, 0.0, 0.0), (half - 0.30, 0.0, 0.0), (half - 0.10, 0.0, 0.05), (half, 0.0, 0.16)]
    k.beam([((a, c / 2, zt + lid / 2), D / 2 - c / 2, lid / 2) for a, _, c in plan], (0, 1, 0), (0, 0, 1), bevel=0.07, row=2)
    # Gallery: a low arch along the wall, so nothing rolls off the back.
    n, g = 9, half - 0.22
    rise = []
    for i in range(n):
        q = -1 + 2 * i / (n - 1)
        h = 0.12 + 0.30 * math.cos(math.pi / 2 * q) ** 1.1
        rise.append(((q * g, rear - 0.10, top - 0.02 + h / 2), 0.085, h / 2))
    k.beam(rise, (0, 1, 0), (0, 0, 1), bevel=0.05, row=3)
    # Beadboard back, let in behind the boards. Inside, each opening gets the
    # whole height of the painted panel, so soft shade falls under every board.
    zlo, zhi = z1 - shelf + 0.02, zt + 0.02
    ya, yz = rear - 0.13, rear - 0.04
    levels = [zlo, z1, z2 - shelf, z2, zhi]
    p.loft([[(-reach / 2, ya, z), (reach / 2, ya, z), (reach / 2, yz, z), (-reach / 2, yz, z)] for z in levels], color="accent").smooth()

    def panel(f, v):
        c = f.calc_center_median().z
        lo, hi = (z1, z2 - shelf) if c < z2 - shelf else (z2, zhi)
        if f.normal.y > -0.5:
            lo, hi = zlo, zhi
        return 0.5 + v.co.x / reach, (v.co.z - lo) / (hi - lo)

    k._uv(p.last, "beadboard", panel)

    ys = y0 + 0.86
    for name, sx, z in (("SlotLowerLeft", -1, z1), ("SlotLowerRight", 1, z1), ("SlotUpperLeft", -1, z2), ("SlotUpperRight", 1, z2), ("SlotTopLeft", -1, top), ("SlotTopRight", 1, top)):
        k.attach(name, (sx * inner / 4, ys, z))
    for name, z in (("SlotLowerCenter", z1), ("SlotUpperCenter", z2), ("SlotTopCenter", top)):
        k.attach(name, (0, ys, z))
    k.attach("WallBack", (0, rear, 0))
    k.done((4, 2), [((0, 0, top - lid / 2), (W, D, lid)), ((0, 0.05, z2 - shelf / 2), (inner, D - 0.1, shelf)), ((0, 0.05, z1 / 2), (inner, D - 0.1, z1)),
                    ((-x, 0.05, zt / 2), (side, D - 0.1, zt)), ((x, 0.05, zt / 2), (side, D - 0.1, zt)), ((0, rear - 0.06, zt / 2), (inner, 0.12, zt))], wall=True,
           surfaces=[("Lower", (0, ys, z1), (inner, 1.7), z2 - shelf - z1), ("Upper", (0, ys, z2), (inner, 1.7), top - lid - z2), ("Top", (0, ys, top), (W - 0.2, 1.75), None)])
