"""Walking fox: rust with an ivory lower face that runs from the snout into the
cheeks, a soft wedge of a head, tall triangular ears with round tips, a slim
body whose paws are dyed dark softly into the limbs, a full round tail and a
periwinkle neckerchief. One continuous skin like the teddy's (lowpoly/sewn.py),
with its own outline; only eyes, nose, mouth and neckerchief are separate.
"""
import math

from mathutils import Euler, Vector

from lowpoly import plush, rig, sewn

SHEET = "plush"
SKELETON = "biped"
JOINTS = {"Ear": (0.165, 0.01, 0.93), "Tail": (0, 0.165, 0.262)}
MUZZLE = plush.toward(0, -0.94, -0.28)
MIDDLE = (0, 0.012, 0.747)


def skull():
    def wedge(d, q):  # broad between the cheeks, flatter on top than the teddy
        return (q.x * (1 - 0.06 * max(0.0, d.z)), q.y * (0.95 if d.y < 0 else 0.98), q.z * (0.95 if d.z < 0 else 0.97))

    return plush.former(MIDDLE, (0.262, 0.23, 0.238), MUZZLE, shape=wedge, bumps=[
        (plush.toward(0, -0.95, -0.32), (36, 24), (0, -0.046, 0.0), 2), (plush.toward(0, -0.955, -0.26), (18, 13), (0, -0.036, 0.0), 2),
        (plush.toward(0.9, -0.3, -0.3), (28, 27), (0.034, -0.01, -0.012), 2), (plush.toward(-0.9, -0.3, -0.3), (28, 27), (-0.034, -0.01, -0.012), 2),
        (plush.toward(0, -0.78, -0.63), (24, 13), (0, -0.022, 0.002), 2),
        (plush.toward(0.42, -0.9, 0.04), 14, -0.012, 2), (plush.toward(-0.42, -0.9, 0.04), 14, -0.012, 2)])


def mask(a):
    """The ivory face panel's edge, in degrees from the snout: a narrow blaze
    between the eyes, out over the cheeks below them, up to the chin."""
    up = math.sin(math.radians(a))
    side = math.cos(math.radians(a)) ** 2
    return 21 + 33 * side ** (1.05 if up > 0 else 1.3) * plush.smoothstep(0.74, -0.12, up) + 6.5 * plush.smoothstep(0.0, -1.0, up)


def share(k):
    return lambda a: k * mask(a)


def beyond(k, back):  # rows between the mask and an even ring further back
    return lambda a: mask(a) + (back - mask(a)) * k


def hem(a):  # the row round the mask; under the chin it stops short of the neck
    up = math.sin(math.radians(a))
    return mask(a) + (72 - mask(a)) * 0.24 * (1 - 0.7 * plush.smoothstep(-0.5, -0.95, up))


RINGS = (0, share(0.34), share(0.7), mask, hem, beyond(0.55, 72), beyond(0.8, 74), 76, 90, 104, 120, 138, 158, 180)


def ear(net, s, hole, form):
    """A tall soft triangle, hollow in front, with a round dark tip."""
    def soft(t):  # a round end, not a point
        return math.sqrt(max(0.03, 1 - (max(0.0, t - 0.6) / 0.405) ** 2))

    def width(t):
        return 0.096 * (1 - 0.6 * plush.smoothstep(0.15, 1.12, t)) * soft(t)

    def thick(t):
        return 0.053 * (1 - 0.4 * t) * soft(t)

    turn = Euler([math.radians(a) for a in (-4, 15, 12)], "XYZ").to_matrix()
    place = sewn.blade((0.167, 0.015, 0.875), turn, 0.256, width, thick, dish=0.3, fill=(0.55, 0.85), root=0.3, inner=lambda t: 0.7 - 0.25 * plush.smoothstep(0.35, 0.72, t) - 0.18 * plush.smoothstep(0.42, 0.2, t))
    sewn.leaf(net, s, hole, form, place, (0.1, 0.27, 0.47, 0.65, 0.81, 0.92, 0.985), MIDDLE, lining=(2, 4))


def tail(net, hole):
    """The fox's own cue: a full brush that sweeps back and up
    with a slight curl to its left, round and ivory at the end. A stronger curl
    fills the gap at the neck and spoils the outline from the front."""
    sewn.brush(net, hole, [(0, 0.196, 0.26), (0.003, 0.246, 0.247), (0.012, 0.31, 0.252), (0.028, 0.37, 0.29), (0.046, 0.408, 0.35), (0.058, 0.422, 0.42), (0.058, 0.424, 0.488), (0.052, 0.434, 0.54), (0.047, 0.443, 0.572), (0.045, 0.447, 0.584)],
               [0.058, 0.084, 0.112, 0.13, 0.134, 0.124, 0.1, 0.068, 0.03], tip=5, wide=2)


