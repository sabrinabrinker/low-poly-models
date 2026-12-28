"""Decorative sheep: a round, woolly loaf resting on its tummy. The wool is one
skin gathered into soft, offset puffs; a smooth little face looks out from under
a woolly crown, with ears that hang out to the sides and four stubby feet. The
face, inner ears and blush are painted. Static: no rig, no clips. Modelled in
units of about its length.
"""
import math

from mathutils import Vector

from lowpoly import plush, pod, sewn, velvet

SHEET = "decor"
CENTRE = Vector((0, 0.0, 0.33))
POLE = Vector((0, -1, 0.02)).normalized()
ACROSS = POLE.cross(Vector((1, 0, 0)))
LOBES = 8  # four of the 32 columns each
ROWS = (45, 84, 123, 161)  # degrees from the face where a row of puffs starts; behind the last sits the tail
MARKS = ((41, 0), (103, 22.5), (103, -22.5), (103, 67.5), (103, -67.5), (142, 0), (142, 45), (142, -45), (142, 90), (142, -90), (66, 90), (66, -90))  # puffs that carry a print: (degrees from the face, from the top)
LIFT, TAIL = 0.07, 0.065


def wool_at(d):
    """How full the wool is in direction d = (degrees from the pole, angle from the top), 0 to 1."""
    th, a = d
    if th < ROWS[0]:
        return 0.0
    k = max(i for i, r in enumerate(ROWS) if th >= r)
    if k == len(ROWS) - 1:
        return math.sin(min(1.0, (th - ROWS[k]) / 11) * math.pi / 2) ** 0.8
    t = (th - ROWS[k]) / (ROWS[k + 1] - ROWS[k])
    lobe = abs(math.sin(LOBES * a / 2 + math.pi / 2 * (k + 1)))  # a puff sits on the middle of the crown
    return math.sin(math.pi * t) ** 1.2 * (0.25 + 0.75 * lobe ** 1.2)


def polar(q):
    d = q - CENTRE
    return math.degrees(d.angle(POLE, 0.0)), math.atan2(d.x, d.dot(ACROSS) or 1e-9)


