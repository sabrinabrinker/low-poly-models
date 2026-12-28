"""Decorative whale: a long, blunt-headed body lying on its tummy that slims into
a thick tail with two broad flukes, a wide closed mouth low on the head, eyes
at its corners, two padded side flippers and a small stuffed spout over the
blowhole. The grooved pale throat and the pattern are painted: bubbles for the
bubble whale, stars over a soft wave for the dreamy one, on the same mesh.
Static: no rig, no clips. Modelled in body lengths.
"""
import math

from mathutils import Vector

from lowpoly import plush, pod, sewn, velvet

SHEET = "decor"
RAMPS = {
    "lagoon": ["#6484AE", "#7FA2C8", "#9CBEDA", "#BBD6E8", "#DCEDF5"],
    "twilight": ["#67649E", "#7F7CB6", "#9A97CA", "#B8B5DC", "#D9D7EE"],
}


def build(lp, p, seed, length=1.45, skin="lagoon", light="cream", spout="snow", motif="bubbles"):
    """motif: "bubbles", "stars" or None. skin: a cloth of the sheet or one of RAMPS."""
    plush.begin(p, "plush_decor")
    for k, c in RAMPS.items():
        p.palette.painted.setdefault(k, {"colors": c})

    def form(q):
        f = sewn.blend(sewn.egg(q, (0, -0.02, 0.29), (0.385, 0.4, 0.315)), sewn.egg(q, (0, -0.25, 0.285), (0.355, 0.24, 0.275)), 0.12)  # back, blunt head
        f = sewn.blend(f, sewn.egg(q, (0, 0.33, 0.25), (0.22, 0.3, 0.19)), 0.2)
        return pod.rest(f, q.z, k=0.085)

    b = pod.Pod(form, centre=(0, 0, 0.28), pole=(0, -1, 0), rings=(0, 13, 26, 39, 51, 63, 75, 87, 99, 111, 123, 134, 144), sides=28)
    b.end("body", side=(1, 0, 0),
          path=[(0, 0.46, 0.255), (0, 0.55, 0.275), (0, 0.625, 0.33), (0, 0.675, 0.42), (0, 0.7, 0.5), (0, 0.715, 0.56), (0, 0.722, 0.585)],
          radii=[0.14, (0.13, 0.108), (0.1, 0.08), (0.13, 0.068), (0.255, 0.07), (0.305, 0.054), (0.265, 0.018)],
          bend=lambda t, x, y: 0.085 * math.sin(math.pi * min(1.0, abs(x) * 1.02)) ** 1.2 * plush.smoothstep(0.4, 0.85, t), tip=None)
    for s in (-1, 1):
        flipper = pod.pad([(s * 0.35, -0.06, 0.15), (s * 0.44, -0.04, 0.125), (s * 0.51, 0.02, 0.095), (s * 0.55, 0.1, 0.07)],
                          [(0.085, 0.06), (0.1, 0.064), (0.098, 0.058), (0.072, 0.046)], rows=4, cap=0.85, dome=(48,))
        b.grow("flipper", at=(s * 0.36, -0.05, 0.15), cells=(3, 3), side=(0.3 * s, 1, 0), seat=(0.088, 0.06), collar=1.25, **flipper)
    parts = b.sew(p)

    # Spout: one stuffed stem that parts into two drooping curls.
    root = Vector((0, -0.16, 0.57))
    for s in (-1, 1):
        path = [root + Vector((s * x, 0, z)) * 0.85 for x, z in ((0.0, 0.0), (0.012, 0.07), (0.04, 0.135), (0.095, 0.17), (0.15, 0.15), (0.17, 0.105))]
        size = [0.035, 0.033, 0.037, 0.044, 0.044, 0.032]
        rings = [[tuple(path[0])]]
        for i, c in enumerate(path):
            t = (path[min(i + 1, 5)] - path[max(i - 1, 0)]).normalized()
            v = t.cross(Vector((0, 1, 0)))
            rings.append([tuple(c + (Vector((0, 1, 0)) * math.cos(a) + v * math.sin(a)) * size[i]) for a in (math.tau * k / 8 for k in range(8))])
        rings.append([tuple(path[-1] + t * 0.022)])
        p.loft(rings, color="cottage_cream").smooth()
        parts.setdefault("spout", []).extend(p.last)

    face = pod.Face(p, (0, 0, 0.28))
    for s in (-1, 1):
        face.eye(s * 0.235, 0.012, 0.03)
    face.line([(-0.17, -0.036), (-0.12, -0.062), (-0.06, -0.077), (0, -0.081), (0.06, -0.077), (0.12, -0.062), (0.17, -0.036)], 0.0085, sides=4, steps=1)

    np = velvet.np

    def throat(q):  # from the mouth line down and back along the tummy
        return 0.2 + 1.25 * np.minimum(q.x**2, 0.2) - 0.2 * velvet.smooth(-0.35, 0.25, q.y) - q.z

    look = velvet.Look(p, parts)
    look.cloth(["body", "flipper"], skin, low=0.32, span=0.44)
    if motif == "stars":  # a soft wave along the flank
        look.cloth("body", skin, low=0.5, span=0.42, edge=0.012, where=lambda q: np.where(np.abs(q.y - 0.1) < 1, 0.262 + 0.022 * np.sin(q.y * 19) - q.z, -1.0))
    look.cloth("body", light, low=0.36, span=0.4, where=throat)
    look.cloth("body", light, low=0.2, span=0.36, edge=0.006, where=lambda q: np.minimum(np.minimum(throat(q) - 0.03, 0.05 - q.y), 0.0055 - np.abs((q.x / 0.075 + 0.5) % 1 - 0.5) * 0.075))
    look.cloth("spout", spout, low=0.4, span=0.42)
    if motif == "bubbles":
        for x, y, z, r in ((0.3, 0.02, 0.44, 0.052), (0.37, 0.13, 0.33, 0.034), (0.2, 0.16, 0.52, 0.036), (0.28, 0.27, 0.36, 0.026), (0.35, -0.13, 0.4, 0.024),
                           (-0.27, -0.03, 0.47, 0.042), (-0.36, 0.08, 0.36, 0.05), (-0.22, 0.2, 0.47, 0.03), (-0.27, 0.29, 0.34, 0.036), (-0.13, 0.07, 0.58, 0.026), (0.04, 0.2, 0.55, 0.045), (-0.02, 0.36, 0.44, 0.03)):
            flat = look._patch((x, y, z))
            def ball(q, flat=flat, r=r):
                u, v, off = flat(q)
                return np.where(off < 0.06, r - np.hypot(u, v), -1.0)
            def shine(q, flat=flat, r=r):
                u, v, off = flat(q)
                return np.where(off < 0.06, 0.24 * r - np.hypot(u + 0.36 * r, v - 0.36 * r), -1.0)
            look.cloth("body", skin, ball, low=0.72, span=0.3)
            look.cloth("body", skin, lambda q, f=ball, r=r: f(q) - 0.24 * r, low=0.5, span=0.36, edge=0.007)
            look.cloth("body", "milk", shine, low=0.5, span=0.4)
    elif motif == "stars":
        for i, (x, y, z, r) in enumerate(((0.28, 0.02, 0.46, 0.05), (0.33, 0.17, 0.37, 0.032), (0.17, 0.17, 0.53, 0.032), (0.35, -0.13, 0.4, 0.028), (-0.25, -0.02, 0.49, 0.036), (-0.33, 0.1, 0.4, 0.048),
                                          (-0.2, 0.24, 0.46, 0.03), (-0.27, 0.33, 0.34, 0.03), (0.02, 0.18, 0.56, 0.046), (0.03, 0.38, 0.43, 0.032), (-0.12, 0.02, 0.6, 0.026), (0.16, -0.24, 0.52, 0.026))):
            flat = look._patch((x, y, z), turn=0.25 * (-1) ** i)
            def star(q, flat=flat, r=r):
                u, v, off = flat(q)
                a = np.abs((np.arctan2(u, v) + math.pi / 5) % (math.tau / 5) - math.pi / 5)
                return np.where(off < 0.06, r * (0.95 - 0.62 * np.sin(np.minimum(a * 1.5, math.pi / 2)) ** 0.8 * 0.72) - np.hypot(u, v), -1.0)
            look.cloth("body", "butter", star, low=0.42, span=0.42)
    look.glow((0, -0.14, 0.6), (0.3, 0.3, 0.15), 0.07).glow((0, 0.68, 0.52), 0.2, 0.05)
    for s in (-1, 1):
        look.blush((s * 0.315, -0.3, 0.245), 0.085, "#F0A3B4", 0.66)
        look.glow((s * 0.5, 0.0, 0.14), 0.09, 0.06)
    p.scale(length, piece="all")
    plush.stand(p)
