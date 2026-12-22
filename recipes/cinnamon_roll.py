"""Cinnamon roll: one plump strip of dough coiled from the middle out, each
turn lower than the last so the roll domes, with a cinnamon-brown band painted
down the side of every coil and a tail that tucks in at the front.

A single loft along the spiral; the cross-section leans on the next turn, so
the groove is real geometry and the cinnamon follows it exactly.
"""
import math
import random

from lowpoly import food


def build(lp, p, seed, diameter=1.6, height=0.86, turns=3.1, steps=20):
    rng = random.Random(seed)
    food.begin(p, "bun")
    R = diameter / 2
    pitch = R / (turns + 0.45)
    total = int(turns * steps)
    tail = math.radians(-125)  # where the coil ends: front, a little left
    wob = rng.uniform(0, math.tau)
    rings, last_turn = [], []
    for k in range(total + 1):
        f = k / total
        turn = k / steps
        a = tail - math.tau * (turns - turn)
        if k == total:
            a -= math.tau * 0.55 / steps  # close the last ring sooner, for a round end
        r = pitch * (turn + 0.42)
        h = height * (1 - 0.5 * (r / R) ** 1.6) * (1 + 0.012 * math.sin(a * 2 + wob))
        outer = turn > turns - 1 - 0.9 / steps  # no coil outside this one
        w = pitch
        # ease the strip in at the heart and out at the tail
        grow = min(1.0, 0.45 + turn * 0.9)
        left = total - k  # the last few sections round off into a plump tail
        end = (0.8, 0.42, 0.16, 0.04)[left] if left < 4 else 0.0
        h *= (1 - 0.16 * end) * (0.9 if k == 0 else 0.97 if k == 1 else 1.0)
        belly = pitch * 0.2 * min(1.0, max(0.0, turn - (turns - 1)) * 4) if outer else 0.0
        half_out = w * 0.5
        groove = height * 0.24
        prof = [
            (-w * 0.5, 0.0),
            (-w * 0.5, h - groove),
            (-w * 0.34, h - height * 0.05),
            (-w * 0.12, h),
            (half_out * (0.5 if outer else 0.44), h - height * 0.03),
            (half_out * 0.96 + belly * 0.45, h - height * (0.17 if outer else 0.12)),
            (half_out + belly, h * 0.42),
            (half_out * 0.72 + belly * 0.4, 0.0),
        ]
        prof = [(-w * 0.5 + (o + w * 0.5) * (1 - end), z) for o, z in prof]
        ca, sa = math.cos(a), math.sin(a)
        rings.append([(ca * (r + o * grow), sa * (r + o * grow), z) for o, z in prof])
        last_turn.append(outer)
    p.loft(rings, color="dough")
    p.smooth()
    n = 8

    def paint(s, t, co, nn):
        side = round(s * n) % n
        k = round(t * total)
        outer = last_turn[k]
        u = [0.05, 0.05, 0.24, 0.92, 0.46, 0.08, 0.05, 0.05][side]
        if outer and side >= 4:
            u = [0.82, 0.74, 0.64, 0.4][side - 4]  # the outside wall stays golden, toasted at the foot
        return (u + 0.07 * (food.lit(nn, 0, 1) - 0.5), food.mirror(t * 6))

    p.ramp_grid("cinnamon", paint)

    # a dark plug in the heart, so nobody sees through the coil from above
    top = height * 0.5
    p.lathe([(pitch * 1.75, 0.0), (pitch * 1.75, top), (0.0, top + height * 0.05)], sides=8, color="dough")
    p.smooth()
    p.ramp("cinnamon", lambda co, nn: 0.1)
