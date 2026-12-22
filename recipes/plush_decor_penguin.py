"""Decorative penguin: a chubby upright dusk-blue body that sits on its wide
bottom, with rounded paddle wings and padded apricot feet grown out of it. The
cream heart of a face over a round tummy and the blush are painted; the small
beak is a soft bead. Static: no rig, no clips. Modelled in units of about its
height.
"""
from mathutils import Vector

from lowpoly import plush, pod, sewn, velvet

SHEET = "decor"


def build(lp, p, seed, height=1.4, coat="dusk", light="cream", beak="apricot"):
    plush.begin(p, "plush_decor")

    def form(q):
        f = sewn.blend(sewn.egg(q, (0, 0.01, 0.275), (0.42, 0.365, 0.325)), sewn.egg(q, (0, -0.01, 0.555), (0.33, 0.3, 0.265)), 0.2)
        f = sewn.blend(f, sewn.egg(q, (0.185 if q.x > 0 else -0.185, -0.15, 0.5), (0.155, 0.15, 0.12)), 0.07)  # cheeks
        return pod.rest(f, q.z, k=0.06)

    b = pod.Pod(form, centre=(0, 0, 0.4), pole=(0, 0, 1), sides=28, rings=(0, 13, 26, 39, 52, 64, 76, 88, 100, 112, 123, 133, 143, 155, 180))
    for s in (-1, 1):
        wing = pod.pad([(s * 0.36, 0, 0.465), (s * 0.452, -0.008, 0.425), (s * 0.498, -0.02, 0.35), (s * 0.518, -0.032, 0.275)],
                       [(0.1, 0.066), (0.122, 0.07), (0.122, 0.066), (0.088, 0.053)], rows=5, cap=0.85)
        b.grow("body", at=(s * 0.355, 0, 0.47), cells=(3, 3), side=(0, 1, 0), seat=(0.104, 0.072), collar=1.35, **wing)
        foot = pod.pad([(s * 0.15, -0.28, 0.072), (s * 0.157, -0.34, 0.066), (s * 0.165, -0.395, 0.058)],
                       [(0.09, 0.056), (0.112, 0.066), (0.116, 0.062)], rows=3, cap=0.62)
        b.grow("toes", at=(s * 0.15, -0.29, 0.07), cells=(3, 3), side=(1, 0, 0), seat=(0.092, 0.056), collar=1.2, **foot)
    tail = pod.pad([(0, 0.335, 0.13), (0, 0.38, 0.13), (0, 0.415, 0.143)], [(0.08, 0.058), (0.076, 0.054), (0.06, 0.042)], rows=2, cap=0.7, dome=(48,))
    b.grow("body", at=(0, 0.34, 0.13), cells=(2, 3), side=(1, 0, 0), seat=(0.085, 0.06), **tail)

    parts = b.sew(p)
    face = pod.Face(p, (0, 0, 0.57))
    for s in (-1, 1):
        face.eye(s * 0.135, 0.01, 0.028)
    face.button(0, -0.035, (0.05, 0.034, 0.052), beak, sides=10, light=(0.34, 0.42))

    np = velvet.np

    def front(q):  # a heart over the eyes that runs into a round tummy
        a = np.hypot(np.abs(q.x) - 0.122, q.z - 0.565) - 0.14
        b = 0.26 * (np.hypot(q.x / 0.27, (q.z - 0.27) / 0.28) - 1)
        h = np.maximum(0.16 - np.abs(a - b), 0) / 0.16
        return np.where(q.y < 0, h * h * 0.04 - np.minimum(a, b), -1.0)

    look = velvet.Look(p, parts)
    look.cloth("body", coat, low=0.3, span=0.42)
    look.cloth("body", light, where=front, low=0.37, span=0.4)
    look.cloth("toes", beak, low=0.33, span=0.4)
    look.glow((0, 0, 0.82), (0.3, 0.3, 0.2), 0.07).glow((0, -0.34, 0.33), (0.2, 0.16, 0.2), 0.06)
    for s in (-1, 1):
        look.blush((s * 0.2, -0.285, 0.5), 0.085, "#F2A79F", 0.62)
        look.glow((s * 0.165, -0.38, 0.13), (0.09, 0.09, 0.06), 0.09).glow((s * 0.47, -0.02, 0.42), (0.1, 0.12, 0.12), 0.07)
    p.scale(height, piece="all")
    plush.stand(p)
