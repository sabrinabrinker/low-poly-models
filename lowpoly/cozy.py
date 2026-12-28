"""Shared shapes of the furniture collections (Picnic and later), on top of lowpoly/furnish.py.

    from lowpoly import cozy
    k = cozy.Kit(p, "seating", primary="honey", accent="sage")
    k.board(...); k.turned(...); k.cushion(...)      # everything furnish.Kit has
    with k.on("Leaf"):                               # what follows belongs to a fixed channel
        k.leaf(at, way, 0.3)
    k.done(footprint, collision, surfaces=[...])

Channels: Primary and Accent take the player's colours. FIXED ones are meshes of their own that
keep their colour in the game (cream trim, leaves, lamp glass); use three at most on a piece, each
is one more thing to draw. Same neutral sheet, no new texture. Every shape here is closed, so
backs and undersides exist. Rules: references/furniture-collections.md.
"""
import math
from contextlib import contextmanager

import bmesh
import bpy
from mathutils import Matrix, Vector

from . import furnish
from .furnish import CELLS, CHECK, heart, rounded  # noqa: F401  (recipes take them from here)

FIXED = {"Trim": "#FCF5E6", "Leaf": "#8FB57C", "Rose": "#E8A5AE", "Honey": "#EABF72", "Metal": "#8E8A88", "Lamp": "#FFE9AE", "Ink": "#4B4450", "Fur": "#D9A273"}
NAMES = ["Primary", "Accent", *FIXED]
# Config/Paints by id, for previews in the game's own colours.
PAINTS = {"whitewash": "#F6ECDA", "chestnut": "#8E5B3A", "driftwood": "#B8A892", "cream": "#FFF1D8", "mint": "#B5DEC6", "dustyPink": "#E6A2A9",
          "lavender": "#B9A3D6", "sky": "#9CC7E3", "terracotta": "#CC7A58"}
for _k, _v in PAINTS.items():
    furnish.TINTS.setdefault(_k, _v)
# Triangles a piece may cost, by what it is.
BUDGET = {"seating": 3000, "table": 2200, "display": 3200, "storage": 2600, "lighting": 2000, "plant": 3000, "textile": 2800, "small": 1500}


class Paint(furnish.Sheet):
    """The furniture sheet with the fixed channels added."""

    def __init__(self, game):
        super().__init__(game)
        self.names = list(NAMES)
        self.index = {n: i for i, n in enumerate(NAMES)} | {"primary": 0, "accent": 1}
        self.hex = {n: "#FFFFFF" for n in self.index}
        self.now = None

    def idx(self, name):
        return self.index[self.now or name]


def curve(points, n):
    """n points along a smooth line through points, evenly spread over its spans (Catmull-Rom)."""
    P = [Vector(q) for q in points]
    out = []
    for i in range(n):
        t = i / (n - 1) * (len(P) - 1)
        j = min(int(t), len(P) - 2)
        t -= j
        a, b, c, d = P[max(0, j - 1)], P[j], P[j + 1], P[min(len(P) - 1, j + 2)]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out


def even(ring, n=None):
    """The same closed outline with its points spread evenly, so a weave keeps one width all round."""
    P = [Vector(q) for q in ring]
    n, m = n or len(P), len(P)
    D = [(P[(i + 1) % m] - P[i]).length for i in range(m)]
    out, i, run = [], 0, 0.0
    for j in range(n):
        s = sum(D) * j / n
        while i < m - 1 and run + D[i] <= s:
            run += D[i]
            i += 1
        out.append(tuple(P[i].lerp(P[(i + 1) % m], min(1.0, (s - run) / max(1e-9, D[i])))))
    return out


def frame(up, turn=0.0):
    """Matrix whose Z looks along up; X stays level where it can."""
    z = Vector(up).normalized()
    x = Vector((0, 0, 1)).cross(z)
    x = x.normalized() if x.length > 1e-3 else Vector((1, 0, 0))
    return Matrix((x, z.cross(x), z)).transposed().to_4x4() @ Matrix.Rotation(turn, 4, "Z")


