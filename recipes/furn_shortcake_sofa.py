"""Strawberry shortcake sofa: a cake cut open for two guests and upholstered. Softly stuffed layers of
sponge, cream and strawberry run round base, arms and back at the same heights, with a crease
between them; cream is draped over the back in uneven round tongues and over the rolled arms with an
even scalloped edge. Tufted cushions with piping, a scalloped skirt, six turned feet, and on the back three
whole strawberries between piped swirls.

PrimaryColor: the sponge and the feet (a wood finish: birch is vanilla, walnut chocolate). AccentColor:
the strawberry layers and the cushions. Cream, strawberries and leaves are fixed. Footprint 6 x 3, 4.5
studs clear between the arms.
"""
import math

from mathutils import Matrix

from lowpoly import sweets
from lowpoly.sweets import plan

Y0 = 1.0  # middle of the back


def crown(x, y, z):
    """The back rises softly to its middle."""
    return z + 0.17 * max(0.0, min(1.0, (z - 1.7) / 1.3)) * math.cos(min(1.0, abs(x) / 2.95) * math.pi / 2)


def build(lp, p, seed, primary="birch", accent="dustyPink"):
    k = sweets.Kit(p, "seating", primary, accent)
    k.ceiling, k.soft = 6500, True
    with k.on("Primary"):
        for x, y in [(sx * 2.45, y) for sx in (-1, 1) for y in (-1.0, 1.0)] + [(0, -1.0), (0, 1.0)]:
            k.spin([(0.15, 0.0, 0.42), (0.235, 0.07, 0.78), (0.245, 0.17, 0.88), (0.17, 0.40, 0.50)], (x, y, 0), sides=6)

    # Base: strawberry, cream, sponge, cream; the skirt hides where the lowest layer starts.
    k.layers(plan(2.79, 1.32, 22, 6.0), [("Accent", 0.34, 0.68, 0.10), ("Trim", 0.68, 0.80, 0.045), ("Primary", 0.80, 1.12, 0.10), ("Trim", 1.12, 1.24, 0.05)])
    k.skirt(plan(2.79, 1.32, 96, 6.0), 0.22, 0.47, 16, out=0.12)

    # Back and arms carry the same layers on, so the cake runs through.
    back = plan(2.74, 0.33, 20, 4.5, (0, Y0))
    k.layers(back, [("Accent", 1.22, 1.68, 0.10), ("Trim", 1.68, 1.81, 0.05), ("Primary", 1.81, 2.36, 0.11), ("Trim", 2.36, 2.50, 0.05), ("Accent", 2.50, 3.10, 0.085)], bend=crown)
    k.drape(plan(2.72, 0.31, 200, 4.5, (0, Y0)), 3.04, 3.24, 13, drop=(0.16, 0.46), out=0.15, seed=5, bend=crown)
    for sx in (-1, 1):
        x = sx * 2.60
        k.layers(plan(0.25, 1.04, 12, 4.0, (x, -0.34)), [("Accent", 1.22, 1.68, 0.08), ("Trim", 1.68, 1.80, 0.02)], lid=False)
        arm(k, x, sx)

    # Cushions: two to sit on, two to lean on.
    us, vs = (-1, -0.86, -0.42, 0, 0.42, 0.86, 1), (-1, -0.86, -0.40, 0.0, 0.40, 0.86, 1)
    four = [(2, 2), (4, 2), (2, 4), (4, 4)]
    for sx in (-1, 1):
        k.tufted(1.09, 0.99, 0.30, 0.22, Matrix.Translation((sx * 1.11, -0.42, 1.455)), us, vs, four, sag=0.03, dip=0.06, base=0.78)
        lean = Matrix.Translation((sx * 1.10, 0.52, 2.14)) @ Matrix.Rotation(sx * -0.02, 4, "Y") @ Matrix.Rotation(math.radians(78), 4, "X")
        k.tufted(1.08, 0.58, 0.30, 0.18, lean, us, (-1, -0.76, 0.0, 0.76, 1), [(2, 2), (4, 2)], dip=0.09, base=0.84)

    # On the cream: strawberries with their tips in it, piped swirls between them.
    for x, tilt, r in ((-1.66, -0.30, 0.37), (0.0, 0.10, 0.41), (1.66, 0.32, 0.36)):
        top = crown(x, Y0, 3.25)
        L = 2.0 * r
        way = (-tilt, -0.34, -0.92)
        k.fruit((x + tilt * L, Y0 + 0.09, top + 0.72 * L), way, r, L, turn=0.3 + x)
    for i, x in enumerate((-0.84, 0.84)):
        k.swirl((x, Y0, crown(x, Y0, 3.20)), 0.38, 0.56, turn=2.0 * i + 0.5)
    for i, sx in enumerate((-1, 1)):
        k.attach(f"SeatAnchor{i + 1}", (sx * 1.17, -0.5, 1.7))
    k.done((6, 3), [((0, -0.42, 0.85), (4.5, 1.98, 1.7)), ((0, 0.99, 1.6), (5.8, 0.86, 3.2))] + [((sx * 2.57, -0.42, 1.06), (0.7, 1.98, 2.12)) for sx in (-1, 1)],
           surfaces=[("Seat", (0, -0.42, 1.70), (4.0, 1.4), None)])


def arm(k, x, sx):
    """A swiss roll for an arm: sponge outside, strawberry and a spiral of cream at its end."""
    z, r, y0, y1 = 1.93, 0.275, -1.40, 0.66
    n = 12
    ring = lambda q, y: [(x + q * math.cos(math.tau * i / n), y, z + q * math.sin(math.tau * i / n)) for i in range(n)]
    k.skin([ring(0.13, y0 - 0.05), ring(0.225, y0 - 0.02), ring(0.255, y0 + 0.02), ring(r + 0.01, y0 + 0.02), ring(r + 0.015, y0 + 0.10), ring(r, y1)])
    k._own(["Accent", "Accent", "Primary", "Primary", "Primary"])
    val, g = [0.92, 0.82, 0.40, 0.86, 0.92, 0.8], k.p.grid
    cap = {id(f) for f in k.p.last if len(f.verts) > 4 and min(g[v][2] for v in f.verts) == 0}
    for f in k.p.last:
        if id(f) in cap:
            f[k.p.color_layer] = k.sheet.index["Accent"]
    k._uv(k.p.last, "cloth", lambda f, v: (val[g[v][2]], 0.5))
    m, path = 18, []
    for i in range(m):
        t = i / (m - 1)
        a, q = sx * (0.6 + math.tau * 1.55 * t), 0.035 + 0.165 * t
        path.append((x + q * math.cos(a), y0 - 0.05 + 0.03 * t, z + q * math.sin(a)))
    with k.on("Trim"):
        k.cord(path, [0.026 + 0.014 * min(1, 3 * i / m) for i in range(m)], sides=3, ref=(0, 1, 0), shade=0.90)
    k.wrap(x, z, r, y0 + 0.07, y1 - 0.08, 4)