def build(lp, p, seed, length=1.55, wool="snow", skin="cream", lining="rose", ribbon=None, bow=None, berries=False, sprigs=None):
    """ribbon: a cloth for a band laid in the groove behind the head; bow: one for a bow on the
    crown; berries: strawberries on the puffs; sprigs: a cloth for sprigs of lavender on them."""
    plush.begin(p, "plush_decor")
    head = Vector((0, -0.31, 0.37))

    def form(q):
        fleece = sewn.blend(sewn.egg(q, (0, 0.08, 0.29), (0.335, 0.365, 0.295)), sewn.egg(q, (0, -0.19, 0.5), (0.2, 0.17, 0.125)), 0.12)
        way = polar(q)
        fleece -= wool_at(way) * (TAIL if way[0] >= ROWS[-1] else LIFT)
        face = sewn.blend(sewn.egg(q, head, (0.205, 0.19, 0.2)), sewn.egg(q, head + Vector((0, -0.13, -0.075)), (0.125, 0.1, 0.09)), 0.09)
        return pod.rest(sewn.blend(fleece, face, 0.03), q.z, k=0.06)

    rings = [0, 11, 21, 30, 38]
    for lo, hi in zip(ROWS, ROWS[1:]):
        rings += [lo, lo + 0.22 * (hi - lo), lo + 0.5 * (hi - lo), lo + 0.78 * (hi - lo)]
    rings += [ROWS[-1], 167, 173, 180]
    b = pod.Pod(form, centre=CENTRE, pole=POLE, sides=32, rings=rings)
    for s in (-1, 1):
        ear = pod.pad([(s * 0.185, -0.27, 0.44), (s * 0.27, -0.28, 0.435), (s * 0.345, -0.29, 0.39)], [(0.05, 0.036), (0.075, 0.04), (0.055, 0.034)], rows=3, cap=0.95, dome=(48,))
        b.grow("ear", at=(s * 0.185, -0.27, 0.44), cells=(2, 2), side=(0, -0.45, 1), seat=(0.055, 0.04), collar=1.2, **ear)
        for x, y, dx, dy in ((0.13, -0.24, 0.015, -0.09), (0.25, 0.2, 0.075, -0.03)):
            d, root = Vector((s * dx, dy, -0.012)), Vector((s * x, y, 0.075))
            foot = pod.pad([root, root + d * 0.6, root + d], [(0.062, 0.054), (0.07, 0.058), (0.066, 0.054)], rows=2, cap=0.65, dome=(45,))
            b.grow("feet", at=root, cells=(2, 2), side=(-dy, dx * s, 0), seat=(0.064, 0.054), collar=1.2, **foot)

    parts = b.sew(p)
    face = pod.Face(p, head)
    for s in (-1, 1):
        face.eye(s * 0.112, 0.015, 0.028)
    face.button(0, -0.045, (0.026, 0.017, 0.018), lining, sides=8, light=(0.2, 0.4))
    face.line([(s * 0.02 * (1 - math.cos(k * math.pi / 4)), -0.079 - 0.016 * math.sin(k * math.pi / 4)) for s, k in ((-1, 4), (-1, 3), (-1, 2), (-1, 1), (1, 0), (1, 1), (1, 2), (1, 3), (1, 4))], 0.0062, lift=0.4, sides=4, steps=1)

    np = velvet.np
    look = velvet.Look(p, parts)
    look.cloth("body", wool, low=0.24, span=0.46)

    def hollow(q):  # a soft shade between the puffs
        d = q.p - np.array(CENTRE)
        th = np.degrees(np.arccos(np.clip(d @ np.array(POLE) / np.linalg.norm(d, axis=1), -1, 1)))
        a = np.arctan2(d[:, 0], d @ np.array(ACROSS))
        return 0.36 - np.array([wool_at(w) for w in zip(th, a)])

    look.cloth("body", wool, hollow, low=0.12, span=0.44, edge=0.4)

    def bare(q):  # the smooth face, under a wavy fringe of wool
        d = q.p - np.array(CENTRE)
        th = np.degrees(np.arccos(np.clip(d @ np.array(POLE) / np.linalg.norm(d, axis=1), -1, 1)))
        fringe = 0.475 + 0.016 * np.abs(np.sin(q.x * 34 + math.pi / 2)) - q.z
        return np.minimum((43 - th) * 0.006, fringe)

    look.cloth("body", skin, low=0.3, span=0.42, where=bare)

    def on_puff(th, a):  # a point on the wool, as degrees from the face and from the top
        a = math.radians(a)
        return CENTRE + 0.42 * (math.cos(math.radians(th)) * POLE + math.sin(math.radians(th)) * (math.cos(a) * ACROSS + math.sin(a) * Vector((1, 0, 0))))

    if ribbon:
        def band(q):
            d = q.p - np.array(CENTRE)
            r = np.linalg.norm(d, axis=1)
            return 0.026 - np.abs(np.degrees(np.arccos(np.clip(d @ np.array(POLE) / r, -1, 1))) - ROWS[1]) * math.pi / 180 * r
        look.cloth("body", ribbon, band, low=0.3, span=0.45)
    if bow:
        look.bow("body", on_puff(41, 0), 0.125, bow)
    for i, (th, a) in enumerate(MARKS):
        if berries:
            look.berry("body", on_puff(th, a), 0.056, turn=(0.0, 0.25, -0.3, 0.15)[i % 4])
        if sprigs:
            look.sprig("body", on_puff(th, a), 0.098 if i else 0.09, sprigs, turn=(0.25, -0.3, 0.35, -0.2)[i % 4])
    look.cloth(["ear", "feet"], skin, low=0.24, span=0.42)
    for s in (-1, 1):
        look.cloth("ear", lining, low=0.42, span=0.32, where=lambda q, s=s: np.where((q.y < -0.29), 0.03 * (1 - np.hypot((q.x - s * 0.3) / 0.075, (q.z - 0.415) / 0.042)), -1.0))
        look.blush((s * 0.155, -0.44, 0.33), 0.075, "#F0A3A0", 0.6)
    look.glow((0, -0.2, 0.66), (0.2, 0.2, 0.1), 0.05)
    p.scale(length, piece="all")
    plush.stand(p)
