"""Decorative hedgehog: a low half-oval back whose coat lies in soft, scalloped
rows like padded quills (no spikes), a pale face with a rounded, tapering
snout peeping out from under its edge, small round ears and stubby paws. Paler
quill tips, the pale face and blush are painted. Static: no rig, no clips.
Modelled in units of about its length.
"""
import math

from mathutils import Vector

from lowpoly import plush, pod, sewn, velvet

SHEET = "decor"
CENTRE = Vector((0, -0.05, 0.27))
POLE = Vector((0, -1, 0.1)).normalized()
ACROSS = POLE.cross(Vector((1, 0, 0)))
SCALLOPS = 7  # four of the 28 columns each
TIERS = (58, 86, 115, 144)  # degrees from the face where a row of quills starts
WAVE, LIFT = 8.0, 0.055


def polar(q):
    """(degrees from the pole, angle round it from the top) of a point."""
    d = q - CENTRE
    return math.degrees(d.angle(POLE, 0.0)), math.atan2(d.x, d.dot(ACROSS) or 1e-9)


def edge(k, a):
    """Where row k starts at angle a: round lobes pointing backwards, every other
    row offset by half a lobe, like overlapping scales."""
    return TIERS[k] + (WAVE * (2 * abs(math.sin(SCALLOPS * a / 2 + math.pi / 2 * k)) - 1) if k else 0.0)


def build(lp, p, seed, length=1.6, coat="plum", light="cream", paws="rose", flowers=None):
    """flowers: petal cloths; every other scale of the coat gets a printed flower."""
    plush.begin(p, "plush_decor")

    def quills(q):
        th, a = polar(q)
        k = max((i for i in range(len(TIERS)) if th >= edge(i, a) - 1e-3), default=None)
        if k is None:
            return 0.0
        if k == 0:
            t = min(1.0, (th - TIERS[0]) / 4)
            return LIFT * (0.7 * t + 0.3 * min(1.0, (th - TIERS[0]) / (edge(1, a) - TIERS[0])))
        end = edge(k + 1, a) if k + 1 < len(TIERS) else 185
        t = (th - edge(k, a)) / (end - edge(k, a))
        return LIFT * (1 - 0.1 * k) * (0.8 * math.sin(math.pi * t) if k + 1 == len(TIERS) else t ** 0.7)

    def form(q):
        coatf = sewn.egg(q, (0, 0.045, 0.225), (0.365, 0.415, 0.34)) - quills(q)
        face = sewn.blend(sewn.egg(q, (0, -0.24, 0.2), (0.24, 0.2, 0.19)), sewn.egg(q, (0, -0.42, 0.185), (0.105, 0.125, 0.09)), 0.13)
        return pod.rest(sewn.blend(coatf, face, 0.02), q.z, k=0.06)

    rings = [0, 12, 24, 36, 47, TIERS[0] - 2, TIERS[0] + 4]
    for k in range(1, len(TIERS)):
        f = lambda off, k=k, d=0.0: edge(k, math.radians(off)) + d
        rings += [lambda off, k=k: (edge(k - 1, math.radians(off)) + edge(k, math.radians(off))) / 2, lambda off, f=f: f(off, d=-2.6), lambda off, f=f: f(off, d=2.6)]
    rings += [158, 169, 180]
    b = pod.Pod(form, centre=CENTRE, pole=POLE, sides=28, rings=rings)
    for s in (-1, 1):
        paw = pod.pad([(s * 0.15, -0.27, 0.06), (s * 0.17, -0.34, 0.054), (s * 0.18, -0.375, 0.05)], [(0.06, 0.046), (0.07, 0.05), (0.068, 0.046)], rows=2, cap=0.7, dome=(42,))
        b.grow("toes", at=(s * 0.15, -0.29, 0.065), cells=(2, 2), side=(1, 0, 0), seat=(0.06, 0.046), collar=1.2, **paw)

        tip = pod.pad([(s * 0.185, -0.2, 0.43), (s * 0.198, -0.225, 0.465), (s * 0.206, -0.235, 0.488)], [(0.05, 0.036), (0.056, 0.038), (0.05, 0.034)], rows=2, cap=0.9, dome=(45,))
        b.grow("ear", at=(s * 0.185, -0.2, 0.43), cells=(2, 2), side=(1, 0, -0.4 * s), seat=(0.052, 0.038), collar=1.2, **tip)

    parts = b.sew(p)
    face = pod.Face(p, (0, 0, 0.24))
    for s in (-1, 1):
        face.eye(s * 0.1, 0.06, 0.027)
    face.button(0, -0.05, (0.036, 0.03, 0.034), "ink", sides=10, light=(0.1, 0.35))

    np = velvet.np

    def angles(q):
        d = q.p - np.array(CENTRE)
        r = np.linalg.norm(d, axis=1)
        return np.degrees(np.arccos(np.clip(d @ np.array(POLE) / r, -1, 1))), np.arctan2(d[:, 0], d @ np.array(ACROSS))

    look = velvet.Look(p, parts)
    look.cloth("body", coat, low=0.26, span=0.44)
    for k in range(1, len(TIERS)):  # each row is paler towards its scalloped edge
        def tips(q, k=k):
            th, a = angles(q)
            end = TIERS[k] + WAVE * (2 * np.abs(np.sin(SCALLOPS * a / 2 + math.pi / 2 * k)) - 1)
            return np.minimum(0.08 - 0.012 * (end - th), 0.04 * (end - th) - 0.05)
        look.cloth("body", coat, tips, low=0.42, span=0.42, edge=0.05)
    if flowers:
        n = 0
        for k in range(1, len(TIERS)):
            for j in range(SCALLOPS):
                a = (math.pi * (1 - k) + math.tau * j) / SCALLOPS
                a = math.remainder(a, math.tau)
                if abs(a) > 2.2 or (j + k) % 3 == 0:
                    continue
                th = math.radians(TIERS[k] - 5)
                d = POLE * math.cos(th) + (Vector((1, 0, 0)) * math.sin(a) + ACROSS * math.cos(a)) * math.sin(th)
                cloth = flowers[(j // 2 + j + k) % len(flowers)]
                look.flower("body", CENTRE + d * 0.4, 0.066 - 0.007 * (n % 3), cloth, "butter" if cloth != "butter" else "apricot", turn=n * 0.8)
                n += 1
        look.flower("body", CENTRE - POLE * 0.45 + Vector((0, 0, 0.05)), 0.06, flowers[0], "butter")
    look.cloth("body", light, low=0.38, span=0.4, where=lambda q: (TIERS[0] - angles(q)[0]) * 0.006)
    look.cloth("ear", light, low=0.26, span=0.4)
    look.cloth("toes", paws, low=0.36, span=0.4)
    for s in (-1, 1):
        look.blush((s * 0.17, -0.36, 0.2), 0.075, "#F0A3A0", 0.6)
        look.blush((s * 0.2, -0.27, 0.485), (0.035, 0.05, 0.04), "#E2A0A6", 0.8)
    look.glow((0, 0.0, 0.62), (0.3, 0.3, 0.15), 0.06)
    p.scale(length, piece="all")
    plush.stand(p)
