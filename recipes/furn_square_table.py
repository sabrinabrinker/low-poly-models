"""Square dining table: a thick breadboard-ended plank top on four chunky turned
legs, with gently arched aprons.

One channel. PrimaryColor: everything. A table this plain needs no second
colour, so it has none. Top 0.54 H; exactly 4 x 4 studs, so two of them make a
long table without a gap. TableTop and four Setting points mark where things go.
"""
import math

from lowpoly import furnish


def build(lp, p, seed, primary="honey", accent="sage", size=4.0):
    k = furnish.Kit(p, "furn_table", primary, accent)
    H = p.palette.cfg.get("avatar_height", 5)
    top = 0.54 * H
    w, t, cleat = size, 0.32, 0.46
    # Planks, each its own timber, with a groove where the bevels meet.
    n = 4
    pw = w / n
    for i in range(n):
        k.board((w - 2 * cleat + 0.04, pw, t - 0.04), (0, -w / 2 + pw * (i + 0.5), top - t + 0.02), bevel=0.045, row=i)
    for sx in (-1, 1):  # breadboard ends, corners rounded in plan
        x = sx * (w / 2 - cleat / 2)
        plan = [(-w / 2, 0.62), (-w / 2 + 0.12, 0.93), (-w / 2 + 0.36, 1.0), (w / 2 - 0.36, 1.0), (w / 2 - 0.12, 0.93), (w / 2, 0.62)]
        k.beam([((x - sx * cleat / 2 * (1 - s), y, top - t / 2), cleat / 2 * s, t / 2) for y, s in plan], (1, 0, 0), (0, 0, 1), bevel=0.07, row=1 + sx)
    under = top - t
    # Legs: square shoulder, ring, full belly, ankle, round foot.
    inset, r, block = 0.50, 0.27, 0.48
    off = w / 2 - inset
    prof = [(0.66, 0.0, 0.40), (0.88, 0.06, 0.62), (0.60, 0.17, 0.50), (0.74, 0.38, 0.80), (1.00, 0.68, 0.95), (0.70, 0.84, 0.52), (0.98, 0.91, 0.88), (0.90, 1.0, 0.45)]
    low = under - block
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.turned([(a * r, z * (low + 0.01), s) for a, z, s in prof], (sx * off, sy * off, 0), sides=10, phase=18)
            k.board((0.5, 0.5, block + 0.03), (sx * off, sy * off, low), bevel=0.055, row=sx + sy + 2)
    # Aprons: shallow arches that leave room for knees.
    L = off - 0.2
    arch = [(-L, 0.42), (-L * 0.62, 0.31), (0, 0.25), (L * 0.62, 0.31), (L, 0.42)]
    for q in range(4):
        a = math.radians(90 * q)
        s, c = math.sin(a), -math.cos(a)
        k.beam([((s * off + -c * x, c * off + s * x, under + 0.02 - h / 2), 0.08, h / 2) for x, h in arch], (s, c, 0), (0, 0, 1), bevel=0, housed=True, row=q)
    k.attach("TableTop", (0, 0, top))
    for i, (sx, sy) in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):
        k.attach(f"Setting{i + 1}", (sx * w * 0.3, sy * w * 0.3, top))
    k.done((w, w), [((0, 0, top - t / 2), (w, w, t))] + [((sx * off, sy * off, under / 2), (0.55, 0.55, under)) for sx in (-1, 1) for sy in (-1, 1)],
           surfaces=[("Top", (0, 0, top), (w - 0.1, w - 0.1), None)])
