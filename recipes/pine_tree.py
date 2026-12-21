"""Pine tree: hexagonal trunk with stacked, slightly jittered cones."""
import random


def build(lp, p, seed, height=14.0, tiers=3, snow=False):
    rng = random.Random(seed)
    trunk_h = height * 0.3
    p.cylinder(r=height * 0.045, h=trunk_h, sides=6, color="bark")
    p.jitter(height * 0.006, seed=seed, vertical=False)
    z = trunk_h * 0.6
    tier_h = (height - z) / tiers * 1.35
    for i in range(tiers):
        r = height * 0.24 * (1 - i / (tiers + 1)) * rng.uniform(0.92, 1.08)
        color = "leaf_dark" if i == 0 else ("leaf" if i < tiers - 1 else "leaf_light")
        p.cone(r=r, h=tier_h, sides=7, at=(0, 0, z), rot=(0, 0, rng.uniform(0, 360)), color=color)
        p.jitter(r * 0.06, seed=seed * 31 + i)
        if snow:
            p.paint("snow", up=0.75)
        z += tier_h * 0.55
