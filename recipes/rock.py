"""Rock: squashed, jittered icosphere sitting on the ground."""
import random


def build(lp, p, seed, size=4.0, detail=1, color="stone", moss=False):
    rng = random.Random(seed)
    sx, sy, sz = rng.uniform(0.9, 1.2), rng.uniform(0.7, 1.0), rng.uniform(0.5, 0.75)
    p.sphere(r=size / 2, detail=detail, scale=(sx, sy, sz), rot=(0, 0, rng.uniform(0, 360)), color=color)
    p.jitter(size * 0.07, seed=seed)
    p.paint(color + "_dark" if color + "_dark" in p.palette.index else color, down=0.3)
    if moss:
        p.paint("leaf", up=0.8)
