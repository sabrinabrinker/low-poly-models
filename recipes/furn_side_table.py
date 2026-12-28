"""Classic side table: a rounded top, one painted drawer with a turned knob, painted aprons with a
scalloped edge on the other sides, four turned legs and a low shelf between them.

PrimaryColor: all timber, knob included. AccentColor: drawer front and aprons.
As high as the arm of the armchair (2.3), footprint 2 x 2.
"""
import math

from lowpoly import cozy


def build(lp, p, seed, primary="honey", accent="sage"):
    k = cozy.Kit(p, "table", primary, accent)
    top, t, w = 2.30, 0.24, 1.96
    under = top - t
    case, off, low = 0.58, 0.68, under - 0.58
    k.slab(cozy.rounded(w / 2, w / 2, 24, 4.2), t, (0, 0, under), bevel=0.075, row=1)
    prof = [(0.10, 0.0, 0.40), (0.16, 0.08, 0.82), (0.095, 0.21, 0.50), (0.145, 0.34, 0.85), (0.15, 0.64, 0.90), (0.10, 0.78, 0.52),
            (0.17, 1.14, 0.96), (0.12, 1.31, 0.55), (0.155, 1.39, 0.90), (0.14, low + 0.01, 0.48)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.turned(prof, (sx * off, sy * off, 0), sides=8)
            k.board((0.34, 0.34, case + 0.02), (sx * off, sy * off, low), bevel=0.05, row=sx + sy + 2)
    # The case: a wooden core, so nothing looks through; round it a cut, painted apron.
    k.board((2 * off, 2 * off, case - 0.12), (0, 0, low + 0.12), bevel=0, housed=True, row=0)
    span = 2 * off - 0.30
    for q in range(4):
        a = math.radians(90 * q)
        s, c = math.sin(a), -math.cos(a)
        drop, up = (0.26, under - 0.36) if q == 0 else (case + 0.02, under + 0.01)
        k.scallops(span, drop, 3, (s * (off + 0.045), c * (off + 0.045), up), thick=0.13, band=0.30 if q == 0 else 0.62, yaw=math.degrees(a), k=6)
    # Drawer: a painted front with soft corners standing out of the wooden case, and its knob.
    y = -off
    with k.on("Accent"):
        k.slab(cozy.rounded(span / 2 - 0.035, 0.17, 16, 6.0), 0.16, (0, 0, 0), bevel=0.05, row=2)
        k.coat(0.84, 0.99, 0.10)
    p.rotate((90, 0, 0)).move((0, y + 0.03, under - 0.185))
    k.knob((0, y - 0.125, under - 0.185), 0.09)
    # Low shelf, let into the legs.
    k.slab(cozy.rounded(off + 0.07, off + 0.07, 20, 5.0), 0.15, (0, 0, 0.42), bevel=0.05, row=0)

    k.attach("TableTop", (0, 0, top))
    k.done((2, 2), [((0, 0, top / 2), (w, w, top))], surfaces=[("Top", (0, 0, top), (1.7, 1.7), None), ("Shelf", (0, 0, 0.57), (1.0, 1.0), low - 0.57)])
