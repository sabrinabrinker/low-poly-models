"""The village notice board (ordered 2026-12-26): a cottage roof in small, cork, real papers, a carved name.

frame(b) builds the wood, roof, pins and spools in the painted channels; papers() is one mesh with the
sheet of scripts/notice_papers.py as its colour. scenes.build("NoticeBoard") joins both.
"""
import importlib.util
import math
import os
import random

import bmesh
import bpy
import market
import woodland
from mathutils import Vector

from lowpoly import architecture as arch
from lowpoly.prop import PIECE_LAYER

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("notice_papers", os.path.join(HERE, "scripts", "notice_papers.py"))
sheet = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sheet)

HALF, DEEP, EAVE, RISE = 2.70, 0.98, 5.18, 0.92  # roof: half length, reach to each side, height of its low edge, rise
CORK = -0.17  # the face of the cork
FASCIA = -(DEEP + 0.07)
SIGN = (0, FASCIA - 0.052, 4.86, 2.36, 0.43)
PEN = 600  # sheet pixels to a stud of paper

# name: x, z, scale, tilt, layer, curl of the corners (left top, right top, left bottom, right bottom), pins [(across, up, look)]
PAPERS = {
    "petal": (-1.36, 3.68, 1.0, 0.035, 0, (0.02, 0.0, 0.13, 0.05), [(0, 0.44, "Rose")]),
    "card": (-1.17, 2.52, 1.0, -0.05, 1, (0.03, 0.02, 0.05, 0.12), [(-0.40, 0.42, "Timber"), (0.40, 0.42, "Timber")]),
    "news": (-0.26, 3.60, 1.0, -0.012, 2, (0.03, 0.04, 0.10, 0.14), [(-0.42, 0.44, "Accent"), (0.42, 0.44, "Accent")]),
    "note": (-0.02, 2.40, 0.98, 0.07, 1, (0.02, 0.05, 0.06, 0.15), [(0, 0.41, "Lilac")]),
    "couch": (0.70, 3.74, 0.86, 0.03, 0, (0.04, 0.0, 0.09, 0.0), [(0, 0.44, "Butter")]),
    "photo": (1.42, 3.45, 0.80, -0.06, 2, (0.02, 0.06, 0.10, 0.08), [(0, 0.445, "Timber")]),
    "map": (1.10, 2.46, 1.0, 0.025, 1, (0.03, 0.0, 0.12, 0.09), [(0.02, 0.45, "Sky")]),
}


def slope(y):
    """Height of the wooden roof's upper face."""
    return EAVE + RISE * (1 - abs(y) / DEEP)


# ---- roof


