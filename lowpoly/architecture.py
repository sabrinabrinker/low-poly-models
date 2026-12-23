"""Construction kit for buildings and street pieces, in the furniture's own paint.

Same neutral sheet, tint formula and edge rules as lowpoly/furnish.py, but with
any number of colour channels (Wall, Trim, Accent, Timber, Roof, ...), each one
mesh with one tint, so a building matches the furniture inside it and a street
can vary its colours without new textures.

    from lowpoly import architecture as arch
    b = arch.Build("ShopRoof", {"Roof": "#C2685F", "Timber": "#D9A76C"})
    b.use("Timber").board((4, 0.4, 0.4), at=(0, 0, 3))   # everything Kit has
    b.use("Roof").shingles(corner, along, up, width, length)
    obj, report = b.finish()

Coordinates as everywhere: studs, Z up, front faces -Y. Open sheets (shingles,
siding, floors) have no back: they always lie on something solid.
"""

import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

from . import furnish
from .prop import COLOR_LAYER, SMOOTH_LAYER, Prop

GAME = "cozy_bakery"


class Paint(furnish.Sheet):
    """The furniture sheet with a free list of channels; `now` colours new pieces."""

    def __init__(self, game, channels):
        super().__init__(game)
        self.names = list(channels)
        self.index = {n: i for i, n in enumerate(self.names)}
        self.hex = {n: "#FFFFFF" for n in self.names}
        self.now = 0

    def idx(self, name):
        return self.now