# half of the smile, from its corner to the middle
LIPS = [(0.041, 0.675), (0.034, 0.6655), (0.024, 0.6605), (0.013, 0.6615), (0.005, 0.6655), (0.0, 0.671)]


def face(p, dark):
    c, n = plush.surface(p, 0, 0.716)
    plush.puff(p, c + Vector((0, 0.002, 0)), (0.037, 0.026, 0.027), sides=9, rings=(0, 50, 90, 180),
               shape=lambda d, q: (q.x * (1 + 0.28 * d.z), q.y, q.z), tilt=(-10, 0, 0))
    plush.felt(p, dark, low=0.12, span=0.5)
    p.bind("Head")
    plush.stitch(p, [(0, 0.696), (0, 0.667)], 0.0048, flat=0.6, blunt=True)
    p.bind("Head")
    plush.stitch(p, [(s * x, z) for s, row in ((-1, LIPS), (1, LIPS[-2::-1])) for x, z in row], 0.005, flat=0.6)
    p.bind("Head")
    for s in (-1, 1):
        plush.eye(p, s * 0.124, 0.764, 0.0255)
        p.bind("Head")


def neckerchief(p, ramp):
    """A rolled band with a soft triangle in front that swings from the neck."""
    plush.hoop(p, (0, 0.0, 0.522), 0.143, 0.03, sides=12, tube=4, squash=(1, 0.93), tilt=(5, 0, 0))
    plush.felt(p, ramp, near=[((0, 0.02, 0.6), 0.2, 0.2)], low=0.22, span=0.5)
    p.bind("Body")
    rings = []
    for z, w in ((0.505, 0.096), (0.468, 0.078), (0.433, 0.052), (0.4, 0.018)):
        row = []
        for k in range(5):
            u = k / 2 - 1
            x = w * u
            # The top edge starts inside the band; the rest hangs just off the chest.
            y = -0.133 * math.sqrt(1 - (x / 0.143) ** 2) - 0.018 if z > 0.5 else plush.surface(p, x, z)[0].y - 0.024
            row.append((Vector((x, y, z)), 0.012 - 0.008 * u * u))
        rings.append([tuple(q - Vector((0, puff, 0))) for q, puff in row] + [tuple(q + Vector((0, 0.005, 0))) for q, _ in reversed(row)])
    p.loft(rings, color="lavender")
    p.smooth()
    plush.felt(p, ramp, near=[((0, -0.14, 0.53), 0.09, 0.15)], low=0.3, span=0.45)
    p.bind("Charm")


def hind(c):
    """How far the dark of the hind paw has spread up the leg at c, 0 to 1."""
    front = max(0.0, min(1.0, -c.y / 0.1))
    return 1 - plush.smoothstep(0.035, 0.158 + 0.016 * front, c.z)


def fore(c):
    """The same along the forearm, from above the wrist to the paw."""
    q = Vector((abs(c.x), c.y, c.z)) - Vector((0.291, -0.012, 0.348))
    return plush.smoothstep(-0.07, 0.05, q.dot(Vector((0.62, -0.18, -0.76))))


def build(lp, p, seed, height=2.6, fur="rust", light="cream", dark="cocoa", dye="rust_to_cocoa", ribbon="periwinkle"):
    plush.begin(p, "plush_walk")
    net = sewn.biped(skull(), RINGS, ear, tail, patch=(0.108, 0.13, 0.33), long=1.05, ear_at=1, 
                     build={"chest": 0.92, "hips": 0.88, "belly": 0.92, "arm": 0.9, "leg": 0.93})
    part = sewn.sew(p, net)
    skin = list(p.last)
    soft = [((0, 0, 0.53), 0.2, 0.2), ((0, 0, 0.15), 0.12, 0.16)]
    plush.felt(p, fur, piece=skin, near=soft, low=0.25, span=0.45)
    plush.felt(p, light, piece=part["tummy"] + part["muzzle"] + part["tailtip"], low=0.35, span=0.46)
    plush.felt(p, light, piece=part["earliningL"] + part["earliningR"], low=0.4, span=0.2)
    # The dark paws and ear tips are dyed into the fur, so no edge reads as a
    # glove or a boot: higher on the front of the leg, as on a fox.
    for names, spread in ((("leg", "foot"), hind), (("arm",), fore)):
        limbs = [f for k in names for S in "LR" for f in part[k + S]]
        plush.felt(p, dye, piece=limbs, near=soft, low=0.25, span=0.45, across=spread)
    plush.felt(p, dye, piece=part["earL"] + part["earR"], low=0.25, span=0.45, across=lambda c: plush.smoothstep(1.052, 1.11, c.z))
    plush.felt(p, dark, piece=part["soleL"] + part["soleR"], low=0.3, span=0.4)
    face(p, dark)
    if ribbon:
        neckerchief(p, ribbon)
    rig.done(p, height)