def tiles(b, side):
    """Closed, round-ended shingles in staggered courses. Every course laps half of the one below, and
    each joint lies over the middle of a shingle, so nothing but shingle shows between them."""
    L = math.hypot(DEEP, RISE)
    U = Vector((0, -side * DEEP, RISE)) / L
    N = Vector((0, side * RISE, DEEP)) / L
    C = Vector((-HALF, side * DEEP, EAVE))
    cols, rows, reach, thick, gap = 11, 6, 0.09, 0.085, 0.008
    w, show = 2 * HALF / cols, (L + reach - 0.06) / rows

    def one(a, e, s0, s1, round_, high, low, q):
        mid, half = (a + e) / 2, (e - a) / 2
        k = 7 if round_ else 2
        arc = [-1 + 2 * i / (k - 1) for i in range(k)]
        ring = [(mid + half * t, s0 + round_ * (1 - math.sqrt(max(0, 1 - (t * 0.94) ** 2)))) for t in arc] + [(e, s1), (a, s1)]
        n, cx, cs = len(ring), mid, (s0 + s1) / 2
        rise = lambda s: high + (low - high) * (s - s0) / (s1 - s0)
        def lay(inset, h):
            out = []
            for x, s in ring:
                x2, s2 = x + (cx - x) / half * inset, s + (inset if s < cs else 0)
                out.append(C + Vector((x2, 0, 0)) + U * s2 + N * (rise(s2) * h if h > 0 else -0.004))
            return out
        V = lay(0.012, 0) + lay(0, 0.45) + lay(0.010, 0.82) + lay(0.036, 1.0)
        F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(3) for i in range(n)]
        F += [tuple(range(3 * n, 4 * n)), tuple(range(n))]
        up = lambda s, t: t + q - 0.16 * max(0, (s - s0) / (s1 - s0))
        T = [0.42 + q] * n + [up(s, 0.70) for _, s in ring] + [up(s, 0.93) for _, s in ring] + [up(s, 0.86) for _, s in ring]
        m = C + Vector((cx, 0, 0)) + U * cs + N * (rise(cs) * 0.4)
        b.use("Cap").raw(V, F, T, out=lambda c, m=m: c - m, smooth=True)

    one(0, 2 * HALF, -reach + 0.03, show, 0, 0.035, 0.02, -0.12)  # the starting strip under the first course
    for r in range(rows):
        s0 = -reach + r * show
        s1 = min(L - 0.01, s0 + show * 2.3)
        for c in range(cols + r % 2):
            m = (c + (0.5 if r % 2 == 0 else 0)) * w
            a, e = max(0, m - w / 2 + gap), min(2 * HALF, m + w / 2 - gap)
            one(a, e, s0 + b.rng.uniform(-0.012, 0.012), s1, 0.10, thick + b.rng.uniform(-0.006, 0.010), 0.014, b.rng.choice((-0.10, -0.05, -0.02, 0.0, 0.03, 0.06)))


def ridge(b):
    """Round caps, each lapping the next; their feet lie in the shingles."""
    k = RISE / DEEP
    n, top = 11, slope(0) + 0.07
    step = 2 * HALF / n
    for i in range(n):
        x0, x1 = -HALF + step * i - 0.035, -HALF + step * (i + 1)
        def arc(x, g):
            pts = [(-0.21, -0.21 * k - 0.05), (-0.20, -0.20 * k + 0.035), (-0.12, -0.035), (0, 0.035), (0.12, -0.035), (0.20, -0.20 * k + 0.035), (0.21, -0.21 * k - 0.05), (0, -0.10)]
            return [(x, y * g, top + z + (g - 1) * 0.25) for y, z in pts]
        A = arc(x0, 1.03) + arc(x0 + 0.03, 1.06) + arc(x1, 1.0)
        F = [(j * 8 + q, j * 8 + (q + 1) % 8, (j + 1) * 8 + (q + 1) % 8, (j + 1) * 8 + q) for j in range(2) for q in range(8)] + [tuple(range(8)), tuple(range(16, 24))]
        q = b.rng.uniform(-0.06, 0.05)
        m = Vector(((x0 + x1) / 2, 0, top - 0.06))
        b.use("Cap").raw(A, F, [0.74 + q] * 8 + [0.96 + q] * 8 + [0.72 + q] * 8, out=lambda c, m=m: (c - m), smooth=True)


