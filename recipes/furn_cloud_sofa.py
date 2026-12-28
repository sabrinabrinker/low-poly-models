"""Cloud-shaped sofa: back and arms are clouds, each stuffed as one cushion whose lobes melt into each
other with soft valleys between them; two tufted seat cushions sink in between, on a full border
that nearly touches the floor.

PrimaryColor: the cloud. AccentColor: seat cushions. Both take cloth paints; the small feet (Trim) are
fixed. Footprint 6.5 x 3.5, 4.5 studs clear for two guests, seat top 0.34 H.
"""
import math

from lowpoly import sweets
from lowpoly.sweets import plan
from mathutils import Matrix


def build(lp, p, seed, primary="cream", accent="sky"):
    k = sweets.Kit(p, "seating", primary, accent)
    with k.on("Trim"):
        for sx in (-1, 1):
            for y in (-1.05, 1.0):
                k.spin([(0.17, 0.0, 0.50), (0.24, 0.07, 0.80), (0.22, 0.24, 0.60)], (sx * 2.25, y, 0), sides=8)
    k.cake(plan(2.60, 1.38, 30, 4.0, (0, -0.10)), [("Primary", 0.16, 1.36, 0.13)], wave=0.0, top=0.22)
    # Back: own x, y are right and up, it swells towards the guests.
    up = lambda x, y, z, lean: Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(90 - lean), 4, "X")
    k.puff([(0, 1.30, 2.0, 1.30), (0.05, 2.12, 1.02, 0.98), (-1.35, 1.72, 0.92, 0.90), (1.42, 1.66, 0.88, 0.86), (-2.22, 1.02, 0.72, 0.74), (2.26, 0.98, 0.70, 0.72), (0, 0.80, 2.7, 0.8)],
           0.56, 0.50, up(0, 1.02, 0.90, 7), n=50, low=0.0)
    # Arms: clouds seen from the side.
    for sx in (-1, 1):
        side = Matrix.Translation((sx * 2.62, -0.20, 0.55)) @ Matrix.Rotation(math.radians(90 * sx), 4, "Z") @ Matrix.Rotation(math.radians(90), 4, "X")
        f = -sx  # towards the front in the cloud's own x
        k.puff([(0, 0.95, 1.12, 0.92), (f * 0.62, 1.22, 0.62, 0.66), (f * -0.35, 1.38, 0.76, 0.72), (f * 0.86, 0.62, 0.52, 0.60)], 0.50, 0.38, side, n=30, steps=(0.42, 0.72, 0.93), behind=(0.50, 0.90), low=0.0)
    for sx in (-1, 1):
        k.cushion(1.14, 1.06, 0.52, (sx * 1.13, -0.52, 1.22), n=22, e=4.2, dome=0.16, tuft=0.17, paint=lambda co, n: 0.78 + 0.15 * n.z - 0.30 * max(0.0, 1 - (co.z - 1.22) / 0.25) - 0.18 * max(0.0, 1 - math.hypot(co.x - sx * 1.13, co.y + 0.52) / 0.35))
        with k.on("Accent"):
            k.spin([(0.07, -0.05, 0.4), (0.10, 0.0, 0.62), (0.07, 0.045, 0.80), (0, 0.055, 0.84)], (sx * 1.13, -0.52, 1.22 + 0.52 * 1.16 - 0.16), sides=8)
        k.attach(f"SeatAnchor{(3 + sx) // 2}", (sx * 1.17, -0.5, 1.7))
    k.done((6.5, 3.5), [((0, -0.50, 0.85), (4.5, 2.1, 1.7)), ((0, 1.05, 1.9), (5.8, 1.0, 3.8))] + [((sx * 2.66, -0.40, 1.3), (0.85, 2.1, 2.6)) for sx in (-1, 1)],
           surfaces=[("Seat", (0, -0.50, 1.72), (4.0, 1.4), None)])
