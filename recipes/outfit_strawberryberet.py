"""Strawberry Beret: a plump felt beret like a ripe strawberry, with sewn seeds, a
sage leaf crown and a short stalk. It leans to one side; both ears come out of
bound openings."""

import math

import numpy as np

BERRY = ["#A9404F", "#C95565", "#DF6F7B", "#EE969C", "#F9C6C6"]
WINE = ["#8E3140", "#AB4351", "#C45763", "#D97F86", "#ECB1B2"]
LEAF = ["#54785C", "#6C9273", "#86AC8C", "#A8C7AC", "#CDE0CF"]
AT, LEAN = (0.0, -0.018, 0.948), (12, -6, 0)


def build(O, V):
    o = O.Outfit("StrawberryBeret")
    to = O.frame(AT, LEAN)
    holes = O.ear_holes(o, 0.009, 0.05)
    sk = o.parts["skull"]

    def puff(P):  # a cushion gathered into its band, drawn a little to a point at the front
        q = to(P)
        a = np.arctan2(q[:, 0], -q[:, 1])
        r = np.hypot(q[:, 0] / 1.12, q[:, 1])
        R = 0.224 + 0.012 * np.cos(a) + 0.004 * np.cos(9 * a) * V.smooth(0.03, -0.02, q[:, 2])
        z = q[:, 2] - 0.036
        t = np.where(z > 0, 0.088, 0.05)
        s = np.sqrt((r / R) ** 2.3 + (np.abs(z) / t) ** 2.0)
        d = (s - 1) * 0.062
        crown = 0.014 * np.exp(-((r / 0.045) ** 2)) * (z > 0)  # dimple under the leaves
        return d + crown * 0.5

    def rim(P):
        q = to(P)
        return V._round(np.hypot(q[:, 0] / 1.04, q[:, 1] / 0.97) - 0.166, 0 * q[:, 0], q[:, 2] + 0.018, 0.026, 1.0, 0.021)
    form = V.join(0.006, puff, rim)

    def beret(P):
        h = holes(P)
        d = form(P) - 0.004 * V.smooth(-0.022, -0.010, h)  # a bound edge round each ear
        return V.smax(d, h, 0.014)
    o.wear("beret", beret, lambda c: felt(V, c, to, holes, form), tris=880, rigid="Head", step=0.0062)

    # leaf crown on top, laid on the felt, with curled tips, and a short stalk
    mid = np.array([0.0, -0.028])

    def crown(P):
        q = to(P)
        x, y = q[:, 0] - mid[0], q[:, 1] - mid[1]
        r, a = np.hypot(x, y), np.arctan2(x, -y)
        k = np.abs(((a / math.tau * 5) % 1.0) - 0.5) * 2  # 1 on a leaf's middle
        out = 0.034 + 0.060 * k ** 0.75
        up = 0.007 + 0.010 * V.smooth(0.04, 0.085, r) + 0.004 * k
        d = np.abs(form(P) - up) - 0.0075
        return V.smax(V.smax(d, (r - out) * 0.75, 0.006), 0.05 - q[:, 2], 0.0)
    top = o_top(V, form, to, mid)
    R = V.spin(LEAN)
    w = lambda p: np.array(AT) + R @ np.array(p)
    stalk = V.tube([w((0, mid[1], top - 0.01)), w((0.004, mid[1], top + 0.022)), w((0.016, mid[1] - 0.004, top + 0.046))], [0.014, 0.0115, 0.0145], 4)
    o.wear("leaves", V.join(0.012, crown, stalk), lambda c: leaves(V, c, to, mid, top), tris=360, rigid="Head", step=0.0045)
    o.build()
    return o


def o_top(V, form, to, mid):
    """Height of the felt under the leaves, in the beret's own frame."""
    R = V.spin(LEAN)
    z = np.linspace(0.2, 0.0, 400)
    P = np.array(AT) + (R @ np.column_stack([0 * z + mid[0], 0 * z + mid[1], z]).T).T
    return float(z[np.argmax(form(P.astype(np.float32)) < 0)])


def felt(V, c, to, holes, form):
    c.felt(BERRY, low=0.26, span=0.5)
    q = to(c.P)
    # cream seed stitches in rings, each a small drop pointing outwards
    for i, (r, n) in enumerate(((0.108, 9), (0.152, 12), (0.196, 15))):
        for j in range(n):
            a = math.tau * (j + 0.5 * (i % 2)) / n
            x, y = r * math.sin(a), -r * math.cos(a)
            dx, dy = q[:, 0] - x, q[:, 1] - y
            out, side = dx * math.sin(a) - dy * math.cos(a), dx * math.cos(a) + dy * math.sin(a)
            near = (q[:, 2] > 0.012) if i < 2 else (q[:, 2] > 0.03)
            d = np.sqrt((out / 0.0135) ** 2 + (side / (0.0068 - 0.0022 * np.clip(out / 0.0135, -1, 1))) ** 2)
            c.mix("#B04455", 0.55 * V.smooth(1.5, 1.05, d) * near)
            c.felt(["#E2C795", "#F2DDB4", "#FBEFD3", "#FFF7E6", "#FFFCF4"], V.smooth(1.08, 0.92, d) * near, low=0.4)
    rr = np.hypot(q[:, 0], q[:, 1])
    c.felt(WINE, V.smooth(0.001, -0.001, q[:, 2] - 0.001) * (rr > 0.12) * (rr < 0.2), low=0.3)
    c.felt(WINE, V.smooth(-0.014, -0.0125, holes(c.P)), low=0.3)


def leaves(V, c, to, mid, top):
    c.felt(LEAF, low=0.3, span=0.5)
    q = to(c.P)
    x, y = q[:, 0] - mid[0], q[:, 1] - mid[1]
    r, a = np.hypot(x, y), np.arctan2(x, -y)
    vein = np.abs(((a / math.tau * 5) % 1.0) - 0.5 - 0.5 * np.sign(((a / math.tau * 5) % 1.0) - 0.5)) * math.tau / 5 * r
    c.felt(LEAF, V.smooth(0.0032, 0.0018, vein) * (r > 0.025) * (q[:, 2] < top + 0.02), low=0.1)
    c.felt(["#6E8A58", "#89A46F", "#A5BD89", "#C1D3AB", "#DDE8CE"], V.smooth(top + 0.008, top + 0.014, q[:, 2]) * (r < 0.03), low=0.35)