def roof(b):
    k = RISE / DEEP
    t = 0.12 * math.hypot(1, k)  # the slab's height measured upright
    # One closed wooden body: two slopes that meet in the ridge, 0.12 thick, open nowhere.
    ring = [(-DEEP, EAVE), (0, EAVE + RISE), (DEEP, EAVE), (DEEP, EAVE - t), (0, EAVE + RISE - t), (-DEEP, EAVE - t)]
    b.use("Timber").raw([(s * HALF, y, z) for s in (-1, 1) for y, z in ring], [(0, 1, 7, 6), (1, 2, 8, 7), (2, 3, 9, 8), (5, 0, 6, 11), (0, 1, 4, 5), (1, 2, 3, 4), (6, 7, 10, 11), (7, 8, 9, 10)], [0.7] * 12,
                          out=lambda c: (c.x if abs(c.x) > 2 else 0, c.y if abs(c.y) > DEEP - 0.01 else 0, 0 if abs(c.x) > 2 or abs(c.y) > DEEP - 0.01 else 1))
    for s in (-1, 1):  # seen from below: five boards, their joints dark
        n = Vector((0, -s * k, -1))
        at = lambda f, s=s: (s * DEEP * (1 - f), EAVE - t + RISE * f)
        for i in range(5):
            tone = 0.72 + b.rng.uniform(-0.07, 0.06)
            for f0, f1, u in ((i / 5, (i + 0.93) / 5, tone), ((i + 0.93) / 5, (i + 1) / 5, 0.36)):
                (y0, z0), (y1, z1) = at(f0), at(f1)
                b.use("Timber").raw([(-HALF, y0, z0), (HALF, y0, z0), (HALF, y1, z1), (-HALF, y1, z1)], [(0, 1, 2, 3)], [u] * 4, out=tuple(n))
        # white boards under the low edges
        b.use("Trim").board((2 * HALF + 0.02, 0.09, 0.17), (0, s * (DEEP + 0.025), EAVE - 0.245), bevel=0.025).coat(0.94)
        # white gable boards in one piece: straight along both slopes, joined in the ridge, round at the feet
        d = Vector((DEEP, -RISE)).normalized()
        up = Vector((-d.y, d.x))
        E = Vector((DEEP + 0.115, EAVE - 0.115 * k))
        hi, lo = 0.125, -0.135
        half = [Vector((0, EAVE + RISE + hi * math.hypot(1, k))), E + up * hi, E + up * (hi - 0.05) + d * 0.045, E + up * (lo + 0.07) + d * 0.045, E + up * lo - d * 0.02]
        low = [Vector((0, EAVE + RISE + lo * math.hypot(1, k)))]
        line = [(p.x, p.y) for p in half] + [(p.x, p.y) for p in low] + [(-p.x, p.y) for p in reversed(half[1:])]
        b.use("Trim").cutout(line, 0.12, at=(s * (HALF + 0.045), 0, 0), rot=(0, 0, 90), bevel=0.03).coat(0.95)
        tiles(b, s)
    ridge(b)


# ---- wood, pins, spools


def pin(b, look, x, y, z, turn=0.0):
    """A drawing pin pressed through the paper; the stem ends in the cork."""
    o = 0.8 + 0.1 * math.sin(turn)
    b.use(look).turned([(0.012, -0.08, 0.5), (0.052, 0.0, 0.62), (0.056, 0.014, 0.80), (0.030, 0.026, 0.62), (0.030, 0.055, 0.72), (0.050, 0.070, o), (0.044, 0.090, 0.96), (0, 0.098, 1.0)], (x, y, z), sides=9, rot=(90, 0, 0))


