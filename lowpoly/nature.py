"""Plants for Build a Plushie Factory: foliage as one connected skin with painted leaves.

A crown, bush or hedge is several round masses melted into one mesh. Its leaves are painted
from their place in space onto the shared nature sheet, so no seam shows; rounded leaf
clusters are modelled only where the outline needs them. Flowers take their petals from
small painted tiles whose alpha says what a colour may tint (SurfaceAppearance TintMask):
petals 1, everything green or yellow 0.

    nature.build("TreeCrown")   -> object        nature.sheet() -> path of the painted sheet

Blender studs, Z up, front -Y. Rules: references/environment-standards.md.
"""
import hashlib
import inspect
import math
import os
import random
import struct
import tempfile
import zlib

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOLDER = os.path.join(ROOT, "games", "cozy_bakery", "nature")
PX = 1024
RECT = {"TreeCrown": (0, 0, 640, 640), "Bush": (640, 0, 384, 384), "Hedge": (640, 384, 384, 384), "Bark": (0, 640, 256, 384)}
TILES = ["leaf0", "leaf1", "leaf2", "leaf3", "leaf4", "leaf5"] + ["daisy", "tulip", "pansy", "pansy_face", "rose", "rose_in", "hyacinth", "lavender", "heart", "heart_pale", "stem", "blade",
         "blade_pale", "tuft", "roseleaf0", "roseleaf1", "sage0", "sage1", "core", "stone", "soil", "pansyleaf0", "pansyleaf1", "bud"]
for _i, _t in enumerate(TILES):
    RECT[_t] = (256 + 64 * _i, 640, 64, 128) if _i < 6 else (256 + 64 * ((_i - 6) % 12), 768 + 128 * ((_i - 6) // 12), 64, 128)

GREEN = [(0.0, "#2F6B45"), (0.22, "#3F8048"), (0.45, "#58994A"), (0.66, "#74AE52"), (0.84, "#95C060"), (1.0, "#BAD277")]
SAGE = [(0.0, "#386A4C"), (0.4, "#5A8C60"), (0.75, "#7DA86F"), (1.0, "#A2C184")]
BARK = [(0.0, "#6B4634"), (0.35, "#8A5E43"), (0.65, "#A87854"), (1.0, "#CB9C70")]


def rgb(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])


def ramp(stops, t):
    t = np.clip(t, 0, 1)
    at = [s[0] for s in stops]
    c = np.array([rgb(s[1]) for s in stops])
    return np.stack([np.interp(t, at, c[:, k]) for k in range(3)], -1)


def ease(a, b, x):
    q = np.clip((x - a) / (b - a), 0, 1)
    return q * q * (3 - 2 * q)


# ---- one connected skin from round masses

def dist(P, masses):
    """Distance to every mass (about right near the skin)."""
    out = []
    for c, r in masses:
        q = (P - np.array(c)) / np.array(r)
        k0 = np.linalg.norm(q, axis=-1)
        k1 = np.linalg.norm(q / np.array(r), axis=-1)
        out.append(k0 * (k0 - 1) / np.maximum(k1, 1e-6))
    return np.stack(out, -1)


def skin(masses, tris, voxel=0.3, soft=5, floor=None):
    """The masses melted together: vertices and triangles."""
    bm = bmesh.new()
    for c, r in masses:
        bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1, matrix=Matrix.Translation(c) @ Matrix.Diagonal((*r, 1)))
    me = bpy.data.meshes.new("skin")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("skin", me)
    bpy.context.scene.collection.objects.link(o)
    m = o.modifiers.new("r", "REMESH")
    m.mode, m.voxel_size = "VOXEL", voxel
    m = o.modifiers.new("s", "SMOOTH")
    m.factor, m.iterations = 0.5, soft
    dg = bpy.context.evaluated_depsgraph_get()
    n = len(o.evaluated_get(dg).data.loop_triangles) or 1
    me2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    me2.calc_loop_triangles()
    n = len(me2.loop_triangles)
    m = o.modifiers.new("d", "DECIMATE")
    m.ratio = min(1.0, tris / n)
    dg = bpy.context.evaluated_depsgraph_get()
    done = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    done.calc_loop_triangles()
    V = np.array([v.co[:] for v in done.vertices])
    if floor is not None:
        V[:, 2] = np.maximum(V[:, 2], floor)
    F = np.array([t.vertices[:] for t in done.loop_triangles])
    bpy.data.objects.remove(o, do_unlink=True)
    return V, F


def normals(V, F):
    N = np.zeros_like(V)
    f = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    for k in range(3):
        np.add.at(N, F[:, k], f)
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)


# ---- a mesh in the making

