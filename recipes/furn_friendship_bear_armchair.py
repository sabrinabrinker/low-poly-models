"""Friendship bear armchair (Little Treasures): the chair is a sitting teddy bear that hugs its guest.
The head is the backrest, with two dished ears and a small sleeping face; the arms end in paws with
sewn pads; a buttoned, piped cushion lies in the lap and an embroidered heart with a running stitch
round it on the belly under it. A seam runs down the back to a round tail. Four turned bun feet.

PrimaryColor: the bear. AccentColor: cushion, inner ears, paw pads, heart. Muzzle and piping (Trim),
wood and the face's thread (Cocoa) are fixed, so the face reads on every colour. Seat top 0.34 H, 2.4 studs clear, footprint 4 x 3.
"""
import math

from mathutils import Matrix

from lowpoly import treasures
from lowpoly.treasures import ellipse, heart, plan


def build(lp, p, seed, primary="cream", accent="dustyPink"):
    k = treasures.Kit(p, "seating", primary, accent)
    k.ceiling, k.soft = 5000, True
    base, clear, seat = 0.36, 2.40, 1.70

    # Feet: turned buns of warm wood.
    with k.on("Cocoa"):
        for sx in (-1, 1):
            for y in (-0.98, 0.98):
                k.turned([(0.16, 0.0, 0.50), (0.255, 0.07, 0.86), (0.27, 0.18, 1.0), (0.19, 0.30, 0.66), (0.22, base + 0.08, 0.5)], (sx * 1.44, y, 0), sides=10)

    # Head and back in one skin: a full round head on a body that is narrower at the neck.
    yc, zc = 0.90, 2.98
    head = lambda z: max(0.0, 1 - (abs(z - zc) / (1.14 if z > zc else 1.30)) ** 2.3) ** (1 / 2.3)
    levels = [(base, 1.30, 0.34), (base + 0.10, 1.45, 0.42), (0.95, 1.56, 0.45), (1.50, 1.54, 0.44), (1.95, 1.47, 0.42), (2.20, 1.45, 0.42)]
    levels += [(z, 1.76 * head(z) if z > 2.6 else (1.53 if z > 2.35 else 1.45), 0.42 + 0.12 * min(1, (z - 2.2) / 0.5) - 0.40 * max(0.0, (z - 3.2) / 0.92) ** 2.2) for z in (2.42, 2.66, 2.95, 3.25, 3.52, 3.76, 3.94, 4.06)]
    rings = [[(x, y, z) for x, y in plan(w, d, 26, 2.7, (0, yc))] for z, w, d in levels]
    k.skin(rings + [[(0, yc, 4.12)]], colour="primary")

    def fur(co, n):
        v = 0.84 + 0.09 * n.z - 0.30 * max(0.0, 1 - (co.z - base) / 0.6) ** 1.4
        v -= 0.16 * math.exp(-(((co.z - 2.22) / 0.13) ** 2))  # the chin's soft shadow
        if n.y < 0 and co.z < 2.0:
            v -= 0.22 * max(0.0, 1 - abs(co.z - seat) / 0.5)
        return max(0.05, v)

    k.tone(fur, relief=0.16)

    # Ears: thick dishes let into the crown.
    for sx in (-1, 1):
        mark = k.mark()
        with k.on("Primary"):
            k.spin([(0.0, -0.19, 0.74), (0.28, -0.18, 0.78), (0.45, -0.09, 0.86), (0.50, 0.03, 0.96), (0.455, 0.13, 1.0), (0.36, 0.15, 0.80), (0.30, 0.08, 0.50)], sides=18)
        with k.on("Accent"):
            k.spin([(0.335, 0.06, 0.45), (0.31, 0.12, 0.72), (0.18, 0.115, 0.84), (0.0, 0.10, 0.86)], sides=18)
        k.place(mark, Matrix.Translation((sx * 1.27, yc - 0.02, 3.94)) @ Matrix.Rotation(sx * 0.42, 4, "Y") @ Matrix.Rotation(math.radians(90), 4, "X") @ Matrix.Diagonal((1.0, 0.97, 1.0, 1)))

    # Face: a low muzzle, a stitched nose, two closed eyes, rosy cheeks.
    k.applique(ellipse(0.42, 0.29, 0, 2.86, 16), k.front, 0.13, "Trim", shade=0.90, steps=((0.86, 0.72), (0.55, 0.96)))
    k.applique([(-0.15, 3.03), (-0.13, 2.96), (0.0, 2.88), (0.13, 2.96), (0.15, 3.03), (0.08, 3.075), (-0.08, 3.075)][::-1], k.front, 0.05, "Cocoa", shade=0.48)
    for sx in (-1, 1):
        k.thread([(0.0, 2.89), (sx * 0.05, 2.79), (sx * 0.14, 2.755), (sx * 0.21, 2.80)], k.front, 0.024)
        k.thread([(sx * (0.56 + 0.18 * math.cos(a)), 3.16 - 0.12 * math.sin(a)) for a in (math.pi * i / 5 for i in range(6))], k.front, 0.034)
        k.applique(ellipse(0.17, 0.115, sx * 0.96, 2.90, 12), k.front, 0.028, "Accent", shade=0.88)

    # Belly: fills the gap under the cushion.
    k.layers(plan(clear / 2 + 0.12, 0.95, 20, 5.0, (0, -0.36)), [("Primary", base, 1.24, 0.07)], crease=0.05, uneven=0.0)

    # Arms: stuffed, a little fuller at the paw.
    sec = [(-0.26, base), (-0.34, 0.80), (-0.36, 1.35), (-0.37, 1.80), (-0.28, 2.12), (-0.06, 2.30), (0.18, 2.27), (0.36, 2.06), (0.43, 1.72), (0.43, 1.25), (0.40, 0.78), (0.28, base)]
    mid = 1.36
    arm = lambda sx, y, s, w=1.0: [(sx * (clear / 2 + 0.33 + a * s * w), y, max(base, mid + (z - mid) * (s if z > mid else 0.5 + 0.5 * s))) for a, z in sec]
    rows = [(-1.42, 0.50, 1), (-1.40, 0.72, 1), (-1.31, 0.90, 1), (-1.16, 0.99, 1), (-0.90, 1.03, 1), (-0.40, 0.97, 0.97), (0.35, 0.94, 0.95), (0.90, 0.92, 0.95), (1.12, 0.80, 0.9), (1.20, 0.5, 0.9)]
    for sx in (-1, 1):
        k.skin([arm(sx, *r) for r in rows], colour="primary")
        k.tone(lambda co, n, sx=sx: max(0.05, 0.83 + 0.09 * n.z - 0.30 * max(0.0, 1 - (co.z - base) / 0.55) ** 1.4 - 0.26 * max(0.0, 1 - math.hypot(co.x - sx * clear / 2, co.z - 1.55) / 0.45)), relief=0.16)
        cx = sx * (clear / 2 + 0.37)
        k.applique(ellipse(0.205, 0.17, cx, 1.60, 12), k.front, 0.055, "Accent", shade=0.86)
        for dx, dz in ((-0.21, 0.235), (0.0, 0.325), (0.21, 0.235)):
            k.applique(ellipse(0.078, 0.092, cx + dx, 1.60 + dz, 8), k.front, 0.045, "Accent", shade=0.86)
        # the seam where the paw is set into the arm
        ring = arm(sx, -1.10, 1.004)[1:-1]
        with k.on("Trim"):
            k.cord(treasures.curve(ring, 17), 0.032, sides=5, shade=0.92)

    # Heart on the belly, embroidered: raised satin with a running stitch round it.
    z = 0.86
    k.applique(heart(0.60, 0, z, 20), k.front, 0.05, "Accent", shade=0.86, steps=((0.84, 0.9), (0.5, 1.05)))
    k.running(heart(0.80, 0, z, 24), k.front, long=0.10, gap=0.055, r=0.024, closed=True, channel="Accent", shade=0.80)

    # Cushion.
    us, vs = (-1, -0.86, -0.42, 0, 0.42, 0.86, 1), (-1, -0.86, -0.42, 0.0, 0.42, 0.86, 1)
    k.tufted(1.19, 0.98, 0.30, 0.22, Matrix.Translation((0, -0.45, 1.445)), us, vs, [(2, 2), (4, 2), (2, 4), (4, 4)], sag=0.03, dip=0.07, base=0.80, pipe=0.05)

    # Behind: the seam down the back, and the tail.
    k.running([(0, 3.95 - 0.2 * i) for i in range(12)], k.rear, long=0.15, gap=0.10, r=0.028, channel="Accent")
    q, _ = k.rear(0, 1.18)
    k.dome((0, q.y - 0.05, 1.18), (0, 1, 0.12), 0.30, 0.27, 0.16, "Primary", sides=14, shade=0.88, sink=0.10)

    k.attach("SeatAnchor", (0, -0.42, seat))
    k.done((4, 3), [((0, -0.45, seat / 2), (2.34, 1.94, seat)), ((0, 0.94, 2.0), (3.3, 0.96, 4.0)), ((-1.57, -0.1, 1.15), (0.8, 2.64, 2.3)), ((1.57, -0.1, 1.15), (0.8, 2.64, 2.3))],
           surfaces=[("Seat", (0, -0.42, seat), (2.0, 1.5), None)])