def frame(b):
    for s in (-1, 1):
        x = s * 2.1
        b.use("Timber").board((0.36, 0.36, slope(0.1) - 0.12), (x, 0, 0), bevel=0.10, row=1)
        for k, (u, r) in enumerate(((0.0, 0.40), (0.26 * s, 0.22))):
            woodland.dome(b, "Moss", lambda p, q, h, u=u, k=k: Vector((x + u + p, -0.10 + 0.07 * k + q, 0.02 + h)), r, 0.15 - 0.04 * k, 0.12, s + k)
        # a curved brace from the post to the roof boards
        path = [(-0.10, 4.40), (-0.22, 4.66), (-0.44, 4.93), (-0.74, slope(0.74) - 0.10)]
        b.use("Timber").beam([((x, y, z), 0.085, 0.085) for y, z in path], (1, 0, 0), (0, 0.7, 0.7), bevel=0.035)
        # thread spool on a small shelf, held by a peg
        b.use("Timber").board((0.46, 0.44, 0.08), (x, -0.36, 1.98), bevel=0.03, row=2)
        b.use("Timber").beam([((x, -0.15, 1.70), 0.06, 0.05), ((x, -0.30, 1.80), 0.06, 0.05), ((x, -0.44, 2.00), 0.06, 0.05)], (1, 0, 0), (0, 0.7, 0.7), bevel=0.02)
        market.spool(b, (x, -0.37, 2.055), 0.17, 0.36, "Rose" if s < 0 else "Sky", sides=14)
        b.use("Timber").turned([(0.040, 0, 0.6), (0.040, 0.40, 0.8), (0.062, 0.41, 0.85), (0.056, 0.45, 0.95), (0, 0.475, 1.0)], (x, -0.37, 2.02), sides=9)
    b.use("Timber").board((4.0, 0.20, 0.22), (0, 0, slope(0.1) - 0.36), bevel=0.05, row=3)  # the beam under the ridge
    # the board: upright planks behind, one solid sheet in front of them
    for i in range(7):
        b.use("Timber").board((0.578, 0.13, 3.14), (-1.728 + 0.576 * i, 0.075, 1.68), bevel=0.022, row=i % 4)
    b.use("Timber").board((3.94, 0.13, 2.96), (0, -0.045, 1.72), bevel=0)
    for z in (2.25, 4.05):
        b.use("Timber").board((4.0, 0.09, 0.24), (0, 0.165, z), bevel=0.035, row=1)
    # rounded frame
    for z in (1.66, 4.40):
        b.use("Accent").board((3.98, 0.40, 0.27), (0, -0.11, z), bevel=0.10).coat(0.9)
    for s in (-1, 1):
        b.use("Accent").board((0.17, 0.32, 2.62), (s * 1.885, -0.12, 1.86), bevel=0.07).coat(0.88)
    roof(b)
    x, y, z, w, h = SIGN
    b.use("Timber").cutout(outline(w + 0.05, h + 0.05, 0.13), 0.09, at=(x, y + 0.012, z), bevel=0.025)
    for name, (px, pz, k, tilt, layer, _, pins) in PAPERS.items():
        pw, ph = (q / PEN * k for q in sheet.PLACE[name][2:])
        c, s = math.cos(tilt), math.sin(tilt)
        for i, (u, v, look) in enumerate(pins):
            u, v = u * pw, v * ph
            pin(b, look, px + u * c - v * s, face(layer) - 0.004, pz + u * s + v * c, i + px)


def outline(w, h, r, n=5):
    out = []
    for cx, cz, a in ((w / 2 - r, h / 2 - r, 0), (r - w / 2, h / 2 - r, 90), (r - w / 2, r - h / 2, 180), (w / 2 - r, r - h / 2, 270)):
        out += [(cx + r * math.cos(math.radians(a + 90 * i / n)), cz + r * math.sin(math.radians(a + 90 * i / n))) for i in range(n + 1)]
    return out


# ---- papers


def face(layer):
    return CORK - 0.022 - 0.030 * layer


