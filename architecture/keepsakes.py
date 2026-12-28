"""Small things to hold, give and collect: the present, the reading book, the Worker Reroll Token.

    k.piece("Box") -> object, report          PIECES lists the names, TINT the colours
    k.paper_picture("strawberry") -> path     one picture per wrapping; the mesh stays the same

Present: Box, Lid, four straps of ribbon, Bow and Tag share one origin, the middle of the box's floor, so they fit
together where they are and each can move alone. Only the channel Paper takes a wrapping's picture;
everything else is the neutral furniture sheet with a tint. Front to -Y, studs, Z up.
"""
import math
import os

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

from lowpoly import architecture as arch
from lowpoly import nature

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOLDER = os.path.join(ROOT, "games", "cozy_bakery", "wrapping")
TINT = {"Paper": "#FFFFFF", "Inside": "#FCF5E6", "Ribbon": "#E8A5AE", "Card": "#FFF4DF", "Heart": "#D9828E", "String": "#C9A06B",
        "Cover": "#E8A5AE", "Pages": "#FFF8EA", "Mark": "#EABF72", "Mint": "#A9D9BF", "Frame": "#FFF4DF", "Reel": "#D9A76C", "Thread": "#E8929F", "Star": "#EABF72"}
# wrapping -> ribbon colour
WRAPS = {"cream": "#E8A5AE", "strawberry": "#FCF5E6", "sage_gingham": "#FCF5E6", "butter_dots": "#E8A5AE", "lavender_stars": "#F3D27E", "peach_floral": "#91B79B", "kraft": "#FFF1D8"}
BOOKS = {"strawberry": "#E8A5AE", "sage": "#91B79B", "periwinkle": "#9AA8DC"}
W, HIGH, LID, SKIRT, WALL = 1.90, 1.22, 2.04, 0.42, 0.07  # box, its height, lid, the lid's edge
TOP = HIGH + 0.09
SPAN = 2.30  # studs one picture covers
SIDES = {"Front": -90, "Back": 90, "PlusX": 180, "MinusX": 0}  # the ribbon's four straps, named after Roblox's axes, which turn x round
STRAPS = tuple("Ribbon" + s for s in SIDES)
PIECES = ("Box", "Lid", *STRAPS, "Bow", "Tag", "Book", "Token")


def ring(a, z, r=0.10, k=3):
    """A square of half size a with rounded corners, at height z."""
    out = []
    for cx, cy, g in ((a - r, a - r, 0), (r - a, a - r, 90), (r - a, r - a, 180), (a - r, r - a, 270)):
        out += [(cx + r * math.cos(math.radians(g + 90 * i / k)), cy + r * math.sin(math.radians(g + 90 * i / k)), z) for i in range(k + 1)]
    return out


def tray(b, rings, floor):
    """An open box: outside skin in Paper, rim and inside plain. rings: outside then inside."""
    for ch, part in (("Paper", rings[0]), ("Inside", rings[1])):
        b.use(ch)
        V, F, n = [q for r in part for q in r], [], len(part[0])
        for j in range(len(part) - 1):
            F += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
        F.append(tuple(range((len(part) - 1) * n, len(part) * n)))
        s = 1 if ch == "Paper" else -1

        def out(m, s=s):  # walls look away from the middle, the floor (or top) away from it too; the inside the other way
            return Vector((0, 0, m.z - floor)) * s if abs(m.x) + abs(m.y) < 0.01 else Vector((m.x, m.y, 0)) * s
        b.raw(V, F, [0.86] * len(V), out=out, smooth=True)


def box(b):
    a, i = W / 2, W / 2 - WALL
    tray(b, ([ring(a, HIGH), ring(a, 0.05), ring(a - 0.05, 0.0)], [ring(i, HIGH), ring(i, 0.09)]), HIGH / 2)
    rim(b, a, i, HIGH, 1)


def rim(b, a, i, z, way):
    o, q = ring(a, z), ring(i, z)
    n = len(o)
    b.use("Inside").raw(o + q, [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)], [0.95] * (2 * n), out=(0, 0, way))


