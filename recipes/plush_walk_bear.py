"""Walking teddy, the approved reference for every walking plush: a honey-shop
bear with low heavy cheeks, a shallow muzzle that grows out of them, dished
ears, a stuffed body and a knitted scarf whose ends swing. Head, ears, trunk,
arms, legs and tail are one continuous skin (lowpoly/sewn.py); only the button
eyes, felt nose, smile and scarf are separate pieces. No eyebrows, stitches,
seam lines or belly mark.

Modelled in units of its standing height, then scaled to `height` studs.
"""
import math

from mathutils import Euler, Vector

from lowpoly import plush, rig, sewn

SHEET = "plush"
SKELETON = "biped"
JOINTS = {}  # the shared biped's own defaults were measured on this toy
MUZZLE = plush.toward(0, -0.93, -0.3)


def skull():
    def crown(d, q):  # narrower on top, so the cheeks carry the width
        return (q.x * (1 - 0.13 * max(0.0, d.z) ** 1.3), q.y * (0.97 if d.y < 0 else 1.0), q.z * (0.94 if d.z < 0 else 1.0))

    return plush.former((0, 0.012, 0.75), (0.279, 0.236, 0.238), MUZZLE, shape=crown, bumps=[
        (MUZZLE, (25, 17), (0, -0.066, -0.003), 2.6),
        (plush.toward(0.86, -0.36, -0.42), (34, 30), 0.034, 2), (plush.toward(-0.86, -0.36, -0.42), (34, 30), 0.034, 2),
        (plush.toward(0, -0.78, -0.63), (24, 13), (0, -0.034, 0.002), 2),
        (plush.toward(0, -0.8, 0.6), (46, 26), 0.02, 2),
        (plush.toward(0.44, -0.88, 0.04), 13, -0.010, 2), (plush.toward(-0.44, -0.88, 0.04), 13, -0.010, 2)])


def lip(k):  # the sewn muzzle: a wide soft oval, a little flatter on top
    return lambda a: k * (24 - 3.2 * abs(math.sin(math.radians(a))) ** 2)


RINGS = (0, lip(0.38), lip(0.75), lip(1.0), lip(1.22), 41, 56, 72, 88, 104, 120, 138, 158, 180)


LINING = (0.006, 0.066)  # how far above the head it starts, half its width


def ear(net, s, hole, form):
    """A thick soft rim round a dish, grown out of the head: rows of eight from
    the hole up to the tip. Each column starts where it leaves the head, so the
    rows fan out and none is buried."""
    S = "L" if s > 0 else "R"
    c, spin = Vector((0.207, 0.02, 0.928)), Euler([math.radians(a) for a in (-6, 27, 14)], "XYZ").to_matrix()

    def rim(i, h):
        k = math.sqrt(max(0.0, 1 - (h / 0.096) ** 2))
        w, d = 0.098 * k * (1 + 0.1 * h / 0.094), 0.05 * k**0.6
        dish = -d * (0.42 + 0.5 * plush.smoothstep(0.04, 0.085, h))
        x, y = [(0.7 * w, -0.74 * d), (0, dish), (-0.7 * w, -0.74 * d), (-w, 0.05 * d), (-0.66 * w, 0.8 * d), (0, d), (0.66 * w, 0.8 * d), (w, 0.05 * d)][i]
        return c + spin @ Vector((x, y, h))

    start = []
    for i in range(8):
        h = -0.085
        while h < 0.05:
            q = rim(i, h)
            hit = form.find_nearest(q)[0]
            if (q - hit).dot(hit - Vector((0, 0.012, 0.75))) > 0:
                break
            h += 0.002
        start.append(h)
        q = form.find_nearest(rim(i, h) + (rim(i, h) - c) * 0.14)[0]
        net.at[hole[i]] = Vector((q.x * s, q.y, q.z))
        net.w[hole[i]] = {"Head": 1.0}

    # The lining is an oval on the front of the dish, clear of the head below
    # and of the rim above; its verts sit on that oval, not on the ear's rows.
    low, high, wide = max(start[:3]) + LINING[0], 0.071, LINING[1]
    mid, tall = (low + high) / 2, (high - low) / 2

    def front(x, h):
        a, b, c1 = rim(0, h), rim(1, h), rim(2, h)
        k = max(0.0, 0.7 * 0.098 * math.sqrt(max(0.0, 1 - (h / 0.096) ** 2)))
        t = x / k if k > 1e-6 else 0.0
        side = a if t > 0 else c1
        return b.lerp(side, min(1.0, abs(t))) if abs(t) <= 1 else side

    last = hole
    for j, t in enumerate((0.12, 0.36, 0.6, 0.82, 1.0), 1):
        row = []
        for i in range(8):
            q = rim(i, start[i] + (0.085 - start[i]) * t)
            if i < 3:
                a = math.radians(((-90, -26, -4, 16, 33) if i == 1 else (-52, -22, 6, 34, 63))[j - 1])
                q = front((1 - i) * wide * math.cos(a), mid + tall * math.sin(a))
            row.append(net.add((q.x * s, q.y, q.z), {f"Ear.{S}": 1.0} if j > 1 else {"Head": 0.5, f"Ear.{S}": 0.5}, stiff=j > 2))
        net.bridge("ear" + S, last, row, parts=lambda i, j=j: ("earlining" if j > 1 and i in (0, 1) else "ear") + S)
        last = row
    a = last
    net.face("earlining" + S, a[0], a[1], a[2])
    net.face("ear" + S, a[0], a[2], a[3], a[7])
    net.face("ear" + S, a[7], a[3], a[4], a[6])
    net.face("ear" + S, a[4], a[5], a[6])