class Plant:
    def __init__(self, name, seed=1):
        self.name, self.V, self.F, self.UV, self.N = name, [], [], [], []
        self.rng = random.Random(seed)

    def add(self, V, F, uv, N=None):
        """uv: one per vertex, in 0..1 of the sheet."""
        k = len(self.V)
        V = [Vector(v) for v in V]
        if N is None:
            N = [Vector() for _ in V]
            for f in F:
                n = (V[f[1]] - V[f[0]]).cross(V[f[2]] - V[f[0]])
                for i in f:
                    N[i] += n
        self.V += V
        for f in F:  # Roblox draws and lights the side a face looks to: it must be the side its normals mean
            g = (V[f[1]] - V[f[0]]).cross(V[f[2]] - V[f[0]])
            if g.dot(sum((Vector(N[i]) for i in f), Vector())) < 0:
                f = (f[0], f[2], f[1])
            self.F.append(tuple(i + k for i in f))
        self.UV += [tuple(q) for q in uv]
        self.N += [Vector(n).normalized() if Vector(n).length > 1e-9 else Vector((0, 0, 1)) for n in N]
        return self

    def tile(self, name, u, v):
        x, y, w, h = RECT[name]
        g = 3
        return (x + g + (w - 2 * g) * min(1, max(0, u))) / PX, 1 - (y + h - g - (h - 2 * g) * min(1, max(0, v))) / PX

    def petal(self, tile, rows, side, shade=None, cols=1, lean=None):
        """A rounded petal or leaf. rows: (middle point, half width, lift of its edges along
        lean, v); the last row may have half width 0. cols=2 gives it a crease or a cup."""
        V, uv, F, at = [], [], [], []
        side, lean = Vector(side), Vector(lean or (0, 0, 1))
        for c, w, up, v in rows:
            c = Vector(c)
            if w == 0:
                at.append([len(V)])
                V.append(c)
                uv.append(self.tile(tile, 0.5, v))
                continue
            at.append(list(range(len(V), len(V) + cols + 1)))
            for i in range(cols + 1):
                s = 2 * i / cols - 1
                V.append(c + side * w * s + lean * up * abs(s))
                uv.append(self.tile(tile, 0.5 + 0.46 * s * min(1, w / max(r[1] for r in rows)), v))
        for a, b in zip(at, at[1:]):
            if len(a) == 1:
                F += [(a[0], b[i + 1], b[i]) for i in range(len(b) - 1)]
            elif len(b) == 1:
                F += [(a[i], a[i + 1], b[0]) for i in range(len(a) - 1)]
            else:
                for i in range(cols):
                    F += [(a[i], a[i + 1], b[i + 1]), (a[i], b[i + 1], b[i])]
        return self.add(V, F, uv, shade)

    def blob(self, tile, at, r, detail=1, v=(0.1, 0.9)):
        """A small round piece: a flower's heart, a pebble, the dark inside of a mound."""
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=detail, radius=1)
        P = [q.co.copy() for q in bm.verts]
        F = [tuple(q.index for q in f.verts) for f in bm.faces]
        bm.free()
        r = r if hasattr(r, "__len__") else (r, r, r)
        return self.add([Vector(at) + Vector((q.x * r[0], q.y * r[1], q.z * r[2])) for q in P], F, [self.tile(tile, 0.5 + 0.4 * q.x, v[0] + (v[1] - v[0]) * (q.z + 1) / 2) for q in P],
                        [Vector((q.x / r[0], q.y / r[1], q.z / r[2])) for q in P])

    def tube(self, tile, pts, sides=5, v=(0.0, 1.0)):
        """A round stalk through (point, radius)."""
        V, uv, F, N = [], [], [], []
        for k, (c, r) in enumerate(pts):
            c = Vector(c)
            a = (Vector(pts[min(k + 1, len(pts) - 1)][0]) - Vector(pts[max(k - 1, 0)][0])).normalized()
            x = a.cross(Vector((0.3, 1, 0))).normalized()
            y = a.cross(x)
            for i in range(sides):
                g = math.tau * i / sides
                n = x * math.cos(g) + y * math.sin(g)
                V.append(c + n * r)
                N.append(n)
                uv.append(self.tile(tile, i / (sides - 1), v[0] + (v[1] - v[0]) * k / (len(pts) - 1)))
        for k in range(len(pts) - 1):
            for i in range(sides):
                a, b = k * sides + i, k * sides + (i + 1) % sides
                F += [(a, b, b + sides), (a, b + sides, a + sides)]
        return self.add(V, F, uv, N)

    def finish(self):
        me = bpy.data.meshes.new(self.name)
        me.from_pydata([v[:] for v in self.V], [], self.F)
        uv = me.uv_layers.new(name="UVMap")
        for p in me.polygons:
            p.use_smooth = True
            for i in p.loop_indices:
                uv.data[i].uv = self.UV[me.loops[i].vertex_index]
        me.normals_split_custom_set_from_vertices([n[:] for n in self.N])
        o = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(o)
        me.materials.append(material())
        o["tris"] = len(self.F)
        return o


# ---- painting leaves on a skin

def noise(P, size, seed=0):
    """Smooth 0..1 noise in space."""
    q = P / size + seed * 17.3
    i = np.floor(q).astype(int)
    f = q - i
    f = f * f * (3 - 2 * f)

    def h(a):
        n = a[..., 0] * 374761393 + a[..., 1] * 668265263 + a[..., 2] * 2147483647 + seed * 974711
        n = (n ^ (n >> 13)) * 1274126177
        return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = np.where(dx, f[..., 0], 1 - f[..., 0]) * np.where(dy, f[..., 1], 1 - f[..., 1]) * np.where(dz, f[..., 2], 1 - f[..., 2])
                out = out + w * h(i + np.array([dx, dy, dz]))
    return out


def scatter(V, F, N, gap, seed):
    """Points spread evenly over the skin."""
    rng = np.random.default_rng(seed)
    a = np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1) / 2
    n = int(a.sum() / gap ** 2 * 7)
    t = rng.choice(len(F), n, p=a / a.sum())
    q = rng.random((n, 2))
    q[q.sum(1) > 1] = 1 - q[q.sum(1) > 1]
    w = np.stack([1 - q.sum(1), q[:, 0], q[:, 1]], 1)[..., None]
    P, M = (V[F[t]] * w).sum(1), (N[F[t]] * w).sum(1)
    keep = []
    for i in range(n):
        if not keep or np.min(((P[keep] - P[i]) ** 2).sum(1)) > gap ** 2:
            keep.append(i)
    M = M[keep]
    return P[keep], M / np.linalg.norm(M, axis=1, keepdims=True)


def flow(P, N, seed, spread=0.6):
    """The way each leaf hangs: down along the skin, a little to one side."""
    rng = np.random.default_rng(seed)
    d = np.array([0, 0, -1.0]) - N * -N[:, 2:3]
    out = P - P.mean(0)
    out[:, 2] = 0
    d = d + 0.35 * out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-6)
    d -= N * (d * N).sum(1, keepdims=True)
    d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6)
    s = np.cross(N, d)
    a = rng.normal(0, spread, len(P))[:, None]
    return d * np.cos(a) + s * np.sin(a)


def light(P, N, masses, low, high):
    """How bright the foliage is: round light on every mass, dark folds between them and
    dark undersides. The sun is not painted, only the sky."""
    D = np.sort(dist(P, masses), -1)
    k = np.argmin(dist(P, masses), -1)
    C, R = np.array([m[0] for m in masses]), np.array([m[1] for m in masses])
    z = ((P - C[k]) / R[k])[:, 2]
    fold = ease(0.0, 0.55, D[:, 1] - D[:, 0]) if len(masses) > 1 else 1.0
    h = (P[:, 2] - low) / (high - low)
    return 0.10 + 0.24 * ease(-0.9, 1.0, z) + 0.22 * h + 0.16 * ease(-0.8, 0.9, N[:, 2]) + 0.16 * fold