def lid(b):
    a, i, low = LID / 2, LID / 2 - 0.05, TOP - SKIRT
    tray(b, ([ring(a, low), ring(a, TOP - 0.05), ring(a - 0.05, TOP)], [ring(i, low), ring(i, TOP - 0.08)]), HIGH / 2)
    rim(b, a, i, low, -1)


def band(b, path, across, wide, thick=0.022, closed=False, tone=None):
    """A flat strip of cloth along a path of (point, outward direction); wide is a number or fn(t)."""
    s, n = Vector(across), len(path)
    rows = []
    for k, (c, o) in enumerate(path):
        c, o, w = Vector(c), Vector(o).normalized(), (wide(k / (n - 1)) if callable(wide) else wide) / 2
        rows.append([c - s * w, c + s * w, c + s * w + o * thick, c - s * w + o * thick])
    V, F = [q for r in rows for q in r], []
    for k in range(n if closed else n - 1):
        x, y = 4 * k, 4 * ((k + 1) % n)
        F += [(x + e, x + (e + 1) % 4, y + (e + 1) % 4, y + e) for e in range(4)]
    if not closed:
        F += [(0, 1, 2, 3), tuple(4 * (n - 1) + e for e in range(4))]
    p = b.p
    V = [p.bm.verts.new(q) for q in V]
    made = [p.bm.faces.new([V[i] for i in f]) for f in F]
    bmesh.ops.recalc_face_normals(p.bm, faces=made)
    p.bm.normal_update()
    p._piece(V, "")
    p.last = made
    p.smooth()
    b.tone(tone or (lambda co, nn: 0.80 + 0.12 * nn.z))


def strap(b, side):
    """One of the four ribbons, for the side front: from under the knot over the lid's edge and down to the
    box's lower edge, about which it tips outwards (HINGE) when the present opens. Nothing goes below the floor."""
    a, l, low, t = W / 2, LID / 2, TOP - SKIRT, 0.005
    more = 0.018 if side in ("PlusX", "MinusX") else 0.0  # one pair lies over the other
    path = [((a - 0.02, 0, 0.032), (1, 0, -0.8)), ((a + t, 0, 0.065), (1, 0, -0.2)), ((a + t, 0, low - 0.10), (1, 0, 0)), ((l + t, 0, low + 0.02), (1, 0, -0.2)),
            ((l + t, 0, TOP - 0.055), (1, 0, 0.3)), ((l - 0.045, 0, TOP + t + more), (0.3, 0, 1)), ((0, 0, TOP + t + more), (0, 0, 1))]
    m = b.mark()
    band(b.use("Ribbon"), path, (0, 1, 0), 0.34)
    b.place(m, Matrix.Rotation(math.radians(SIDES[side]), 4, "Z"))


def smooth_line(pts, n):
    """n points at even distances on a soft curve through pts."""
    P = [np.array(q, float) for q in pts]
    P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    fine = []
    for p0, p1, p2, p3 in zip(P, P[1:], P[2:], P[3:]):
        for t in np.linspace(0, 1, 12, endpoint=False):
            fine.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    fine = np.array(fine + [P[-2]])
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(fine, axis=0), axis=1))])
    at = np.linspace(0, d[-1], n)
    return [tuple(float(np.interp(q, d, fine[:, k])) for k in range(fine.shape[1])) for q in at]


