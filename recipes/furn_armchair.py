"""Armchair: a deep, stuffed cottage chair. A rounded loaf of a back, two fat
arms that swell at the front, a padded inner back that follows the outer curve in one
skin with it, and a ticking-striped seat cushion pressed in between the arms, on
a wooden plinth with turned bun feet.

PrimaryColor: plinth and feet. AccentColor: all upholstery; the cream in the
ticking is fixed. Seat top 0.34 H, 2.4 studs clear between the arms, footprint
4 x 3 studs.
"""
import math

from lowpoly import furnish


def build(lp, p, seed, primary="honey", accent="rose", pattern="stripes"):
    k = furnish.Kit(p, "furn_armchair", primary, accent)
    H = p.palette.cfg.get("avatar_height", 5)
    top = 0.34 * H
    W, D, clear = 3.94, 2.94, 2.40
    foot, rail = 0.42, 0.28
    deck = foot + rail
    front, rear = -D / 2, D / 2

    for sx in (-1, 1):
        for sy in (-1, 1):
            k.turned([(0.17, 0.0, 0.40), (0.27, 0.08, 0.72), (0.28, 0.21, 0.92), (0.19, 0.33, 0.55), (0.22, foot + 0.02, 0.40)],
                     (sx * (W / 2 - 0.42), sy * (D / 2 - 0.40), 0), sides=9)
    half = W / 2 - 0.10
    plan = [(-half, 0.80), (-half + 0.14, 0.96), (-half + 0.45, 1.0), (half - 0.45, 1.0), (half - 0.14, 0.96), (half, 0.80)]
    k.beam([((x, 0.0, foot + rail / 2), (D / 2 - 0.08) * s, rail / 2) for x, s in plan], (0, 1, 0), (0, 0, 1), bevel=0.07, row=1)

    def soft(tucks, base=0.60, lift=0.16):
        """Cloth lit a little from above, darker where it is tucked in: (point, radius, strength)."""
        def u(co, n):
            v = base + lift * n.z
            for c, r, s in tucks:
                d = math.dist([a for a, b in zip(co, c) if b is not None], [b for b in c if b is not None])
                v -= s * max(0.0, 1 - d / r) ** 1.3
            return min(1.0, max(0.04, v))
        return u

    # Back: one stuffed loaf, broad shoulders, leaning back a little, padded behind too.
    zb, zt = deck - 0.06, 3.92
    outline = [(1.66, zb), (1.72, 1.5), (1.74, 2.3), (1.71, 2.72), (1.62, 3.10), (1.46, 3.41), (1.22, 3.64), (0.90, 3.80), (0.48, 3.89), (0.0, zt)]
    outline += [(-x, z) for x, z in reversed(outline[:-1])]
    cz = 2.25

    def slab(y, s):
        return [(x * s, y + 0.13 * (cz + (z - cz) * s - deck), max(zb, cz + (z - cz) * s)) for x, z in outline]

    y = rear - 0.83

    def valley(co, n):
        """Soft shade in the groove between border and inner back, and where the back meets the seat."""
        v = 0.80 + 0.10 * n.z
        lean_y = co.y - 0.13 * (co.z - deck)
        if lean_y < y - 0.1:  # the front side only
            s = max(abs(co.x) / 1.74, 0.0)
            r = ((s ** 2.6) + (max(0.0, co.z - cz) / (zt - cz)) ** 2.6) ** (1 / 2.6)
            v -= 0.30 * max(0.0, 1 - abs(r - 0.745) / 0.10) ** 1.2
            v += 0.08 * max(0.0, 1 - math.dist((co.x, co.z), (0, 2.75)) / 0.9)
            v -= 0.30 * max(0.0, 1 - (co.z - top + 0.1) / 0.5) if co.z > top - 0.1 else 0.30
        return min(1.0, max(0.04, v - 0.25 * max(0.0, 1 - (co.z - deck) / 0.6)))

    levels = [(y + 0.50, 0.42), (y + 0.46, 0.72), (y + 0.37, 0.90), (y + 0.24, 0.98), (y + 0.08, 1.0), (y - 0.08, 0.985), (y - 0.19, 0.92),
              # the rolled border, the valley beside it, and the inner back swelling out of that valley
              (y - 0.235, 0.85), (y - 0.20, 0.785), (y - 0.135, 0.745), (y - 0.19, 0.70), (y - 0.275, 0.61), (y - 0.335, 0.44), (y - 0.36, 0.22)]
    k.stuffed([[(0.0, y + 0.52 + 0.13 * (cz - deck), cz)]] + [slab(a, s) for a, s in levels] + [[(0.0, y - 0.365 + 0.13 * (cz - deck), cz)]],
              paint=valley)

    # Arms: stuffed bolsters, round outside, on top and at the front.
    def arm(sx, y, s, push):
        sec = [(-0.30, deck - 0.05), (-0.34, 1.25), (-0.38, 1.72), (-0.35, 2.05), (-0.20, 2.29), (0.02, 2.37), (0.24, 2.28), (0.40, 2.04), (0.455, 1.70), (0.44, 1.32), (0.38, 0.98), (0.30, deck - 0.05)]
        out = []
        for a, z in sec:
            zz = max(deck - 0.05, 1.5 + (z - 1.5) * s)
            out.append((sx * (clear / 2 + 0.33 + a * s), y - push * (1 - ((zz - 1.6) / 0.95) ** 2), zz))
        return out

    f = front + 0.13
    rows = [(f, 0.42, 0.13), (f + 0.03, 0.70, 0.12), (f + 0.11, 0.87, 0.10), (f + 0.25, 0.97, 0.06), (f + 0.50, 1.0, 0.02), (0.35, 0.98, 0), (rear - 0.44, 0.95, 0), (rear - 0.30, 0.86, 0), (rear - 0.24, 0.60, 0)]
    for sx in (-1, 1):
        k.stuffed([arm(sx, y1, s, q) for y1, s, q in rows],
                  paint=soft([((sx * clear / 2, None, 1.62), 0.45, 0.34), ((None, None, deck), 0.55, 0.36), ((None, rear - 0.6, None), 0.4, 0.2), ((sx * 2.0, None, 1.75), 0.55, -0.10)], 0.74, 0.10))
    # Front border: fills the gap between the arms up to the cushion, flush with it.
    pad = 0.40
    pad_z = top - pad - 0.02
    p.box((clear + 0.2, D - 0.55, pad_z + 0.10 - deck), (0, -0.05 + 0.0, deck - 0.03), color="accent").smooth()
    k.shade(p.last, "cloth", soft([((None, None, pad_z), 0.22, 0.34), ((None, None, deck), 0.25, 0.2)], 0.62, 0.0))

    # Seat cushion: as wide as the gap and a little more, so the arms and the back hold it.
    cy, cd = front + 0.16 + 1.10, 1.10
    k.cushion(clear / 2 + 0.10, cd, pad, (0, cy, pad_z), tile=pattern, n=24, e=9.0, dome=0.07, span=2.4 * 1.32)

    def settle(co):
        """Sits down where the arms and the back press on it, and swells a little in the middle and at the lip."""
        ahead = max(0.0, min(1.0, (front + 0.7 - co.y) / 0.5))
        side = min(1.0, abs(co.x) / (clear / 2)) ** 5
        high = max(0.0, (co.z - pad_z) / pad)
        co.y -= 0.05 * ahead ** 2 * (1 - (co.x / 1.5) ** 2)
        co.z -= 0.05 * side * high
        return co

    p.warp(settle)

    k.attach("SeatAnchor", (0, cy - 0.1, top))
    # Arms and back reach the floor and share the base's outline: a base that sticks out
    # by even 0.02 is a stair, and avatars walk up it and over the arm.
    outer, inner, half = W / 2, clear / 2 - 0.03, (D - 0.1) / 2
    k.done((4, 3), [((0, -0.45, top / 2), (2 * inner, 2 * half - 0.9, top)), ((0, half - 0.45, 1.95), (3.3, 0.9, 3.9))]
           + [((sx * (outer + inner) / 2, 0, 1.175), (outer - inner, 2 * half, 2.35)) for sx in (-1, 1)],
           surfaces=[("Seat", (0, front + 1.05, top), (2.2, 1.6), None)])
