"""Barrel: bulging 8-sided body with two metal hoops."""


def build(lp, p, seed, height=4.0, radius=1.3, color="wood", hoop_color="metal_dark", sides=8):
    h = height
    p.cylinder(r=radius * 0.85, r_top=radius, h=h / 2, sides=sides, color=color)
    p.cylinder(r=radius, r_top=radius * 0.85, h=h / 2, sides=sides, at=(0, 0, h / 2), color=color)
    p.paint("wood_dark", piece="all", up=0.95)  # darker lid and base
    for z in (h * 0.18, h * 0.76):
        p.cylinder(r=radius * 1.04, h=h * 0.06, sides=sides, at=(0, 0, z), color=hoop_color)
