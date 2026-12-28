"""Little Banana Hat: a half-peeled banana worn as a cap. The cream fruit with its cocoa
tip stands upright in front of the ears, four soft peel flaps fold down round the head
with their tips turned out, and the ears come out between the flaps."""

import math

import numpy as np

PEEL = ["#C08E2C", "#DDAE41", "#F2CD63", "#F9DF90", "#FEF0C2"]
FLESH = ["#D3BC8C", "#E9D8AE", "#F8ECCB", "#FDF6E2", "#FFFDF3"]
COCOA = ["#4A3328", "#5F4335", "#775746", "#93725F", "#B09482"]
MID, TOP = (0.0, 0.008, 0.755), (0.0, -0.045)
WAYS = (38, -38, 146, -146)  # degrees from the front


def build(O, V):
    o = O.Outfit("BananaHat")
    sk = o.parts["skull"]

    def polar(P):  # angle from the crown (tilted a little forward), and the way round
        q = P - np.array(MID)
        t = math.radians(7)
        y, z = q[:, 1] * math.cos(t) + q[:, 2] * math.sin(t), q[:, 2] * math.cos(t) - q[:, 1] * math.sin(t)
        r = np.sqrt((q * q).sum(1)) + 1e-9
        return np.degrees(np.arccos(np.clip(z / r, -1, 1))), np.arctan2(q[:, 0], -y)

    def flap(P, i):
        """> 0 beside flap i; its half width narrows to a round tip."""
        th, a = polar(P)
        d = np.abs((np.degrees(a) - WAYS[i] + 180) % 360 - 180)
        end = 71 if i < 2 else 80
        t = np.clip((th - 12) / (end - 12), 0, 1)
        half = 0.112 * (1 - 0.32 * t) * np.sqrt(np.clip(1 - t ** 5, 0.0, 1)) + 0.002
        across = np.radians(d) * 0.245 * np.sin(np.radians(np.maximum(th, 6)))
        return np.where(d < 90, np.maximum(across - half, (th - end) * 0.0043), 0.2), t

    def lift(P):  # how far the peel stands off the head: it turns out at the tips
        th, _ = polar(P)
        return 0.014 + 0.034 * V.smooth(48, 80, th) ** 1.5
    holes = O.ear_holes(o, 0.010, 0.05)

    def peel(P):
        away = np.minimum.reduce([flap(P, i)[0] for i in range(4)])
        th, _ = polar(P)
        away = np.minimum(away, (th - 24) * 0.0043)  # the cap in the middle
        shell = np.abs(sk(P) - lift(P)) - 0.0135
        return V.smax(V.smax(shell, away, 0.012), holes(P), 0.010)
    o.wear("peel", peel, lambda c: skin(V, c, polar, lift, sk, flap), tris=900, rigid="Head", step=0.0055)

    path = [(0.0, TOP[1], 0.955), (0.0, TOP[1] - 0.004, 1.03), (0.003, TOP[1] - 0.010, 1.09), (0.010, TOP[1] - 0.020, 1.135), (0.017, TOP[1] - 0.029, 1.160)]
    body = V.tube(path, [0.060, 0.056, 0.047, 0.031, 0.016], 5)

    def fruit(P):  # five soft sides
        a = np.arctan2(P[:, 0], -(P[:, 1] - TOP[1]))
        return V.smax(body(P) + 0.0035 * np.cos(5 * a), holes(P) - 0.004, 0.008)
    o.wear("fruit", fruit, lambda c: flesh(V, c), tris=320, rigid="Head", step=0.0052)
    o.build()
    return o


def skin(V, c, polar, lift, sk, flap):
    c.felt(PEEL, low=0.3, span=0.48)
    th, a = polar(c.P)
    out = sk(c.P) - lift(c.P)  # < 0 on the side that faces the head
    c.felt(FLESH, V.smooth(-0.001, -0.004, out), low=0.35)
    for i in range(4):
        d, t = flap(c.P, i)
        on = V.smooth(0.004, -0.002, d)
        w = np.abs((np.degrees(a) - WAYS[i] + 180) % 360 - 180)
        c.felt(PEEL, on * V.smooth(0.0052, 0.0030, np.radians(w) * 0.245 * np.sin(np.radians(th))) * (th > 26) * (out > 0) * V.smooth(1.0, 0.8, t), low=0.13)  # the ridge of the peel
        c.felt(COCOA, on * V.smooth(0.925, 0.955, t), low=0.3)
    for x, z, r in ((0.088, 0.925, 0.006), (0.120, 0.885, 0.0045), (-0.105, 0.90, 0.0055), (-0.075, 0.938, 0.004)):  # ripe freckles
        s = c.stamp((x, z), 1.0, form=c.form)
        c.mix("#A9762F", 0.75 * s.near * V.smooth(0.0015, -0.0015, s.disc(0, 0, r, r * 1.3)))


def flesh(V, c):
    c.felt(FLESH, low=0.36, span=0.5)
    a = np.arctan2(c.x, -(c.y - TOP[1]))
    c.tone(-0.05 * V.smooth(0.8, 1.0, np.cos(5 * a)) * (c.z < 1.12))
    c.felt(COCOA, V.smooth(1.141, 1.146, c.z + 0.004 * np.cos(5 * a)), low=0.3)