class Build(furnish.Kit):
    def __init__(self, name, tints, game=GAME, seed=1):
        self.p = p = Prop(name, game)
        self.tints = dict(tints)
        p.palette = self.sheet = Paint(game, self.tints)
        p.style["sharp_angle"] = 62
        self.n, self.meta, self.rng = 0, {}, random.Random(seed)

    def use(self, channel):
        self.sheet.now = self.sheet.index[channel]
        return self

    # Kit's pieces return the Prop; here they return the Build, so paint can follow.
    def beam(self, *a, **k):
        super().beam(*a, **k)
        return self

    def board(self, *a, **k):
        super().board(*a, **k)
        return self

    def turned(self, *a, **k):
        super().turned(*a, **k)
        return self

    def cutout(self, *a, **k):
        super().cutout(*a, **k)
        return self

    # ---- placing groups of pieces

    def mark(self):
        return set(self.p.bm.verts)

    def place(self, mark, matrix):
        """Move every vertex made since mark()."""
        new = [v for v in self.p.bm.verts if v not in mark]
        bmesh.ops.transform(self.p.bm, matrix=matrix, verts=new)
        return self

    # ---- raw painted geometry

    def raw(self, verts, faces, u, v=None, out=None, smooth=False, tile="cloth"):
        """Vertices, faces and one shade 0..1 per vertex (or per face, as a dict
        {face index: shade}). out: direction (or fn(centre)) faces must look to."""
        p, bm = self.p, self.p.bm
        V = [bm.verts.new(Vector(c)) for c in verts]
        made = []
        for f in faces:
            face = bm.faces.new([V[i] for i in f])
            face.normal_update()
            if out is not None:
                ref = Vector(out(face.calc_center_median())) if callable(out) else Vector(out)
                if face.normal.dot(ref) < 0:
                    face.normal_flip()
            made.append(face)
        p._piece(V, "")
        p.last = made
        if smooth:
            p.smooth()
        t = self.sheet.tile(tile) + 1
        at = {q: i for i, q in enumerate(V)}
        vv = self.rng.random()
        for k, face in enumerate(made):
            face[p.tile_layer] = t
            for loop in face.loops:
                i = at[loop.vert]
                loop[p.tu] = min(1.0, max(0.0, u[1][k] if isinstance(u, tuple) and k in u[1] else (u[0] if isinstance(u, tuple) else u)[i]))
                loop[p.tv] = v[i] if v else vv
        return self

    def coat(self, base=0.80, edge=0.99, thin=0.13):
        """Repaint the last piece as opaque painted wood: flat tone, light edges, no grain."""
        p = self.p
        tone = base + self.rng.uniform(-0.02, 0.02)
        for f in p.last:
            u = edge if min(e.calc_length() for e in f.edges) < thin else tone
            self._uv([f], "cloth", lambda f, v, u=u: (u, 0.5 + 0.45 * math.sin(v.co.x * 0.9 + v.co.z * 0.7)))
        return self

    def tone(self, fn, across=None, relief=0.0):
        """Repaint the last piece with one shade, or fn(co, normal) -> 0..1."""
        f = fn if callable(fn) else (lambda co, n: fn)
        p = self.p
        p.last = [q for q in p.bm.faces if q[p.piece_layer] == p.pieces]  # a bevel replaces faces
        self.shade(self.p.last, "cloth", f, across or (lambda co: 0.5 + 0.45 * math.sin(co.x * 1.3 + co.y * 0.9 + co.z)), relief)
        return self

    # ---- walls

    def siding(self, x0, x1, z0, z1, y, holes=(), row=0.95, top=None, lip=0.17):
        """Painted weatherboards on a wall looking to -Y at depth y. holes:
        (x0, x1, z0, z1). top: fn(z) -> half width, for a gable triangle."""
        n = max(1, round((z1 - z0) / row))
        h = (z1 - z0) / n
        for r in range(n):
            a, c = z0 + r * h, z0 + (r + 1) * h
            cuts = sorted({a, c} | {z for q in holes for z in q[2:] if a < z < c})
            tone = 0.80 + self.rng.uniform(-0.025, 0.025)
            for za, zb in zip(cuts, cuts[1:]):
                zm = (za + zb) / 2
                xs = sorted({x0, x1} | {x for q in holes if q[2] < zm < q[3] for x in q[:2] if x0 < x < x1})
                for xa, xb in zip(xs, xs[1:]):
                    if any(q[0] < (xa + xb) / 2 < q[1] and q[2] < zm < q[3] for q in holes):
                        continue
                    ta, tb = (za - a) / h, (zb - a) / h
                    lo = [xa, xb] if top is None else [max(xa, -top(za)), min(xb, top(za))]
                    hi = [xa, xb] if top is None else [max(xa, -top(zb)), min(xb, top(zb))]
                    if lo[1] - lo[0] < 0.02:
                        continue
                    ya, yb = y - lip * (1 - ta) - 0.02, y - lip * (1 - tb) - 0.02
                    sh = lambda t: tone + 0.10 - 0.30 * max(0.0, t - 0.55) / 0.45
                    V = [(lo[0], ya, za), (lo[1], ya, za), (hi[1], yb, zb), (hi[0], yb, zb), (lo[0], y, za), (lo[1], y, za)]
                    F = [(0, 1, 2, 3)] + ([(4, 5, 1, 0)] if za == a else [])
                    self.raw(V, F, [sh(ta), sh(ta), sh(tb), sh(tb), 0.45, 0.45], out=lambda c: (0, -1, -0.3))
        return self

    def sheet_wall(self, x0, x1, z0, z1, y, holes=(), step=3.2, tile="cloth", tone=0.80, look=1):
        """A flat wall face split round its holes; look 1 faces +Y (the room), -1 the street."""
        xs = sorted({x0, x1} | {x for q in holes for x in q[:2] if x0 < x < x1})
        zs = sorted({z0, z1} | {z for q in holes for z in q[2:] if z0 < z < z1})
        for xa, xb in zip(xs, xs[1:]):
            n = max(1, math.ceil((xb - xa) / step - 1e-6))
            for i in range(n):
                a, c = xa + (xb - xa) * i / n, xa + (xb - xa) * (i + 1) / n
                for za, zb in zip(zs, zs[1:]):
                    if any(q[0] < (a + c) / 2 < q[1] and q[2] < (za + zb) / 2 < q[3] for q in holes):
                        continue
                    V = [(a, y, za), (c, y, za), (c, y, zb), (a, y, zb)]
                    if tile == "cloth":
                        k = lambda z: tone - 0.10 * max(0, (z - z1 + 2.5) / 2.5) if z1 - z0 > 5 else tone
                        self.raw(V, [(0, 1, 2, 3)], [k(q[2]) for q in V], [0.5 + 0.4 * math.sin(q[0] * 0.5 + q[2] * 0.4) for q in V], out=(0, look, 0))
                    else:
                        self.raw(V, [(0, 1, 2, 3)], [0, (c - a) / step, (c - a) / step, 0], [(za - z0) / (z1 - z0), (za - z0) / (z1 - z0), (zb - z0) / (z1 - z0), (zb - z0) / (z1 - z0)], out=(0, look, 0), tile=tile)
        return self

    # ---- roofs

    def shingles(self, corner, along, up, width, length, tile=2.05, show=1.75, keep=None, thick=0.27, curve=0.62, k=6):
        """Courses of big round-ended shingles on a sloping plane. corner: its lower
        left point; along, up: unit vectors in the plane. keep(point) -> False skips
        a shingle that another roof covers. Low end light, high end shaded by the
        course above, one quiet tone per shingle."""
        C, A, U = Vector(corner), Vector(along).normalized(), Vector(up).normalized()
        N = A.cross(U).normalized()
        N = N if N.z > 0 else -N
        cols = round(width / tile)
        w = width / cols
        rows = math.ceil((length - 0.1) / show)
        for r in range(rows):
            s0 = r * show
            for c in range(cols + r % 2):
                mid = (c + (0.5 if r % 2 == 0 else 0.0)) * w
                a, b = max(0.0, mid - w / 2 + 0.035), min(width, mid + w / 2 - 0.035)
                if b - a < 0.2:
                    continue
                xs = [a + (b - a) * i / (k - 1) for i in range(k)]
                drop = [s0 + curve * (1 - math.sqrt(max(0.0, 1 - (2 * (x - mid) / w) ** 2))) for x in xs]
                s1 = min(length, s0 + show + curve + 0.25)
                if keep and not any(keep(C + A * x + U * s) for x in (a, b) for s in (s0, s1)):
                    continue
                jig = self.rng.uniform(-0.03, 0.05)
                top = [C + A * x + U * d + N * (thick + jig) for x, d in zip(xs, drop)]
                lip = [C + A * x + U * (d + 0.05) for x, d in zip(xs, drop)]
                hi = [C + A * b + U * s1 + N * 0.05, C + A * a + U * s1 + N * 0.05]
                m = len(top)
                q = self.rng.uniform(-0.09, 0.07)
                inner = [C + A * (x + (mid - x) * 0.10) + U * (d + 0.16) + N * (thick + jig + 0.02) for x, d in zip(xs, drop)]
                V = top + lip + inner + hi
                F = [(i, i + 1, 2 * m + i + 1, 2 * m + i) for i in range(m - 1)] + [tuple(2 * m + i for i in range(m)) + (3 * m, 3 * m + 1)]
                F += [(i + 1, i, m + i, m + i + 1) for i in range(m - 1)]
                u = [0.97 + q * 0.3] * m + [0.34] * m + [0.80 + q] * m + [0.40 + q] * 2
                self.raw(V, F, u, out=lambda c, n=N, l=U: n - l * 0.35)
        return self

    def ridge(self, a, b, r=0.62, step=1.9, pitch=0.7, rest=0.3, sink=0.10):
        """Round caps along a ridge, each lapping the next. Their sides reach down to the
        roof (rest: its peak above the axis a-b, pitch: its slope) and sink into it, so no
        light shows below them."""
        a, b = Vector(a), Vector(b)
        L = (b - a).length
        n = max(1, round(L / step))
        d = (b - a).normalized()
        side = d.cross(Vector((0, 0, 1))).normalized()
        for i in range(n):
            p0, p1 = a + d * (L * i / n - 0.12), a + d * (L * (i + 1) / n)
            arc = lambda c, q: [c + side * (q * math.cos(t)) + Vector((0, 0, q * math.sin(t) * 0.85)) for t in [math.pi * j / 6 for j in range(7)]]
            foot = lambda c, q: [c + side * w + Vector((0, 0, rest - sink - pitch * abs(w))) for w in (-q, 0.0, q)]
            V = arc(p0, r + 0.10) + foot(p0, r + 0.10) + arc(p1, r - 0.02) + foot(p1, r - 0.02)
            F = [(j, j + 1, 11 + j, 10 + j) for j in (0, 1, 2, 3, 4, 5, 6, 9 - 10)][:7] + [(9, 0, 10, 19), tuple(range(10)), tuple(range(10, 20))]
            q = self.rng.uniform(-0.05, 0.05)
            c = (p0 + p1) / 2 + Vector((0, 0, r * 0.45))
            self.raw(V, F, [0.96] * 7 + [0.7] * 3 + [0.62 + q] * 7 + [0.5] * 3, out=lambda m, c=c: (m - c) if abs((m - c).dot(d)) < 0.2 * L / n else d * (m - c).dot(d))
            # The hollow underside faces down: whoever stands below the gable sees it.
            self.raw(foot(p0, r + 0.10) + foot(p1, r - 0.02), [(0, 1, 4, 3), (1, 2, 5, 4)], [0.7] * 3 + [0.5] * 3, out=(0, 0, -1))
        return self

    def awning(self, x0, x1, y, z, reach, drop, stripes, pair, valance=0.95):
        """Striped cloth awning on a wall at depth y: real stripes that sag a little,
        each ending in a round tongue. pair: the two channels, turn about."""
        w = (x1 - x0) / stripes
        for i in range(stripes):
            self.use(pair[i % 2])
            a, c = x0 + i * w, x0 + (i + 1) * w
            path = [(0.0, 0.0, 0.72), (0.33, 0.42, 0.90), (0.68, 0.76, 0.97), (1.0, 1.0, 0.99)]
            top = [(xx, y - reach * s, z - drop * d) for s, d, _ in path for xx in (a, c)]
            shade = [q for _, _, q in path for _ in (0, 1)]
            F = [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(3)]
            m = (a + c) / 2
            yf, zf = y - reach, z - drop
            flap = [(a, yf - 0.03, zf - valance * 0.55), (a + w * 0.16, yf - 0.06, zf - valance * 0.86), (m, yf - 0.07, zf - valance), (c - w * 0.16, yf - 0.06, zf - valance * 0.86), (c, yf - 0.03, zf - valance * 0.55)]
            V = top + flap
            F.append((6, 8, 9, 10, 11, 12, 7))
            u = shade + [0.80, 0.72, 0.70, 0.72, 0.80]
            self.raw(V, F, u, out=lambda q: (0, -1, 0.6))
            self.raw([(p[0], p[1] + 0.05, p[2] - 0.05) for p in V], F, [q - 0.42 for q in u], out=lambda q: (0, 1, -0.6))
        for s, xx in ((-1, x0), (1, x1)):  # closed cheeks, so it has a body from the side
            self.use(pair[0])
            V = [(xx, y, z), (xx, y - reach * 0.33, z - drop * 0.42), (xx, y - reach * 0.68, z - drop * 0.76), (xx, y - reach, z - drop), (xx, y - reach, z - drop - valance * 0.5), (xx, y, z - drop - valance * 0.3)]
            self.raw(V, [tuple(range(6))], [0.62, 0.7, 0.8, 0.86, 0.8, 0.55], out=(s, 0, 0))
            self.raw([(xx - s * 0.05, b, c) for _, b, c in V], [tuple(range(6))], [0.3] * 6, out=(-s, 0, 0))
        return self

    # ---- openings

    def window(self, x0, x1, z0, z1, y, cols, rows, frame="Trim", sill=True, deep=0.95, glass=None, transom=None):
        """A cased window in a wall whose street face is at y. transom: height of a
        stronger cross bar with one more row of panes above it."""
        f = 0.42
        self.use(frame)
        yc = y + deep / 2 - 0.25
        for xx in (x0 - f / 2 + 0.06, x1 + f / 2 - 0.06):
            self.board((f, deep, z1 - z0 + 0.1), (xx, yc, z0), bevel=0.07).coat()
        self.board((x1 - x0 + 2 * f + 0.25, deep + 0.12, 0.5), (0.5 * (x0 + x1), yc - 0.05, z1 - 0.05), bevel=0.08).coat()
        if sill:
            self.board((x1 - x0 + 2 * f + 0.45, deep + 0.5, 0.36), (0.5 * (x0 + x1), yc - 0.22, z0 - 0.32), bevel=0.08).coat(0.84)
        ym = y + 0.18
        top = transom or z1
        for i in range(1, cols):
            self.board((0.17, 0.2, z1 - z0), (x0 + (x1 - x0) * i / cols, ym, z0), bevel=0).coat(0.86)
        for j in range(1, rows):
            self.board((x1 - x0, 0.17, 0.15), (0.5 * (x0 + x1), ym, z0 + (top - z0) * j / rows - 0.07), bevel=0).coat(0.86)
        if transom:
            self.board((x1 - x0, 0.3, 0.26), (0.5 * (x0 + x1), ym, transom - 0.13), bevel=0.05).coat(0.88)
        if glass is not None:
            glass.append(((x0 + x1) / 2, ym, (z0 + z1) / 2, x1 - x0, 0.06, z1 - z0, 0))
        return self

    # ---- planting

    def foliage(self, at, radii, leaves, size, dark="LeafDark", light="Leaf", low=-0.45):
        """A soft bush or tree crown: a dark core under rows of big folded leaves."""
        c, R = Vector(at), Vector(radii)
        self.use(dark)
        self.p.sphere(r=1.0, detail=1, at=at, scale=[q * 0.88 for q in radii], color="").smooth()
        self.tone(lambda co, n: 0.28 + 0.25 * n.z)
        self.use(light)
        turn = math.pi * (3 - math.sqrt(5))
        V, F, U, VV = [], [], [], []
        for i in range(leaves):
            z = 1 - (1 - low) * (i + 0.5) / leaves
            q = math.sqrt(max(0.0, 1 - z * z))
            t = i * turn + self.rng.uniform(-0.15, 0.15)
            d = Vector((q * math.cos(t), q * math.sin(t), z))
            s = Vector((d.x * R.x, d.y * R.y, d.z * R.z))
            n = Vector((d.x / R.x, d.y / R.y, d.z / R.z)).normalized()
            down = Vector((0, 0, -1)) - n * -n.z
            if down.length < 0.25:
                down = Vector((math.cos(t), math.sin(t), 0)) - n * n.dot(Vector((math.cos(t), math.sin(t), 0)))
            down.normalize()
            side = n.cross(down).normalized()
            L = size * self.rng.uniform(0.85, 1.15)
            o = c + s * 0.93
            tip = o + down * L + n * L * 0.30
            mid = o + down * L * 0.45 + n * L * 0.32
            k = len(V)
            V += [o - down * L * 0.15, mid + side * L * 0.40 - n * L * 0.14, tip, mid - side * L * 0.40 - n * L * 0.14, mid]
            F += [(k, k + 1, k + 4), (k + 1, k + 2, k + 4), (k + 2, k + 3, k + 4), (k + 3, k, k + 4)]
            b = 0.50 + 0.30 * d.z + self.rng.uniform(-0.05, 0.05)
            U += [b - 0.22, b + 0.02, b + 0.20, b + 0.02, b + 0.08]
            VV += [self.rng.random()] * 5
        self.raw(V, F, U, VV, out=lambda q: Vector(((q.x - c.x) / R.x, (q.y - c.y) / R.y, (q.z - c.z) / R.z)))
        return self

    def flower(self, at, r, petals, heart, lean=(0, 0), stem=0.5, n=5):
        x, y, z = at
        top = Vector((x + lean[0] * stem, y + lean[1] * stem, z + stem))
        self.use("Leaf")
        s = 0.045
        self.raw([(x - s, y, z), (x + s, y, z), (top.x + s, top.y, top.z), (top.x - s, top.y, top.z)], [(0, 1, 2, 3)], [0.4, 0.4, 0.7, 0.7], out=(0, -1, 0))
        tilt = Vector((lean[0], lean[1] - 0.75, 1.0)).normalized()
        a = tilt.cross(Vector((1, 0, 0.01))).normalized()
        b = tilt.cross(a)
        self.use(petals)
        V, F, U = [tuple(top)], [], [0.55]
        for i in range(n):
            for k, (t, q, h) in enumerate(((-0.42, 0.72, 0.16), (0.0, 1.0, 0.10), (0.42, 0.72, 0.16))):
                g = math.tau * (i + t) / n
                V.append(tuple(top + (a * math.cos(g) + b * math.sin(g)) * r * q + tilt * r * h * 1.6))
                U.append((0.86, 0.99, 0.86)[k])
            j = 1 + 3 * i
            F.append((0, j, j + 1, j + 2))
        self.raw(V, F, U, out=tilt)
        self.use(heart)
        self.p.sphere(r=r * 0.30, detail=0, at=tuple(top + tilt * r * 0.12), color="").smooth()
        self.tone(0.9)
        return self

    def tuft(self, at, h=0.6, blades=5):
        self.use("Leaf")
        c = Vector(at)
        V, F, U = [], [], []
        for i in range(blades):
            t = math.tau * i / blades + self.rng.uniform(-0.4, 0.4)
            d = Vector((math.cos(t), math.sin(t), 0))
            s = Vector((-d.y, d.x, 0)) * h * 0.13
            k = len(V)
            q = h * self.rng.uniform(0.75, 1.1)
            V += [c + d * 0.06 - s, c + d * 0.06 + s, c + d * h * 0.5 + Vector((0, 0, q))]
            F += [(k, k + 1, k + 2), (k + 1, k, k + 2)]
            U += [0.40, 0.40, 0.85]
        # two one-sided faces per blade need their own vertices
        W = V + V
        m = len(V)
        self.raw(W, [f if i % 2 == 0 else tuple(j + m for j in f) for i, f in enumerate(F)], U + U)
        return self

    # ---- cloth hangings

    def curtain(self, x0, x1, z0, z1, y, look=1, frame="Timber", cloth="Curtain", part=0.33, hem=-0.3, folds=3, puff=0.46, drop=1.25):
        """Two plump curtains tied back at a window under one gathered valance on a rod.
        y: the wall face; look 1 hangs them towards +Y (the room). Every panel is a closed
        body of broad round folds, so it has volume from both sides of the glass. part: share
        of the window one panel covers at the top; hem: where it ends against z0; puff: how
        far a fold stands out; drop: how deep the valance hangs."""
        w, h = x1 - x0, z1 - z0
        Y = lambda d: y + look * d
        self.use(frame).p.cylinder(r=0.13, h=w + 1.5, sides=8, at=(x0 - 0.75, Y(0.34), z1 + 0.5), rot=(0, 90, 0), color="")
        self.tone(0.8)
        for x in (x0 - 0.86, x1 + 0.86):
            self.p.sphere(r=0.25, detail=1, at=(x, Y(0.34), z1 + 0.5), color="").smooth()
            self.tone(0.88)
        top, low, tie = z1 + 0.42, z0 + hem, z0 + h * 0.36
        ease = lambda t: t * t * (3 - 2 * t)
        for s in (-1, 1):
            e = x0 - 0.55 if s < 0 else x1 + 0.55  # outer edge, over the casing
            full, neck, foot = w * part + 0.13, w * part * 0.44, w * part * 0.80
            rows = []  # height, width, how far the folds stand out, shade
            for t, d in ((0, 0.40), (0.25, 0.66), (0.5, 1.0), (0.72, 0.98), (0.88, 0.85), (1, 0.56)):
                rows.append((top + (tie + 0.2 - top) * t, full + (neck - full) * ease(max(0, (t - 0.25) / 0.75)), d, 0.84 - 0.16 * (t > 0.95) - 0.12 * (t == 0)))
            for t, d in ((0, 0.56), (0.3, 0.88), (0.62, 1.0), (0.86, 1.0), (0.96, 0.72), (1, 0.22)):
                rows.append((tie - 0.2 + (low - tie + 0.2) * t, neck + (foot - neck) * ease(min(1, t / 0.75)), d, 0.86 - 0.16 * (t == 0) - 0.10 * (t == 1)))

            def body(k, sign):
                """One side of the panel: every fold its own skin, so the light turns round
                it and the crease between two stays a dark line."""
                hem_line = []
                for c in range(folds):
                    V, U = [], []
                    for r, (z, wide, d, u) in enumerate(rows):
                        for i in range(k + 1):
                            f = math.sin(math.pi * i / k) ** 0.6 if 0 < i < k else 0.0
                            f = f if (c == 0 and i == 0) or (c == folds - 1 and i == k) else max(f, 0.18)  # outer edges close, creases stay cloth
                            reach = 0.34 + (puff * f * d if sign > 0 else -0.24 * f * min(1, d * 1.2))
                            drop_at = -0.12 * f if r >= len(rows) - 3 else 0
                            V.append((e - s * wide * (c + i / k) / folds, Y(reach), z + drop_at))
                            U.append(u - 0.30 * (1 - f) - (0.14 if sign < 0 else 0))
                    F = [(q * (k + 1) + i, q * (k + 1) + i + 1, (q + 1) * (k + 1) + i + 1, (q + 1) * (k + 1) + i) for q in range(len(rows) - 1) for i in range(k)]
                    self.use(cloth).raw(V, F, U, out=(0, look * sign, 0.0), smooth=True)
                    hem_line += V[(len(rows) - 1) * (k + 1) + (1 if c else 0) :]
                return hem_line

            a, c = body(5, 1), body(2, -1)
            # close the hem from below
            self.raw(a + c[::-1], [tuple(range(len(a) + len(c)))], [0.5] * (len(a) + len(c)), out=(0, 0, -1))
            self.tieback(e, s, neck, tie, Y, folds, puff * 0.56)
        self.valance(x0 - 0.65, x1 + 0.65, z1 + 0.86, drop, Y, cloth)
        return self

    def tieback(self, e, s, neck, tie, Y, folds, puff, cloth="Trim"):
        """A cloth band that follows the gathered folds, tied in a small bow: two soft
        loops, a knot and two curved tails. e: outer edge of the panel, s: its side, neck:
        its width at the tie, puff: how far its folds stand out there."""
        self.use(cloth)
        cx = e - s * neck / 2
        # Band: one closed skin round the panel; it dips a little into every crease.
        line, k = [], 3 * folds
        for i in range(k + 1):
            f = math.sin(math.pi * (i / 3 % 1)) ** 0.6 if i % 3 else 0.5
            line.append((e - s * neck * i / k, 0.34 + puff * f + 0.03, f))
        line += [(e - s * (neck + 0.05), 0.34, 0.4)] + [(e - s * neck * q, 0.15, 0.2) for q in (0.85, 0.5, 0.15)] + [(e + s * 0.05, 0.34, 0.4)]
        m = len(line)
        V, U = [], []
        for dz, g, u in ((-0.21, -0.03, 0.58), (-0.12, 0.05, 0.76), (0.10, 0.06, 0.86), (0.20, -0.02, 0.74)):
            for x, d, f in line:
                V.append((x + (g if x > cx else -g) * min(1, abs(x - cx) / neck * 2), Y(d + (g if d > 0.34 else -g if d < 0.34 else 0)), tie + dz))
                U.append(u + 0.13 * f)
        F = [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for j in range(3) for i in range(m)]
        self.raw(V, F, U, out=lambda q, o=Vector((cx, Y(0.38), tie)): Vector(((q.x - o.x) * 0.5, q.y - o.y, 0)), smooth=True)
        at = 0.80  # how far the bow stands from the wall
        for g in (-1, 1):
            # Loop: a puffed ribbon, pinched and creased at the knot, open at its outer fold.
            V, U = [], []
            path = ((0.05, 0.00, 0.075, 0.06, 0.45, 0.50), (0.16, 0.035, 0.145, 0.115, 0.55, 0.74), (0.31, 0.055, 0.215, 0.15, 0.32, 0.92), (0.46, 0.04, 0.235, 0.145, 0.14, 0.97), (0.57, 0.015, 0.195, 0.115, 0.04, 0.93), (0.63, 0.00, 0.12, 0.05, 0.0, 0.80))
            for x, z, hh, hd, crease, u in path:
                for i in range(8):
                    a = math.tau * i / 8
                    d = hd * math.cos(a) * (1 - (crease if i == 0 else 0))
                    V.append((cx + g * x, Y(at - 0.08 * x * x / 0.38 + d), tie + z + hh * math.sin(a)))
                    U.append(u - (crease * 0.75 if i == 0 else 0) - (0.16 if math.cos(a) < -0.1 else 0) - 0.05 * max(0, -math.sin(a)))
            V.append((cx + g * 0.54, Y(at - 0.07), tie))
            U.append(0.34)
            n = 8 * len(path)
            F = [(j * 8 + i, j * 8 + (i + 1) % 8, (j + 1) * 8 + (i + 1) % 8, (j + 1) * 8 + i) for j in range(len(path) - 1) for i in range(8)]
            axis = lambda q: Vector((0, q.y - Y(at - 0.03), q.z - tie - 0.02))
            self.raw(V, F, U, out=axis, smooth=True)
            rim = [V[n - 8 + i] for i in range(8)] + [V[n]]
            self.raw(rim, [(i, (i + 1) % 8, 8) for i in range(8)], [0.70] * 8 + [0.30], out=(g, 0, 0), smooth=True)
            # Tail: a flat ribbon that swings out and ends in a cut notch.
            V, U = [], []
            for r, (x, z, wide, d, u) in enumerate(((0.05, -0.06, 0.06, 0.80, 0.60), (0.12, -0.28, 0.105, 0.81, 0.86), (0.23, -0.50, 0.135, 0.84, 0.90), (0.27, -0.73, 0.15, 0.83, 0.96))):
                last = r == 3
                for q, t in ((-1, 0), (0, 0.045), (1, 0), (0, -0.02)):
                    V.append((cx + g * x + q * wide, Y(d + t), tie + z + (0.10 if last and q == 0 else 0) + q * g * 0.03))
                    U.append(u - (0.12 if t > 0 else 0.0) - (0.2 if t < 0 else 0))
            self.raw(V, [(r * 4 + i, r * 4 + (i + 1) % 4, r * 4 + 4 + (i + 1) % 4, r * 4 + 4 + i) for r in range(3) for i in range(4)] + [(12, 13, 15), (13, 14, 15)], U,
                     out=lambda c, g=g: Vector((0, 0, -1)) if c.z < tie - 0.69 else Vector((0, Y(1) - Y(0), 0)) * (1 if abs(c.y - Y(0)) > 0.815 else -1), smooth=True)
        rings = [[(cx + r * w * math.cos(math.tau * i / 8), Y(at + 0.02 + r * 0.15 * math.sin(math.tau * i / 8)), tie + z) for i in range(8)] for z, r, w in ((-0.15, 0.55, 0.12), (-0.08, 1.0, 0.125), (0.08, 1.0, 0.125), (0.15, 0.55, 0.12))]
        self.p.loft(rings, color="").smooth()
        self.tone(lambda co, n: 0.84 + 0.12 * n.z)
        return self

    def valance(self, x0, x1, top, drop, Y, cloth="Curtain", fold=1.3, k=6):
        """One length of gathered cloth over a rod: a single closed skin whose broad folds
        start small at the gather, open towards the hem and end in a gentle scallop. Cloth
        is one continuous piece; never build it from separate pillows or spheres."""
        rng = random.Random(round((x1 - x0) * 10))
        n = max(4, round((x1 - x0) / fold))
        wide = [1 + rng.uniform(-0.13, 0.13) for _ in range(n)]
        unit = (x1 - x0) / sum(wide)
        at, x = [(x0, 0.0, 0.0)], x0  # x, how far on the crest of a fold, how far from the ends
        for i, w in enumerate(wide):
            full = rng.uniform(0.86, 1.0)
            for c in range(k + 1 if i == n - 1 else k):
                q = c / k
                f = full * (0.5 - 0.5 * math.cos(math.tau * q)) ** 0.7
                at.append((max(x0 + 0.14, min(x1 - 0.14, x + q * w * unit)), f, 1.0))
            x += w * unit
        at.append((x1, 0.0, 0.0))
        V, U = [], []
        for x, f, e in at:
            hem = top - drop * (0.80 + 0.20 * f)
            fall = lambda t, a=top - 0.30: a + (hem - a) * t
            ring = [  # out from the wall, height, shade: up the back, over the rod, down the front, round the hem
                (0.50, hem + 0.10, 0.44), (0.46, top - 0.12, 0.48), (0.55, top + 0.06 * f, 0.74 + 0.18 * f),
                (0.64 + 0.11 * f, top - 0.10, 0.62 + 0.30 * f), (0.61 + 0.08 * f, top - 0.29, 0.46 + 0.24 * f),
                (0.62 + 0.25 * f, fall(0.30), 0.42 + 0.48 * f), (0.63 + 0.33 * f, fall(0.64), 0.42 + 0.53 * f),
                (0.65 + 0.36 * f, hem + 0.16, 0.46 + 0.49 * f), (0.64 + 0.33 * f, hem + 0.03, 0.46 + 0.38 * f), (0.58 + 0.20 * f, hem - 0.03, 0.38 + 0.14 * f)]
            for d, z, u in ring:
                V.append((x, Y(d if e else min(d, 0.50) + 0.25 * max(0, d - 0.50)), z))
                U.append(u - 0.08 * (1 - e))
        m = len(ring)
        F = [(a * m + b, a * m + (b + 1) % m, (a + 1) * m + (b + 1) % m, (a + 1) * m + b) for a in range(len(at) - 1) for b in range(m)]
        F += [tuple(range(m))[::-1], tuple((len(at) - 1) * m + b for b in range(m))]
        inside = 0.0  # signed volume: tells which way round the skin looks outwards
        for face in F:
            a = Vector(V[face[0]])
            inside += sum(a.dot(Vector(V[face[i]]).cross(Vector(V[face[i + 1]]))) for i in range(1, len(face) - 1))
        self.use(cloth).raw(V, F if inside > 0 else [face[::-1] for face in F], U, smooth=True)
        return self

    def carve(self, mark, planes, drop):
        """Split what was made since mark() along planes [(point, normal)], then delete the
        faces whose middle drop(point) names: roofs that meet in a clean valley."""
        bm = self.p.bm
        for at, normal in planes:
            faces = [f for f in bm.faces if not any(v in mark for v in f.verts)]
            geom = list({v for f in faces for v in f.verts}) + list({e for f in faces for e in f.edges}) + faces
            bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-4, plane_co=Vector(at), plane_no=Vector(normal))
        gone = [f for f in bm.faces if not any(v in mark for v in f.verts) and drop(f.calc_center_median())]
        bmesh.ops.delete(bm, geom=gone, context="FACES")
        return self

    def cut_below(self, mark, at, normal):
        """Cut away whatever was made since mark() on the far side of a plane: roofs that
        run into each other, a chimney that ends inside the roof."""
        bm = self.p.bm
        new = {v for v in bm.verts if v not in mark}
        geom = list(new) + [e for e in bm.edges if e.verts[0] in new] + [f for f in bm.faces if f.verts[0] in new]
        bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-4, plane_co=Vector(at), plane_no=Vector(normal), clear_inner=True)
        return self

    # ---- floors: flat, top at z, each fills its rectangle to straight edges

    def ground(self, x0, x1, y0, y1, z=-0.03, tone=0.6, tile="cloth"):
        self.raw([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)], [tone] * 4, [0.2, 0.4, 0.8, 0.6], out=(0, 0, 1), tile=tile)
        return self

    def slab(self, x0, x1, y0, y1, z=0.0, tone=0.8, rim=0.07, low=0.05):
        """One tile with a soft light edge."""
        V = [(x0, y0, z - low), (x1, y0, z - low), (x1, y1, z - low), (x0, y1, z - low), (x0 + rim, y0 + rim, z), (x1 - rim, y0 + rim, z), (x1 - rim, y1 - rim, z), (x0 + rim, y1 - rim, z)]
        F = [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [(4, 5, 6, 7)]
        t = tone + self.rng.uniform(-0.05, 0.05)
        self.raw(V, F, ([t - 0.12] * 4 + [min(1, t + 0.16)] * 4, {4: t}), out=(0, 0, 1))
        return self

    def planks(self, x0, x1, y0, y1, wide=1.9, along="y", lengths=(9.0, 12.0, 7.0), z=0.0, gap=0.022):
        """Broad quiet boards, joints staggered."""
        (a0, a1), (c0, c1) = ((x0, x1), (y0, y1)) if along == "y" else ((y0, y1), (x0, x1))
        n = max(1, round((a1 - a0) / wide))
        for i in range(n):
            a, b = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
            c, k = c0, i
            while c < c1 - 0.05:
                L = lengths[k % len(lengths)] * (0.6 if c == c0 and i % 2 else 1)
                d = c1 if c + L > c1 - 1.6 else c + L
                s = self.rng.random() * 0.15
                q = min(1.0, s + (d - c) / 12)
                box = [(a + gap, c + gap), (b - gap, c + gap), (b - gap, d - gap), (a + gap, d - gap)]
                V = [(*(p if along == "y" else p[::-1]), z) for p in box]
                self.raw(V, [(0, 1, 2, 3)], [s, s, q, q], [0.16, 0.84, 0.84, 0.16], out=(0, 0, 1), tile=f"board{(i + k) % 2}")
                c, k = d, k + 1
        return self

    def parquet(self, x0, x1, y0, y1, cell=2.9, slats=4, z=0.0, gap=0.02):
        """Basket weave: squares of slats, turned by turns."""
        nx, ny = max(1, round((x1 - x0) / cell)), max(1, round((y1 - y0) / cell))
        wx, wy = (x1 - x0) / nx, (y1 - y0) / ny
        for i in range(nx):
            for j in range(ny):
                a, c = x0 + i * wx, y0 + j * wy
                for k in range(slats):
                    r = (a, a + wx, c + wy * k / slats, c + wy * (k + 1) / slats) if (i + j) % 2 else (a + wx * k / slats, a + wx * (k + 1) / slats, c, c + wy)
                    s = self.rng.random() * 0.7
                    q = [s, s + 0.25, s + 0.25, s] if (i + j) % 2 else [s, s, s + 0.25, s + 0.25]
                    v = [0.2, 0.2, 0.8, 0.8] if (i + j) % 2 else [0.2, 0.8, 0.8, 0.2]
                    self.raw([(r[0] + gap, r[2] + gap, z), (r[1] - gap, r[2] + gap, z), (r[1] - gap, r[3] - gap, z), (r[0] + gap, r[3] - gap, z)], [(0, 1, 2, 3)], q, v, out=(0, 0, 1), tile=f"board{(i + k) % 2}")
        return self

    def checker(self, x0, x1, y0, y1, pair, cell=2.0, z=0.0):
        nx, ny = max(1, round((x1 - x0) / cell)), max(1, round((y1 - y0) / cell))
        wx, wy = (x1 - x0) / nx, (y1 - y0) / ny
        for i in range(nx):
            for j in range(ny):
                self.use(pair[(i + j) % 2]).slab(x0 + i * wx + 0.02, x0 + (i + 1) * wx - 0.02, y0 + j * wy + 0.02, y0 + (j + 1) * wy - 0.02, z, tone=0.82)
        return self

    def bricks(self, x0, x1, y0, y1, size=(2.0, 1.0), z=0.0):
        """Running bond that repeats along x every two bricks."""
        rows = max(1, round((y1 - y0) / size[1]))
        cols = max(1, round((x1 - x0) / size[0]))
        w, h = (x1 - x0) / cols, (y1 - y0) / rows
        for j in range(rows):
            cuts = sorted({x0, x1} | {x0 + (i + (0.5 if j % 2 else 0)) * w for i in range(cols + 1) if x0 < x0 + (i + (0.5 if j % 2 else 0)) * w < x1})
            for a, c in zip(cuts, cuts[1:]):
                self.slab(a + 0.03, c - 0.03, y0 + j * h + 0.03, y0 + (j + 1) * h - 0.03, z, tone=0.74, rim=0.08)
        return self

    def paving(self, x0, x1, y0, y1, cell=2.1, z=0.0, gap=0.08, seed=3):
        """Rounded slabs, no two alike, cut straight at the rectangle's edges."""
        rng = random.Random(seed)
        nx, ny = max(1, round((x1 - x0) / cell)), max(1, round((y1 - y0) / cell))
        wx, wy = (x1 - x0) / nx, (y1 - y0) / ny
        site = {(i, j): Vector((x0 + (i + 0.5 + (0.25 if j % 2 else -0.25) + rng.uniform(-0.2, 0.2)) * wx, y0 + (j + 0.5 + rng.uniform(-0.2, 0.2)) * wy)) for i in range(-1, nx + 1) for j in range(-1, ny + 1)}

        def cut(poly, n, m):  # keep the side where point . n <= m
            new = []
            for a, b in zip(poly, poly[1:] + poly[:1]):
                sa, sb = a.dot(n) - m, b.dot(n) - m
                if sa <= 0:
                    new.append(a)
                if sa * sb < 0:
                    new.append(a + (b - a) * sa / (sa - sb))
            return new

        g = gap / 2
        for (i, j), c in site.items():
            poly = [Vector((x0 + g, y0 + g)), Vector((x1 - g, y0 + g)), Vector((x1 - g, y1 - g)), Vector((x0 + g, y1 - g))]
            for (k, l), o in site.items():
                if (k, l) != (i, j) and abs(k - i) < 4 and abs(l - j) < 4 and poly:
                    d = (o - c).normalized()
                    poly = cut(poly, d, ((o + c) / 2).dot(d) - g)
            area = 0.5 * abs(sum(a.x * b.y - b.x * a.y for a, b in zip(poly, poly[1:] + poly[:1]))) if len(poly) > 2 else 0
            if area < 0.12:
                continue
            pos = [q for a, b in zip(poly, poly[1:] + poly[:1]) for q in (a.lerp(b, 0.16), a.lerp(b, 0.84)) if (b - a).length > 0.06]
            if len(pos) < 3:
                continue
            cc = sum(pos, Vector((0, 0))) / len(pos)
            k = len(pos)
            inn = [cc + (q - cc) * (1 - 0.12 / max(0.3, (q - cc).length)) for q in pos]
            V = [(q.x, q.y, z - 0.06) for q in pos] + [(q.x, q.y, z) for q in inn]
            F = [(a, (a + 1) % k, k + (a + 1) % k, k + a) for a in range(k)] + [tuple(range(k, 2 * k))]
            t = 0.72 + rng.uniform(-0.09, 0.09)
            self.raw(V, F, ([t - 0.16] * k + [t + 0.1] * k, {k: t}), out=(0, 0, 1))
        return self

    # ---- finish

    def finish(self, budget=20000):
        """One mesh object, one material per used channel, normals as on the furniture."""
        p, bm = self.p, self.p.bm
        uv = bm.loops.layers.uv.verify()
        bare = 0
        for f in bm.faces:
            t = f[p.tile_layer]
            bare += t == 0
            for loop in f.loops:
                loop[uv].uv = self.sheet.tile_uv(max(0, t - 1), loop[p.tu], loop[p.tv])
        if bare:
            where = {}
            for f in bm.faces:
                if f[p.tile_layer] == 0:
                    c = f.calc_center_median()
                    where.setdefault((f[p.piece_layer], self.sheet.names[f[p.color_layer]]), tuple(round(q, 1) for q in c))
            print("BARE", list(where.items())[:12])
        me = bpy.data.meshes.new(p.name)
        bm.to_mesh(me)
        bm.free()
        n = len(me.polygons)
        smooth, used = [0] * n, [0] * n
        me.attributes[SMOOTH_LAYER].data.foreach_get("value", smooth)
        me.attributes[COLOR_LAYER].data.foreach_get("value", used)
        me.set_sharp_from_angle(angle=math.radians(62))
        me.polygons.foreach_set("use_smooth", [bool(s) for s in smooth])
        obj = bpy.data.objects.new(p.name, me)
        bpy.context.scene.collection.objects.link(obj)
        names = self.sheet.names
        have = [i for i in range(len(names)) if i in set(used)]
        for i in have:
            me.materials.append(furnish.material(self.sheet, names[i], self.tints[names[i]]))
        me.polygons.foreach_set("material_index", [have.index(i) for i in used])
        furnish.soften(obj)
        me = obj.data
        me.calc_loop_triangles()
        per = {}
        for t in me.loop_triangles:
            c = names[have[t.material_index]]
            per[c] = per.get(c, 0) + 1
        obj["lp_channels"] = [names[i] for i in have]
        obj["lp_game"] = p.game
        lo, hi = Vector(obj.bound_box[0]), Vector(obj.bound_box[6])
        tris = len(me.loop_triangles)
        problems = ([f"{bare} faces without paint"] if bare else []) + ([f"{tris} tris over {budget}"] if tris > budget else [])
        return obj, {"name": p.name, "tris": tris, "channels": per, "lo": [round(q, 2) for q in lo], "hi": [round(q, 2) for q in hi], "problems": problems}
