"""Hand-painted plush cloth: one small picture per toy, painted from its shape.

The palette sheets colour a face by looking up one strip, so paint can only be
as fine as the mesh. Here the finished mesh is unwrapped and every texel gets
its own colour from where it lies on the toy, so markings, blush and shading
don't need vertices, and shape and paint can be judged and changed separately.

    look = velvet.Look(p, parts)                 # after the last piece, before p.scale
    look.cloth("body", "periwinkle")             # a solid cloth on a part of the skin
    look.cloth("body", "cream", where=lambda q: 0.3 - q.z)   # > 0 inside, soft painted edge
    look.stripe("body", "caramel", points, width)            # a curved, tapering band
    look.glow(point, radius, 0.1)                # broad light on a crown, < 0 a soft shadow
    look.blush(point, radius, "#EFA9A6", 0.5)
    look.gingham("body", "cherry", "cream", where)           # printed cloth: checks, flowers, berries
    look.flower("body", point, 0.05, "milk", "butter")
    look.berry("body", point, 0.06, "berry", "leaf")

What the paint does, always gently: light from straight above (toys turn), a
warm light and cooler shadow end of each ramp, contact shading where volumes
meet, broad cloudy tone and a very faint, low-frequency nap. No fur, no pores.
"""

import math
import os
import struct
import zlib
from types import SimpleNamespace

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from . import config
from .plush import UP

SIZE = 512
REST, PART = "lp_rest", "lp_part"
WARM, COOL = np.array([1.0, 0.84, 0.66]), np.array([0.74, 0.78, 1.0])


def _rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i : i + 2], 16) / 255 for i in (0, 2, 4)])


def smooth(a, b, x):
    t = np.clip((x - a) / ((b - a) or 1e-9), 0, 1)
    return t * t * (3 - 2 * t)


def _hash(i, j, k, seed):
    n = (i * 374761393 + j * 668265263 + k * 2147483647 + seed * 1274126177) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


def clouds(q, size, seed=0):
    """Soft noise, -1..1, whose blotches are about `size` wide (a number or x, y, z)."""
    c = q / np.asarray(size, float) + 100.0
    i = np.floor(c).astype(np.int64)
    f = c - i
    f = f * f * f * (f * (f * 6 - 15) + 10)
    out = 0.0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[:, 0] if dx else 1 - f[:, 0]) * (f[:, 1] if dy else 1 - f[:, 1]) * (f[:, 2] if dz else 1 - f[:, 2])
                out = out + w * _hash(i[:, 0] + dx, i[:, 1] + dy, i[:, 2] + dz, seed)
    return out * 2 - 1


def _line(points, steps=10):
    from .pod import curve

    return np.array([tuple(c) for c in curve(points, steps)])


