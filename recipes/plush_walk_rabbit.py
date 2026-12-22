"""Walking rabbit: an oat bunny with an egg-shaped head, full low cheeks, long
ears (the left one flops), a pear-shaped body, long feet, a big cotton tail and
a lilac bow. One continuous skin like the teddy's (lowpoly/sewn.py), with its
own outline; only eyes, nose, mouth and bow are separate pieces.
"""
import math

from mathutils import Euler, Vector

from lowpoly import plush, rig, sewn

SHEET = "plush"
SKELETON = "biped"
JOINTS = {"Ear": (0.105, 0.02, 0.965), "Tail": (0, 0.17, 0.262)}
MUZZLE = plush.toward(0, -0.93, -0.33)
MIDDLE = (0, 0.008, 0.755)


def skull():
    def egg(d, q):  # narrow crown, weight low in the cheeks
        return (q.x * (1 - 0.1 * max(0.0, d.z) ** 1.2), q.y * (0.98 if d.y < 0 else 1.0), q.z * (0.92 if d.z < 0 else 1.0))

    return plush.former(MIDDLE, (0.242, 0.222, 0.243), MUZZLE, shape=egg, bumps=[
        (plush.toward(0.17, -0.92, -0.33), (13, 13), (0, -0.030, -0.002), 2.2), (plush.toward(-0.17, -0.92, -0.33), (13, 13), (0, -0.030, -0.002), 2.2),
        (plush.toward(0, -0.86, -0.12), (12, 12), (0, -0.014, 0), 2), (plush.toward(0, -0.78, -0.63), (26, 13), (0, -0.030, 0), 2),
        (plush.toward(0.86, -0.44, -0.44), (32, 28), 0.051, 2), (plush.toward(-0.86, -0.44, -0.44), (32, 28), 0.051, 2),
        (plush.toward(0, -0.7, 0.7), (40, 26), 0.012, 2)])


def lip(k):  # two soft pads under a small nose: wider than high
    return lambda a: k * (21 - 4.5 * abs(math.sin(math.radians(a))) ** 2)


RINGS = (0, lip(0.38), lip(0.75), lip(1.0), lip(1.3), 41, 56, 72, 88, 104, 120, 138, 158, 180)


def ear(net, s, hole, form):
    """A long soft leaf; the toy's left one folds outwards over its top half."""
    flop = s > 0

    def tip(t):  # both width and thickness round off towards the end
        return math.sqrt(max(0.03, 1 - (max(0.0, t - 0.55) / 0.455) ** 2))

    def width(t):
        return 0.083 * (0.68 + 0.32 * plush.smoothstep(0.0, 0.55, t)) * tip(t)

    def thick(t):
        return 0.056 * (1 - 0.12 * t) * tip(t) ** 0.8

    def inner(t):
        return 0.68 - 0.3 * plush.smoothstep(0.45, 0.15, t) - 0.42 * plush.smoothstep(0.52, 0.88, t)

    def bend(q):
        q = Vector((q.x, q.y + 0.35 * q.z**2, q.z))  # a slight backward sweep
        if not flop or q.z < 0.17:
            return q
        L, turn = 0.2, math.radians(102)
        a, R = (q.z - 0.17) / L * turn, L / turn
        return Vector((R * (1 - math.cos(a)) + q.x * math.cos(a), q.y - 0.02 * (q.z - 0.17) / L, 0.17 + R * math.sin(a) - q.x * math.sin(a)))

    turn = Euler([math.radians(a) for a in (-5, 11 if flop else 7, 6)], "XYZ").to_matrix()
    place = sewn.blade((0.088, 0.02, 0.93), turn, 0.37, width, thick, dish=0.45, bend=bend, inner=inner, fill=(0.4, 0.8), root=0.3)
    sewn.leaf(net, s, hole, form, place, (0.1, 0.3, 0.52, 0.7, 0.84, 0.935, 0.988), MIDDLE, lining=(2, 5))