def leafy(P, N, T, V, F, VN, size, seed, stops=GREEN, contrast=1.0):
    """Colour of every point P (normal N, light T) under rounded, overlapping painted leaves."""
    C, M = scatter(V, F, VN, size * 0.52, seed)
    D = flow(C, M, seed + 1)
    S = np.cross(M, D)
    rng = np.random.default_rng(seed + 2)
    L = size * rng.uniform(0.85, 1.2, len(C))
    order = C[:, 2] + rng.uniform(-0.35, 0.35, len(C)) * size
    own = rng.uniform(-1, 1, len(C))
    out = np.zeros((len(P), 3))
    for a in range(0, len(P), 12000):
        p, n = P[a:a + 12000], N[a:a + 12000]
        d2 = ((p[:, None] - C[None]) ** 2).sum(-1)
        near = np.argpartition(d2, min(18, len(C) - 1), 1)[:, :18]
        v = p[:, None] - C[near]
        t = (v * D[near]).sum(-1) / L[near] + 0.5  # 0 at the stalk, 1 at the tip
        s = (v * S[near]).sum(-1) / L[near]
        w = 0.40 * np.sqrt(np.clip(1 - ((np.clip(t, 0, 1) - 0.52) / 0.52) ** 2, 0, 1)) * (1 - 0.12 * np.clip(t, 0, 1))
        edge = np.where((t > 0) & (t < 1), w - np.abs(s), -0.2)
        edge = np.where((n[:, None] * M[near]).sum(-1) > 0.2, edge, -1)
        rank = np.where(edge > 0, order[near], -1e9)
        top = np.argmax(rank, 1)
        r = np.arange(len(p))
        got = rank[r, top] > -1e8
        g, tt, ss, ee = near[r, top], t[r, top], s[r, top], edge[r, top]
        over = np.where((order[near] > order[g][:, None]) & (edge > -0.12), edge, -0.12).max(1)  # a leaf just above throws a soft shade
        lit = 0.55 * (np.clip(tt, 0, 1) - 0.5) + 0.16 * own[g] - 0.30 * (over + 0.12) / 0.12 * (over < 0)
        lit += 0.13 * (1 - ease(0.0, 0.07, ee)) * ease(0.45, 0.8, tt)  # a light lip round the tip
        lit -= 0.10 * (1 - ease(0.008, 0.03, np.abs(ss))) * ease(0.05, 0.2, tt) * (1 - ease(0.7, 0.85, tt))  # the middle rib
        lit = np.where(got, lit, -0.42)
        k = contrast * (0.30 + 0.70 * ease(0.35, 0.65, noise(p, size * 4.2, seed)))  # leaves show in places and rest elsewhere
        out[a:a + 12000] = ramp(stops, T[a:a + 12000] + 0.36 * k * lit + 0.05 * (noise(p, size * 6, seed + 5) - 0.5))
    return out


def unwrap(V, F):
    """Islands over the whole square, packed; one uv per triangle corner."""
    me = bpy.data.meshes.new("uv")
    me.from_pydata(V.tolist(), [], F.tolist())
    o = bpy.data.objects.new("uv", me)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    for q in bpy.context.scene.objects:
        if q.name in bpy.context.view_layer.objects:
            q.select_set(q == o)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.012, area_weight=0.4)
    bpy.ops.object.mode_set(mode="OBJECT")
    uv = np.array([q.uv[:] for q in me.uv_layers[0].data]).reshape(-1, 3, 2)
    vi = np.array([l.vertex_index for l in me.loops]).reshape(-1, 3)
    bpy.data.objects.remove(o, do_unlink=True)
    return uv, vi


def points(V, N, uv, F, size):
    """Place and normal of every texel; texels outside the islands take their neighbour's."""
    P, M, on = np.zeros((size[1], size[0], 3)), np.zeros((size[1], size[0], 3)), np.zeros((size[1], size[0]), bool)
    q = uv * np.array([size[0], size[1]]) - 0.5
    for t in range(len(F)):
        a, b, c = q[t]
        det = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(det) < 1e-9:
            continue
        lo = np.maximum(np.floor(q[t].min(0)).astype(int) - 1, 0)
        hi = np.minimum(np.ceil(q[t].max(0)).astype(int) + 2, size)
        x, y = np.meshgrid(np.arange(lo[0], hi[0]), np.arange(lo[1], hi[1]))
        w1 = ((x - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (y - a[1])) / det
        w2 = ((b[0] - a[0]) * (y - a[1]) - (x - a[0]) * (b[1] - a[1])) / det
        w0 = 1 - w1 - w2
        e = -0.02
        m = (w0 >= e) & (w1 >= e) & (w2 >= e)
        w = np.stack([w0[m], w1[m], w2[m]], 1)
        yy, xx = y[m], x[m]
        P[yy, xx], M[yy, xx], on[yy, xx] = w @ V[F[t]], w @ N[F[t]], True
    for _ in range(12):  # margin
        for ax, st in ((0, 1), (0, -1), (1, 1), (1, -1)):
            m = ~on & np.roll(on, st, ax)
            P[m], M[m] = np.roll(P, st, ax)[m], np.roll(M, st, ax)[m]
            on = on | m
    return P, M / np.maximum(np.linalg.norm(M, axis=-1, keepdims=True), 1e-9), on


CACHE = {}


def painted(name, *a):
    """The skin with its picture. Kept in the temporary folder: painting takes seconds, and
    most runs change something else. The key holds the code and every number that goes in."""
    masses, tris, leaf, seed, voxel, floor, stops, soft, w, h = a
    code = "".join(inspect.getsource(f) for f in (skin, normals, dist, light, leafy, scatter, flow, noise, unwrap, points, ramp, ease, painted))
    path = os.path.join(tempfile.gettempdir(), "lowpoly-nature-" + hashlib.sha1((code + repr((name, a))).encode()).hexdigest()[:16] + ".npz")
    if os.path.exists(path):
        q = np.load(path)
        return [q[k] for k in ("V", "F", "N", "uv", "vi", "col")]
    V, F = skin(masses, tris, voxel, soft, floor)
    N = normals(V, F)
    uv, vi = unwrap(V, F)
    P, M, on = points(V, N, uv, vi, (2 * w, 2 * h))
    q, m = P[on], M[on]
    col = np.tile(rgb("#58994A"), (2 * h, 2 * w, 1))
    col[on] = leafy(q, m, light(q, m, masses, V[:, 2].min(), V[:, 2].max()), V, F, N, leaf, seed, stops)
    col = col.reshape(h, 2, w, 2, 3).mean((1, 3))[::-1]
    np.savez(path, V=V, F=F, N=N, uv=uv, vi=vi, col=col)
    return V, F, N, uv, vi, col


def foliage(name, plant, masses, tris, leaf, seed, clusters=(), size=None, voxel=0.3, floor=None, stops=GREEN, where=None, soft=5):
    """Skin, painted leaves and modelled leaf clusters. clusters: how many, leaves in each, length."""
    x, y, w, h = RECT[name]
    V, F, N, uv, vi, CACHE[name] = painted(name, masses, tris, leaf, seed, voxel, floor, stops, soft, w, h)
    low, high = V[:, 2].min(), V[:, 2].max()
    C = V[vi].reshape(-1, 3)
    plant.add([Vector(c) for c in C], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(vi))],
              [((x + w * a) / PX, 1 - (y + h - h * b) / PX) for a, b in uv.reshape(-1, 2)], [Vector(n) for n in N[vi].reshape(-1, 3)])
    if clusters:
        many, each, L = clusters
        A, B = scatter(V, F, N, L * 1.15, seed + 9)
        fit = np.array([(-0.60 < b[2] < 0.90) and (where is None or where(a, b)) for a, b in zip(A, B)])
        A, B = A[fit], B[fit]
        DD = dist(A, masses)
        kk = np.argmin(DD, -1)
        zz = np.array([(a[2] - masses[k][0][2]) / masses[k][1][2] for a, k in zip(A, kk)])
        rim = 0.9 * np.exp(-((zz + 0.30) / 0.35) ** 2) + 0.35 * np.exp(-((zz - 0.75) / 0.25) ** 2)  # the skirt of a mass first, then its shoulder
        rng = np.random.default_rng(seed + 4)
        # clusters keep company: they thin out where the noise is low
        want = -(rim + 0.6 * noise(A, L * 5, seed) + 0.25 * rng.random(len(A)))
        side = ((np.arctan2(A[:, 1], A[:, 0]) / (2 * np.pi) + 0.5) * 8).astype(int) % 8  # no side goes bare: each gets its share
        rank = np.array([np.sum((side == k) & (want < q)) for k, q in zip(side, want)])
        pick = np.lexsort((want, rank))[:many]
        A, B = A[pick], B[pick]
        D = flow(A, B, seed + 11, 0.3)
        T = light(A, B, masses, low, high)
        for a, n, d, t in zip(A, B, D, T):
            spread = [(j - (each - 1) / 2) * 0.80 + rng.normal(0, 0.12) for j in range(each)]
            for j in sorted(range(each), key=lambda j: -abs(spread[j])):
                leaf_on(plant, Vector(a), Vector(n), Vector(d), spread[j], L * rng.uniform(0.85, 1.12), t + rng.uniform(-0.06, 0.07), 0.02 + 0.03 * (1 - abs(spread[j])), stops)
    return V