def bow(b):
    """One ribbon tied: two open loops, two notched ends that lie down on the lid, a knot round the middle."""
    b.use("Ribbon")
    z = TOP + 0.05
    for s in (-1, 1):
        pts = [(0.03, 0.10), (0.20, 0.09), (0.44, 0.10), (0.66, 0.18), (0.76, 0.33), (0.68, 0.47), (0.50, 0.50), (0.30, 0.40), (0.14, 0.27), (0.03, 0.20)]
        mid = Vector((0.45, 0, 0.29))
        path = [((s * x, 0, z + h), (s * (x - mid.x), 0, (h - mid.z) * 1.6)) for x, h in smooth_line(pts, 17)]
        m = b.mark()
        band(b, path, (0, 1, 0), lambda t: 0.17 + 0.25 * math.sin(math.pi * t) ** 0.7, thick=0.028, tone=lambda co, n: 0.52 + 0.40 * min(1, abs(co.x) / 0.45) + 0.06 * n.z)
        b.place(m, Matrix.Rotation(math.radians(20), 4, "Z"))
        # an end: from the knot down onto the lid and on towards its corner, cut to a swallow tail
        g = math.radians(-34 if s > 0 else -128)
        d, n = Vector((math.cos(g), math.sin(g), 0)), Vector((-math.sin(g), math.cos(g), 0))
        V = []
        for t, w, h in ((0.04, 0.08, 0.13), (0.24, 0.13, 0.13), (0.45, 0.155, 0.045), (0.74, 0.165, 0.03)):
            for q in (-1, 0, 1):
                far = t + (0.12 if t > 0.7 and q else 0)
                V.append(d * far + n * w * q + Vector((0, 0, z + h)))
        lo = [v - Vector((0, 0, 0.026)) for v in V]
        F = [(3 * j + q, 3 * j + q + 1, 3 * j + q + 4, 3 * j + q + 3) for j in range(3) for q in range(2)]
        rim_ = [0, 1, 2, 5, 8, 11, 10, 9, 6, 3]
        k = len(V)
        faces = F + [tuple(i + k for i in f) for f in F] + [(rim_[i], rim_[(i + 1) % 10], rim_[(i + 1) % 10] + k, rim_[i] + k) for i in range(10)]
        vs = [b.p.bm.verts.new(v) for v in V + lo]
        made = [b.p.bm.faces.new([vs[i] for i in f]) for f in faces]
        bmesh.ops.recalc_face_normals(b.p.bm, faces=made)
        b.p.bm.normal_update()
        b.p._piece(vs, "")
        b.p.last = made
        b.p.smooth()
        b.tone(lambda co, nn: 0.60 + 0.28 * min(1, Vector((co.x, co.y)).length / 0.5) + 0.06 * nn.z)
    m = b.mark()
    b.stuffed([[(0.13 * w * math.cos(t), y, z + 0.155 + 0.125 * w * math.sin(t)) for t in [math.tau * i / 10 for i in range(10)]] for y, w in ((-0.15, 0.62), (-0.11, 0.95), (0.0, 1.05), (0.11, 0.95), (0.15, 0.62))], paint=lambda co, n: 0.78 + 0.16 * n.z)
    b.place(m, Matrix.Rotation(math.radians(20), 4, "Z"))


def tag(b):
    """A card on a string: from the knot over the lid's edge, hanging before the front."""
    y = -LID / 2 - 0.075
    b.use("String")
    pts = [Vector(q) for q in ((0.10, -0.14, TOP + 0.13), (0.30, -0.60, TOP + 0.055), (0.42, -LID / 2 + 0.02, TOP + 0.045), (0.445, y + 0.01, TOP - 0.03), (0.47, y + 0.012, TOP - 0.225))]
    cord(b, pts, 0.016)
    w, h, c = 0.23, 0.62, 0.10
    out = [(-w, -h), (w, -h), (w, -c), (w - 0.11, 0.05), (0.11 - w, 0.05), (-w, -c)]
    hole = [(0.038 * math.cos(-math.tau * i / 8), -0.055 + 0.038 * math.sin(-math.tau * i / 8)) for i in range(8)]
    m = b.mark()
    b.use("Card").cutout(out, 0.045, holes=[hole], bevel=0.012).coat(0.9, 0.99, 0.02)
    b.use("Heart").cutout(arch.furnish.heart(0.25, 0, -0.35, 14), 0.03, at=(0, -0.026, 0), bevel=0.01).coat(0.85, 0.95, 0.015)
    b.place(m, Matrix.Translation((0.47, y, TOP - 0.17)) @ Matrix.Rotation(math.radians(-7), 4, "Y"))


def cord(b, pts, r, sides=5):
    rows = []
    for k, c in enumerate(pts):
        a = (pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)]).normalized()
        x = a.cross(Vector((1, 0.2, 0.1))).normalized()
        y = a.cross(x)
        rows.append([tuple(c + (x * math.cos(math.tau * i / sides) + y * math.sin(math.tau * i / sides)) * r) for i in range(sides)])
    b.p.loft(rows, color="").smooth()
    b.tone(0.7)


