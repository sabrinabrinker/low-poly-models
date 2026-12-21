"""Round tree: tapered trunk under a cluster of soft, faceted canopy blobs.

The rounded "blob" tree of stylised packs (references/STYLE.md, Nature):
chunky toy proportions, a few big shapes rather than many small leaves,
lighter blobs on top so the gradient palette reads as sunlight.
"""
import math
import random


def build(lp, p, seed, height=10.0, blobs=3, lean=6.0, color="leaf"):
    rng = random.Random(seed)
    trunk_h = height * 0.42
    r = height * 0.07
    p.cylinder(r=r, r_top=r * 0.65, h=trunk_h, sides=6, color="bark", rot=(rng.uniform(-lean, lean), 0, 0))
    p.jitter(r * 0.08, seed=seed, vertical=False)
    canopy_r = height * 0.3
    center_z = trunk_h + canopy_r * 0.55
    shades = [f"{color}_dark", color, f"{color}_light"]
    # One big blob, then smaller ones around and above it.
    p.sphere(r=canopy_r, detail=1, at=(0, 0, center_z), scale=(1, 1, 0.82), color=color)
    p.jitter(canopy_r * 0.07, seed=seed * 7 + 1)
    for i in range(blobs - 1):
        a = rng.uniform(0, math.tau)
        d = canopy_r * rng.uniform(0.45, 0.65)
        br = canopy_r * rng.uniform(0.55, 0.7)
        z = center_z + canopy_r * rng.uniform(0.1, 0.45)
        shade = shades[2] if z > center_z + canopy_r * 0.25 else shades[1 + (i % 2)]
        p.sphere(r=br, detail=1, at=(math.cos(a) * d, math.sin(a) * d, z), scale=(1, 1, 0.85), color=shade)
        p.jitter(br * 0.08, seed=seed * 7 + 2 + i)
