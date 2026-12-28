"""Postcard garland (Little Treasures): five postcards from our own village on a cotton string, each held by
a wooden clothes peg with its spring. The string hangs between two turned wall pegs and ends in bows.
The cards are thick board with a stitched-looking raised rim and small relief pictures of our own: the
toy shop on its hill, a stuffed heart, flowers from the garden, the market stall, the path to the tree.

PrimaryColor: pegs and wall pegs, houses' wood. AccentColor: string, bows, card rims. Card (Trim), greens (Leaf)
and rose are fixed. For walls: 5 x 0.5, 1.5 high, back flush.
"""
import math

from mathutils import Matrix

from lowpoly import treasures
from lowpoly.treasures import curve, ellipse, heart, lobes, rounded


def build(lp, p, seed, primary="honey", accent="cream"):
    k = treasures.Kit(p, "small", primary, accent)
    k.ceiling = 5000
    rear, ys = 0.25, 0.10  # the wall, the string's distance
    end, high, S = 2.16, 1.27, 1.16  # S: scale of the cards and their pegs
    drop = lambda x: high - 0.30 * (1 - (x / end) ** 2)
    # Wall pegs, turned, and the string knotted round them.
    for s in (-1, 1):
        k.turned([(0.15, 0.0, 0.5), (0.16, 0.04, 0.92), (0.10, 0.075, 0.55), (0.062, 0.12, 0.72), (0.062, 0.22, 0.80), (0.10, 0.26, 0.95), (0.105, 0.31, 1.0), (0.0, 0.35, 0.98)], (s * end, rear, high + 0.02), sides=12, rot=(90, 0, 0))
        k.bow((s * end, ys - 0.075, high - 0.02), 0.27, droop=0.15)
    k.cord([(x, ys, drop(x)) for x in (-end + 2 * end * i / 26 for i in range(27))], 0.030, sides=6, rope=True, ref=(0, 1, 0), turns=2)

    def card(i, x, w, h, tilt, draw):
        z = drop(x)
        M = Matrix.Translation((x, ys, z)) @ Matrix.Rotation(math.radians(tilt), 4, "Y") @ k.face((0, -1, 0)) @ Matrix.Scale(S, 4) @ Matrix.Translation((0, -h / 2 - 0.035, 0.0))
        out = rounded(w / 2, h / 2, 16, 7.0)
        k.plump(out, 0.012, 0.0, M, "Trim", steps=((0.97, 1.0),), shade=0.90, edge=0.045)
        mark = k.mark()
        k.cord([(a * 0.955, b * 0.95, 0.034) for a, b in out], 0.017, sides=4, closed=True, ref=(0, 0, 1), shade=0.80)
        k.place(mark, M)

        def pic(outline, channel, layer=0, thick=0.012, shade=0.84):
            """One cut-out of the picture, lying on the layer below it."""
            k.plump(outline, thick * 0.4, 0.0, M @ Matrix.Translation((0, 0, 0.038 + 0.013 * layer)), channel, steps=((0.90, 1.0),), shade=shade, edge=thick * 1.6)

        draw(pic, w / 2 - 0.055, h / 2 - 0.055, M)
        # the peg: two legs and the wire between them, over the string and the card's edge
        P = Matrix.Translation((x, ys, z)) @ Matrix.Rotation(math.radians(tilt + (3 if i % 2 else -4)), 4, "Y") @ Matrix.Scale(S, 4)
        for y in (-0.062, 0.062):
            mark = k.mark()
            k.beam([((0, y, -0.135), 0.036, 0.022), ((0, y * 0.95, 0.0), 0.046, 0.027), ((0, y * 1.05, 0.135), 0.036, 0.020)], (1, 0, 0), (0, 1, 0), bevel=0.012, row=i)
            k.place(mark, P)
        mark = k.mark()
        with k.on("Accent"):
            p.box((0.112, 0.17, 0.026), (0, 0, 0.005), color="accent")
            k.tone(0.62)
        k.place(mark, P)

    def hill(w, low, h, n=8, lean=0.0):
        return [(-w, low), (w, low)] + [(w - 2 * w * i / n, low + h * math.sin(math.pi * (0.12 + 0.76 * i / n)) ** 1.2 + lean * (1 - 2 * i / n)) for i in range(n + 1)]

    def house(pic, x, z, s, wall="Primary", roof="Rose", layer=1):
        pic([(x - 0.13 * s, z), (x + 0.13 * s, z), (x + 0.13 * s, z + 0.19 * s), (x - 0.13 * s, z + 0.19 * s)], wall, layer, shade=0.92)
        pic([(x - 0.18 * s, z + 0.17 * s), (x + 0.18 * s, z + 0.17 * s), (x + 0.10 * s, z + 0.32 * s), (x + 0.02 * s, z + 0.37 * s), (x - 0.02 * s, z + 0.37 * s), (x - 0.10 * s, z + 0.32 * s)], roof, layer + 1)
        pic([(x - 0.045 * s, z), (x + 0.045 * s, z), (x + 0.045 * s, z + 0.09 * s), (x, z + 0.125 * s), (x - 0.045 * s, z + 0.09 * s)], roof, layer + 1, shade=0.70)

    def tree(pic, x, z, s, layer=1):
        pic([(x - 0.022 * s, z), (x + 0.022 * s, z), (x + 0.018 * s, z + 0.14 * s), (x - 0.018 * s, z + 0.14 * s)], "Primary", layer, shade=0.62)
        pic([(x + a, z + 0.23 * s + b) for a, b in lobes(0.105 * s, 6, 0.03 * s, 2)], "Leaf", layer + 1, shade=0.88)

    def flower(pic, x, z, r, layer=2, petals="Rose", eye="Trim"):
        pic([(x + a, z + b) for a, b in lobes(r * 0.62, 5, r * 0.40, 3, 0.8)], petals, layer, shade=0.90)
        pic(ellipse(r * 0.30, r * 0.30, x, z, 6), eye, layer + 1, shade=0.94)

    def shop(pic, a, b, M):
        pic(hill(a, -b, 0.23), "Leaf", 0, shade=0.72)
        house(pic, -0.02, -b + 0.17, 1.12)
        tree(pic, 0.24, -b + 0.13, 0.95)
        tree(pic, -0.26, -b + 0.12, 0.75)
        pic([(x - 0.17, z + 0.20) for x, z in ellipse(0.085, 0.032, n=8)], "Accent", 0, shade=0.76)

    def love(pic, a, b, M):
        k.plump(heart(0.38, 0, 0.02, 20), 0.050, 0.0, M @ Matrix.Translation((0, 0, 0.036)), "Rose", steps=((0.60, 0.95), (0.88, 0.62)), shade=0.86)
        for x, z, w in ((-0.21, -0.23, 0.10), (0.21, -0.23, 0.10), (0.0, -0.29, 0.075), (-0.21, 0.27, 0.075), (0.21, 0.27, 0.075)):
            pic(heart(w, x, z, 10), "Rose", 0, shade=0.92)

    def garden(pic, a, b, M):
        for x, top in ((-0.17, 0.05), (0.0, 0.16), (0.17, 0.03)):
            pic([(x - 0.011, -b + 0.02), (x + 0.011, -b + 0.02), (x + 0.009, top), (x - 0.009, top)], "Leaf", 0, shade=0.66)
            for s in (-1, 1):
                pic([(x + s * u, -0.12 + v + 0.04 * s) for u, v in ((0.0, -0.05), (0.055, -0.01), (0.085, 0.055), (0.03, 0.03))][::s], "Leaf", 1, shade=0.86)
        for x, z, r, c in ((-0.17, 0.07, 0.10, "Rose"), (0.0, 0.19, 0.115, "Rose"), (0.17, 0.05, 0.095, "Rose")):
            flower(pic, x, z, r, 1, c, "Primary")

    def stall(pic, a, b, M):
        pic([(-a, -b), (a, -b), (a, -b + 0.09), (-a, -b + 0.09)], "Leaf", 0, shade=0.76)
        pic([(-0.22, -b + 0.05), (0.22, -b + 0.05), (0.22, -b + 0.20), (-0.22, -b + 0.20)], "Primary", 1, shade=0.86)
        for s in (-1, 1):
            pic([(s * 0.20 - 0.013, -b + 0.18), (s * 0.20 + 0.013, -b + 0.18), (s * 0.20 + 0.013, 0.12), (s * 0.20 - 0.013, 0.12)], "Primary", 1, shade=0.70)
        for j in range(5):  # the awning, stripe by stripe
            x0, x1 = -0.26 + 0.104 * j, -0.26 + 0.104 * (j + 1)
            t0, t1 = x0 * 0.80, x1 * 0.80
            pic([(x0, 0.06), ((x0 + x1) / 2, 0.022), (x1, 0.06), (t1, 0.185), (t0, 0.185)], "Rose" if j % 2 == 0 else "Accent", 2, shade=0.88)
        for x in (-0.12, 0.0, 0.12):
            pic(ellipse(0.045, 0.040, x, -b + 0.235, 8), "Rose", 1, shade=0.92)

    def path(pic, a, b, M):
        pic(hill(a, -b, 0.32, lean=0.05), "Leaf", 0, shade=0.72)
        pic([(-0.10, -b + 0.01), (0.06, -b + 0.01), (0.05, -0.19), (0.12, -0.11), (0.10, -0.06), (0.06, -0.10), (-0.02, -0.18)], "Accent", 1, shade=0.88)
        tree(pic, 0.12, -0.10, 1.35)
        house(pic, -0.13, -0.13, 0.62)

    for i, (x, w, h, tilt, draw) in enumerate(((-1.70, 0.76, 0.62, -5, shop), (-0.86, 0.60, 0.76, 4, love), (0.0, 0.60, 0.76, -2, garden), (0.86, 0.72, 0.64, 5, stall), (1.70, 0.60, 0.72, -4, path))):
        card(i, x, w, h, tilt, draw)
    k.attach("WallBack", (0, rear, high))
    k.done((5, 0.5), [((0, 0.08, 0.75), (4.6, 0.3, 1.46))], wall=True)