class Kit(furnish.Kit):
    def __init__(self, p, category, primary="honey", accent="sage"):
        super().__init__(p, category, primary, accent)
        p.palette = self.sheet = Paint(p.game)
        self.tints = {"Primary": primary, "Accent": accent, **FIXED}

    @contextmanager
    def on(self, channel):
        """Everything made inside belongs to this channel, whatever it would have been."""
        old, self.sheet.now = self.sheet.now, channel
        try:
            yield self
        finally:
            self.sheet.now = old

    def mark(self):
        return set(self.p.bm.verts)

    def place(self, mark, matrix):
        """Move everything made since mark()."""
        bmesh.ops.transform(self.p.bm, matrix=matrix, verts=[v for v in self.p.bm.verts if v not in mark])

    # ---- skins

    def skin(self, rings, closed=False, colour="accent"):
        """A smooth skin over rings; closed: the last ring meets the first (a frill, a wreath)."""
        p = self.p
        if not closed:
            return p.loft(rings, color=colour).smooth()
        V = [[p.bm.verts.new(c) for c in r] for r in rings]
        m, new = len(rings[0]), []
        for lo, hi in zip(V, V[1:] + V[:1]):
            for i in range(m):
                new.append(p.bm.faces.new((lo[i], lo[(i + 1) % m], hi[(i + 1) % m], hi[i])))
        bmesh.ops.recalc_face_normals(p.bm, faces=new)
        p.bm.normal_update()
        p._grid(V, m)
        return p._piece([v for r in V for v in r], colour).smooth()

    def tone(self, fn, relief=0.0, tile="cloth"):
        """Paint the last piece plain: a shade, or fn(co, normal) -> 0..1."""
        f = fn if callable(fn) else (lambda co, n: fn)
        self.shade(self.p.last, tile, f, lambda co: 0.5 + 0.45 * math.sin(co.x * 1.6 + co.z * 1.1 + 0.4) * math.cos(co.y * 1.3), relief)
        return self.p

    def spin(self, profile, at=(0, 0, 0), sides=14, rot=(0, 0, 0), scale=(1, 1, 1), square=2.0, colour="accent", lift=0.0):
        """Ceramic, painted metal or cloth from the lathe: (radius, z, shade), without grain."""
        self.p.lathe([(r, z) for r, z, _ in profile], sides=sides, at=at, rot=rot, scale=scale, color=colour, squareness=square).smooth()
        g = dict(self.p.grid)
        t = self.sheet.tile("cloth") + 1
        self.p.bm.normal_update()
        for f in self.p.last:
            f[self.p.tile_layer] = t
            for loop in f.loops:
                loop[self.p.tu] = min(1.0, max(0.0, profile[g[loop.vert][2]][2] + lift * loop.vert.normal.z))
                loop[self.p.tv] = 0.5
        return self.p

    def lay(self, coord, tile="gingham", size=CHECK, faces=None):
        """Woven pattern without an end: coord(co) -> studs along both threads. Each face takes
        the middle of the painted tile, moved by whole repeats, so checks run on over any size.
        Keep faces under six checks."""
        per = {"gingham": 2, "stripes": 3}[tile]
        p = self.p
        t = self.sheet.tile(tile) + 1
        for f in faces or p.last:
            q = [coord(loop.vert.co) for loop in f.loops]
            sx, sy = (per * round(sum(c[i] for c in q) / len(q) / size / per) for i in (0, 1))
            f[p.tile_layer] = t
            for loop, (x, y) in zip(f.loops, q):
                loop[p.tu], loop[p.tv] = 0.5 + (x / size - sx) / CELLS, 0.5 + (y / size - sy) / CELLS
        return p

    # ---- lines

    def cord(self, path, r, sides=6, closed=False, rope=False, shade=0.8, ref=None, colour="accent", turns=4):
        """Piping, stems, wire or a twisted rope along a path. r: radius, or one for each point."""
        P = [Vector(q) for q in path]
        m = len(P)
        R = r if isinstance(r, (list, tuple)) else [r] * m
        secs, u = [], None
        for i, q in enumerate(P):
            a, b = P[(i - 1) % m if closed else max(i - 1, 0)], P[(i + 1) % m if closed else min(i + 1, m - 1)]
            t = (b - a).normalized()
            if ref is not None:
                u = t.cross(Vector(ref)).normalized()
            else:
                u = (u - t * u.dot(t)).normalized() if u else t.orthogonal().normalized()
            w = u.cross(t).normalized()
            secs.append([tuple(q + (u * math.cos(math.tau * j / sides) + w * math.sin(math.tau * j / sides)) * R[i]) for j in range(sides)])
        self.skin(secs, closed, colour)
        if not rope:
            return self.tone(shade if callable(shade) else (lambda co, n: shade + 0.12 * n.z))
        g = self.p.grid

        def twist(f, v):
            js, is_ = [g[w][2] for w in f.verts], [g[w][3] for w in f.verts]
            j = m - 1 if closed and max(js) - min(js) > 1 else min(js)
            i = sides - 1 if max(is_) - min(is_) > 1 else min(is_)
            if len(set(js)) == 1:
                return 0.1, 0.1
            return ((j % turns) + (0 if g[v][2] == j else 1)) / turns, (i + (0 if g[v][3] == i else 1)) / sides

        self._uv(self.p.last, "rope", twist)
        return self.p

    # ---- timber

    def slab(self, outline, h, at=(0, 0, 0), bevel=0.05, row=0, along_x=True):
        """A board of any plan (outline in x, y) lying on `at`."""
        x, y, z = at
        self.cutout(list(outline), h, rot=(-90, 0, 0), at=(x, y, z + h / 2), bevel=bevel, row=row, upright=not along_x)
        return self.p

    def coat(self, base=0.82, edge=0.99, thin=0.13):
        """Repaint the last piece as opaque painted wood: flat tone, light edges, no grain."""
        for f in self.p.last:
            u = edge if min(e.calc_length() for e in f.edges) < thin else base
            self._uv([f], "cloth", lambda f, v, u=u: (u, 0.5 + 0.45 * math.sin(v.co.x * 0.9 + v.co.z * 0.7)))
        return self.p

    def round_top(self, r, t, at, n=5, sides=30, bevel=0.045):
        """A round table top of n planks, each its own board, lying on `at`."""
        x, y, z = at
        w = 2 * r / n
        for i in range(n):
            y0, y1 = -r + w * i, -r + w * (i + 1)
            pts = []
            a0, a1 = math.asin(max(-1, y0 / r)), math.asin(min(1, y1 / r))
            m = max(2, round((a1 - a0) / math.tau * sides) + 1)
            right = [(r * math.cos(a0 + (a1 - a0) * j / m), r * math.sin(a0 + (a1 - a0) * j / m)) for j in range(m + 1)]
            if i == 0:
                right = right[1:]
            if i == n - 1:
                right = right[:-1]
            pts = right + [(-a, b) for a, b in reversed(right)]
            self.slab([(a, b) for a, b in pts], t, (x, y, z), bevel=bevel, row=i % 3)
        return self.p

    def knob(self, at, r=0.09, way=(0, -1, 0), sides=10):
        mark = self.mark()
        self.turned([(r * 0.45, -0.03, 0.3), (r * 0.5, r * 0.5, 0.4), (r, r * 1.0, 0.8), (r * 0.95, r * 1.5, 0.96), (r * 0.5, r * 1.85, 1.0), (0, r * 1.92, 1.0)], (0, 0, 0), sides=sides)
        self.place(mark, Matrix.Translation(at) @ frame(way))

    def scallops(self, width, drop, n, at, thick=0.07, band=0.35, colour="accent", yaw=0.0, k=5):
        """A straight cut trim hanging from `at` (its top middle): a band, then n round tongues."""
        w = width / n
        top = [(-width / 2, 0.0), (width / 2, 0.0)]
        low = []
        for i in range(n):
            for j in range(k + (i == n - 1)):
                a = math.pi * j / k
                low.append((width / 2 - w * (i + 0.5) + w / 2 * math.cos(a), -drop * band - drop * (1 - band) * math.sin(a)))
        self.p.prism(top + low, depth=thick, at=(0, 0, 0), color=colour).smooth()
        self.p.bm.normal_update()
        self.shade(self.p.last, "cloth", lambda co, nn: 0.95 if abs(nn.y) < 0.5 else 0.60 + 0.34 * min(1.0, -co.z / drop / 0.7))
        self.p.rotate((0, 0, yaw)).move(at)
        return self.p

    # ---- cloth

    def pad(self, outline, front, back, matrix, tile="gingham", size=CHECK, piping=True, steps=((0.55, 0.88), (0.86, 0.60), (0.97, 0.27)), button=0.0):
        """A stuffed pad seen from both sides: outline in its own x, y, swelling `front` along +z
        and `back` along -z, piping round the seam. tile None: plain cloth."""
        c = sum((Vector((*q, 0)) for q in outline), Vector()) / len(outline)
        ring = lambda s, z: [(c.x + (x - c.x) * s, c.y + (y - c.y) * s, z) for x, y in outline]
        mark = self.mark()
        dip = 0.35 if button else 1.0
        rings = [[(c.x, c.y, -back)]] + [ring(s, -back * h) for s, h in steps] + [ring(1.0, 0.0)]
        rings += [ring(s, front * h) for s, h in reversed(steps)] + [[(c.x, c.y, front * dip)]]
        self.skin(rings)
        if tile:
            self.lay(lambda co: (co.x, co.y), tile, size)
        else:
            self.tone(lambda co, n: 0.66 + 0.24 * abs(n.z), relief=0.15)
        if piping:
            self.cord([(x, y, 0) for x, y in outline], 0.045, sides=5, closed=True, shade=0.86, ref=(0, 0, 1))
        if button:
            self.spin([(button * 0.7, front * dip - 0.05, 0.4), (button, front * dip + 0.02, 0.8), (button * 0.7, front * dip + 0.06, 0.98), (0, front * dip + 0.07, 1.0)], sides=8)
        self.place(mark, matrix)

    def frill(self, path, drop, wave=0.05, per=4, folds=None, closed=False, lean=0.0, thick=0.04, tile="gingham", size=CHECK, colour="accent", scallop=0.0):
        """Gathered cloth hanging from a path of (point, outward): one skin whose folds start small
        at the seam and open towards the hem."""
        P = [Vector(q) for q, _ in path]
        O = [Vector(o).normalized() for _, o in path]
        L = [0.0]
        for a, b in zip(P, P[1:] + (P[:1] if closed else [])):
            L.append(L[-1] + (b - a).length)
        total = L[-1]
        folds = folds or max(3, round(total / 0.42))
        m = folds * per
        rings, run = [], []
        for i in range(m if closed else m + 1):
            s = total * i / m
            j = max(q for q in range(len(L) - 1) if L[q] <= s + 1e-9)
            t = (s - L[j]) / max(1e-9, L[j + 1] - L[j])
            q, o = P[j].lerp(P[(j + 1) % len(P)], t), O[j].lerp(O[(j + 1) % len(P)], t).normalized()
            f = math.cos(math.tau * i / per)
            hem = drop * (1 - scallop * (0.5 - 0.5 * f))
            out = lambda d, z: tuple(q + o * d + Vector((0, 0, -z)))
            rings.append([out(0.0, 0.0), out(thick + 0.35 * wave * f, 0.25 * hem), out(thick + lean + wave * (1 + f), hem),
                          out(lean + wave * (1 + f) - thick * 0.6, hem - 0.01), out(-thick, 0.3 * hem)])
            run.append(s)
        self.skin(rings, closed, colour)
        g = self.p.grid
        deep = [0.0, 0.28, 1.0, 1.0, 0.3]
        if tile:
            pos = {v: (run[g[v][2]], deep[g[v][3]] * drop) for v in g}
            self.p.bm.normal_update()
            per2, t = 2, self.sheet.tile(tile) + 1
            for f in self.p.last:
                js = [g[v][2] for v in f.verts]
                far = closed and max(js) - min(js) > 1
                q = {v: ((total if far and g[v][2] == 0 else pos[v][0]) / size, pos[v][1] / size) for v in f.verts}
                sx = per2 * round(sum(a for a, _ in q.values()) / len(q) / per2)
                f[self.p.tile_layer] = t
                for loop in f.loops:
                    a, b = q[loop.vert]
                    loop[self.p.tu], loop[self.p.tv] = 0.5 + (a - sx) / CELLS, 0.5 + (b - 2) / CELLS
        else:
            shade = {v: 0.55 + 0.17 * deep[g[v][3]] + 0.20 * math.cos(math.tau * g[v][2] / per) * (g[v][3] in (1, 2)) for v in g}
            self._uv(self.p.last, "cloth", lambda f, v: (shade[v], 0.5))
        return self.p

    def bow(self, at, s, way=(0, -1, 0), tails=True, colour="accent", droop=0.0):
        """A tied ribbon: two loops drawn in at the knot, the knot, two ends. s: half its width."""
        mark = self.mark()
        # built in x, y (up), z (towards the viewer)
        for q in (-1, 1):
            secs = []
            for t, h, d in ((0.02, 0.10, 0.07), (0.22, 0.20, 0.10), (0.52, 0.33, 0.13), (0.82, 0.32, 0.11), (0.97, 0.20, 0.06)):
                x, y0 = q * t * s, (0.16 * t - droop * t * t) * s
                secs.append([(x, y0 + h * s, 0.0), (x, y0 + 0.55 * h * s, d * s), (x, y0, d * s * (0.45 if t > 0.1 else 0.9)), (x, y0 - 0.55 * h * s, d * s), (x, y0 - h * s, 0.0), (x, y0, -d * s)])
            self.skin(secs, colour=colour)
            self.tone(lambda co, n: 0.42 + 0.50 * min(1.0, abs(co.x) / (0.7 * s)) + 0.08 * n.y)
            if tails:
                line = [((0.05, -0.05), 0.09), ((0.26, -0.42), 0.13), ((0.40, -0.86), 0.16)]
                V = []
                for (x, y), w in line:
                    V.append([(q * (x - w) * s, y * s, 0.02 * s), (q * (x + w * 0.2) * s, (y - (0.0 if y > -0.8 else -0.14)) * s, 0.09 * s), (q * (x + w) * s, (y + 0.08) * s, 0.03 * s), (q * x * s, y * s + (0.12 * s if y < -0.8 else 0), -0.03 * s)])
                self.skin(V, colour=colour)
                self.tone(lambda co, n: 0.48 + 0.42 * min(1.0, -co.y / (0.8 * s)))
        self.p.sphere(r=0.17 * s, detail=0, at=(0, 0, 0.07 * s), scale=(0.95, 1.15, 0.85), color=colour).smooth()
        self.tone(lambda co, n: 0.80 + 0.14 * n.y)
        self.place(mark, Matrix.Translation(at) @ self.face(way))

    @staticmethod
    def face(way):
        """Own x, y, z -> right, up, towards `way` (a level direction): for things drawn upright."""
        z = Vector(way).normalized()
        x = Vector((0, 0, 1)).cross(z).normalized()
        return Matrix((x, z.cross(x), z)).transposed().to_4x4()

    # ---- wicker

    def woven(self, ring, z0, coils, ch, inner, floor, colour="primary", bulge=0.05, dip=0.035):
        """A basket in one skin: ring(z, out) -> the points of its outline at a height, `out` studs
        further out (their number divides by four); fat coils outside, a plain wall inside down to
        `floor`. Returns the rim's height."""
        rim = z0 + coils * ch
        rings = []
        for c in range(coils):
            z = z0 + c * ch
            rings += [ring(z + 0.015, -dip), ring(z + ch * 0.28, bulge), ring(z + ch * 0.72, bulge)]
        rings += [ring(rim, -dip + 0.005), ring(rim - 0.02, -inner), ring(floor, -inner - 0.02)]
        self.skin(rings, colour=colour)
        g, last, N = self.p.grid, len(rings) - 3, len(rings[0])

        def weave(f, v):
            ids = [g[w][3] for w in f.verts]
            i = N - 1 if max(ids) - min(ids) > 1 else min(ids)
            c = min(g[w][2] for w in f.verts) // 3
            t = {0: 0.02, 1: 0.28, 2: 0.72}[g[v][2] % 3] if g[v][2] // 3 == c else 0.98
            return (i % 4 + (0.0 if g[v][3] == i else 1.0)) / 4, (c % 4 + t) / 4

        side = [f for f in self.p.last if len(f.verts) == 4 and max(g[v][2] for v in f.verts) <= last]
        self._uv(side, "wicker", weave)
        self.shade([f for f in self.p.last if f not in side], "wood", lambda co, n: 0.28)
        return rim

    def lining(self, ring, rim, hem, inside, wave=0.055, waves=4, checks=2):
        """Gingham folded over a basket's rim: hem studs down outside, `inside` studs down inside."""
        N = len(ring(rim, 0))
        low = [rim - hem - wave * math.cos(math.tau * waves * i / N) for i in range(N)]
        outer = [(x, y, z) for (x, y, _), z in zip(ring(rim - hem, 0.105), low)]
        self.skin([outer, ring(rim - 0.10, 0.10), ring(rim + 0.075, 0.04), ring(rim + 0.07, -0.15), ring(rim - 0.08, -0.22), ring(rim - inside, -0.24)], colour="accent")
        depth = {0: 0.0, 1: 0.20, 2: 0.32, 3: 0.44, 4: 0.56, 5: 0.94}
        self._band(depth, checks, N)

    def _band(self, depth, checks, N):
        g = self.p.grid

        def cloth(f, v):
            ids = [g[w][3] for w in f.verts]
            i = N - 1 if max(ids) - min(ids) > 1 else min(ids)
            return ((i * checks) % 32 + (0 if g[v][3] == i else 1) * checks) / 32, depth[g[v][2]]

        self._uv(self.p.last, "gingham_band", cloth)

    # ---- plants

    def leaf(self, at, way, L, w=0.42, up=(0, 0, 1), droop=0.25, shade=0.72):
        """One thick, round-shouldered folded leaf (12 triangles) from `at` along `way`; w is its
        width as a share of L."""
        o, d = Vector(at), Vector(way).normalized()
        s = d.cross(Vector(up))
        s = s.normalized() if s.length > 1e-3 else d.orthogonal().normalized()
        n = s.cross(d).normalized()
        q1, q2 = o + d * L * 0.30 + n * L * 0.08, o + d * L * 0.68 + n * L * (0.07 - 0.35 * droop)
        tip, h1, h2 = o + d * L - n * L * droop, s * L * w * 0.50, s * L * w * 0.40
        mid = o + d * L * 0.48 + n * L * 0.09
        bm = self.p.bm
        V = [bm.verts.new(c) for c in (o, q1 + h1, q2 + h2, tip, q2 - h2, q1 - h1, mid - n * L * 0.09, mid - n * L * 0.17)]
        rim, m, u = V[:6], V[6], V[7]
        new = [bm.faces.new(q) for i in range(6) for q in ((rim[i], rim[(i + 1) % 6], m), (rim[(i + 1) % 6], rim[i], u))]
        bmesh.ops.recalc_face_normals(bm, faces=new)
        bm.normal_update()
        self.p._piece(V, "accent")
        val = dict(zip(V, (shade - 0.28, shade + 0.04, shade + 0.12, shade + 0.18, shade + 0.08, shade, shade - 0.10, shade - 0.30)))
        self._uv(self.p.last, "cloth", lambda f, v: (min(1, max(0, val[v])), 0.5))

    def blossom(self, at, way, r, petals="Trim", middle="Accent", n=5, turn=0.0, cup=0.16):
        """A plump open flower of one skin, its petals told apart by outline and shade."""
        mark = self.mark()
        bm = self.p.bm
        top, low = bm.verts.new((0, 0, 0.02 * r)), bm.verts.new((0, 0, -0.24 * r))
        rim, val = [], {top: 0.60, low: 0.45}
        for i in range(n):
            for t, q, z, u in ((-0.5, 0.52, 0.02, 0.52), (-0.27, 0.93, cup, 0.90), (0.0, 1.02, cup * 0.8, 1.0), (0.27, 0.93, cup, 0.90)):
                a = math.tau * (i + t) / n + turn
                v = bm.verts.new((r * q * math.cos(a), r * q * math.sin(a), r * z))
                rim.append(v)
                val[v] = u
        m = len(rim)
        new = [bm.faces.new(q) for i in range(m) for q in ((top, rim[i], rim[(i + 1) % m]), (low, rim[(i + 1) % m], rim[i]))]
        bm.normal_update()
        with self.on(petals):
            self.p._piece([top, low, *rim], "accent").smooth()
        self.p.last = new
        self._uv(new, "cloth", lambda f, v: (val[v] - (0.25 if low in f.verts else 0), 0.5))
        with self.on(middle):
            self.p.sphere(r=0.27 * r, detail=0, at=(0, 0, 0.06 * r), scale=(1, 1, 0.75), color="accent").smooth()
            self.tone(lambda co, nn: 0.72 + 0.24 * nn.z)
        self.place(mark, Matrix.Translation(at) @ frame(way))

    def greens(self, at, radii, leaves, size, low=-0.2, seed=1, w=0.5, core=0.86, e=2.0, back=None):
        """A soft mound of leaves over a dark core, for pots and boxes. e above 2 fills the corners
        of a trough; back: nothing reaches past this y (a wall)."""
        import random

        rng = random.Random(seed)
        c, R = Vector(at), Vector(radii)
        full = lambda x, y: 1.0 if e == 2 or abs(x) + abs(y) < 1e-6 else math.hypot(x, y) / (abs(x) ** e + abs(y) ** e) ** (1 / e)
        mark = self.mark()
        with self.on("Leaf"):
            self.p.sphere(r=1.0, detail=1 if e == 2 else 2, at=at, scale=[q * core for q in radii], color="accent").smooth()
            for v in {v for f in self.p.last for v in f.verts} if e != 2 else ():
                q = v.co - c
                k = full(q.x / R.x, q.y / R.y)
                v.co = c + Vector((q.x * k, q.y * k, q.z))
            self.tone(lambda co, n: 0.26 + 0.22 * n.z)
            for i in range(leaves):
                z = 1 - (1 - low) * (i + 0.5) / leaves
                q, t = math.sqrt(max(0.0, 1 - z * z)), i * 2.39996 + rng.uniform(-0.2, 0.2)
                k = full(math.cos(t), math.sin(t))
                d = Vector((q * k * math.cos(t), q * k * math.sin(t), z))
                o = c + Vector((d.x * R.x, d.y * R.y, d.z * R.z)) * (core - 0.06)
                n = Vector((d.x / R.x, d.y / R.y, d.z / R.z)).normalized()
                out = Vector((math.cos(t), math.sin(t), 0.25 + 0.3 * z))
                self.leaf(o, out + n * 0.55, size * rng.uniform(0.85, 1.15), w, up=n, droop=0.2, shade=0.62 + 0.16 * z + rng.uniform(-0.05, 0.05))
        if back is not None:
            for v in self.p.bm.verts:
                if v not in mark and v.co.y > back:
                    v.co.y = back - 0.02 * rng.random()

    def book(self, at, thick, high, deep, cover="accent", ch=None, lean=0.0, flat=False, turn=0.0):
        """A book: rounded spine to the front, cream pages let in at the other three edges.
        Upright on `at`, or lying with its spine to the front."""
        t, d, e = thick / 2, deep, min(0.035, thick * 0.2)
        mark = self.mark()
        C = [(-t, -d + 0.0), (-t, -0.07), (-t * 0.72, -0.012), (0, 0.012), (t * 0.72, -0.012), (t, -0.07), (t, -d), (t - e, -d), (t - e, -0.10), (-t + e, -0.10), (-t + e, -d)]
        with self.on(ch):
            self.p.prism([(x, z) for x, z in C], depth=high, color=cover)
            self.p.bm.normal_update()
            self.shade(self.p.last, "cloth", lambda co, n: 0.80 + 0.14 * min(1.0, (abs(co.x) / t) ** 2) if co.z > -0.08 else 0.74)
        with self.on("Trim"):
            self.p.box((2 * (t - e) + 0.004, high - 0.07, d - 0.14), at=(0, 0, -d + 0.04), color="accent")
            self.tone(0.66)
        # own z (spine) -> front, own y (height) -> up
        M = Matrix(((1, 0, 0, 0), (0, 0, -1, -d / 2), (0, 1, 0, high / 2), (0, 0, 0, 1)))
        if flat:
            M = Matrix.Translation((0, 0, t)) @ Matrix.Rotation(math.radians(90), 4, "Y") @ Matrix.Translation((0, 0, -high / 2)) @ M
        self.place(mark, Matrix.Translation(at) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Rotation(math.radians(lean), 4, "Y") @ M)

    # ---- finish

    def _done(self, recipe=None, seed=None, params=None):
        p = self.p
        lost = [(tuple(round(q, 2) for q in f.calc_center_median())) for f in p.bm.faces if f[p.tile_layer] == 0]
        report = self._finish(recipe=recipe, seed=seed, params=params)
        obj = bpy.data.objects[report["name"]]
        furnish.soften(obj)
        used = [0] * len(obj.data.polygons)
        obj.data.attributes["lp_color"].data.foreach_get("value", used)
        have = [i for i in range(len(NAMES)) if i in set(used)]
        obj.data.materials.clear()
        for i in have:
            obj.data.materials.append(furnish.material(self.sheet, NAMES[i], self.tints[NAMES[i]]))
        obj.data.polygons.foreach_set("material_index", [have.index(i) for i in used])
        import json

        obj["lp_furniture"] = json.dumps(self.meta)
        obj["lp_channels"] = [NAMES[i] for i in have]
        obj["lp_tints"] = {NAMES[i]: self.tints[NAMES[i]] for i in have}
        report["channels"], report["footprint"] = [NAMES[i] for i in have], self.meta.get("footprint")
        # the collections have their own ceilings, see BUDGET
        top = BUDGET[p.category]
        report["budget"], report["size_class"] = top, p.category
        report["problems"] = [q for q in report["problems"] if " budget of " not in q]
        if report["tris"] > top:
            report["problems"].append(f"{report['tris']} tris is over the {p.category} ceiling of {top}")
        if lost:
            report["problems"].append(f"{len(lost)} faces without paint, one at {lost[0]}")
        if len(have) > 5:
            report["problems"].append(f"{len(have)} channels, five at most")
        fx, fy = self.meta.get("footprint", (99, 99))
        box = [Vector(c) for c in obj.bound_box]
        over = max(max(abs(c.x) for c in box) - fx / 2, max(abs(c.y) for c in box) - fy / 2)
        if over > 0.005:
            report["problems"].append(f"reaches {over:.2f} studs past its {fx} x {fy} footprint: x {min(c.x for c in box):.2f}..{max(c.x for c in box):.2f}, y {min(c.y for c in box):.2f}..{max(c.y for c in box):.2f}")
        report["ok"] = not report["problems"]
        return report
