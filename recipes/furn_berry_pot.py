"""Berry flowerpot: a strawberry plant in a round-bellied ceramic pot with a scalloped glaze that
runs over the rim; soft leaves, white flowers and ripe berries that hang over the edge.

PrimaryColor: the pot. AccentColor: the glaze and the flowers' hearts. Leaves, berries and petals
are fixed. For tables and shelves, footprint 1.5 x 1.5, 1.6 high.
"""
import math

from lowpoly import sweets


def build(lp, p, seed, primary="cream", accent="dustyPink"):
    k = sweets.Kit(p, "small", primary, accent)
    with k.on("Primary"):
        k.spin([(0.0, 0.0, 0.3), (0.27, 0.0, 0.45), (0.30, 0.05, 0.75), (0.27, 0.10, 0.66), (0.42, 0.28, 0.86), (0.46, 0.46, 0.90), (0.42, 0.66, 0.80), (0.0, 0.67, 0.2)], sides=14)
    disc = [(0.425 * math.cos(math.tau * i / 40), 0.425 * math.sin(math.tau * i / 40)) for i in range(40)]
    k.icing(disc, 0.60, 0.74, 7, drop=0.19, out=0.075, per=4, low=0.85, colour="Accent", seed=2)
    k.greens((0, 0, 0.84), (0.42, 0.42, 0.30), 15, 0.42, low=0.0, seed=4, w=0.72)
    for a, r, z in ((-70, 0.145, 0.76), (-150, 0.13, 0.79), (20, 0.135, 0.79)):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        q = (c * 0.565, s * 0.565, z)
        with k.on("Leaf"):
            k.cord([(c * 0.25, s * 0.25, 1.0), (c * 0.48, s * 0.48, z + 0.16), q], 0.024, sides=3, shade=0.6)
        k.strawberry(q, (0.10 * c, 0.10 * s, -1), r, 2.0 * r, sides=7, seeds=5, leaves=4, stem=False, turn=a)
    for a, d, z, r in ((-100, 0.30, 1.16, 0.18), (-20, 0.33, 1.12, 0.165), (100, 0.24, 1.22, 0.175)):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        with k.on("Leaf"):
            k.cord([(c * 0.12, s * 0.12, 0.95), (c * d, s * d, z)], 0.022, sides=3, shade=0.6)
        k.blossom((c * d, s * d, z), (c * 0.7, s * 0.7 - 0.25, 0.8), r, "Trim", "Accent", turn=a)
    k.done((1.5, 1.5), [((0, 0, 0.7), (1.0, 1.0, 1.4))])