def book(b):
    """An open book for a 2.6 stud plush. The reader sits behind it (+Y): pages to +Y, cover to -Y.
    Origin: bottom of the spine. GRIP says where the paws hold it."""
    rise = math.tan(math.radians(17))
    H = 0.66
    # cover: one board of cloth bent at a rounded spine
    xs = [(0.0, 0.0), (0.045, 0.004), (0.09, 0.018), (0.54, 0.018 + 0.45 * rise)]
    line = [(-x, y) for x, y in reversed(xs[1:])] + xs
    b.use("Cover")
    b.beam([((x, y, H / 2), 0.020, H / 2) for x, y in line], (0, 1, 0), (0, 0, 1), bevel=0.014)
    b.tone(lambda co, n: 0.78 + 0.10 * abs(co.x) / 0.5 - 0.10 * (abs(co.x) < 0.06))
    b.p.smooth()
    # pages: a soft block on each side, full near the spine, thin at the edge
    for s in (-1, 1):
        rows = []
        for x, t in ((0.008, 0.020), (0.045, 0.085), (0.12, 0.115), (0.24, 0.108), (0.38, 0.080), (0.495, 0.052)):
            y = 0.024 + max(0, x - 0.05) * rise
            rows.append([(s * x, y, 0.035), (s * x, y + t, 0.035), (s * x, y + t, H - 0.035), (s * x, y, H - 0.035)])
        b.use("Pages").p.loft(rows, color="").smooth()
        b.tone(lambda co, n: 0.62 if abs(n.z) > 0.7 or abs(n.x) > 0.9 else 0.62 + 0.36 * min(1, abs(co.x) / 0.10))
        at = lambda x: 0.024 + max(0, x - 0.05) * rise + np.interp(x, (0.12, 0.24, 0.38, 0.495), (0.115, 0.108, 0.080, 0.052)) + 0.004
        rowsz = [0.53, 0.455, 0.38, 0.305, 0.23, 0.155] if s < 0 else [0.23, 0.155]
        for i, z in enumerate(rowsz):  # lines of writing, a little picture on the other page
            e = 0.43 if i != len(rowsz) - 1 else 0.31
            V = [(s * x, at(x), z + q) for x in (0.12, 0.24, min(0.38, e), e) for q in (-0.013, 0.013)]
            b.use("Pages").raw(V, [(0, 1, 3, 2), (2, 3, 5, 4), (4, 5, 7, 6)] if e > 0.38 else [(0, 1, 3, 2), (2, 3, 5, 4)], [0.0] * 8, out=(0, 1, 0))
    m = b.mark()
    star(b, "Mark", 0.13, 0.016)
    b.place(m, Matrix.Translation((0.265, 0.098 + 0.024 + 0.215 * rise + 0.012, 0.42)) @ Matrix.Rotation(math.radians(17 - 9), 4, "Z"))
    m = b.mark()
    star(b, "Mark", 0.12, 0.024)  # on the front cover, which the reader's left paw holds
    b.place(m, Matrix.Translation((0.31, 0.018 + 0.22 * rise - 0.026, 0.36)) @ Matrix.Rotation(math.radians(17), 4, "Z"))
    # a marker ribbon out of the spine
    band(b.use("Mark"), [((0.0, 0.055, 0.60), (0, 1, 0)), ((0.004, 0.060, 0.30), (0, 1, 0)), ((0.0, 0.058, 0.02), (0, 1, 0)), ((0.006, 0.040, -0.09), (0, 1, 0.3))], (1, 0, 0), 0.05, thick=0.012)


GRIP = {"Left": (-0.50, 0.12, 0.20), "Right": (0.50, 0.12, 0.20), "Spine": (0, 0, 0.33)}


def star(b, channel, r, depth, at=(0, 0, 0), turn=0.0, soft=0.55):
    pts = [((r if i % 2 == 0 else r * soft) * math.sin(math.pi * i / 5 + turn), (r if i % 2 == 0 else r * soft) * math.cos(math.pi * i / 5 + turn)) for i in range(10)]
    b.use(channel).cutout(pts, depth, at=at, bevel=min(0.02, depth * 0.4)).coat(0.86, 0.99, 0.022)