def leaf_on(plant, at, n, d, turn, L, tone, lift, stops=GREEN, tiles="leaf", count=6):
    """A broad rounded leaf lying on the skin, its tip a little raised."""
    s = n.cross(d)
    d, s = d * math.cos(turn) + s * math.sin(turn), s * math.cos(turn) - d * math.sin(turn)
    k = min(count - 1, max(0, int(tone * count)))
    P = lambda t, up: at + d * L * t + n * (lift + up * L)
    rows = [(P(-0.10, -0.08), 0.18 * L, 0, 0.0), (P(0.34, 0.06), 0.38 * L, 0, 0.38), (P(0.74, 0.085), 0.335 * L, 0, 0.74), (P(0.94, 0.06), 0.18 * L, 0, 0.93), (P(1.0, 0.045), 0, 0, 1.0)]
    near = [(n + s * q * 0.30 + d * 0.15).normalized() for q in (-1, 1)]
    plant.petal(f"{tiles}{k}", rows, s, near * 4 + [(n + d * 0.4).normalized()], lean=n)


# ---- the plants

CROWN = [((0, 0, 8.8), (4.3, 4.0, 3.0)), ((-3.6, -0.8, 7.8), (2.7, 2.6, 2.1)), ((3.5, -1.1, 8.1), (2.8, 2.6, 2.2)), ((0.6, 3.3, 7.9), (2.9, 2.5, 2.1)), ((-0.6, -3.2, 7.6), (2.7, 2.3, 1.9)),
         ((-2.2, 0.7, 10.3), (2.7, 2.6, 2.0)), ((2.1, -0.6, 10.7), (2.7, 2.6, 2.0)), ((-3.2, 2.3, 8.5), (2.1, 2.1, 1.7)), ((3.3, 2.1, 9.2), (2.1, 2.1, 1.8)), ((0.0, 1.0, 11.6), (2.2, 2.1, 1.5)), ((1.6, -3.2, 9.0), (1.9, 1.7, 1.5))]
BUSH = [((0, 0, 1.0), (1.45, 1.35, 1.15)), ((-0.95, -0.15, 0.85), (1.0, 1.05, 0.95)), ((0.95, -0.10, 0.95), (1.05, 1.05, 1.0)), ((0.25, -0.85, 0.70), (0.95, 0.75, 0.75)), ((0.1, 0.3, 1.55), (0.95, 0.9, 0.75)), ((-0.35, 0.85, 0.75), (0.95, 0.75, 0.8))]
HEDGE = [((x, y, z), (rx, 0.92 + 0.05 * k, h)) for k, (x, y, z, rx, h) in enumerate(((-1.75, 0.02, 1.25, 0.95, 1.40), (-0.85, -0.07, 1.30, 0.95, 1.46), (0.05, 0.05, 1.27, 0.95, 1.40), (0.95, -0.04, 1.32, 0.95, 1.48), (1.75, 0.03, 1.25, 0.95, 1.41)))] + [((0, 0, 0.8), (2.35, 0.98, 1.0))]


def tree_crown(p):
    foliage("TreeCrown", p, CROWN, 1100, 1.05, 3, (62, 3, 0.92), voxel=0.32)


def bush(p):
    foliage("Bush", p, BUSH, 420, 0.50, 5, (24, 3, 0.52), voxel=0.14, floor=0.0)


def hedge(p):
    """One length, 3.3 along x; the next one overlaps it by a round end."""
    foliage("Hedge", p, HEDGE, 420, 0.50, 7, (22, 3, 0.50), voxel=0.15, floor=0.0, where=lambda a, n: abs(a[0]) < 1.75)