class Look:
    def __init__(self, p, parts, edge=0.0045, fold=0.34, cloud=0.075, nap=0.02, floor=0.1, drift=0.07):
        """edge: half width of a painted outline; fold: how much darker a deep
        crease is; cloud and nap: strength of the broad and the fine mottling;
        floor: soft shade towards the resting patch; drift: how far broad areas
        lean to a warmer or a cooler tone. In the recipe's own units."""
        self.p, self.names = p, list(parts)
        self.edge, self.fold, self.cloud, self.nap, self.floor, self.drift = edge, fold, cloud, nap, floor, drift
        self.coats, self.spots, self.cheeks = [], [], []
        p.bm.faces.index_update()  # a new layer drops every reference to a face
        index = {name: [f.index for f in parts[name]] for name in self.names}
        rest = p.bm.verts.layers.float_vector.new(REST)
        part = p.bm.faces.layers.int.new(PART)
        for v in p.bm.verts:
            v[rest] = v.co
        p.bm.faces.ensure_lookup_table()
        for k, name in enumerate(self.names):
            for i in index[name]:
                p.bm.faces[i][part] = k + 1
        p.painter = self

    def cloth(self, on, ramp, where=None, low=0.3, span=0.42, edge=None):
        """Lay a cloth over part `on` (a name or several). low, span: where on the
        ramp its shaded and lit sides fall."""
        on = [on] if isinstance(on, str) else list(on)
        self.coats.append((on, ramp, where, low, span, edge or self.edge))
        return self

    def stripe(self, on, ramp, points, width, low=0.3, span=0.42, blunt=0.35):
        """A marking along a curve through `points`, fullest in the middle and
        tapering to soft ends. Only skin within 2.5 widths of the curve takes it."""
        line = _line(points)
        t = np.linspace(0, 1, len(line))
        half = width * (1 - np.abs(2 * t - 1) ** (1 / blunt)) ** 0.5

        def where(q):
            best = np.full(len(q.p), -1.0)
            near = ((q.p > line.min(0) - 3 * width) & (q.p < line.max(0) + 3 * width)).all(1)
            c = q.p[near]
            b = np.full(len(c), -1.0)
            for at, h in zip(line, half):
                b = np.maximum(b, h - np.linalg.norm(c - at, axis=1))
            best[near] = b
            return best

        return self.cloth(on, ramp, where, low, span)

    # ---- printed cloth: small motifs, painted where they lie on the skin --------

    def _patch(self, at, up=(0, 0, 1), turn=0.0):
        """Flat coordinates round the skin nearest to `at`: q -> (across, up, how far off the plane)."""
        if not hasattr(self, "_tree"):
            self._tree = BVHTree.FromBMesh(self.p.bm)
        c, n, _, _ = self._tree.find_nearest(Vector(at))
        v = Vector(up) - n * Vector(up).dot(n)
        v = (v if v.length > 0.1 else Vector((0, 1, 0)) - n * n.y).normalized()
        u = v.cross(n)
        k, s = math.cos(turn), math.sin(turn)
        u, v = u * k + v * s, v * k - u * s
        c, u, v, n = (np.array(x) for x in (c, u, v, n))

        def flat(q):
            d = q.p - c
            return d @ u, d @ v, np.abs(d @ n)

        return flat

    def gingham(self, on, ramp, light, where, size=0.05, along=None, low=0.3, span=0.42):
        """Checked cloth inside `where`: a light ground, paler threads both ways and
        full colour where they cross. along(q) -> the two directions of the weave."""
        along = along or (lambda q: (q.x, q.z))
        self.cloth(on, light, where, low + 0.08, span)

        def bands(q):
            return [np.abs((c / (2 * size)) % 1 - 0.5) * 2 * size - 0.5 * size for c in along(q)]

        self.cloth(on, ramp, lambda q: np.minimum(where(q), np.maximum(*bands(q))), low + 0.3, span * 0.8)
        return self.cloth(on, ramp, lambda q: np.minimum(where(q), np.minimum(*bands(q))), low, span)

    def flower(self, on, at, size, petals, heart, turn=0.0, low=0.42, span=0.4):
        """A five-petalled flower of radius `size`, as printed on cotton."""
        flat = self._patch(at, turn=turn)

        def petal(q):
            u, v, off = flat(q)
            r = np.hypot(u, v)
            return np.where(off < size, size * (0.55 + 0.45 * np.abs(np.cos(2.5 * (np.arctan2(u, v))))) - r, -1.0)

        def middle(q):
            u, v, off = flat(q)
            return np.where(off < size, 0.3 * size - np.hypot(u, v), -1.0)

        return self.cloth(on, petals, petal, low, span).cloth(on, heart, middle, 0.3, 0.35)

    def berry(self, on, at, size, fruit="berry", leaf="leaf", seed="cream", up=(0, 0, 1), turn=0.0):
        """A strawberry `size` high from its middle, with a leafy cap and a few seeds."""
        flat = self._patch(at, up, turn)

        def body(q):
            u, v, off = flat(q)
            return np.where(off < size, size - np.hypot(u / (0.8 + 0.3 * np.clip(v / size, -1, 1)), v), -1.0)

        def cap(q):
            u, v, off = flat(q)
            v = v - 0.82 * size
            return np.where(off < size, size * (0.26 + 0.34 * np.abs(np.cos(2.5 * np.arctan2(u, v)))) - np.hypot(u, v), -1.0)

        def seeds(q):
            u, v, off = flat(q)
            r = np.min([np.hypot(u - a * size, v - b * size) for a, b in ((-0.4, 0.2), (0.4, 0.2), (0, -0.05), (-0.22, -0.42), (0.24, -0.42))], axis=0)
            return np.where(off < size, 0.085 * size - r, -1.0)

        self.cloth(on, fruit, body, 0.26, 0.4).cloth(on, seed, seeds, 0.5, 0.3, edge=0.003)
        return self.cloth(on, leaf, cap, 0.25, 0.4)

    def bow(self, on, at, size, ramp, up=(0, 0, 1), turn=0.0):
        """A ribbon bow, `size` from the knot to the end of a loop, with two short tails."""
        flat = self._patch(at, up, turn)

        def loops(q, less=0.0):
            u, v, off = flat(q)
            x = np.abs(u) / size
            wide = np.where(x < 1, 0.13 + 0.42 * np.sin(np.clip(x, 0, 1) * math.pi * 0.62), -1.0) * np.sqrt(np.clip(1 - np.clip((x - 0.72) / 0.28, 0, 1) ** 2, 0, 1))
            return np.where((off < size) & (x < 1), wide * size - np.abs(v) - less, -1.0)

        def tails(q):
            u, v, off = flat(q)
            t = -v / size
            mid = 0.12 + 0.42 * t
            end = 0.92 - 0.35 * np.abs(np.abs(u) / size - mid) * 2
            return np.where(off < size, np.minimum(0.13 * size - np.abs(np.abs(u) - mid * size), np.minimum(v + end * size, -v)), -1.0)

        def inner(q):  # the shaded hollow of a loop
            u, v, off = flat(q)
            return np.where(off < size, 0.16 * size * (1 - np.hypot((np.abs(u) / size - 0.56) / 0.26, v / size / 0.17)), -1.0)

        def knot(q):
            u, v, off = flat(q)
            return np.where(off < size, 0.19 * size - (np.abs(u / size) ** 3 + np.abs(v / size) ** 3) ** (1 / 3) * size, -1.0)

        self.cloth(on, ramp, tails, 0.22, 0.36).cloth(on, ramp, loops, 0.36, 0.42)
        return self.cloth(on, ramp, inner, 0.08, 0.3, edge=0.006).cloth(on, ramp, knot, 0.55, 0.4)

    def sprig(self, on, at, size, buds, stem="leaf", up=(0, 0, 1), turn=0.0):
        """A sprig of lavender, `size` from its middle to the tip: buds in pairs up a thin stem."""
        flat = self._patch(at, up, turn)

        def stalk(q):
            u, v, off = flat(q)
            t = v / size
            leaf = 0.12 * size * (1 - np.hypot((np.abs(u) / size - 0.2 - 0.4 * (t + 0.72)) / 0.15, (t + 0.55) / 0.26))
            return np.where(off < size, np.maximum(np.minimum(0.07 * size - np.abs(u), np.minimum(v + size, -v)), leaf), -1.0)

        def bloom(q):
            u, v, off = flat(q)
            r = [np.hypot((np.abs(u) / size - x) / a, (v / size - y) / b) for x, y, a, b in ((0.17, -0.12, 0.17, 0.15), (0.17, 0.18, 0.16, 0.15), (0.13, 0.46, 0.14, 0.14), (0.0, 0.74, 0.12, 0.2))]
            return np.where(off < size, 0.15 * size * (1 - np.min(r, axis=0)), -1.0)

        return self.cloth(on, stem, stalk, 0.25, 0.4, edge=0.004).cloth(on, buds, bloom, 0.3, 0.45)

    def glow(self, at, r, k):
        self.spots.append((np.array(at, float), np.array(r, float), k))
        return self

    def blush(self, at, r, colour, k=0.55):
        self.cheeks.append((np.array(at, float), np.array(r, float), _rgb(colour), k))
        return self

    # ---- after Prop.finish has made the mesh -------------------------------

    def bake(self, obj, name):
        """Unwrap the mesh, paint its picture and put it on. Returns the path."""
        mesh = obj.data
        ramps = {k: np.array([_rgb(c) for c in (r["colors"] if isinstance(r, dict) else r)]) for k, r in {**self.p.palette.ramps, **self.p.palette.painted}.items()}
        tiles = [n for _, n in self.p.palette.tiles]
        rest = np.empty(len(mesh.vertices) * 3)
        mesh.attributes[REST].data.foreach_get("vector", rest)
        rest = rest.reshape(-1, 3)
        part, tile = np.zeros(len(mesh.polygons), int), np.zeros(len(mesh.polygons), int)
        mesh.attributes[PART].data.foreach_get("value", part)
        mesh.attributes["lp_tile"].data.foreach_get("value", tile)
        tu = np.empty(len(mesh.loops))
        mesh.attributes["lp_tu"].data.foreach_get("value", tu)
        for angle in (66, 56, 46, 36):  # flatter islands until none folds over itself
            _unwrap(obj, angle)
            uv = np.empty(len(mesh.loops) * 2)
            mesh.uv_layers.active.data.foreach_get("uv", uv)
            uv = uv.reshape(-1, 2) * SIZE - 0.5
            self.overlap = _overlap(mesh, uv)
            if self.overlap < 25:
                break
        else:
            self.p.warnings.append(f"{self.overlap} painted texels are shared by two places")
        nor = np.array([tuple(n.vector) for n in mesh.corner_normals])
        mesh.calc_loop_triangles()
        dark = self._creases(mesh, rest, part)

        P, N = np.zeros((SIZE, SIZE, 3)), np.zeros((SIZE, SIZE, 3))
        A, U = np.zeros((SIZE, SIZE)), np.zeros((SIZE, SIZE))
        K, best = np.zeros((SIZE, SIZE), int), np.full((SIZE, SIZE), -9.0)
        for t in mesh.loop_triangles:
            a, b, c = (uv[i] for i in t.loops)
            det = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
            if abs(det) < 1e-9:
                continue
            lo = np.maximum(np.floor(np.minimum(np.minimum(a, b), c)).astype(int) - 1, 0)
            hi = np.minimum(np.ceil(np.maximum(np.maximum(a, b), c)).astype(int) + 2, SIZE)
            x, y = np.meshgrid(np.arange(lo[0], hi[0]), np.arange(lo[1], hi[1]))
            w1 = ((x - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (y - a[1])) / det
            w2 = ((b[0] - a[0]) * (y - a[1]) - (x - a[0]) * (b[1] - a[1])) / det
            w0 = 1 - w1 - w2
            size = math.sqrt(abs(det)) + 1e-9
            depth = np.minimum(np.minimum(w0, w1), w2) * size
            s = (slice(lo[1], hi[1]), slice(lo[0], hi[0]))
            take = (depth > -1.0) & (depth > best[s])
            if not take.any():
                continue
            w = np.stack([w0, w1, w2], -1)[take]
            w = np.clip(w, 0, 1)
            w /= w.sum(1, keepdims=True)
            v = list(t.vertices)
            for buf, val in ((P, rest[v]), (N, nor[list(t.loops)])):
                q = buf[s]
                q[take] = w @ val
            # contact shade: corner and mid-edge samples, joined by a quadratic
            e = [dark[1][frozenset((v[i], v[(i + 1) % 3]))] for i in range(3)]
            q = A[s]
            q[take] = (sum(dark[0][v[i]] * w[:, i] * (2 * w[:, i] - 1) for i in range(3)) + sum(4 * e[i] * w[:, i] * w[:, (i + 1) % 3] for i in range(3)))
            q = U[s]
            q[take] = w @ tu[list(t.loops)]
            K[s][take] = -tile[t.polygon_index] if tile[t.polygon_index] else part[t.polygon_index]
            best[s][take] = depth[take]

        on = best > -9
        img = np.zeros((SIZE, SIZE, 3))
        img[on] = self._colour(P[on], N[on], np.clip(A[on], 0, 1), U[on], K[on], ramps, tiles)
        self.used = float(on.mean())
        for _ in range(6):  # carry the paint past every island's edge, for filtering and mipmaps
            tot, num = np.zeros_like(img), np.zeros((SIZE, SIZE))
            for ax, st in ((0, 1), (0, -1), (1, 1), (1, -1)):
                m = np.roll(on, st, ax)
                tot += np.roll(img, st, ax) * m[..., None]
                num += m
            new = ~on & (num > 0)
            img[new] = tot[new] / num[new][:, None]
            on = on | new
        img[~on] = img[on].mean(0)
        folder = os.path.join(self.p.palette.cfg["_dir"], "paint")
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, f"{name}.png")
        _png(path, img[::-1])
        for a in (REST, PART):
            mesh.attributes.remove(mesh.attributes[a])
        mesh.materials.clear()
        mesh.materials.append(_material(name, path))
        obj["lp_texture"] = os.path.relpath(path, config.REPO_ROOT)
        return path

    def _creases(self, mesh, rest, part, reach=0.34, rays=40):
        """How much of the sky each corner and mid-edge misses because of the
        toy itself, near things most: {vertex: 0..1}, {edge: 0..1}."""
        tris = [tuple(t.vertices) for t in mesh.loop_triangles]
        co = [Vector(c) for c in rest]
        # eyes and nose are too small for the net to catch their shade evenly
        tree = BVHTree.FromPolygons(co, [tuple(t.vertices) for t in mesh.loop_triangles if part[t.polygon_index]])
        nv = [Vector((0, 0, 0)) for _ in co]
        for a, b, c in tris:
            n = (co[b] - co[a]).cross(co[c] - co[a])
            for i in (a, b, c):
                nv[i] += n
        dirs = []
        for i in range(rays):
            z = math.sqrt(1 - (i + 0.5) / rays)
            r, a = math.sqrt(1 - z * z), i * 2.399963
            dirs.append((r * math.cos(a), r * math.sin(a), z))

        def shade(c, n):
            n = n.normalized()
            m = n.to_track_quat("Z", "Y").to_matrix()
            o, s = c + n * 0.008, 0.0
            for d in dirs:
                hit = tree.ray_cast(o, m @ Vector(d), reach)
                if hit[0] is not None:
                    s += (1 - hit[3] / reach) ** 1.5
            return s / rays

        at_v = {i: shade(co[i], nv[i]) for i in {i for t in tris for i in t}}
        edges = {frozenset((t[i], t[(i + 1) % 3])) for t in tris for i in range(3)}
        at_e = {}
        for e in edges:
            a, b = e
            at_e[e] = shade((co[a] + co[b]) / 2, nv[a].normalized() + nv[b].normalized())
        return at_v, at_e

    def _colour(self, P, N, dark, U, K, ramps, tiles):
        q = SimpleNamespace(p=P, n=N, x=P[:, 0], y=P[:, 1], z=P[:, 2], dark=dark)
        light = 0.5 + 0.5 * (N @ np.array(UP))
        u = self.cloud * clouds(P, 0.24, 3) + 0.6 * self.cloud * clouds(P, 0.11, 5)
        u += self.nap * clouds(P, (0.035, 0.035, 0.07), 8)  # the pile, brushed downwards
        u -= self.fold * smooth(0.02, 0.6, dark)
        u -= self.floor * smooth(0.16, 0.0, q.z) * (1 - 0.6 * light)
        for at, r, k in self.spots:
            d = np.sqrt((((P - at) / r) ** 2).sum(1))
            u += k * smooth(1, 0, d)
        out = np.ones((len(P), 3)) * 0.5

        def pick(ramp, t):
            c = ramps[ramp]
            x = np.clip(t, 0, 1) * (len(c) - 1)
            return np.stack([np.interp(x, np.arange(len(c)), c[:, i]) for i in range(3)], 1)

        for on, ramp, where, low, span, edge in self.coats:
            here = np.isin(K, [self.names.index(n) + 1 for n in on if n in self.names])
            a = here.astype(float)
            if where is not None:
                a = a * smooth(-edge, edge, np.asarray(where(q), float))
            col = pick(ramp, low + span * light + u)
            out = out * (1 - a[:, None]) + col * a[:, None]
        lean = clouds(P, 0.3, 9) + 0.8 * (light - 0.55)
        for tone, k in ((WARM, np.clip(lean, 0, 1)), (COOL, np.clip(-lean, 0, 1))):
            a = self.drift * k[:, None]
            out = out * (1 - a) + out * tone / 0.85 * a
        for at, r, colour, k in self.cheeks:
            d = np.sqrt((((P - at) / r) ** 2).sum(1))
            a = (k * smooth(1, 0, d) * (K > 0))[:, None]
            out = out * (1 - a) + colour * a * (0.75 + 0.25 * light[:, None]) + out * a * (0.25 - 0.25 * light[:, None])
        for i, n in enumerate(tiles):  # eyes, nose and mouth keep the ramp they were made with
            m = K == -(i + 1)
            if m.any() and n in ramps:
                out[m] = pick(n, U[m])
        return np.clip(out, 0, 1)


