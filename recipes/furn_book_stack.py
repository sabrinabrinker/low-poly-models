"""Book stack: three thick storybooks, each turned a little, tied together with a cloth ribbon and a
bow on top; the uppermost carries a stitched heart.

PrimaryColor and AccentColor: the covers, both take paints. Cream (Trim: pages, heart) and the rose
ribbon are fixed. For tables and shelves, footprint 1 x 1, 0.95 high with the bow.
"""
from lowpoly import cozy
from mathutils import Matrix


def build(lp, p, seed, primary="butter", accent="sage"):
    k = cozy.Kit(p, "small", primary, accent)
    z = 0.0
    for thick, high, deep, ch, turn, dx in ((0.25, 0.92, 0.70, "Accent", 3, 0.0), (0.20, 0.82, 0.62, "Primary", -6, 0.02), (0.22, 0.74, 0.56, "Accent", 5, -0.02)):
        k.book((dx, -0.02, z), thick, high, deep, "accent", ch, flat=True, turn=turn)
        z += thick - 0.004
    # Ribbon: a band round the stack, front to back, that follows its steps.
    w, x = 0.055, 0.16
    path = [(-0.28, z + 0.012), (-0.335, z - 0.05), (-0.350, z - 0.21), (-0.385, z - 0.26), (-0.390, 0.24), (-0.405, 0.19), (-0.405, 0.008),
            (0.375, 0.008), (0.38, 0.23), (0.345, 0.26), (0.34, 0.43), (0.305, 0.46), (0.30, z - 0.04), (0.26, z + 0.012)]
    with k.on("Rose"):
        n = len(path)
        cy, cz = 0.0, z / 2
        rings = []
        for y, zz in path:
            iy, iz = y - 0.05 * (1 if y > cy else -1), zz - 0.03 * (1 if zz > cz else -1)
            rings.append([(x - w, y, zz), (x + w, y, zz), (x + w, iy, iz), (x - w, iy, iz)])
        k.skin(rings, closed=True)
        k.tone(lambda co, nn: 0.74 + 0.16 * nn.z)
        mark = k.mark()
        k.bow((0, 0, 0), 0.24, way=(0, -1, 0), tails=True)
        k.place(mark, Matrix.Translation((x, 0.03, z + 0.035)) @ Matrix.Rotation(-1.25, 4, "X"))
    # Heart on the cover.
    with k.on("Trim"):
        k.slab(cozy.heart(0.26, 0, 0, 14), 0.03, (0, 0, 0), bevel=0.012)
        k.coat(0.9, 1.0, 0.03)
    p.rotate((0, 0, 5)).move((-0.17, -0.02, z - 0.008))
    k.done((1, 1), [((0, 0, z / 2), (0.92, 0.74, z))])