def tree_trunk(p):
    """Chunky, tapered and a little bent, with four soft roots and two forks inside the crown."""
    st = [(-0.25, 1.62, 0.24), (0.10, 1.36, 0.21), (0.50, 1.06, 0.14), (1.25, 0.86, 0.06), (2.7, 0.72, 0.03), (4.3, 0.66, 0.02), (6.2, 0.62, 0.0)]
    sides = 16
    V, uv, F = [], [], []
    for k, (z, r, root) in enumerate(st):
        bend = 0.22 * math.sin(z * 0.42)
        for i in range(sides + 1):
            g = math.tau * i / sides
            q = r * (1 + root * math.cos(4 * g + 0.6) + 0.03 * math.sin(3 * g + z))
            V.append((bend + q * math.cos(g), 0.6 * bend + q * math.sin(g), z))
            uv.append(p.tile("Bark", i / sides, z / 6.4))
    for k in range(len(st) - 1):
        for i in range(sides):
            a, b = k * (sides + 1) + i, (k + 1) * (sides + 1) + i
            F += [(a, a + 1, b + 1), (a, b + 1, b)]
    N = [Vector() for _ in V]
    for f in F:
        n = (Vector(V[f[1]]) - Vector(V[f[0]])).cross(Vector(V[f[2]]) - Vector(V[f[0]]))
        for i in f:
            N[i] += n
    for k in range(len(st)):  # one normal where the picture closes
        a, b = k * (sides + 1), k * (sides + 1) + sides
        N[a] = N[b] = N[a] + N[b]
    p.add(V, F, uv, N)
    for s, y in ((-1, 0.3), (1, -0.25)):
        p.tube("Bark", [((0.15, 0.1, 4.2), 0.42), ((s * 1.1, y * 1.6, 5.7), 0.34), ((s * 1.9, y * 3, 7.0), 0.24)], 7, (0.5, 1.0))


def mound(p, at, r, n, L, tiles, count, low=-0.1):
    """Leafy volume under blossoms: a dark core wrapped in rounded leaves."""
    c = Vector(at)
    p.blob("core", at, [q * 0.70 for q in r], 1)
    for i in range(n):
        z = 0.98 - (0.98 - low) * (i + 0.5) / n
        q, g = math.sqrt(1 - z * z), i * 2.39996 + p.rng.uniform(-0.2, 0.2)
        d = Vector((q * math.cos(g), q * math.sin(g), z))
        m = Vector((d.x / r[0], d.y / r[1], d.z / r[2])).normalized()
        out = Vector((math.cos(g), math.sin(g), 0))
        f = (out * 0.7 + Vector((0, 0, -0.6)))
        f = (f - m * f.dot(m)).normalized()
        o = c + Vector((d.x * r[0], d.y * r[1], d.z * r[2])) * (0.86 if z < 0.75 else 0.74) - out * 0.3 * L * max(0, z - 0.4)
        leaf_on(p, o, m, f, p.rng.uniform(-0.4, 0.4), L * p.rng.uniform(0.85, 1.15), 0.30 + 0.62 * max(0, z) + p.rng.uniform(-0.1, 0.1), 0.02, tiles=tiles, count=count)


def frame(up, turn=0.0):
    """Two axes across a flower that looks along up."""
    up = Vector(up).normalized()
    a = up.cross(Vector((0.01, 1, 0))).normalized()
    b = up.cross(a)
    return up, a * math.cos(turn) + b * math.sin(turn), b * math.cos(turn) - a * math.sin(turn)


def spots(p, n, r, tall, squash=1.0):
    """Places in a natural clump: one leader near the middle, others round it, all unlike."""
    out = []
    for i in range(n):
        g = i * 2.39996 + p.rng.uniform(-0.35, 0.35)
        q = r * math.sqrt((i + 0.25) / n)
        out.append((q * math.cos(g), q * squash * math.sin(g), p.rng.uniform(*tall) * (1.06 - 0.22 * q / r)))
    return out


def stalk(p, x, y, h, out=0.14, r=0.055, tile="stem", sides=4):
    top = Vector((x * (1 + out), y * (1 + out), h))
    p.tube(tile, [((x * 0.55, y * 0.55, 0), r * 1.15), ((x * 0.95, y * 0.95, h * 0.55), r), (top, r * 0.9)], sides)
    return top


def blade(p, at, g, L, w, arch, tile="blade", rise=0.9, tip=1.0):
    """A substantial leaf that rises from the ground and bends outwards."""
    d, s = Vector((math.cos(g), math.sin(g), 0)), Vector((-math.sin(g), math.cos(g), 0))
    c = Vector(at)
    P = lambda t: c + d * L * (0.10 * t + arch * t * t) + Vector((0, 0, L * rise * (t - 0.42 * tip * t * t)))
    up = lambda t: (Vector((0, 0, 1)) - d * (rise * 0.9 * (1 - t))).normalized()
    rows = [(P(0), w * 0.45, 0.02, 0.0), (P(0.35), w, 0.10 * w, 0.35), (P(0.70), w * 0.92, 0.08 * w, 0.7), (P(0.93), w * 0.45, 0.02, 0.92), (P(1.0), 0, 0, 1.0)]
    n = [(up(t) + s * q * 0.3).normalized() for t in (0, 0.35, 0.7, 0.93) for q in (-1, 0, 1)] + [up(1.0)]
    p.petal(tile, rows, s, n, cols=2, lean=up(0.5))


def daisy(p):
    for i in range(7):
        blade(p, (0, 0, 0.02), i * 0.9 + p.rng.uniform(-0.2, 0.2), p.rng.uniform(0.55, 0.75), 0.17, 0.75, rise=0.55)
    for i, (x, y, h) in enumerate(spots(p, 6, 0.62, (0.85, 1.35))):
        top = stalk(p, x, y, h)
        up, a, b = frame((x * 0.5, y * 0.5 - 0.30, 1.0), i * 0.7)
        R = 0.36 * p.rng.uniform(0.92, 1.1)
        for j in range(12):
            g = math.tau * j / 12
            d = a * math.cos(g) + b * math.sin(g)
            s = b * math.cos(g) - a * math.sin(g)
            z = 0.012 * (j % 2)
            q = lambda t, h: top + d * R * t + up * (h + z)
            p.petal("daisy", [(q(0.20, 0.02), 0.045, 0, 0.0), (q(0.62, 0.06), 0.088, 0, 0.55), (q(0.92, 0.045), 0.070, 0, 0.88), (q(1.02, 0.03), 0, 0, 1.0)], s, [(up + d * 0.25).normalized()] * 7)
        p.blob("heart", top + up * 0.05, (0.13, 0.13, 0.10), 1)