def tail(net, hole):
    """A cotton ball, much rounder than the teddy's tuft."""
    sewn.brush(net, hole, [(0, 0.196, 0.272), (0, 0.226, 0.276), (0, 0.262, 0.28), (0, 0.29, 0.283), (0, 0.304, 0.285)],
               [0.066, 0.088, 0.084, 0.052], tip=0)


# half of the mouth: a small w under the nose
LIPS = [(0.043, 0.672), (0.037, 0.6625), (0.027, 0.6575), (0.015, 0.6585), (0.006, 0.664), (0.0, 0.6715)]


def face(p, dark, nose):
    c, n = plush.surface(p, 0, 0.715)
    plush.puff(p, c + Vector((0, 0.004, 0)), (0.030, 0.020, 0.021), sides=8, rings=(0, 50, 90, 180),
               shape=lambda d, q: (q.x * (1 + 0.4 * d.z), q.y, q.z), tilt=(-10, 0, 0))
    plush.felt(p, nose, low=0.1, span=0.45)
    p.bind("Head")
    plush.stitch(p, [(0, 0.699), (0, 0.668)], 0.0048, flat=0.6, blunt=True)
    p.bind("Head")
    plush.stitch(p, [(s * x, z) for s, row in ((-1, LIPS), (1, LIPS[-2::-1])) for x, z in row], 0.005, flat=0.6)
    p.bind("Head")
    for s in (-1, 1):
        plush.eye(p, s * 0.121, 0.757, 0.0255)
        p.bind("Head")


def bow(p, ramp):
    plush.hoop(p, (0, 0.0, 0.522), 0.143, 0.026, sides=13, tube=4, squash=(1, 0.93), tilt=(5, 0, 0))
    plush.felt(p, ramp, near=[((0, 0.02, 0.6), 0.2, 0.2)], low=0.22, span=0.5)
    p.bind("Body")
    knot = Vector((0, -0.166, 0.494))
    for s in (-1, 1):
        path = []
        for i in range(3):
            t = i / 2
            x, z = s * (0.012 + 0.036 * t), knot.z - 0.01 - 0.088 * t
            path.append(Vector((x, min(plush.surface(p, x, z)[0].y - 0.024, knot.y + 0.008), z)))
        rings = []
        for t, c in zip((0, 0.5, 1), path):
            w = 0.022 + 0.008 * t
            rings.append([tuple(c + Vector((w * a, -0.009 * b, 0.35 * s * w * a * t))) for a, b in ((-1, 0), (-0.5, 1), (0.5, 1), (1, 0), (0.5, -1), (-0.5, -1))])
        p.loft(rings, color="lavender")
        p.smooth()
        plush.felt(p, ramp, near=[(tuple(knot), 0.05, 0.2)], low=0.3, span=0.45)
        p.bind("Charm")
    plush.bow(p, knot, 0.235, ramp)
    p.bind("Body")


def build(lp, p, seed, height=2.6, fur="oat", light="cream", lining="rose", ribbon="lilac"):
    plush.begin(p, "plush_walk")
    net = sewn.biped(skull(), RINGS, ear, tail, patch=(0.122, 0.118, 0.318), long=1.24, ear_at=2,
                     build={"chest": 0.9, "hips": 1.0, "belly": 1.0, "arm": 0.92, "leg": 0.97, "foot": 1.07})
    part = sewn.sew(p, net)
    skin = list(p.last)
    soft = [((0, 0, 0.53), 0.2, 0.2), ((0, 0, 0.15), 0.12, 0.16)]
    plush.felt(p, fur, piece=skin, near=soft, low=0.25, span=0.45)
    plush.felt(p, light, piece=part["tummy"] + part["muzzle"] + part["tailtip"], low=0.35, span=0.46)
    plush.felt(p, lining, piece=part["earliningL"] + part["earliningR"], low=0.4, span=0.25)
    plush.felt(p, lining, piece=part["soleL"] + part["soleR"], low=0.5, span=0.2)
    face(p, "cocoa", lining)
    if ribbon:
        bow(p, ribbon)
    rig.done(p, height)
