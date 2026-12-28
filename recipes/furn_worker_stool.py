"""Worker's stool: a small cottage footstool to stand on. Four plump turned legs, splayed a little,
with rounded toes and a rung between each two; a soft-edged wooden seat, and on it a thick gingham
cushion, fuller at the edge than at the top, with piping round its seam. Its middle is level, so
feet stand on it and neither sink in nor float.

PrimaryColor: the wood. AccentColor: cushion and piping; the cream in the checks is fixed.
1.3 high (Config/Workers: stool), footprint 2 x 2. It never collides: the worker stands still.
"""
import math

from lowpoly import cozy

TOP = 1.30


def build(lp, p, seed, primary="honey", accent="sage"):
    k = cozy.Kit(p, "small", primary, accent)
    # Legs: leaning outwards, their toes level on the floor.
    lean, foot, head = math.radians(9), 0.73, 0.60
    prof = [(0.105, -0.02, 0.45), (0.155, 0.05, 0.78), (0.165, 0.15, 0.94), (0.115, 0.29, 0.70), (0.135, 0.50, 0.92), (0.165, 0.68, 0.96), (0.15, 0.80, 0.55)]
    at = lambda a, z: ((foot - (foot - head) * z / 0.8) * math.cos(a), (foot - (foot - head) * z / 0.8) * math.sin(a), z)
    corners = [math.radians(45 + 90 * i) for i in range(4)]
    for a in corners:
        k.turned(prof, (0, 0, 0), sides=8)
        p.rotate((0, -math.degrees(lean), 0)).rotate((0, 0, math.degrees(a))).move(at(a, 0))
        for v in {v for f in p.last for v in f.verts}:
            v.co.z = max(0.0, v.co.z)
    # Rungs, a pair low and a pair a little higher.
    for i in range(4):
        z = 0.34 if i % 2 else 0.44
        a, b = at(corners[i], z), at(corners[(i + 1) % 4], z)
        with k.on("Primary"):
            k.cord([a, [(q + r) / 2 for q, r in zip(a, b)], b], [0.058, 0.074, 0.058], sides=6, shade=lambda co, n: 0.74 + 0.16 * n.z)
    # Seat board, then the cushion.
    n, e = 24, 2.8
    ring = lambda r, z: [(x, y, z) for x, y in cozy.rounded(r, r, n, e)]
    k.skin([ring(0.74, 0.735), ring(0.84, 0.775), ring(0.86, 0.835), ring(0.80, 0.885)], colour="primary")
    k.tone(lambda co, nn: 0.40 if nn.z < -0.6 else 0.90, tile="wood")
    seam, R = 1.035, 0.90
    k.stuffed([ring(0.76, 0.872), ring(0.865, 0.92), ring(R, seam), ring(0.915, 1.13), ring(0.88, 1.235), ring(0.77, TOP - 0.002), [(0, 0, TOP)]], tile="gingham", span=2.4)
    k.cord(ring(R + 0.012, seam), 0.046, sides=5, closed=True, shade=lambda co, nn: 0.78 + 0.14 * nn.z, ref=(0, 0, 1))
    k.attach("Stand", (0, 0, TOP))
    k.done((2, 2), [((0, 0, TOP / 2), (1.8, 1.8, TOP))])