def tulip(p):
    for i, (x, y, h) in enumerate(spots(p, 5, 0.60, (1.05, 1.5))):
        top = stalk(p, x, y, h, 0.12, 0.065)
        up, a, b = frame((x * 0.22, y * 0.22, 1.0), i * 1.1)
        k = p.rng.uniform(0.92, 1.08)
        for ring in (0, 1):  # three petals inside, three outside between them
            for j in range(3):
                g = math.tau * (j + 0.5 * ring) / 3
                d, s = a * math.cos(g) + b * math.sin(g), b * math.cos(g) - a * math.sin(g)
                r = 0.92 if ring == 0 else 1.0
                q = lambda t, z: top + (d * t * r + up * z) * k
                rows = [(q(0.03, -0.03), 0.09 * k, 0, 0.0), (q(0.245, 0.10), 0.245 * k, -0.07, 0.25), (q(0.29, 0.34), 0.26 * k, -0.08, 0.6), (q(0.245, 0.55), 0.19 * k, -0.05, 0.88), (q(0.225, 0.615 + 0.02 * ring), 0, 0, 1.0)]
                n = [(d + s * w * 0.75 + up * u).normalized() for u in (-0.7, -0.2, 0.05, 0.25) for w in (-1, 0, 1)] + [(d + up * 0.5).normalized()]
                p.petal("tulip", rows, s, n, cols=2, lean=d)
        for j in range(2):
            blade(p, (x * 0.6, y * 0.6, 0), math.atan2(y, x) + (1 if j else -1) * p.rng.uniform(0.7, 1.4), h * p.rng.uniform(0.62, 0.80), 0.17, 0.32, "blade_pale", rise=1.05, tip=0.9)


def pansy(p):
    mound(p, (0, 0, 0.10), (0.78, 0.70, 0.42), 20, 0.40, "pansyleaf", 2)
    for i, (x, y, h) in enumerate(spots(p, 6, 0.66, (0.62, 0.78))):
        top = Vector((x * 1.12, y * 1.12 - 0.04, h))
        p.tube("stem", [((x * 0.7, y * 0.7, 0.2), 0.045), (top, 0.04)], 5)
        look = Vector((x * 0.9, y * 0.9 - 0.75, 0.80)).normalized()
        side = Vector((0, 0, 1)).cross(look).normalized()
        upw = look.cross(side)
        R = 0.30 * p.rng.uniform(0.94, 1.1)
        # two petals behind, one at each side, a broad one below that carries the face
        for g, L, w, z, tile in ((62, 1.0, 0.60, 0.0, "pansy"), (118, 1.0, 0.60, 0.012, "pansy"), (178, 0.95, 0.56, 0.030, "pansy_face"), (2, 0.95, 0.56, 0.036, "pansy_face"), (270, 1.02, 0.74, 0.052, "pansy_face")):
            g = math.radians(g)
            d, s = side * math.cos(g) + upw * math.sin(g), upw * math.cos(g) - side * math.sin(g)
            q = lambda t, h: top + d * R * L * t + look * (z + h)
            rows = [(q(-0.06, 0), 0.10 * R, 0, 0.0), (q(0.42, 0.035), w * R * 0.92, 0, 0.42), (q(0.78, 0.03), w * R, 0, 0.75), (q(1.0, 0.005), w * R * 0.55, 0, 0.95), (q(1.06, -0.005), 0, 0, 1.0)]
            p.petal(tile, rows, s, [(look + d * 0.22).normalized()] * 9)
        p.blob("heart", top + look * 0.07, 0.042, 1)


def rose(p):
    mound(p, (0, 0, 0.46), (0.88, 0.82, 0.68), 34, 0.46, "roseleaf", 2, low=-0.5)
    for i, (x, y, h) in enumerate(((0.02, -0.05, 1.22), (-0.60, -0.34, 0.95), (0.58, -0.40, 0.93), (0.10, 0.62, 0.98))):
        up, a, b = frame((x * 0.7, y * 0.7 - 0.12, 1.0), i * 1.3)
        top = Vector((x, y, h - 0.10))
        k = p.rng.uniform(0.95, 1.12) * 1.08
        p.blob("rose_in", top + up * 0.15 * k, (0.105 * k, 0.105 * k, 0.16 * k), 1)
        for n, r, z, w, open_, tw in ((3, 0.12, 0.29, 0.15, 0.00, 0.0), (4, 0.20, 0.27, 0.185, 0.05, 0.5), (5, 0.275, 0.215, 0.205, 0.13, 0.2)):
            for j in range(n):
                g = math.tau * (j + tw) / n
                d, s = a * math.cos(g) + b * math.sin(g), b * math.cos(g) - a * math.sin(g)
                q = lambda t, zz: top + (d * t + up * zz) * k
                rows = [(q(0.03, 0.0), 0.05 * k, 0, 0.0), (q(r * 0.86, z * 0.42), w * 0.92 * k, -0.045, 0.42), (q(r, z * 0.85), w * k, -0.05, 0.8), (q(r + open_ * 0.9, z), w * 0.66 * k, -0.02, 0.96), (q(r + open_ * 1.15, z + 0.012), 0, 0, 1.0)]
                nn = [(d + s * w2 * 0.6 + up * u).normalized() for u in (-0.6, 0.0, 0.35, 0.9) for w2 in (-1, 0, 1)] + [(d + up).normalized()]
                p.petal("rose", rows, s, nn, cols=2, lean=d)


def hyacinth(p):
    for i in range(8):
        blade(p, (0.12 * math.cos(i * 2.4), 0.12 * math.sin(i * 2.4), 0), i * 0.8 + p.rng.uniform(-0.2, 0.2), p.rng.uniform(0.75, 1.0), 0.13, 0.42, "blade", rise=0.95)
    for i, (x, y, h) in enumerate(((0.02, 0.02, 1.42), (-0.46, -0.20, 1.14), (0.44, -0.26, 1.2))):
        base = Vector((x * 0.7, y * 0.7, 0))
        tip = Vector((x * 1.1, y * 1.1, h))
        p.tube("stem", [(base, 0.075), (base.lerp(tip, 0.5), 0.07), (tip - Vector((0, 0, 0.04)), 0.05)], 5)
        body = [(base.lerp(tip, t), r) for t, r in ((0.36, 0.05), (0.44, 0.15), (0.72, 0.15), (0.93, 0.10), (1.0, 0.02))]
        p.tube("bud", body, 6)
        n = 17
        for j in range(n):  # little stars wound round the stalk, smaller towards the tip
            t = 0.42 + 0.56 * (j + 0.5) / n
            g = j * 2.39996 + i
            out = Vector((math.cos(g), math.sin(g), 0.25 + 0.9 * max(0, t - 0.8) * 4)).normalized()
            r = 0.155 * (1 - 0.40 * ease(0.7, 1.0, t))
            c = base.lerp(tip, t) + out * (0.175 * (1 - 0.35 * ease(0.75, 1.0, t)))
            _, a, b = frame(out, g)
            V, uv = [c - out * 0.03], [p.tile("hyacinth", 0.5, 0.0)]
            for m in range(10):
                f = math.tau * m / 10
                q = 1.0 if m % 2 == 0 else 0.76
                V.append(c + (a * math.cos(f) + b * math.sin(f)) * r * q + out * (0.045 if m % 2 == 0 else 0.035))
                uv.append(p.tile("hyacinth", 0.5 + 0.4 * math.cos(f), q))
            p.add(V, [(0, 1 + m, 1 + (m + 1) % 10) for m in range(10)], uv, [out] + [(out + (v - c) * 1.5).normalized() for v in V[1:]])


