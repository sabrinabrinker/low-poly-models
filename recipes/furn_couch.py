"""Couch for two: a low cottage loveseat, the armchair's family but its own shape. The back
rises in two soft humps with a dip between them and holds one padded panel for each guest; back,
border and panels are a single stuffed skin. Slim rolled arms with a turned wooden rosette
at the front, two ticking-striped seat cushions pressed in between them, a wooden plinth
on six turned bun feet.

PrimaryColor: plinth, feet, rosettes. AccentColor: all upholstery; the cream in the ticking
is fixed. Seat top 0.34 H, 4.68 studs clear between the arms (two guests), footprint 6 x 3 studs.
"""
import math

from lowpoly import furnish


def build(lp, p, seed, primary="honey", accent="sage", pattern="stripes"):
    k = furnish.Kit(p, "furn_couch", primary, accent)
    H = p.palette.cfg.get("avatar_height", 5)
    top = 0.34 * H
    W, D, clear = 5.94, 2.94, 4.68
    foot, rail = 0.42, 0.28
    deck = foot + rail
    front, rear = -D / 2, D / 2
    mid = clear / 4  # the middle of each guest's half

    for sx in (-1, 0, 1):
        for sy in (-1, 1):
            k.turned([(0.17, 0.0, 0.40), (0.27, 0.08, 0.72), (0.28, 0.21, 0.92), (0.19, 0.33, 0.55), (0.22, foot + 0.02, 0.40)],
                     (sx * (W / 2 - 0.42), sy * (D / 2 - 0.40), 0), sides=8)
    half = W / 2 - 0.12
    plan = [(-half, 0.80), (-half + 0.14, 0.96), (-half + 0.45, 1.0), (half - 0.45, 1.0), (half - 0.14, 0.96), (half, 0.80)]
    k.beam([((x, 0.0, foot + rail / 2), (D / 2 - 0.08) * s, rail / 2) for x, s in plan], (0, 1, 0), (0, 0, 1), bevel=0.07, row=1)

    # Back: sections from one end to the other. Its front is a border that turns in through a
    # valley and swells out again as a panel, once for each guest.
    zb = deck - 0.06
    a, b, zc = 0.95, 1.36, 1.97  # half width of a panel, its height above zc

    def crest(x):
        x = abs(x)
        z = 3.72 - 0.30 * math.exp(-((x / 0.42) ** 2)) - 0.10 * (max(0.0, x - mid) / 1.2) ** 2
        return z

    def slim(x):
        """1 along the back, rounding to nothing at its ends."""
        e = max(0.0, abs(x) - 2.12) / 0.70
        return math.sqrt(max(0.0, 1 - min(1.0, e) ** 2.4))

    def panel(x, z):
        """0 in the middle of a guest's panel, 1 in the valley round it, more on the border."""
        return ((abs(abs(x) - mid) / a) ** 2.7 + (max(0.0, z - zc) / b) ** 2.7) ** (1 / 2.7)

    def dent(x, z):
        r = panel(x, z)
        inside = 0.20 * (1 - min(1.0, r) ** 2.6) ** 0.8 - 0.055  # the padding
        valley = 0.105 * math.exp(-(((r - 1.0) / 0.15) ** 2))
        return (inside if r < 1 else -0.055 * math.exp(-(((r - 1) / 0.2) ** 2))) - valley + 0.055

    def section(x):
        s = slim(x)
        zt, h = zb + (crest(x) - zb) * (0.62 + 0.38 * s), 0.36 * (0.30 + 0.70 * s)
        lean = lambda z: 0.72 + 0.105 * (z - deck)
        r = min(0.34, h)
        pts = [(lean(z) + h + 0.03 * math.sin(math.pi * (z - zb) / (zt - zb)), z) for z in (zb, zb + 0.32 * (zt - zb), zb + 0.66 * (zt - zb), zt - 1.35 * r)]
        for deg in (32, 66, 96, 128, 158):
            t = math.radians(deg)
            pts.append((lean(zt - r) + h * math.cos(t), zt - r + r * math.sin(t)))
        zf = [zt - r - q for q in (0.06, 0.16, 0.27, 0.40, 0.58, 0.85, 1.2)] + [1.68, 1.30]
        for z in zf:
            pts.append((lean(z) - h - dent(x, z) * s, z))
        pts.append((lean(zb) - h, zb))
        return [(x, y, z) for y, z in pts]

    right = [0.0, 0.12, 0.22, 0.33, 0.46, 0.68, mid, 1.66, 1.88, 2.01, 2.12, 2.24, 2.42, 2.58, 2.70, 2.78]
    xs = [-x for x in reversed(right[1:])] + right

    def back(co, n):
        v = 0.80 + 0.10 * n.z
        if n.y < 0.35 and co.y < 0.72 + 0.105 * (co.z - deck):
            r = panel(co.x, co.z)
            v -= 0.24 * math.exp(-(((r - 1.0) / 0.15) ** 2))
            v += 0.07 * max(0.0, 1 - r / 0.8)
            v -= 0.30 * max(0.0, 1 - (co.z - top + 0.1) / 0.5) if co.z > top - 0.1 else 0.30
        return min(1.0, max(0.04, v - 0.25 * max(0.0, 1 - (co.z - deck) / 0.6)))

    ends = [[(sx * 2.82, 0.88, 1.7)] for sx in (-1, 1)]
    k.stuffed([ends[0]] + [section(x) for x in xs] + [ends[1]], paint=back)

    # Arms: a narrow stuffed side that rolls over outwards at the top.
    cx = clear / 2 + 0.27
    roll = (0.03, 1.90)
    sec = [(-0.23, deck - 0.05), (-0.25, 1.15), (-0.27, 1.55), (-0.31, 1.84), (-0.25, 2.10), (-0.08, 2.26), (0.12, 2.25), (0.29, 2.11), (0.36, 1.89), (0.31, 1.66), (0.22, 1.48), (0.20, 1.12), (0.19, deck - 0.05)]

    def arm(sx, y, s):
        return [(sx * (cx + roll[0] + (q - roll[0]) * s), y, max(deck - 0.05, roll[1] + (z - roll[1]) * s)) for q, z in sec]

    f = front + 0.10
    rows = [(f, 0.72), (f + 0.025, 0.86), (f + 0.09, 0.95), (f + 0.22, 1.0), (0.2, 1.0), (rear - 0.62, 0.97), (rear - 0.44, 0.86), (rear - 0.36, 0.60)]

    def armpaint(sx):
        def u(co, n):
            v = 0.74 + 0.12 * n.z
            v -= 0.34 * max(0.0, 1 - math.hypot(co.x - sx * clear / 2, co.z - 1.62) / 0.42) ** 1.3  # where the cushion presses
            v -= 0.30 * max(0.0, 1 - (co.z - deck) / 0.5) ** 1.3
            v -= 0.22 * max(0.0, 1 - math.hypot(co.x - sx * (cx + 0.24), co.z - 1.45) / 0.22)  # under the roll
            return min(1.0, max(0.04, v))
        return u

    for sx in (-1, 1):
        k.stuffed([arm(sx, y, s) for y, s in rows], paint=armpaint(sx))
        # the rosette: axis along -Y, sunk a little into the cloth
        k.turned([(0.215, 0.0, 0.35), (0.225, 0.07, 0.80), (0.185, 0.105, 0.98), (0.125, 0.085, 0.45), (0.10, 0.125, 0.90), (0.0, 0.15, 0.96)],
                 (sx * (cx + roll[0]), f + 0.03, roll[1]), sides=12, rot=(90, 0, 0))

    # Front border under the cushions.
    pad = 0.40
    pad_z = top - pad - 0.02
    p.box((clear + 0.2, D - 0.90, pad_z + 0.10 - deck), (0, -0.225, deck - 0.03), color="accent").smooth()

    def border(co, n):
        v = 0.62 - 0.34 * max(0.0, 1 - abs(co.z - pad_z) / 0.22) - 0.2 * max(0.0, 1 - (co.z - deck) / 0.25)
        return min(1.0, max(0.04, v))

    k.shade(p.last, "cloth", border)

    # Seat cushions: together a little wider than the gap, so arms, back and each other hold them.
    cy, cd = front + 0.16 + 1.10, 1.10
    for sx in (-1, 1):
        k.cushion(mid + 0.045, cd, pad, (sx * (mid + 0.005), cy, pad_z), tile=pattern, n=20, e=9.0, dome=0.07, span=2.4 * 1.32)

        def settle(co, c=sx * mid):
            ahead = max(0.0, min(1.0, (front + 0.7 - co.y) / 0.5))
            side = min(1.0, abs(co.x - c) / mid) ** 5
            co.y -= 0.05 * ahead ** 2 * (1 - (min(1.0, abs(co.x - c) / mid)) ** 2)
            co.z -= 0.05 * side * max(0.0, (co.z - pad_z) / pad)
            return co

        p.warp(settle)

    for i, sx in enumerate((-1, 1)):
        k.attach(f"SeatAnchor{i + 1}", (sx * mid, cy - 0.1, top))
    # Arms and back reach the floor and share the base's outline, as on the armchair: no stairs.
    outer, inner, deep = W / 2, clear / 2 - 0.03, (D - 0.1) / 2
    k.done((6, 3), [((0, -0.45, top / 2), (2 * inner, 2 * deep - 0.9, top)), ((0, deep - 0.45, 1.85), (5.4, 0.9, 3.7))]
           + [((sx * (outer + inner) / 2, 0, 1.13), (outer - inner, 2 * deep, 2.26)) for sx in (-1, 1)],
           surfaces=[("Seat", (0, front + 1.05, top), (4.4, 1.6), None)])
