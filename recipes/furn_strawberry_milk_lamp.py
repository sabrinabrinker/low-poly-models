"""Strawberry milk lamp (Little Treasures): a small milk carton that glows. A soft-cornered box with the
folded gable and crimped ridge of a real carton; in each of its four walls a rounded pane of warm glass, on
the front pane a cream label with a scalloped edge and a strawberry; milk has run over the shoulder in
thick drops. A bent, striped straw leans out of the roof; the carton stands on a round cream coaster.

PrimaryColor: the carton. AccentColor: label, milk, straw, coaster. Glass (Lamp) and strawberry (Berry, Leaf)
are fixed. Light at the attachment `Light`. Footprint 1.5 x 1.5, for table tops.
"""
import math

from mathutils import Matrix

from lowpoly import treasures
from lowpoly.treasures import lobes, plan, rounded


def build(lp, p, seed, primary="dustyPink", accent="cream"):
    k = treasures.Kit(p, "small", primary, accent)
    k.ceiling = 3400
    base, w, up = 0.15, 0.55, 1.52  # underside of the carton, half its width, height of its shoulder
    # Coaster.
    k.spin([(0.62, 0.0, 0.42), (0.70, 0.035, 0.82), (0.70, 0.11, 0.97), (0.63, 0.155, 0.98), (0.0, 0.155, 0.70)], sides=24)

    # Carton: walls, sloping gable and the ridge in one skin. The gable falls to front and back.
    ring = lambda a, b, z: [(x, y, z) for x, y in rounded(a, b, 24, 6.0)]
    rings = [ring(w - 0.05, w - 0.05, base - 0.01), ring(w, w, base + 0.05), ring(w + 0.012, w + 0.012, (base + up) / 2), ring(w, w, up - 0.03), ring(w - 0.015, w - 0.02, up + 0.03)]
    rings += [ring(w - 0.05, 0.30, up + 0.27), ring(w - 0.06, 0.075, up + 0.47), ring(w - 0.05, 0.062, up + 0.53), ring(w - 0.05, 0.066, up + 0.66), ring(w - 0.075, 0.035, up + 0.69)]
    k.skin(rings, colour="primary")
    val = [0.42, 0.78, 0.86, 0.95, 0.99, 0.88, 0.62, 0.80, 0.99, 1.0]
    g = p.grid
    k._uv(p.last, "cloth", lambda f, v: (val[g[v][2]], 0.5 + 0.35 * math.sin(v.co.x * 3 + v.co.z * 2)))
    # Crimped ridge: a stitched line, and the folded triangles at both gable ends.
    for s in (-1, 1):
        with k.on("Primary"):
            k.plump([(-0.36, 0.0), (0.36, 0.0), (0.05, 0.42), (-0.05, 0.42)], 0.035, 0.0, Matrix.Translation((s * (w - 0.045), 0, up + 0.045)) @ Matrix.Rotation(math.radians(-7 * s), 4, "Y") @ k.face((s, 0, 0)), "Primary", steps=((0.86, 1.0),), shade=0.80)
    k.running([((x, -0.07, up + 0.60), (0, -1, 0)) for x in (-0.44, -0.15, 0.15, 0.44)], long=0.085, gap=0.06, r=0.016, channel="Accent")
    k.running([((x, 0.07, up + 0.60), (0, 1, 0)) for x in (-0.44, -0.15, 0.15, 0.44)], long=0.085, gap=0.06, r=0.016, channel="Accent")

    # Panes in the four walls, each in a raised frame.
    zc, pw, ph = 0.80, 0.385, 0.475
    for q in range(4):
        way = (math.sin(math.pi / 2 * q), -math.cos(math.pi / 2 * q), 0)
        M = Matrix.Translation((way[0] * (w + 0.008), way[1] * (w + 0.008), zc)) @ k.face(way)
        out = rounded(pw, ph, 20, 3.4)
        k.plump(out, 0.035, 0.0, M, "Lamp", steps=((0.60, 1.0), (0.90, 0.8)), shade=0.90)
        mark = k.mark()
        with k.on("Primary"):
            k.cord([(x * 1.02, y * 1.02, 0.018) for x, y in out], 0.036, sides=5, closed=True, ref=(0, 0, 1), shade=0.96)
        k.place(mark, M)

    # Label with the strawberry, laid on the front pane.
    y = -(w + 0.05)
    M = Matrix.Translation((0, y, 0.77)) @ k.face((0, -1, 0))
    k.plump(lobes(0.265, 9, 0.045, 4), 0.022, 0.02, M, "Accent", steps=((0.90, 1.0),), shade=0.90, edge=0.03)
    from lowpoly.sweets import berry_outline

    k.plump(berry_outline(0.31, 0.33, 18), 0.055, 0.0, M @ Matrix.Translation((0, -0.025, 0.030)), "Berry", steps=((0.55, 0.95), (0.88, 0.60)), shade=0.86)
    for i, (x, z) in enumerate(((-0.075, 0.05), (0.075, 0.05), (0.0, 0.0), (-0.055, -0.065), (0.055, -0.065))):
        q, n = k.front(x, 0.745 + z)
        k.kernel(q, (n.x, n.y, 0.0), 0.055, "Accent")
    with k.on("Leaf"):
        for i in range(5):
            a = math.radians(18 + 36 * i)
            k.leaf((0, y - 0.045, 0.872), (math.cos(a), -0.04, 0.55 * math.sin(a) - 0.12), 0.155, 0.62, up=(0, -1, 0.1), droop=0.12, shade=0.74 + 0.07 * (i % 2))

    # Milk over the shoulder.
    k.drape(plan(w + 0.005, w + 0.005, 200, 5.0), up - 0.06, up + 0.05, 15, drop=(0.05, 0.23), out=0.055, seed=4, inset=0.02, colour="Accent")

    # Straw: comes out of the back slope beside the ridge, bends towards the front.
    path = treasures.curve([(0.24, 0.14, up + 0.30), (0.25, 0.15, up + 0.62), (0.27, 0.16, up + 0.86), (0.32, 0.14, up + 0.99), (0.44, 0.08, up + 1.055), (0.56, 0.02, up + 1.07)], 14)
    k.cord(path, 0.060, sides=7, ref=(0, 1, 0), shade=0.90)
    g = p.grid
    for f in p.last:
        j = min(g[v][2] for v in f.verts)
        if j % 3 == 2:
            f[p.color_layer] = k.sheet.index["Primary"]
    k.attach("Light", (0, 0, 0.85))
    k.done((1.5, 1.5), [((0, 0, 0.08), (1.4, 1.4, 0.16)), ((0, 0, 1.1), (1.1, 1.1, 2.2))])