def lavender(p):
    mound(p, (0, 0, 0.12), (0.62, 0.58, 0.46), 22, 0.42, "sage", 2)
    for i, (x, y, h) in enumerate(spots(p, 11, 0.50, (1.15, 1.65))):
        top = stalk(p, x, y, h - 0.58, 0.22, 0.036, sides=3)
        up = Vector((x * 0.28, y * 0.28, 1.0)).normalized()
        prof = [(0.0, 0.04), (0.08, 0.120), (0.20, 0.080), (0.29, 0.125), (0.41, 0.075), (0.49, 0.095), (0.61, 0.015)]
        p.tube("lavender", [(top + up * t, r) for t, r in prof], 5)


def tuft(p):
    """A small clump of broad, round-tipped grass."""
    for i in range(9):
        g = i * 2.39996 + p.rng.uniform(-0.3, 0.3)
        q = 0.16 * math.sqrt(i / 9)
        d, s = Vector((math.cos(g), math.sin(g), 0)), Vector((-math.sin(g), math.cos(g), 0))
        L = p.rng.uniform(0.42, 0.68) * (1.1 - 0.3 * i / 9)
        c = Vector((q * math.cos(g), q * math.sin(g), -0.02))
        P = lambda t: c + d * L * 0.62 * t * t + Vector((0, 0, L * (t - 0.18 * t * t)))
        rows = [(P(0), 0.055, 0, 0.0), (P(0.5), 0.090, 0, 0.5), (P(0.80), 0.082, 0, 0.80), (P(0.95), 0.046, 0, 0.95), (P(1), 0, 0, 1.0)]
        p.petal("tuft", rows, s, [Vector((d.x * 0.35, d.y * 0.35, 1)).normalized()] * 9)


def cover(p):
    """Low leafy growth that closes the ground between the flowers of a bed."""
    for i in range(26):
        g, q = i * 2.39996 + p.rng.uniform(-0.3, 0.3), 0.95 * math.sqrt((i + 0.3) / 26)
        out = Vector((math.cos(g), math.sin(g), 0))
        rise = 0.30 * (1 - q * q) + 0.05
        n = Vector((out.x * 0.55 * q, out.y * 0.55 * q, 1)).normalized()
        d = (out - n * out.dot(n)).normalized()
        leaf_on(p, Vector((q * math.cos(g), 0.85 * q * math.sin(g), rise)) - d * 0.15, n, d, p.rng.uniform(-0.5, 0.5), p.rng.uniform(0.36, 0.50), 0.55 - 0.40 * q + p.rng.uniform(-0.12, 0.12), 0.02, tiles="pansyleaf", count=2)


def pebbles(p):
    for x, y, r in ((0, 0, 0.17), (0.34, 0.12, 0.11), (-0.22, 0.26, 0.09), (0.10, -0.32, 0.13)):
        p.blob("stone", (x, y, r * 0.18), (r * 1.25, r, r * 0.55), 1)


PLANTS = {"TreeCrown": tree_crown, "TreeTrunk": tree_trunk, "Bush": bush, "Hedge": hedge, "Daisy": daisy, "Tulip": tulip, "Pansy": pansy, "Rose": rose, "Hyacinth": hyacinth, "Lavender": lavender, "Tuft": tuft, "Cover": cover, "Pebbles": pebbles}
PETALS = {"Daisy": "#FFFDF5", "Tulip": "#F08C93", "Pansy": "#B79BE0", "Rose": "#EE9FB0", "Hyacinth": "#8FA8E6", "Lavender": "#A78DD6"}


HINGE = {"TreeCrown": 5.4}  # height the wind turns a piece about; the others bend from the ground


def build(name, seed=4):
    p = Plant(name, seed)
    PLANTS[name](p)
    return p.finish()


# ---- the painted tiles