def token(b):
    """A mint ticket with scalloped ends, standing; the same on both sides, for it turns when it lies about."""
    x, h, n = 0.80, 0.50, 5
    r = 2 * h / n / 2
    right = []
    for i in range(n):
        c = -h + r * (2 * i + 1)
        right += [(x + 0.92 * r * math.cos(t), c + r * math.sin(t)) for t in [math.radians(-90 + 180 * k / 4) for k in range(5)][0 if i == 0 else 1:]]
    out = right + [(-q, z) for q, z in reversed(right)]
    m = b.mark()
    b.use("Mint").cutout(out, 0.13, bevel=0.03).coat(0.84, 0.99, 0.045)
    frame = lambda w, k, c: [(w, -k + c), (w, k - c), (w - c, k), (c - w, k), (-w, k - c), (-w, c - k), (c - w, -k), (w - c, -k)]
    for s in (-1, 1):
        half = b.mark()
        b.use("Frame").cutout(frame(0.70, 0.40, 0.10), 0.03, holes=[[q for q in reversed(frame(0.655, 0.355, 0.08))]], at=(0, -0.068, 0), bevel=0.008).coat(0.95, 0.99, 0.01)
        for q, z, rr, t in ((-0.43, 0.10, 0.145, 0.15), (0.43, -0.08, 0.145, -0.2), (-0.41, -0.20, 0.075, -0.1), (0.41, 0.22, 0.075, 0.2)):
            star(b, "Star", rr, 0.05, at=(q, -0.08, z), turn=t)
        if s > 0:
            b.place(half, Matrix.Rotation(math.pi, 4, "Z"))
    # one reel right through the card, the same from both sides
    for z in (-0.29, 0.20):
        b.use("Reel").turned([(0.225, 0, 0.6), (0.24, 0.02, 0.9), (0.24, 0.07, 0.95), (0.225, 0.09, 0.7)], (0, 0, z), sides=16)
    prof = [q for i in range(4) for q in ((0.19, -0.20 + 0.10 * i + (0.02 if i else -0.005)), (0.19, -0.20 + 0.10 * i + 0.08), (0.172, -0.20 + 0.10 * (i + 1) + (0.005 if i == 3 else 0)))]
    b.use("Thread").p.lathe(prof, sides=16, color="").smooth()
    b.tone(lambda co, nn: 0.52 + 0.40 * min(1, max(0, (math.hypot(co.x, co.y) - 0.170) / 0.018)))
    b.place(m, Matrix.Translation((0, 0, h)))


USES = {"Box": "Paper Inside", "Lid": "Paper Inside", **{s: "Ribbon" for s in STRAPS}, "Bow": "Ribbon", "Tag": "Card Heart String", "Book": "Cover Pages Mark", "Token": "Mint Frame Reel Thread Star"}
MAKE = {"Box": box, "Lid": lid, **{"Ribbon" + s: (lambda b, s=s: strap(b, s)) for s in SIDES}, "Bow": bow, "Tag": tag, "Book": book, "Token": token}
BUDGET = {"Box": 300, "Lid": 300, **{s: 70 for s in STRAPS}, "Bow": 500, "Tag": 250, "Book": 700, "Token": 1800}


def piece(name, wrap="cream", tint=None):
    """tint: other colours for channels, {"Cover": "#..."}."""
    colours = {c: TINT[c] for c in USES[name].split()} | ({"Ribbon": WRAPS[wrap]} if "Ribbon" in USES[name] else {}) | (tint or {})
    b = arch.Build(name, {c: colours[c] for c in USES[name].split()}, seed=5)
    MAKE[name](b)
    obj, rep = b.finish(BUDGET[name])
    if "Paper" in obj["lp_channels"]:
        lay_paper(obj, list(obj["lp_channels"]).index("Paper"), wrap)
    return obj, rep


# ---- wrapping paper