def _overlap(mesh, uv):
    """Texels that lie inside two triangles at once."""
    mesh.calc_loop_triangles()
    n = np.zeros((SIZE, SIZE), int)
    for t in mesh.loop_triangles:
        a, b, c = (uv[i] for i in t.loops)
        det = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(det) < 1e-9:
            continue
        lo = np.maximum(np.floor(np.minimum(np.minimum(a, b), c)).astype(int), 0)
        hi = np.minimum(np.ceil(np.maximum(np.maximum(a, b), c)).astype(int) + 1, SIZE)
        x, y = np.meshgrid(np.arange(lo[0], hi[0]), np.arange(lo[1], hi[1]))
        w1 = ((x - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (y - a[1])) / det
        w2 = ((b[0] - a[0]) * (y - a[1]) - (x - a[0]) * (b[1] - a[1])) / det
        eps = 0.2 / math.sqrt(abs(det))
        n[lo[1] : hi[1], lo[0] : hi[0]] += (w1 > eps) & (w2 > eps) & (1 - w1 - w2 > eps)
    return int((n > 1).sum())


def _unwrap(obj, angle):
    vl = bpy.context.view_layer
    was, sel = vl.objects.active, [o for o in vl.objects if o.select_get()]
    if bpy.context.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    for o in sel:
        o.select_set(False)
    obj.select_set(True)
    vl.objects.active = obj
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=0.008, area_weight=0.3)
    bpy.ops.object.mode_set(mode="OBJECT")
    obj.select_set(False)
    for o in sel:
        o.select_set(True)
    vl.objects.active = was


def _png(path, img):
    a = (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)
    h, w = a.shape[:2]
    raw = b"".join(b"\x00" + a[y].tobytes() for y in range(h))

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def _material(name, path):
    key = f"LP_Paint_{name}"
    img = bpy.data.images.get(key)
    if img is None:
        img = bpy.data.images.load(path)
        img.name = key
    else:
        img.filepath = path
        img.reload()
    mat = bpy.data.materials.get(key)
    if mat is not None:
        return mat
    mat = bpy.data.materials.new(key)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 1.0
    bsdf.inputs["Specular IOR Level"].default_value = 0.0
    bsdf.inputs["Base Color"].default_value = (1, 1, 1, 1)
    mat.use_backface_culling = True
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.location = (-350, 0)
    links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    return mat
