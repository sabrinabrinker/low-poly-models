"""Petal armchair (Botanical Bloom, FH-B01): the back is a loose peony. Five broad stuffed petals stand in
a painted wooden seat frame, each tucked behind the next towards the arms, so back and arms are one
wrap round a thick round seat. Four short tapered legs.

PrimaryColor: frame and legs. AccentColor: petals and seat. No fixed colour.
Seat top 0.34 H, footprint 4 x 3.5.
"""
import math

from lowpoly import treasures
from lowpoly.treasures import curve, even, rounded

RX, RY, CY = 1.68, 1.36, 0.08


def outline(n, notch):
    """A petal, unrolled: s -1..1 across, t 0..1 up; broad in the upper half, a soft dip in its crown."""
    half = curve([(0, 0, 0), (0.66, 0.0, 0), (0.86, 0.05, 0), (0.95, 0.22, 0), (1.0, 0.50, 0), (0.98, 0.74, 0), (0.82, 0.92, 0), (0.46, 1.0, 0), (0.16, 0.994, 0), (0, 1 - notch, 0)], 40)
    ring = [(v.x, v.y, 0) for v in half] + [(-v.x, v.y, 0) for v in reversed(half[1:-1])]
    return [(x, y) for x, y, _ in even(ring, n)]


def petal(k, turn, half, z0, tall, inset, thick=0.27, curl=0.15, lean=0.10):
    """turn: degrees from the middle of the back; half: half its width in degrees; inset: how far in it stands."""
    pts = outline(38, 0.045)
    a0, h = math.radians(turn), math.radians(half)

    def at(s, t, d):
        a = a0 + s * h
        # the crown rolls outwards, both long edges a little too
        out = d - inset + lean * t + curl * max(0.0, (t - 0.45) / 0.55) ** 2 + 0.05 * s * s
        return ((RX + out) * math.sin(a), CY + (RY + out) * math.cos(a), z0 + tall * t - 0.05 * curl * t)

    def ring(q, d):
        return [at(s * q, 0.5 + (t - 0.5) * q, d) for s, t in pts]

    steps = ((0.30, 0.98), (0.55, 0.90), (0.76, 0.72), (0.91, 0.42))
    rings = [[at(0, 0.5, thick * 0.9)]] + [ring(q, thick * 0.9 * u) for q, u in steps]
    rings += [ring(1.0, 0.0)] + [ring(q, -thick * u) for q, u in reversed(steps)] + [[at(0, 0.5, -thick)]]
    k.skin(rings)

    def cloth(co, n):
        t = (co.z - z0) / tall
        a = math.atan2(co.x / RX, (co.y - CY) / RY)
        s = (a - a0) / h
        v = 0.74 + 0.20 * t + 0.07 * n.z
        v -= 0.30 * max(0.0, 1 - t / 0.35) ** 1.5  # where it goes into the seat
        v -= 0.16 * max(0.0, abs(s) - 0.80) / 0.2
        return min(0.99, max(0.05, v))

    k.tone(cloth, relief=0.12)


def build(lp, p, seed, primary="cream", accent="dustyPink"):
    k = treasures.Kit(p, "seating", primary, accent)
    k.ceiling = 5000
    seat = 1.70

    # Frame: a thick shaped rail on a thinner one, on four tapered legs.
    with k.on("Primary"):
        low = lambda a, b: [(x, y + 0.02) for x, y in rounded(a, b, 40, 2.7)]
        k.slab(low(1.62, 1.38), 0.16, (0, 0, 0.56), bevel=0.04)
        k.coat(0.76, 0.90)
        k.slab(low(1.84, 1.58), 0.30, (0, 0, 0.71), bevel=0.075)
        k.coat(0.88, 0.99, thin=0.16)
        for sx in (-1, 1):
            for sy in (-1, 1):
                k.spin([(0.105, 0.0, 0.50), (0.135, 0.04, 0.80), (0.145, 0.10, 0.94), (0.20, 0.40, 0.92), (0.225, 0.58, 0.62)], (sx * 1.20, 0.02 + sy * 0.98, 0), sides=12, colour="primary")

    # Petals: the middle one furthest back, the arms in front of all.
    petal(k, 0, 46, 0.90, 3.10, -0.04)
    for q in (-1, 1):
        petal(k, q * 55, 43, 0.90, 2.50, 0.13)
        petal(k, q * 106, 36, 0.90, 1.72, 0.29, curl=0.18)

    # Seat: one thick round cushion that fills the flower.
    k.cushion(1.34, 1.31, 0.62, (0, -0.20, 0.98), n=36, e=2.4, dome=0.16, tuft=0.0, paint=lambda co, n: 0.76 + 0.17 * n.z - 0.26 * max(0.0, 1 - (co.z - 0.98) / 0.22) - 0.20 * max(0.0, (co.y - 0.55) / 0.6))
    k.attach("SeatAnchor", (0, -0.30, seat))
    k.done((4, 3.5), [((0, -0.1, seat / 2), (2.5, 2.9, seat)), ((0, 1.32, 2.0), (3.0, 0.6, 4.0)), ((-1.56, 0.1, 1.35), (0.5, 2.2, 2.7)), ((1.56, 0.1, 1.35), (0.5, 2.2, 2.7))],
           surfaces=[("Seat", (0, -0.30, seat), (1.8, 1.6), None)])