def lay_paper(obj, slot, wrap):
    """Each side takes the picture flat, in studs, always inside 0..1: no side repeats it."""
    me = obj.data
    uv = me.uv_layers.active.data
    for f in me.polygons:
        if f.material_index != slot:
            continue
        n = f.normal
        k = max(range(3), key=lambda i: abs(n[i]) + (0.02 if i < 2 else 0))
        for i in f.loop_indices:
            x, y, z = me.vertices[me.loops[i].vertex_index].co
            a, c = (x, y) if k == 2 else (y * (1 if n.x > 0 else -1), z - TOP / 2) if k == 0 else (x * (1 if n.y < 0 else -1), z - TOP / 2)
            uv[i].uv = (0.5 + a / SPAN, 0.5 + c / SPAN)
    me.materials[slot] = paper_material(wrap)


def paper_material(wrap):
    name = "LP_Wrap_" + wrap
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    q = N["Principled BSDF"]
    q.inputs["Roughness"].default_value, q.inputs["Specular IOR Level"].default_value = 0.9, 0.2
    t = N.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(paper_picture(wrap))
    L.new(t.outputs["Color"], q.inputs["Base Color"])
    return m


def paper_picture(wrap, px=512):
    path = os.path.join(FOLDER, f"Wrap_{wrap}.png")
    k = 2
    u, v = np.meshgrid((np.arange(px * k) + 0.5) / (px * k), 1 - (np.arange(px * k) + 0.5) / (px * k))
    img = PAPER[wrap](u, v)
    img = img.reshape(px, k, px, k, 3).mean((1, 3))
    nature._png(path, img)
    return path


rgb = nature.rgb
E = 0.0022  # softness of a printed edge


def lay(img, d, colour):
    a = np.clip(0.5 - d / (2 * E), 0, 1)[..., None]
    return img * (1 - a) + rgb(colour) * a


def plain(u, colour):
    return np.ones(u.shape + (3,)) * rgb(colour)


def motifs(u, v, n, seed, wobble=0.18):
    """Places in offset rows, seamless: yields local coordinates (x, y) round each and a number."""
    rng = np.random.default_rng(seed)
    for j in range(n):
        for i in range(n):
            cx, cy = (i + 0.25 + 0.5 * (j % 2)) / n + rng.uniform(-1, 1) * wobble * 0.3 / n, (j + 0.5) / n + rng.uniform(-1, 1) * wobble * 0.3 / n
            g = rng.uniform(-1, 1) * wobble * 1.6
            x, y = np.mod(u - cx + 0.5, 1) - 0.5, np.mod(v - cy + 0.5, 1) - 0.5
            yield x * math.cos(g) + y * math.sin(g), y * math.cos(g) - x * math.sin(g), i + n * j


def wave(x, y, r, petals, deep, turn=0.0):
    """A round shape whose edge swings: flowers and soft stars. Below 0 inside."""
    t = np.arctan2(x, y)
    return np.hypot(x, y) - r * (1 - deep + deep * np.cos(petals * (t - turn)))


def star_shape(x, y, r, soft=0.52):
    t = np.mod(np.arctan2(x, y) + math.pi / 5, math.tau / 5) - math.pi / 5
    q = np.hypot(x, y)
    a, b = q * np.cos(t), np.abs(q * np.sin(t))
    # line from the tip (r, 0) to the notch
    nx, ny = r * soft * math.cos(math.pi / 5), r * soft * math.sin(math.pi / 5)
    ex, ey = nx - r, ny
    L = math.hypot(ex, ey)
    return ((a - r) * ey - b * ex) / L - 0.10 * r


def cream(u, v):
    img = plain(u, "#FFF4DF")
    for x, y, _ in motifs(u, v, 8, 1, 0):
        img = lay(img, np.hypot(x, y) - 0.0085, "#F3DDBE")
    return img