def tail(net, hole):
    """A round tuft that swells out of the seat."""
    last = hole
    for y, r, w in ((0.186, 0.05, 0.5), (0.21, 0.056, 1.0), (0.234, 0.038, 1.0)):
        row = []
        for x, z in ((1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1), (1, 0)):
            n = math.hypot(x, z)
            row.append(net.add((r * x / n, y, 0.27 + r * z / n), {"Tail": w, "Body": 1 - w}))
        net.bridge("tail", last, row)
        last = row
    net.fan("tail", last, net.add((0, 0.246, 0.274), {"Tail": 1.0}))


# half of the smile, from its corner to the middle
LIPS = [(0.052, 0.681), (0.045, 0.6705), (0.034, 0.6635), (0.021, 0.6615), (0.009, 0.6645), (0.0, 0.6715)]


def face(p, dark):
    c, n = plush.surface(p, 0, 0.722)  # felt nose: a soft rounded triangle, wide at the top
    plush.puff(p, c + Vector((0, 0.004, 0)), (0.047, 0.026, 0.032), sides=9, rings=(0, 50, 90, 180),
               shape=lambda d, q: (q.x * (1 + 0.32 * d.z), q.y, q.z), tilt=(-10, 0, 0))
    plush.felt(p, dark, low=0.12, span=0.5)
    p.bind("Head")
    plush.stitch(p, [(0, 0.697), (0, 0.668)], 0.0052, flat=0.6, blunt=True)
    p.bind("Head")
    plush.stitch(p, [(s * x, z) for s, row in ((-1, LIPS), (1, LIPS[-2::-1])) for x, z in row], 0.0054, flat=0.6)
    p.bind("Head")
    for s in (-1, 1):
        plush.eye(p, s * 0.128, 0.752, 0.0265)
        p.bind("Head")


def scarf(p, ramp):
    plush.hoop(p, (0, 0.0, 0.522), 0.145, 0.036, sides=13, tube=5, squash=(1, 0.93), tilt=(5, 0, 0))
    plush.felt(p, ramp, near=[((0, 0.02, 0.6), 0.2, 0.2)], low=0.22, span=0.5)
    p.bind("Body")
    knot = Vector((0.078, -0.158, 0.499))
    for reach, lean, wide in ((0.165, 0.03, 0.036), (0.118, -0.034, 0.033)):
        path = []
        for i in range(4):  # hang down over the tummy, just clear of it
            t = i / 3
            x, z = knot.x + lean * t, knot.z - 0.012 - reach * t
            path.append(Vector((x, min(plush.surface(p, x, z)[0].y - 0.016, knot.y + 0.012 - 0.01 * t), z)))
        across = Vector((1, 0.35, 0)).normalized()
        rings = []
        for t, c in zip((0, 1 / 3, 2 / 3, 1), path):
            w = wide * (0.72 + 0.34 * t)
            rings.append([tuple(c + across * w * a + Vector((0, -1, 0)) * 0.0105 * b) for a, b in ((-1, 0), (-0.55, 1), (0.55, 1), (1, 0), (0.55, -1), (-0.55, -1))])
        p.loft(rings, color="sage")
        p.smooth()
        plush.felt(p, ramp, near=[(tuple(knot), 0.07, 0.2)], low=0.3, span=0.45)
        p.bind("Charm")
    plush.puff(p, knot, (0.044, 0.034, 0.038), sides=10, rings=(0, 45, 90, 135, 180), tilt=(0, 14, 0))
    plush.felt(p, ramp, low=0.3, span=0.5)
    p.bind("Body")


def build(lp, p, seed, height=2.6, fur="cinnamon", light="cream", pads="cocoa", knit="sage"):
    plush.begin(p, "plush_walk")
    net = sewn.biped(skull(), RINGS, ear, tail)
    part = sewn.sew(p, net)
    skin = list(p.last)
    # One light over the whole skin; it only deepens gently under the chin and
    # between the legs, so nothing looks like a separate part.
    soft = [((0, 0, 0.53), 0.2, 0.2), ((0, 0, 0.15), 0.12, 0.16)]
    plush.felt(p, fur, piece=skin, near=soft, low=0.25, span=0.45)
    plush.felt(p, light, piece=part["tummy"] + part["muzzle"], low=0.35, span=0.46)
    plush.felt(p, light, piece=part["earliningL"] + part["earliningR"], low=0.4, span=0.2)
    plush.felt(p, pads, piece=part["soleL"] + part["soleR"], low=0.5, span=0.2)
    face(p, pads)
    if knit:
        scarf(p, knit)
    rig.done(p, height)
