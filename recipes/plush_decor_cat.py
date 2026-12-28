"""Decorative sleeping cat: a rounded butter-coloured back with a haunch, a clearly
separate head with soft cheeks and ears, and a thick tail that grows out of the
rump and curls along the front to under the chin. The curved tabby bands, the
dipped tail tip, cream muzzle and blush are painted. Static: no rig, no clips.
Modelled in body lengths.
"""
import math

from mathutils import Vector

from lowpoly import plush, pod, sewn, velvet

SHEET = "decor"
RING = [(0.4, 0.15), (0.462, 0.09), (0.492, 0.0), (0.478, -0.1), (0.425, -0.195), (0.34, -0.27), (0.225, -0.345), (0.1, -0.402), (-0.03, -0.435), (-0.15, -0.445), (-0.235, -0.43)]


def build(lp, p, seed, length=1.5, fur="butter", mark="caramel", light="cream", lining="rose", lash="cocoa"):
    plush.begin(p, "plush_decor")
    head = Vector((-0.19, -0.18, 0.285))

    def form(q):
        f = sewn.blend(sewn.egg(q, (0.09, 0.08, 0.2), (0.37, 0.33, 0.27)), sewn.egg(q, (0.255, -0.13, 0.145), (0.2, 0.195, 0.165)), 0.07)  # back, haunch
        f = sewn.blend(f, sewn.egg(q, (0.08, -0.2, 0.08), (0.2, 0.17, 0.1)), 0.05)  # tucked paws, so nothing shows through the curl
        skull = sewn.blend(sewn.egg(q, head, (0.265, 0.225, 0.22)), sewn.egg(q, head + Vector((0.15 if q.x > head.x else -0.15, -0.09, -0.07)), (0.128, 0.122, 0.108)), 0.08)
        f = sewn.blend(f, skull, 0.055)
        return pod.rest(f, q.z, k=0.06)

    b = pod.Pod(form, centre=(-0.05, -0.04, 0.2), pole=(-0.5, -0.85, 0.12), sides=28, left=(0.85, -0.5, 0),
                rings=(0, 12, 24, 36, 47, 58, 68, 78, 88, 99, 110, 122, 134, 147, 162, 180))
    ears = []
    for s in (-1, 1):
        root = head + Vector((s * 0.145, 0.0, 0.178))
        up = Vector((s * 0.3, 0.02, 0.95)).normalized()
        ears.append((root, up))
        ear = pod.pad([root, root + up * 0.05, root + up * 0.096], [(0.092, 0.052), (0.078, 0.046), (0.05, 0.035)], rows=3, cap=0.85, dome=(32, 62))
        b.grow("ear", at=root, cells=(3, 3), side=(1, 0.15 * s, 0), seat=(0.09, 0.052), collar=1.25, **ear)
    tail = pod.pad([(x, y, 0.09) for x, y in RING], [0.09, 0.09, 0.092, 0.094, 0.095, 0.094, 0.091, 0.089, 0.09, 0.09, 0.082], rows=11, cap=0.95, dome=(30, 54, 74))
    b.grow("tail", at=(0.41, 0.15, 0.1), cells=(3, 3), side=(0, 0, 1), seat=(0.09, 0.09), collar=1.25, **tail)

    parts = b.sew(p)
    face = pod.Face(p, head)
    for s in (-1, 1):
        face.line([(s * 0.118 + 0.045 * u, 0.012 - 0.022 * (1 - u * u)) for u in (-1, -0.5, 0, 0.5, 1)], 0.0085, lash, lift=0.5, sides=4, steps=2)
    face.button(0, -0.034, (0.024, 0.017, 0.02), lining, sides=8, light=(0.2, 0.4))
    face.line([(s * 0.018 * (1 - math.cos(k * math.pi / 4)), -0.062 - 0.016 * math.sin(k * math.pi / 4)) for s, k in ((-1, 4), (-1, 3), (-1, 2), (-1, 1), (1, 0), (1, 1), (1, 2), (1, 3), (1, 4))], 0.006, lift=0.4, sides=4, steps=1)

    np = velvet.np

    def inner(q):  # a soft, round-cornered triangle on the front of either ear
        best = np.full(len(q.p), -1.0)
        for root, up in ears:
            d = q.p - np.array(root)
            t = d @ np.array(up)
            x = np.abs(d[:, 0] - up.x * t)
            w = 0.05 * np.sqrt(np.clip(1 - (np.clip(t - 0.03, -0.034, 1) / np.where(t > 0.03, 0.075, 0.034)) ** 2, 0, 1))
            best = np.maximum(best, np.where((q.y < root.y - 0.006) & (np.abs(t - 0.035) < 0.08), w - x, -1.0))
        return best

    skin = lambda d: b_skin(form, Vector((-0.05, -0.04, 0.2)), d)
    look = velvet.Look(p, parts)
    look.cloth(["body", "ear", "tail"], fur, low=0.27, span=0.42)
    # Tabby bands drawn over the back as leaning, bowed strokes of unequal length.
    for x, bow, a, z, w in ((0.0, 0.07, -0.3, 1.0, 0.022), (0.1, 0.115, -0.85, 1.25, 0.028), (0.215, 0.13, -1.15, 1.2, 0.026), (0.33, 0.1, 0.35, 1.25, 0.018)):
        pts = []
        for i in range(7):
            t = a + (z - a) * i / 6
            pts.append(skin(Vector((x + 0.05 + bow * math.cos(1.5 * t) + 0.045 * math.sin(1.3 * t), 0.36 * math.sin(t) + 0.12, 0.42 * math.cos(t) + 0.02)) - Vector((-0.05, -0.04, 0.0))))
        look.stripe("body", mark, pts, w)
    # Three small strokes on the brow, fanning out like a drop each.
    for dx, lean, long in ((-0.062, -0.022, 0.055), (0.0, 0.0, 0.075), (0.062, 0.022, 0.055)):
        pts = [skin(head + Vector((dx + lean * k, -0.16 + 0.06 * k, 0.13 + long * k)) - Vector((-0.05, -0.04, 0.2))) for k in (0, 0.33, 0.66, 1)]
        look.stripe("body", mark, pts, 0.0145)
    look.cloth("tail", mark, low=0.3, span=0.42, where=lambda q: np.where(q.y < -0.3, -0.075 + 0.014 * np.sin(q.z * 40) - q.x, -1.0))
    for i in (4, 6):  # two soft bands on the tail
        (x0, y0), (x1, y1) = RING[i], RING[i + 1]
        n = Vector((x1 - x0, y1 - y0)).normalized()
        look.cloth("tail", mark, where=lambda q, x=(x0 + x1) / 2, y=(y0 + y1) / 2, n=n: np.where(np.hypot(q.x - x, q.y - y) < 0.14, 0.021 * smooth_top(q.z) - np.abs((q.x - x) * n.x + (q.y - y) * n.y + 0.03 * (q.z - 0.1) / 0.1), -1.0))
    look.cloth("ear", lining, where=inner, low=0.42, span=0.32)
    m = head + Vector((0, -0.2, -0.055))
    look.cloth("body", light, low=0.38, span=0.4, where=lambda q: np.where(q.y < head.y - 0.1, 0.07 * (1 - np.hypot((q.x - m.x) / 0.09, (q.z - m.z) / 0.056)), -1.0))
    look.glow(head + Vector((0, -0.05, 0.22)), (0.2, 0.2, 0.13), 0.08).glow((0.12, 0.1, 0.47), (0.25, 0.25, 0.16), 0.07).glow((0.28, -0.3, 0.17), (0.25, 0.14, 0.07), 0.06)
    for s in (-1, 1):
        look.blush((head.x + s * 0.19, -0.385, head.z - 0.055), 0.08, "#EE9A88", 0.6)
    p.scale(length, piece="all")
    plush.stand(p)


def smooth_top(z):
    return velvet.smooth(0.02, 0.1, z)


def b_skin(form, c, d):
    """Point of the form's surface from c along d."""
    d, hi = d.normalized(), 1.2
    while hi > 0.1 and form(c + d * hi) > 0:
        hi -= 0.03
    lo, hi = hi, hi + 0.03
    for _ in range(12):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if form(c + d * mid) < 0 else (lo, mid)
    return c + d * lo