def paint_tile(name, u, v):
    """Colour and tint share of a small tile; u across, v from the stalk to the tip."""
    s = np.abs(2 * u - 1)
    grey = lambda t: (np.clip(t, 0, 1)[..., None] * np.ones(3), np.ones_like(u))
    green = lambda stops, t: (ramp(stops, t), np.zeros_like(u))
    leaf = lambda base: base + 0.17 * (v - 0.5) + 0.12 * ease(0.62, 0.95, s) * ease(0.3, 0.8, v) - 0.10 * (1 - ease(0.03, 0.12, s)) * (1 - ease(0.75, 0.95, v))
    vein = 0.05 * ease(0.75, 1.0, np.sin((v * 5.5 - s * 1.6) * math.tau) * 0.5 + 0.5) * ease(0.1, 0.3, s) * (1 - ease(0.8, 1.0, s))
    if name[:4] == "leaf":
        return green(GREEN, leaf(0.20 + 0.135 * int(name[4])))
    if name.startswith("roseleaf"):
        return green(GREEN, leaf(0.26 + 0.22 * int(name[-1])) - vein)
    if name.startswith("pansyleaf"):
        return green(GREEN, leaf(0.40 + 0.22 * int(name[-1])) - vein)
    if name.startswith("sage"):
        return green(SAGE, leaf(0.40 + 0.28 * int(name[-1])))
    if name == "core":
        return green(GREEN, 0.10 + 0.25 * v)
    if name == "stem":
        return green(GREEN, 0.34 + 0.32 * v)
    if name in ("blade", "blade_pale"):
        t = 0.24 + 0.42 * v + 0.10 * ease(0.6, 0.95, s) - 0.10 * (1 - ease(0.03, 0.12, s))
        return green(GREEN if name == "blade" else SAGE, t + (0.10 if name == "blade_pale" else 0))
    if name == "tuft":
        return green(GREEN, 0.40 + 0.46 * v)
    if name in ("heart", "heart_pale"):
        dots = 0.10 * ease(0.2, 0.9, np.sin(u * 26) * np.sin(v * 34))
        return ramp([(0, "#C98A34"), (0.5, "#EDB74D"), (1, "#FBDD84")], 0.10 + 0.75 * v + dots), np.zeros_like(u)
    if name == "stone":
        return ramp([(0, "#9C9184"), (0.5, "#C4B8A6"), (1, "#E4DAC8")], 0.15 + 0.75 * v), np.zeros_like(u)
    if name == "soil":
        return ramp([(0, "#7E5A40"), (1, "#A67C59")], 0.5 + 0.0 * v), np.zeros_like(u)
    streak = 0.035 * np.cos(s * 9.5)
    if name == "daisy":
        return grey(0.84 + 0.16 * ease(0.0, 0.5, v) - 0.05 * (1 - ease(0.0, 0.2, s)) * (1 - v))
    if name == "tulip":
        return grey(0.70 + 0.24 * ease(0.0, 0.55, v) + 0.06 * ease(0.55, 1, v) + streak - 0.06 * (1 - ease(0.0, 0.16, s)))
    if name == "rose":
        return grey(0.66 + 0.26 * ease(0.1, 0.8, v) + 0.08 * ease(0.82, 1.0, v))
    if name == "rose_in":
        return grey(0.62 + 0.20 * v + 0.05 * np.sin(u * 9 + v * 8))
    if name == "hyacinth":
        return grey(0.76 + 0.24 * ease(0.1, 0.8, v) - 0.04 * (1 - ease(0.0, 0.2, s)))
    if name == "lavender":
        return grey(0.74 + 0.18 * v + 0.08 * np.cos(v * math.tau * 4 - 0.6))
    if name == "bud":
        return grey(0.60 + 0.16 * v)
    if name in ("pansy", "pansy_face"):
        c, a = grey(0.76 + 0.24 * ease(0.15, 0.9, v) + 0.5 * streak)
        if name == "pansy_face":  # a dark velvet blotch with fingers, gold at the throat
            m = 1 - ease(-0.05, 0.07, v - 0.52 - 0.07 * np.cos(u * math.tau * 3.5) + 0.35 * s ** 2)
            g = 1 - ease(0.10, 0.20, v)
            c = c * (1 - m[..., None]) + rgb("#5B3B73") * m[..., None]
            c = c * (1 - g[..., None]) + rgb("#F0BE55") * g[..., None]
            a = a * (1 - np.maximum(m, g))
        return c, a
    raise KeyError(name)


def paint_bark():
    """Broad soft ridges that lean a little, no hard black grain; seamless round the trunk."""
    x, y, w, h = RECT["Bark"]
    u, v = np.meshgrid((np.arange(w) + 0.5 - 3) / (w - 6), 1 - (np.arange(h) + 0.5 - 3) / (h - 6))
    g = u * math.tau
    wave = 1.1 * np.sin(v * 7 + np.sin(g) * 0.9) + 0.6 * np.sin(v * 13 + 2 * g)
    r = 0.5 + 0.5 * np.cos(g * 7 + wave)
    t = 0.40 + 0.26 * ease(0.1, 0.75, r) - 0.16 * (1 - ease(0.0, 0.16, r)) + 0.05 * np.cos(g * 3 + 2 * np.sin(v * 5))
    t = t - 0.20 * ease(0.62, 0.95, v) - 0.10 * (1 - ease(0.0, 0.10, v))  # under the crown and at the soil it is darker
    c = ramp(BARK, t)
    moss = (0.45 * (1 - ease(0.03, 0.17, v + 0.05 * np.sin(g * 4 + 1))))[..., None]
    return c * (1 - moss) + rgb("#7E9A55") * moss


def _png(path, img):
    a = (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)
    h, w, c = a.shape
    raw = b"".join(b"\x00" + a[y].tobytes() for y in range(h))
    chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6 if c == 4 else 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def sheet():
    """Write the nature sheet. Every foliage skin must have been built before."""
    img = np.zeros((PX, PX, 4))
    img[..., :3] = rgb("#58994A")
    for name, col in CACHE.items():
        x, y, w, h = RECT[name]
        img[y:y + h, x:x + w, :3] = col
    x, y, w, h = RECT["Bark"]
    img[y:y + h, x:x + w, :3] = paint_bark()
    for name in TILES:
        x, y, w, h = RECT[name]
        u, v = np.meshgrid(np.clip((np.arange(w) + 0.5 - 3) / (w - 6), 0, 1), np.clip(1 - (np.arange(h) + 0.5 - 3) / (h - 6), 0, 1))
        c, a = paint_tile(name, u, v)
        img[y:y + h, x:x + w, :3], img[y:y + h, x:x + w, 3] = c, a
    path = os.path.join(FOLDER, "nature.png")
    _png(path, img)
    for i in bpy.data.images:
        if i.name == "nature_raw":
            i.filepath = path
            i.reload()
    return path


def material(tint="#FFFFFF"):
    """The sheet with a TintMask colour, as Roblox mixes it: on sRGB numbers, by alpha."""
    key = "LP_Nature_" + tint
    if key in bpy.data.materials:
        return bpy.data.materials[key]
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = 1, 0
    img = bpy.data.images.get("nature_raw")
    if img is None:
        path = os.path.join(FOLDER, "nature.png")
        if not os.path.exists(path):
            _png(path, np.ones((8, 8, 4)))
        img = bpy.data.images.load(path)
        img.name = "nature_raw"
    img.colorspace_settings.name, img.alpha_mode = "Non-Color", "CHANNEL_PACKED"
    t = n.new("ShaderNodeTexImage")
    t.image = img
    mix = n.new("ShaderNodeMix")
    mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
    l.new(t.outputs["Alpha"], mix.inputs["Factor"])
    l.new(t.outputs["Color"], mix.inputs[6])
    mix.inputs[7].default_value = (*rgb(tint), 1)
    g = n.new("ShaderNodeGamma")
    g.inputs["Gamma"].default_value = 2.2
    l.new(mix.outputs[2], g.inputs["Color"])
    l.new(g.outputs["Color"], b.inputs["Base Color"])
    return m
