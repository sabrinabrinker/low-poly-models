"""Cottage fruit tart: a thick fluted shortcrust shell, toasted golden at the
ridges and rolled lip and pale in the hollows, filled with glossy custard (or
jam) and topped with a fan of halved strawberries, blueberries with their
crowns, raspberries and a mint leaf.

Cozy bakery guide (references/cozy-bakery-guide.md) 5.1-5.5 and the user's
2026-12-21 redesign brief: low-poly is not low-detail. Identity comes from
silhouette (fluted wall, rolled lip), structure (thick crust around a set
filling), toppings you can name at a glance, and painted colour: the crust,
custard and fruit use the palette's painted ramps and tiles (speckled
golden-to-toasted crust, a strawberry cross-section, drupelet raspberries,
a veined leaf). Smooth-shaded food, crisp crust edges.
"""
import math
import random

from lowpoly import food
from lowpoly.palette import leaf_width


def build(lp, p, seed, diameter=1.6, filling="custard", fruit="mixed", flutes=10, halves=6):
    rng = random.Random(seed)
    food.begin(p, "tart")
    R = diameter / 2
    H = diameter * 0.27
    sides = flutes * 4  # four vertices per flute keep the wall round, not panelled

    # ---- shell: a puffy, softly bellied wall under a fat rolled lip that
    # bulges past it, then the inner wall and floor. Cartoon proportions:
    # fewer, bigger crimps and rounder volumes (2026-12-21 stylization brief).
    shell = [
        (R * 0.84, 0.0),
        (R * 0.92, H * 0.06),
        (R * 0.99, H * 0.3),
        (R * 1.0, H * 0.58),
        (R * 0.98, H * 0.76),
        (R * 1.03, H * 0.9),
        (R * 1.0, H * 1.02),
        (R * 0.91, H * 1.09),
        (R * 0.82, H * 1.03),
        (R * 0.78, H * 0.9),
        (R * 0.77, H * 0.66),
        (0.0, H * 0.6),
    ]
    p.lathe(shell, sides=sides, color="dough")
    p.smooth()
    wob = rng.uniform(0, math.tau)

    def flute(co):
        r, a = math.hypot(co.x, co.y), math.atan2(co.y, co.x)
        k = math.cos(a * flutes)
        h = co.z / H
        if r > R * 0.9 and h < 0.8:  # soft, shallow fluting on the wall
            s = 1 + 0.03 * k
            return (co.x * s, co.y * s, co.z)
        if h >= 0.8 and r > R * 0.8:  # big crimps on the rolled lip
            # broad rounded bumps with pinched valleys, not pointed peaks:
            # f is 1 on a bump's crown, 0.75 on its shoulders, 0 in the pinch
            f = 1 - ((1 - k) / 2) ** 2 - 0.5
            s = 1 + 0.1 * f * (1 if r > R * 0.95 else 0.5)
            return (co.x * s, co.y * s, co.z + H * (0.12 * f + 0.012 * math.sin(a * 3 + wob)) * min(1.0, (h - 0.8) / 0.2))
        return co

    p.warp(flute)

    def toast(co, n):
        # Broad painted bake: pale-golden base, golden belly, toasted crown of
        # the lip (more on each crimp's peak), warm brown in the crease.
        r, a = math.hypot(co.x, co.y), math.atan2(co.y, co.x)
        k = math.cos(a * flutes)
        h = co.z / H
        if n.z < -0.6:
            return 0.45  # baked underside
        pinch = max(0.0, -k) ** 1.5  # 1 in the valley between two scallops
        if r < R * 0.85 and h < 1.0:
            return 0.5 + 0.25 * max(0.0, 1 - abs(h - 0.86) / 0.14)  # warm crease by the filling
        if h > 0.8:
            # golden crowns, warm caramel gathered between the scallops
            return 0.46 + 0.2 * min(1.0, (h - 0.8) / 0.28) + 0.36 * pinch
        return 0.3 + 0.3 * h + 0.12 * pinch * h  # golden from the base up

    # Painted on the 2D "bake" tile: u is how baked, v runs around the tart
    # (mirrored back and forth so it stays continuous) about as fast as u
    # climbs the wall, so flecks stay round.
    p.ramp("crust_bake", toast, across=lambda co: abs((math.atan2(co.y, co.x) / math.pi * 5) % 2 - 1))

    # ---- filling: a glossy set dome just under the lip
    top = H * 0.9
    fr = R * 0.79
    # Sculpted: a soft meniscus where it climbs the crust, a gentle dip, then
    # a pillowy dome, so the smooth shading has curves to follow.
    p.lathe([(fr, H * 0.6), (fr, top - H * 0.06), (fr * 0.93, top + H * 0.01), (fr * 0.74, top - H * 0.015),
             (fr * 0.38, top + H * 0.03), (0.0, top + H * 0.045)],
            sides=18, color="custard" if filling == "custard" else "berry")
    p.smooth()
    # Painted from above: broad stirred swirls, a warm shadow at the crust and
    # one soft highlight toward the shared key light.
    p.pattern("swirl_custard" if filling == "custard" else "swirl_jam", axis="z")

    # ---- fruit
    if fruit in ("mixed", "strawberry"):
        length = R * 0.46  # slightly oversized
        for i in range(halves):
            a = math.tau * i / halves + rng.uniform(-0.06, 0.06)
            rt = R * 0.76
            # lifted and turned so the cut face fans out and the skin's round back shows
            ln = length * rng.uniform(0.9, 1.08)
            food.strawberry_half(p, (math.cos(a) * rt, math.sin(a) * rt, top + length * 0.18), a + rng.uniform(-0.12, 0.12),
                                 ln, -62 + rng.uniform(-11, 11))
    inner = R * 0.22 if fruit != "blueberry" else R * 0.6
    if fruit in ("mixed", "blueberry"):
        n_b = 3 if fruit == "mixed" else 12
        for i in range(n_b):
            if fruit == "mixed":
                a, d = math.tau * i / n_b + rng.uniform(-0.3, 0.3), inner * rng.uniform(0.75, 1.0)
            else:  # two neat rings
                ring = 8 if i < 8 else 4
                a = math.tau * (i % 8) / ring + (0.4 if i >= 8 else 0) + rng.uniform(-0.08, 0.08)
                d = R * (0.56 if i < 8 else 0.26)
            food.blueberry(p, (math.cos(a) * d, math.sin(a) * d, top), R * 0.115 * rng.uniform(0.88, 1.12), rng)
    if fruit == "mixed":
        for i in range(3):
            a = math.tau * i / 3 + 0.9 + rng.uniform(-0.2, 0.2)
            d = inner * 0.45
            food.raspberry(p, (math.cos(a) * d, math.sin(a) * d, top - H * 0.02), R * 0.11 * rng.uniform(0.92, 1.08), rng)
        # mint leaf, lying on the berries and tilted up
        L = R * 0.42
        pts = [(leaf_width(t) * L * 0.9, t * L) for t in (0.05, 0.2, 0.4, 0.6, 0.8, 0.95)]
        outline = [(x, z) for x, z in pts] + [(-x, z) for x, z in reversed(pts)]
        la = rng.uniform(0, 360)
        p.prism(outline, depth=0.012, at=(0, 0, top + H * 0.24), rot=(-70, 0, la), color="mint", pattern="mint_leaf")
        p.smooth()
