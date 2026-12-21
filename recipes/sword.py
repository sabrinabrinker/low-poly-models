"""Cartoon sword: chunky diamond blade, wide guard, wrapped grip, round pommel.

Held items keep their pivot at the grip (references/STYLE.md, Held items), so
Studio can weld them straight to a hand. Toy proportions: the blade is wide
and the guard oversized so the silhouette reads at a distance.
"""


def build(lp, p, seed, length=4.5, metal="metal", trim="gold", grip="wood_dark"):
    grip_h = length * 0.22
    blade_h = length * 0.62
    w = length * 0.11
    p.sphere(r=w * 0.55, detail=0, at=(0, 0, w * 0.5), color=trim)  # pommel
    p.cylinder(r=w * 0.32, h=grip_h, sides=6, at=(0, 0, w * 0.8), color=grip)
    guard_z = w * 0.8 + grip_h
    p.box(size=(w * 3.2, w * 0.9, w * 0.7), at=(0, 0, guard_z), color=trim)
    p.bevel(w * 0.15)
    # Blade: a 4-sided frustum flattened into a diamond section, then a tip.
    base_z = guard_z + w * 0.7
    p.cylinder(r=w * 0.95, r_top=w * 0.8, h=blade_h * 0.85, sides=4, at=(0, 0, base_z), rot=(0, 0, 45),
               scale=(1, 0.32, 1), color=metal)
    p.paint("metal_dark", where=lambda c, n: n.y < -0.5)  # one darker face for a fuller line
    p.cone(r=w * 0.8, h=blade_h * 0.15, sides=4, at=(0, 0, base_z + blade_h * 0.85), rot=(0, 0, 45),
           scale=(1, 0.32, 1), color=metal)
    p.pivot((0, 0, w * 0.8 + grip_h * 0.5))  # middle of the grip