def strawberry(u, v):
    img = plain(u, "#FCE4E0")
    for x, y, _ in motifs(u, v, 6, 3, 0):
        img = lay(img, np.hypot(np.mod(x + 1 / 12 + 0.5, 1) - 0.5, y) - 0.007, "#FFF8EF")
    for x, y, i in motifs(u, v, 4, 3):
        r = 0.056
        yy = y + 0.004
        berry = np.hypot(x / (1.0 - 0.45 * np.clip(-yy / r + 0.1, 0, 1.2)), yy * 0.90) - r
        img = lay(img, berry, "#DE7985")
        for sx, sy in ((-0.026, 0.014), (0.026, 0.014), (0, -0.002), (-0.017, -0.024), (0.017, -0.024), (0, -0.041)):
            img = lay(img, np.hypot((x - sx) * 1.5, y - sy) - 0.0052, "#FFF1D0")
        img = lay(img, np.maximum(wave(x, (y - 0.047) * 1.5, 0.040, 5, 0.30), -(y - 0.030)), "#7FA986")
        img = lay(img, np.maximum(np.abs(x) - 0.005, np.abs(y - 0.070) - 0.013), "#7FA986")
    return img


def sage_gingham(u, v):
    n = 10
    s = lambda q: (np.mod(q * n + 0.25, 1) < 0.5).astype(float)
    a = (s(u) + s(v)) / 2
    lo, mid, hi = rgb("#FBF5E4"), rgb("#C2D6C1"), rgb("#91B79B")
    img = np.where((a == 0)[..., None], lo, np.where((a == 1)[..., None], hi, mid))
    weave = 0.012 * np.sin((u + v) * math.tau * 128)
    return img + (weave * (a == 0.5))[..., None]


def butter_dots(u, v):
    img = plain(u, "#F3CF85")
    for x, y, _ in motifs(u, v, 6, 5, 0):
        img = lay(img, np.hypot(x, y) - 0.030, "#FFF6E0")
    return img


def lavender_stars(u, v):
    img = plain(u, "#C3B2E0")
    for x, y, i in motifs(u, v, 5, 8):
        img = lay(img, star_shape(x, y, 0.058 if i % 3 else 0.044), "#FFF6E0" if i % 3 else "#F6DC9A")
    for x, y, _ in motifs(u, v, 5, 8):
        img = lay(img, np.hypot(np.mod(x + 0.1 + 0.5, 1) - 0.5, y - 0.004) - 0.0085, "#E6DCF5")
    return img


def peach_floral(u, v):
    img = plain(u, "#FBDCC6")
    for x, y, i in motifs(u, v, 4, 12):
        for s in (-1, 1):  # two leaves below the bloom
            a, c = (x - s * 0.052) * 0.8 + s * (y + 0.050) * 0.6, (y + 0.050) * 0.8 - s * (x - s * 0.052) * 0.6
            img = lay(img, np.hypot(a / 0.030, c / 0.014) * 0.014 - 0.014, "#93B58F")
        c = ("#F3A58E", "#FFF7EA", "#EE9DA6")[i % 3]
        img = lay(img, wave(x, y, 0.064, 5, 0.20), c)
        img = lay(img, np.hypot(x, y) - 0.017, "#EABF72" if i % 3 != 1 else "#F0B25E")
    for x, y, _ in motifs(u, v, 4, 12):
        img = lay(img, wave(np.mod(x + 0.125 + 0.5, 1) - 0.5, y, 0.021, 5, 0.18), "#FFF7EA")
    return img


def kraft(u, v):
    m = arch.furnish._noise(u * 9, v * 14, 5) * 0.6 + arch.furnish._noise(u * 40, v * 46, 6) * 0.4
    img = plain(u, "#CDA377") + ((m - 0.5) * 0.045)[..., None]
    rng = np.random.default_rng(4)
    for _ in range(70):  # short fibres
        cx, cy, g, L = rng.uniform(0.03, 0.97), rng.uniform(0.03, 0.97), rng.uniform(0, math.pi), rng.uniform(0.006, 0.016)
        x, y = (u - cx) * math.cos(g) + (v - cy) * math.sin(g), (v - cy) * math.cos(g) - (u - cx) * math.sin(g)
        img = lay(img, np.maximum(np.abs(x) - L, np.abs(y) - 0.0012), "#B98C60" if rng.random() < 0.6 else "#DDB98F")
    return img


PAPER = {"cream": cream, "strawberry": strawberry, "sage_gingham": sage_gingham, "butter_dots": butter_dots, "lavender_stars": lavender_stars, "peach_floral": peach_floral, "kraft": kraft}
