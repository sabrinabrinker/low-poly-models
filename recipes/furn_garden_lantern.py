"""Garden lantern: a turned wooden post on a round foot, its arm bent like a shepherd's crook, and
on it a plump lantern: a painted bell roof with a scalloped edge, a painted tray and four bars
round a softly glowing glass. A tendril climbs the post.

PrimaryColor: post, foot, crook, knob. AccentColor: the lantern's painted metal. Lamp (the glass) and
Leaf are fixed. Light at the attachment `Light`. Footprint 2 x 2, 4.9 studs high.
"""
import math

from lowpoly import cozy


def build(lp, p, seed, primary="honey", accent="sage"):
    k = cozy.Kit(p, "lighting", primary, accent)
    px, lx = -0.42, 0.40  # the post, the lantern
    k.turned([(0.50, 0.0, 0.40), (0.55, 0.06, 0.80), (0.52, 0.17, 0.96), (0.36, 0.24, 0.66), (0.22, 0.33, 0.60), (0.19, 0.42, 0.88), (0.14, 0.52, 0.55), (0.165, 0.95, 0.90), (0.15, 2.3, 0.86),
              (0.13, 3.16, 0.60), (0.19, 3.24, 0.92), (0.19, 3.34, 0.88), (0.12, 3.42, 0.50)], (px, 0, 0), sides=12)
    # Crook: one bent timber from the post's top round to the hook.
    line = [(px, 0, 3.36), (px, 0, 3.90), (px + 0.10, 0, 4.36), (px + 0.42, 0, 4.70), (px + 0.78, 0, 4.62), (lx + 0.12, 0, 4.30), (lx + 0.02, 0, 4.10)]
    P = cozy.curve(line, 14)
    k.cord(P, [0.125, 0.125, 0.12, 0.12, 0.115, 0.115, 0.11, 0.11, 0.105, 0.10, 0.095, 0.09, 0.085, 0.07], sides=8, ref=(0, 1, 0), colour="primary")
    k.tone(lambda co, n: 0.80 + 0.14 * n.z, tile="wood")
    # Lantern, from its ring down.
    z = 3.62  # shoulder of the roof
    k.cord([(lx + 0.115 * math.cos(math.tau * i / 10), 0, z + 0.44 + 0.115 * math.sin(math.tau * i / 10)) for i in range(10)], 0.036, sides=5, closed=True, ref=(0, 1, 0))
    k.turned([(0.12, z + 0.20, 0.5), (0.13, z + 0.26, 0.9), (0.08, z + 0.33, 0.95), (0.0, z + 0.35, 0.9)], (lx, 0, 0), sides=10)
    n = 24
    rnd = lambda r, zz, wave=0.0: [(lx + r * math.cos(math.tau * i / n), r * math.sin(math.tau * i / n), zz - wave * (0.5 - 0.5 * math.cos(math.tau * i / 3))) for i in range(n)]
    roof = [rnd(0.10, z + 0.24), rnd(0.19, z + 0.17), rnd(0.31, z + 0.03), rnd(0.45, z - 0.10), rnd(0.56, z - 0.17), rnd(0.575, z - 0.245, 0.075), rnd(0.535, z - 0.24, 0.075), rnd(0.42, z - 0.15), rnd(0.20, z - 0.12)]
    k.skin(roof)
    k.tone(lambda co, nn: 0.70 + 0.24 * max(0.0, nn.z) + 0.10 * (co.z < z - 0.2) - 0.35 * (nn.z < -0.5))
    zb = 2.58
    k.spin([(0.20, zb - 0.10, 0.4), (0.38, zb - 0.07, 0.66), (0.47, zb + 0.0, 0.92), (0.47, zb + 0.07, 0.98), (0.38, zb + 0.10, 0.62), (0.0, zb + 0.09, 0.5)], (lx, 0, 0), sides=16)
    k.spin([(0.0, zb - 0.19, 0.8), (0.07, zb - 0.16, 0.9), (0.08, zb - 0.10, 0.7), (0.0, zb - 0.06, 0.4)], (lx, 0, 0), sides=8)
    with k.on("Lamp"):
        k.spin([(0.26, zb + 0.08, 0.84), (0.335, zb + 0.20, 0.96), (0.355, zb + 0.44, 1.0), (0.32, zb + 0.70, 0.96), (0.24, z - 0.13, 0.80)], (lx, 0, 0), sides=14)
    for i in range(4):
        a = math.radians(45 + 90 * i)
        c, s = math.cos(a), math.sin(a)
        k.cord([(lx + c * r, s * r, zz) for r, zz in ((0.37, zb + 0.06), (0.405, zb + 0.44), (0.37, z - 0.12))], 0.036, sides=5, shade=0.78)
    # A tendril round the post.
    with k.on("Leaf"):
        pts = []
        for i in range(17):
            t = i / 16
            a = -1.3 + t * 8.6
            pts.append((px + (0.33 - 0.15 * min(1, t * 5)) * math.cos(a), (0.33 - 0.15 * min(1, t * 5)) * math.sin(a), 0.21 + 2.15 * t))
        k.cord(pts, [0.036] * 14 + [0.03, 0.025, 0.012], sides=4, shade=0.48)
        for j in range(1, 17, 2):
            x, y, zz = pts[j]
            d = (x - px, y)
            r = math.hypot(*d)
            c, s = d[0] / r, d[1] / r
            q = 1 if j % 4 == 1 else -1
            k.leaf((x, y, zz), (c * 0.45 - s * q * 0.9, s * 0.45 + c * q * 0.9, 0.45), 0.42 - 0.007 * j, 0.80, up=(c, s, 0.3), droop=0.15, shade=0.70)

    k.attach("Light", (lx, 0, zb + 0.46))
    k.done((2, 2), [((px, 0, 0.13), (1.0, 1.0, 0.26)), ((px, 0, 2.3), (0.36, 0.36, 4.1)), ((lx, 0, 3.2), (0.95, 0.95, 1.5))])