def papers():
    """Cork, papers and the face of the name board: one mesh, coloured by the sheet."""
    me = bpy.data.meshes.new("Papers")
    bm = bmesh.new()
    uv, tag = bm.loops.layers.uv.new("UVMap"), bm.faces.layers.int.new(PIECE_LAYER)
    piece = [100000]

    def add(verts, uvs, faces, front):
        V = [bm.verts.new(v) for v in verts]
        for f in faces:
            q = bm.faces.new([V[i] for i in f])
            q.normal_update()
            if q.normal.dot(Vector(front(q.calc_center_median()) if callable(front) else front)) < 0:
                q.normal_flip()
            q.smooth, q[tag] = True, piece[0]
            at = {V[i]: i for i in f}
            for l in q.loops:
                u, v = uvs[at[l.vert]]
                l[uv].uv = (u / sheet.SIZE, 1 - v / sheet.SIZE)

    x0, y0, w, h = sheet.PLACE["cork"]
    a, lo, hi = 1.86, 1.86, 4.46
    P = [(-a, lo), (a, lo), (a, hi), (-a, hi)]
    add([(x, CORK, z) for x, z in P] + [(x, CORK + 0.10, z) for x, z in P], [(x0 + (x + a) / (2 * a) * w, y0 + (hi - z) / (hi - lo) * h) for x, z in P] * 2,
        [(0, 1, 2, 3), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], lambda c: c - Vector((0, 0, 3.16)))
    piece[0] += 1
    bx, by, bw, bh = sheet.PLACE["blank"]
    blank = (bx + bw / 2, by + bh / 2)
    for name, (px, pz, k, tilt, layer, curl, _) in PAPERS.items():
        x0, y0, w, h = sheet.PLACE[name]
        W, H, n = w / PEN * k, h / PEN * k, 8
        c, s = math.cos(tilt), math.sin(tilt)
        rng = random.Random(name)
        wave = rng.uniform(0, 6)
        V, T = [], []
        for j in range(n + 1):
            for i in range(n + 1):
                f, g = i / n, j / n  # across, down
                u, v = (f - 0.5) * W, (0.5 - g) * H
                lift = 0.004 * (1 + math.sin(5 * f + wave)) * g
                for (cu, cv), q in zip(((0, 0), (1, 0), (0, 1), (1, 1)), curl):
                    d = (abs(f - cu) * W + abs(g - cv) * H) / (0.42 * min(W, H) + 0.12)
                    if d < 1:
                        e = (1 - d) ** 2
                        lift += q * e
                        u += (0.5 - cu) * q * e * 0.9
                        v += (cv - 0.5) * q * e * 0.9
                V.append((px + u * c - v * s, face(layer) - lift, pz + u * s + v * c))
                T.append((x0 + f * w, y0 + g * h))
        at = lambda i, j: j * (n + 1) + i
        F = [(at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)) for j in range(n) for i in range(n)]
        add(V, T, F, (0, -1, 0))
        back = [(x, y + 0.007, z) for x, y, z in V]
        add(back, [blank] * len(V), F, (0, 1, 0))
        rim = [at(i, 0) for i in range(n)] + [at(n, j) for j in range(n)] + [at(n - i, n) for i in range(n)] + [at(0, n - j) for j in range(n)]
        m = len(rim)
        add([V[i] for i in rim] + [back[i] for i in rim], [blank] * (2 * m), [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)], lambda q, px=px, pz=pz: (q.x - px, 0, q.z - pz))
        piece[0] += 1
    x, y, z, W, H = SIGN
    x0, y0, w, h = sheet.PLACE["sign"]
    pts, front = outline(W, H, 0.12), y - 0.052
    ring = [(x + u, front, z + v) for u, v in pts] + [(x + u, front + 0.03, z + v) for u, v in pts]
    T = [(x0 + (u / W + 0.5) * w, y0 + (0.5 - v / H) * h) for u, v in pts]
    m = len(pts)
    add(ring, T + T, [tuple(range(m))] + [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)], lambda c: (c.x - x, -0.5 if c.y < front + 0.001 else 0, (c.z - z) * 4))
    bm.to_mesh(me)
    bm.free()
    me.set_sharp_from_angle(angle=math.radians(50))
    me.materials.append(material())
    obj = bpy.data.objects.new("Papers", me)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def material():
    mat = bpy.data.materials.get("NoticePapers")
    if mat:
        return mat
    mat = bpy.data.materials.new("NoticePapers")
    mat.use_nodes = True
    mat.use_backface_culling = True
    N = mat.node_tree
    p = N.nodes["Principled BSDF"]
    p.inputs["Roughness"].default_value = 0.95
    p.inputs["Specular IOR Level"].default_value = 0.1
    t = N.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(sheet.OUT, check_existing=True)
    N.links.new(t.outputs["Color"], p.inputs["Base Color"])
    return mat


def build(tints):
    b = arch.Build("NoticeBoard", tints, seed=5)
    frame(b)
    obj, rep = b.finish(40000)
    more = papers()
    more.data.uv_layers[0].name = obj.data.uv_layers.active.name
    names = list(obj["lp_channels"]) + ["Papers"]
    bpy.ops.object.select_all(action="DESELECT")
    more.select_set(True)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.join()
    obj["lp_channels"] = names
    obj.data.calc_loop_triangles()
    rep["tris"] = len(obj.data.loop_triangles)
    rep["channels"]["Papers"] = rep["tris"] - sum(rep["channels"].values())
    return obj, rep
