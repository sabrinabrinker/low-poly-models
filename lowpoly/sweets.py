"""Shapes of the dessert collections (Strawberry Shortcake first), on top of lowpoly/cozy.py.

    from lowpoly import sweets
    k = sweets.Kit(p, "seating", primary="birch", accent="dustyPink")
    k.cake(plan, [("Primary", 0.1, 0.6, 0.05), ("Trim", 0.6, 0.8, 0.10), ...])   # layers in one skin
    k.icing(plan, z0, z1, n=26, drop=0.3)      # cream that runs over an edge
    k.dollop(at, r, h); k.piping(path, r)      # piped cream, star nozzle and shell border
    k.strawberry(at, way, r)                   # `at` its cap, `way` from the cap to the tip

k.banana(path, radii), k.puff(lobes, ...)    # Banana Pudding; Cloud & Cotton

Upholstery (the refined sofa, 2026-12-25): k.layers (stuffed bands), k.drape (thick cream with round
tongues), k.wrap (cream over an arm), k.skirt, k.tufted (seam, piping, buttons), k.swirl (a piped rope of
cream), k.fruit (a whole strawberry with seeds in dimples). k.ceiling = 6500 gives one piece its own
number of triangles; k.soft = True shades it round everywhere, for pieces without flat faces.

Adds fixed channels: Berry (a strawberry's red), Glass (mirrors), Cocoa (a banana's tips). Everything is closed skins.
"""
import math
import random

import bmesh
from mathutils import Matrix, Vector

from . import cozy, furnish
from .cozy import curve, even, frame, heart, rounded  # noqa: F401  (recipes take them from here)

for _n, _h in {"Berry": "#D0606B", "Glass": "#CDE2EA", "Cocoa": "#8A6250"}.items():
    if _n not in cozy.FIXED:
        cozy.FIXED[_n] = _h
        cozy.NAMES.append(_n)

BERRY = [(0.0, 0.07, 0.50), (0.52, 0.0, 0.58), (0.88, 0.10, 0.74), (1.0, 0.30, 0.86), (0.91, 0.54, 0.90), (0.64, 0.78, 0.88), (0.28, 0.95, 0.84), (0.0, 1.0, 0.80)]


def smooth(table, x):
    """A soft curve through (x, y) pairs, flat beyond both ends."""
    T = table
    if x <= T[0][0]:
        return T[0][1]
    if x >= T[-1][0]:
        return T[-1][1]
    i = max(j for j in range(len(T) - 1) if T[j][0] <= x)
    slope = lambda j: 0.0 if j in (0, len(T) - 1) else (T[j + 1][1] - T[j - 1][1]) / (T[j + 1][0] - T[j - 1][0])
    (x0, y0), (x1, y1) = T[i], T[i + 1]
    d, t = x1 - x0, (x - x0) / (x1 - x0)
    return (2 * t ** 3 - 3 * t * t + 1) * y0 + (t ** 3 - 2 * t * t + t) * d * slope(i) + (3 * t * t - 2 * t ** 3) * y1 + (t ** 3 - t * t) * d * slope(i + 1)


def grow(plan, d):
    """A plan (x, y counter-clockwise) moved d outwards; d: a number or one for each point."""
    n, out = len(plan), []
    for i, (x, y) in enumerate(plan):
        (ax, ay), (bx, by) = plan[i - 1], plan[(i + 1) % n]
        t = math.hypot(bx - ax, by - ay) or 1.0
        q = d[i] if isinstance(d, (list, tuple)) else d
        out.append((x + (by - ay) / t * q, y - (bx - ax) / t * q))
    return out


def plan(a, b, n, e=6.0, at=(0, 0)):
    """n points round a soft rectangle of half-sizes a, b: half of them for the corners, half along the sides."""
    P = [Vector((x, y)) for x, y, _ in even([(x, y, 0) for x, y in rounded(a, b, 240, e)], 240)]
    m = len(P)
    cost = [1.0 / m + 1.1 * abs((P[(i + 1) % m] - P[i]).angle_signed(P[i] - P[i - 1])) / math.tau for i in range(m)]
    out, i, run = [], 0, 0.0
    for j in range(n):
        s = sum(cost) * (j + 0.5) / n
        while run + cost[i] <= s:
            run += cost[i]
            i += 1
        q = P[i].lerp(P[(i + 1) % m], (s - run) / cost[i])
        out.append((q.x + at[0], q.y + at[1]))
    return out


def lobes(r, n, depth, per=4, power=0.8):
    """A round plan with n scallops, `depth` of them outside r."""
    out = []
    for i in range(n * per):
        q = r + depth * abs(math.sin(math.pi * i / per)) ** power
        out.append((q * math.cos(math.tau * i / n / per), q * math.sin(math.tau * i / n / per)))
    return out


def berry_outline(w, h, n):
    """A strawberry seen from the side: x, y, tip down, its middle at 0."""
    half = curve([(0, 0, 0), (0.13, 0.03, 0), (0.29, 0.20, 0), (0.43, 0.45, 0), (0.50, 0.70, 0), (0.42, 0.91, 0), (0.22, 0.99, 0), (0, 0.94, 0)], 24)
    ring = [(v.x, v.y, 0) for v in half] + [(-v.x, v.y, 0) for v in reversed(half[1:-1])]
    return [(x * w, (y - 0.5) * h) for x, y, _ in even(ring, n)]


def _round_off(obj):
    """Plain smooth normals, fixed before the channels are split, so no seam shows between them."""
    me = obj.data
    me.normals_split_custom_set_from_vertices([v.normal.copy() for v in me.vertices])


class Kit(cozy.Kit):
    ceiling = None
    soft = False

    def _done(self, recipe=None, seed=None, params=None):
        old = furnish.soften
        furnish.soften = _round_off if self.soft else old
        try:
            report = super()._done(recipe=recipe, seed=seed, params=params)
        finally:
            furnish.soften = old
        if self.ceiling:
            report["budget"] = self.ceiling
            report["problems"] = [q for q in report["problems"] if " ceiling of " not in q]
            if report["tris"] > self.ceiling:
                report["problems"].append(f"{report['tris']} tris is over its own ceiling of {self.ceiling}")
            report["ok"] = not report["problems"]
        return report

    def _own(self, owner):
        """Give each strip of the last loft its channel: owner[j] for the faces between ring j and j + 1."""
        g, last = self.p.grid, len(owner)
        for f in self.p.last:
            j = min(g[v][2] for v in f.verts)
            f[self.p.color_layer] = self.sheet.index[owner[min(j, last - 1)]]

    def cake(self, outline, layers, wave=0.35, waves=9, edge=0.05, top=0.12, foot=True):
        """Layers in one skin, from the bottom: (channel, z0, z1, bulge). Cream (Trim) swells unevenly.
        foot=False: its lower edge is hidden in something else."""
        n = len(outline)
        rings, owner, val = [], [], []
        flat = lambda d, z: [(x, y, z) for x, y in grow(outline, d)]
        for q, (ch, z0, z1, b) in enumerate(layers):
            h = z1 - z0
            if q == 0 and foot:
                rings += [flat(-edge - 0.06, z0)]
                val += [0.40]
            o = [b * (1 + (wave * math.sin(math.tau * waves * i / n + q) if ch == "Trim" else 0)) for i in range(n)]
            rings += [flat(o, z0 + (0.24 * h if foot or q else 0.0)), flat(o, z0 + 0.74 * h)]
            val += [0.84, 0.90]
            if q == len(layers) - 1:
                rings += [flat(-0.25 * top, z1 - 0.03), flat(-top, z1)]
                val += [0.95, 0.90]
                owner += [ch] * (4 if foot or q else 3)
            else:
                rings += [flat(-edge, z1)]
                val += [0.52]
                owner += [ch] * (3 if foot or q else 2)
        self.skin(rings)
        self._own(owner)
        g = self.p.grid
        cap = {id(f) for f in self.p.last if len(f.verts) > 4}
        self._uv(self.p.last, "cloth", lambda f, v: (0.86 if id(f) in cap else val[g[v][2]], 0.5 + 0.4 * math.sin(v.co.x * 2.3 + v.co.z) * math.cos(v.co.y * 1.9)))
        return self.p

    def icing(self, outline, z0, z1, n, drop=0.3, out=0.07, per=3, seed=1, colour="Trim", low=0.35):
        """Cream lying on an edge and running down in n uneven tongues; low=1: even ones, a cut
        scalloped trim. outline: any even plan."""
        rng = random.Random(seed)
        pts = [(x, y) for x, y, _ in even([(x, y, 0) for x, y in outline], n * per)]
        a = [low + (1 - low) * rng.random() for _ in range(n)]
        w = [a[i // per] * math.sin(math.pi * (i % per) / per) ** (0.6 if low >= 1 else 0.8) if i % per else 0.0 for i in range(n * per)]
        ring = lambda d, z: [(x, y, z) for x, y in grow(pts, d)]
        hang = [(x, y, z0 - drop * t) for (x, y), t in zip(grow(pts, out * 0.55), w)]
        belly = [(x, y, z0 + 0.05 - 0.62 * drop * t) for (x, y), t in zip(grow(pts, [out * (0.9 + 0.5 * t) for t in w]), w)]
        with self.on(colour):
            self.skin([ring(-0.03, z0 + 0.02), hang, belly, ring(out * 0.45, z1 - 0.045), ring(-0.11, z1)])
            g, val = self.p.grid, [0.35, 0.74, 0.92, 0.99, 0.93]
            self._uv(self.p.last, "cloth", lambda f, v: (val[g[v][2]], 0.5))
        return self.p

    def dollop(self, at, r, h=None, way=(0, 0, 1), points=5, turn=0.0, colour="Trim"):
        """Cream from a star nozzle: one twisted skin that ends in a soft tip."""
        h = h or 1.25 * r
        prof = [(0.80, 0.0, 0.50), (1.0, 0.16, 0.76), (0.90, 0.40, 0.88), (0.58, 0.66, 0.94), (0.24, 0.88, 0.98)]
        rings = []
        for j, (q, z, _) in enumerate(prof):
            rings.append([(r * q * (1.0 if i % 2 else 0.78) * math.cos(math.tau * i / points / 2 + turn + 0.42 * j), r * q * (1.0 if i % 2 else 0.78) * math.sin(math.tau * i / points / 2 + turn + 0.42 * j), h * z) for i in range(points * 2)])
        mark = self.mark()
        with self.on(colour):
            self.skin(rings + [[(0.06 * r, 0, h)]])
            g = self.p.grid
            val = [s for _, _, s in prof] + [1.0]
            self._uv(self.p.last, "cloth", lambda f, v: (max(0.0, val[g[v][2]] - (0.0 if g[v][3] % 2 else 0.15) * (g[v][2] < 5)), 0.5))
        self.place(mark, Matrix.Translation(at) @ frame(way))

    def piping(self, path, r=0.10, step=0.34, closed=False, sides=6, colour="Trim"):
        """A shell border: one cord that swells and narrows, like cream from a bag."""
        P = [Vector(q) for q in path] + ([Vector(path[0])] if closed else [])
        L = [0.0]
        for a, b in zip(P, P[1:]):
            L.append(L[-1] + (b - a).length)
        m = max(1, round(L[-1] / step))
        pts, rad = [], []
        for i in range(m * 3 + (0 if closed else 1)):
            s = L[-1] * (i // 3 + (0.0, 0.26, 0.64)[i % 3]) / m
            j = max(q for q in range(len(L) - 1) if L[q] <= s + 1e-9)
            pts.append(P[j].lerp(P[j + 1], min(1.0, (s - L[j]) / max(1e-9, L[j + 1] - L[j]))))
            rad.append(r * (0.55, 1.0, 0.84)[i % 3])
        with self.on(colour):
            self.cord(pts, rad, sides=sides, closed=closed, shade=lambda co, n: 0.76 + 0.20 * n.z)

    def ribbon(self, at, s, way=(0, -1, 0), droop=0.12, colour="Accent"):
        """A large bow without ends: two full loops with round shoulders, creased towards the knot."""
        mark = self.mark()
        with self.on(colour):
            for q in (-1, 1):
                secs = []
                for t, h, d in ((0.03, 0.10, 0.08), (0.20, 0.19, 0.12), (0.45, 0.31, 0.16), (0.70, 0.36, 0.16), (0.88, 0.30, 0.13), (0.97, 0.18, 0.08), (1.0, 0.07, 0.03)):
                    x, y0 = q * t * s, (0.20 * t - droop * t * t) * s
                    secs.append([(x, y0 + h * s, 0.0), (x, y0 + 0.62 * h * s, d * s), (x, y0 + 0.12 * h * s, d * s * (0.55 if t < 0.6 else 0.9)), (x, y0 - 0.55 * h * s, d * s), (x, y0 - h * s, 0.0), (x, y0, -0.6 * d * s)])
                self.skin(secs)
                g, val = self.p.grid, [0.46, 0.62, 0.78, 0.88, 0.94, 0.94, 0.90]
                self._uv(self.p.last, "cloth", lambda f, v: (val[g[v][2]] - (0.14 if g[v][3] == 2 and g[v][2] < 4 else 0.0) - (0.2 if g[v][3] == 5 else 0.0), 0.5))
            self.spin([(0.0, -0.06 * s, 0.5), (0.15 * s, 0.0, 0.70), (0.17 * s, 0.10 * s, 0.86), (0.10 * s, 0.19 * s, 0.95), (0.0, 0.21 * s, 0.96)], sides=10, scale=(0.92, 1.12, 1))
        self.place(mark, Matrix.Translation(at) @ self.face(way))

    def kernel(self, at, way, s, colour="Trim", rim=4, shade=0.92):
        """One seed: a small drop, half sunk; s its length."""
        mark = self.mark()
        ring = [(0, 0.56), (-0.34, -0.10), (0, -0.46), (0.34, -0.10)] if rim == 4 else [(0, 0.60), (-0.26, 0.16), (-0.32, -0.20), (0, -0.46), (0.32, -0.20), (0.26, 0.16)]
        with self.on(colour):
            self.skin([[(0, -0.08 * s, -0.20 * s)], [(x * s, y * s, 0.0) for x, y in ring], [(0, -0.08 * s, 0.22 * s)]])
            self.tone(shade)
        self.place(mark, Matrix.Translation(at) @ frame(way))

    def strawberry(self, at, way, r, L=None, sides=9, seeds=8, leaves=5, stem=True, turn=0.0, colour="Berry", seed="Trim", leaf=1.0):
        """at: the middle of its cap; way: from the cap to the tip; r: its largest radius."""
        L = L or 2.1 * r
        mark = self.mark()
        with self.on(colour):
            self.spin([(q * r, z * L, s) for q, z, s in BERRY], sides=sides)
        for i in range(seeds):
            t, a = 0.20 + 0.60 * (i + 0.5) / seeds, 2.39996 * i + 0.6
            j = max(q for q in range(1, len(BERRY) - 1) if BERRY[q][1] <= t)
            f = (t - BERRY[j][1]) / (BERRY[j + 1][1] - BERRY[j][1])
            q = r * (BERRY[j][0] + (BERRY[j + 1][0] - BERRY[j][0]) * f) * math.cos(math.pi / sides) ** 0.5
            self.kernel((q * math.cos(a), q * math.sin(a), t * L), (math.cos(a), math.sin(a), 1.6 * (t - 0.32)), 0.27 * r, seed)
        with self.on("Leaf"):
            for i in range(leaves):
                a = math.tau * i / leaves + 0.3
                self.leaf((0, 0, -0.035 * r), (math.cos(a), math.sin(a), 0.05), r * (1.0 if i % 2 else 0.86) * leaf, 0.52, up=(0, 0, -1), droop=0.24, shade=0.72 + 0.08 * (i % 2))
            if stem:
                self.cord([(0, 0, 0.05 * r), (0.04 * r, 0, -0.26 * r), (0.16 * r, 0, -0.50 * r)], [0.11 * r, 0.085 * r, 0.10 * r], sides=5, shade=0.66)
        self.place(mark, Matrix.Translation(at) @ frame(way, turn))

    # ---- Banana Pudding

    def banana(self, path, radii, tall=1.0, n=10, up=(0, 0, 1), ridge=0.07, tips=(1, 1), colour="Primary", flat=None):
        """A stuffed or carved banana along a smooth path: one skin with five soft ridges, the first and
        last strips (tips: how many) in Cocoa. up: the direction its section stands in; tall: how much
        higher than wide; flat: nothing goes below this z."""
        P, U = [Vector(q) for q in path], Vector(up)
        rings, m, step = [], len(P), 3 if n == 15 else 2  # 15: five clear ridges, as on the fruit
        for i, q in enumerate(P):
            t = (P[min(i + 1, m - 1)] - P[max(i - 1, 0)]).normalized()
            side = t.cross(U).normalized()
            v = side.cross(t).normalized()
            ring = []
            for j in range(n):
                a = math.tau * j / n + math.pi / 2
                k = radii[i] * (1 + (ridge if j % step == 0 else -ridge * 0.5))
                c = q + side * k * math.cos(a) + v * k * tall * math.sin(a)
                if flat is not None:
                    c.z = max(c.z, flat)
                ring.append(tuple(c))
            rings.append(ring)
        self.skin(rings)
        self._own(["Cocoa"] * tips[0] + [colour] * (m - 1 - sum(tips)) + ["Cocoa"] * tips[1])
        g = self.p.grid
        self.p.bm.normal_update()

        def u(f, v):
            j, i = g[v][2], g[v][3]
            return min(1.0, max(0.05, 0.76 + 0.12 * v.normal.z + (0.11 if i % step == 0 else -0.08) - (0.16 if j in (tips[0], m - 1 - tips[1]) else 0.0)))

        self._uv(self.p.last, "cloth", lambda f, v: (u(f, v), 0.5 + 0.4 * math.sin(g[v][2] * 0.9)))

    # ---- Cloud & Cotton

    def puff(self, lobes, front, back, matrix, n=44, k=5.0, steps=(0.30, 0.55, 0.74, 0.88, 0.97), behind=(0.45, 0.80, 0.96), colour="Primary", low=None):
        """A cloud stuffed as one cushion: lobes (x, y, rx, ry) melt into one outline and one swelling
        skin with soft valleys between them; `front` and `back` are its thickness to both sides. All
        lobes must be seen from the middle of the first one. low: cut level at this y (it stands there)."""
        cx, cy = lobes[0][0], lobes[0][1]
        big = max(min(q[2], q[3]) for q in lobes)

        def reach(a):
            dx, dy, far = math.cos(a), math.sin(a), 0.0
            for x, y, rx, ry in lobes:
                A = (dx / rx) ** 2 + (dy / ry) ** 2
                B = ((cx - x) * dx / rx ** 2 + (cy - y) * dy / ry ** 2)
                C = ((cx - x) / rx) ** 2 + ((cy - y) / ry) ** 2 - 1
                D = B * B - A * C
                if D > 0:
                    far = max(far, (-B + math.sqrt(D)) / A)
            if low is not None and dy < 0:
                far = min(far, (low - cy) / dy)
            return far

        def full(x, y):
            s = 0.0
            for u, v, rx, ry in lobes:
                q = 1 - ((x - u) / rx) ** 2 - ((y - v) / ry) ** 2
                if q > 0:
                    s += (math.sqrt(q) * (min(rx, ry) / big) ** 0.6) ** k
            return s ** (1 / k)

        dense = [math.tau * i / 360 for i in range(360)]
        edge = even([(cx + reach(a) * math.cos(a), cy + reach(a) * math.sin(a), 0) for a in dense], n)
        at = lambda s, h: [(cx + (x - cx) * s, cy + (y - cy) * s, h * max(0.16 * (1 - s) ** 0.5, full(cx + (x - cx) * s, cy + (y - cy) * s))) for x, y, _ in edge]
        mark = self.mark()
        with self.on(colour):
            self.skin([[(cx, cy, -back * full(cx, cy))]] + [at(s, -back) for s in behind] + [[(x, y, 0.0) for x, y, _ in edge]] + [at(s, front) for s in reversed(steps)] + [[(cx, cy, front * full(cx, cy))]])
            self.tone(lambda co, nn: 0.60 + 0.30 * min(1.0, abs(co.z) / max(0.01, front if co.z > 0 else back)) ** 0.7 + 0.05 * nn.y, relief=0.28)
        self.place(mark, matrix)

    def roll(self, r, thick, tall, at, n, per=4, pinch=0.16, colour="Accent", sides=8):
        """A stuffed ring, drawn in n times like a tufted border."""
        x, y, z = at
        rings = []
        for i in range(n * per):
            a, q = math.tau * i / n / per, 1 - pinch * (1 - math.sin(math.pi * (i % per) / per) ** 0.6 if i % per else 1.0)
            rings.append([(x + (r + thick * q * math.cos(b)) * math.cos(a), y + (r + thick * q * math.cos(b)) * math.sin(a), z + tall * q * math.sin(b)) for b in (math.tau * j / sides for j in range(sides))])
        with self.on(colour):
            self.skin(rings, closed=True)
            g = self.p.grid
            self.p.bm.normal_update()
            self._uv(self.p.last, "cloth", lambda f, v: (max(0.05, (0.52 if g[v][2] % per == 0 else 0.80) + 0.13 * v.normal.z), 0.5))

    # ---- upholstery

    def _sheet(self, co, faces, channel, shade):
        """A closed skin from points and faces; channel: a name or one for each face; shade: one for each point."""
        bm = self.p.bm
        V = [bm.verts.new(c) for c in co]
        F = [bm.faces.new([V[i] for i in f]) for f in faces]
        bmesh.ops.recalc_face_normals(bm, faces=F)
        bm.normal_update()
        self.p._piece(V, "accent").smooth()
        for i, f in enumerate(F):
            f[self.p.color_layer] = self.sheet.index[channel if isinstance(channel, str) else channel[i]]
        val = dict(zip(V, shade))
        self._uv(self.p.last, "cloth", lambda f, v: (min(1.0, max(0.03, val[v])), 0.5 + 0.4 * math.sin(v.co.x * 1.9 + v.co.z) * math.cos(v.co.y * 1.7)))
        return self.p

    def layers(self, outline, bands, bend=None, crease=0.035, uneven=0.12, lid=True):
        """Soft rolls on top of each other in one skin: (channel, z0, z1, bulge), with a crease between
        them. bend(x, y, z) -> z moves the whole stack; uneven: how hand-stuffed it looks."""
        n, rings, val, owner = len(outline), [], [], []
        bend = bend or (lambda x, y, z: z)

        def ring(d, z, s):
            rings.append([(x, y, bend(x, y, z)) for x, y in grow(outline, d)])
            val.append(s)

        for q, (ch, z0, z1, b) in enumerate(bands):
            h, plump = z1 - z0, [b * (1 + uneven * math.sin(math.tau * 5 * i / n + 1.7 * q) + uneven * math.sin(math.tau * 3 * i / n + q)) for i in range(n)]
            ring(-crease, z0, 0.30)
            if h < 0.2:
                ring(plump, z0 + 0.5 * h, 0.95)
                owner += [ch] * 2
            else:
                ring([0.92 * w for w in plump], z0 + 0.27 * h, 0.80)
                ring(plump, z0 + 0.72 * h, 0.90)
                owner += [ch] * 3
        if lid:
            ring(-0.05, bands[-1][2], 0.86)
            ring(-0.16, bands[-1][2] + 0.03, 0.88)
            owner += [bands[-1][0]] * 2
        else:
            ring(-crease, bands[-1][2], 0.4)
        self.skin(rings)
        self._own(owner)
        g = self.p.grid
        self._uv(self.p.last, "cloth", lambda f, v: (val[g[v][2]], 0.5 + 0.4 * math.sin(v.co.x * 2.3 + v.co.z) * math.cos(v.co.y * 1.9)))
        return self.p

    def drape(self, outline, z0, z1, n, drop=(0.2, 0.5), out=0.10, seed=1, bend=None, colour="Trim", first=0.0, inset=0.17):
        """Thick soft cream over an edge: n round tongues of uneven width and length."""
        rng = random.Random(seed)
        bend = bend or (lambda x, y, z: z)
        wide = [rng.uniform(0.75, 1.3) for _ in range(n)]
        long = []
        for i in range(n):  # a long one next to a short one, never a regular saw
            long.append(drop[0] + (drop[1] - drop[0]) * min(1.0, max(0.0, (0.75 if i % 2 else 0.22) + rng.uniform(-0.28, 0.28))))
        t, hang, run = [], [], first
        for w, d, e in zip(wide, long, long[1:] + long[:1]):
            for u, q in ((0.0, 0.0), (0.17, 0.74), (0.5, 1.0), (0.83, 0.74)):
                t.append((run + u * w / sum(wide)) % 1.0)
                hang.append(q * d + (1 - q) * 0.10)
            run += w / sum(wide)
        dense = [Vector((x, y)) for x, y, _ in even([(x, y, 0) for x, y in outline], 480)]
        order = sorted(range(len(t)), key=lambda i: t[i])
        pts, hang = [tuple(dense[int(t[i] * 480) % 480]) for i in order], [hang[i] for i in order]
        most = max(hang)
        ring = lambda d, z: [(x, y, bend(x, y, z if not isinstance(z, list) else z[i])) for i, (x, y) in enumerate(grow(pts, d))]
        with self.on(colour):
            self.skin([ring(0.55 * out, [z0 - h for h in hang]), ring([out * (1.0 + 0.35 * h / most) for h in hang], [z0 + 0.09 - 0.84 * h for h in hang]),
                       ring(out * 0.80, z1 - 0.10), ring(-inset, z1 + 0.03)])
            g, val = self.p.grid, [0.42, 0.88, 0.97, 1.0]
            self._uv(self.p.last, "cloth", lambda f, v: (val[g[v][2]] - (0.12 if g[v][2] == 1 and hang[g[v][3]] < 0.12 else 0.0), 0.5))
        return self.p

    def skirt(self, outline, z0, z1, n, out=0.08, colour="Trim"):
        """An even scalloped edge all round: n round tongues from z1 down to z0."""
        P = [Vector((x, y, 0)) for x, y in outline]
        dense = [Vector(q) for q in even(P, 960)]
        at = lambda i: (i // 4 + (0.0, 0.17, 0.5, 0.83)[i % 4]) / n
        pts = [tuple(dense[int(at(i) * 960) % 960])[:2] for i in range(n * 4)]
        q = [(0.0, 0.72, 1.0, 0.72)[i % 4] for i in range(n * 4)]
        low = [z1 - (z1 - z0) * (0.42 + 0.58 * w) for w in q]
        ring = lambda d, z: [(x, y, z if not isinstance(z, list) else z[i]) for i, (x, y) in enumerate(grow(pts, d))]
        with self.on(colour):
            self.skin([ring(-0.02, low), ring([out * (0.7 + 0.3 * w) for w in q], [z + 0.05 for z in low]), ring(0.0, z1)], closed=True)
            g = self.p.grid
            self._uv(self.p.last, "cloth", lambda f, v: ((0.40, 0.92, 0.70)[g[v][2]] - (0.22 if g[v][3] % 4 == 0 and g[v][2] == 1 else 0.0), 0.5))
        return self.p

    def wrap(self, x, z, r, y0, y1, n, side=1, thick=0.07, drop=(-0.09, 0.15), colour="Trim"):
        """Cream laid over a roll that lies along y at x, z: even round tongues on both sides.
        drop: how far below the roll's middle the cream reaches in the valleys and on the tongues."""
        rings, val = [], []
        for i in range(n * 4 + 1):
            u, q = i / (n * 4), (0.0, 0.76, 1.0, 0.76)[i % 4]
            end = 0.0 if i in (0, n * 4) else 1.0
            y, low = y0 + (y1 - y0) * u, drop[0] + (drop[1] - drop[0]) * q
            R = r + thick * (0.35 + 0.65 * end)
            a = math.asin(min(1.0, max(-1.0, low / R)))  # below the middle
            sec = []
            for t, k in ((-a, 1.0), (math.radians(24), 1.0), (math.radians(57), 1.0), (math.radians(90), 1.0), (math.radians(123), 1.0), (math.radians(156), 1.0), (math.pi + a, 1.0)):
                sec.append((x + R * k * math.cos(t), y, z + R * math.sin(t)))
            inner = r - 0.05
            sec += [(x - inner * math.cos(a), y, z - 0.8 * low), (x + inner * math.cos(a), y, z - 0.8 * low)]
            rings.append(sec)
            val.append([0.88 - 0.24 * (q == 0), 0.94, 0.98, 1.0, 0.98, 0.94, 0.88 - 0.24 * (q == 0), 0.35, 0.35])
        with self.on(colour):
            self.skin(rings)
            g = self.p.grid
            self._uv(self.p.last, "cloth", lambda f, v: (val[g[v][2]][g[v][3]], 0.5))
        return self.p

    def tufted(self, a, b, front, back, matrix, us, vs, tufts=(), sag=0.0, dip=0.09, pipe=0.045, colour="Accent", trim="Trim", base=0.80, corner=0.30):
        """A plump cushion of half-sizes a, b: grid lines us, vs (-1..1) on its face, piping along the
        seam, `tufts`: grid places (i, j) drawn in and closed with a button."""
        place = lambda u, v: (a * u * math.sqrt(1 - corner * v ** 4), b * v * math.sqrt(1 - corner * u ** 4))
        full = lambda u, v: (max(0.0, 1 - abs(u) ** 4) * max(0.0, 1 - abs(v) ** 4)) ** 0.42
        co, val, m, n = [], [], len(us), len(vs)
        spots = [place(us[i], vs[j]) for i, j in tufts]
        for j, v in enumerate(vs):
            for i, u in enumerate(us):
                x, y = place(u, v)
                edge = i in (0, m - 1) or j in (0, n - 1)
                near = max([math.exp(-((x - p) ** 2 + (y - q) ** 2) / 0.045) for p, q in spots] or [0.0])
                h = pipe * 0.7 if edge else front * full(u, v) - sag * (1 - u * u) * (1 - v * v) - dip * near
                co.append((x * (0.985 if edge else 1.0), y * (0.985 if edge else 1.0), h))
                val.append(0.42 if edge else base + 0.12 * full(u, v) - 0.34 * near)
        rim = [i for i in range(m)] + [j * m + m - 1 for j in range(1, n)] + [(n - 1) * m + i for i in range(m - 2, -1, -1)] + [j * m for j in range(n - 2, 0, -1)]
        faces = [(j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i) for j in range(n - 1) for i in range(m - 1)]
        own, last, R = [colour] * len(faces), rim, [co[i] for i in rim]
        for q, (k, d, z, s, ch) in enumerate(((1.0, pipe, pipe * 0.55, 0.98, trim), (1.0, pipe, -pipe * 0.55, 0.86, trim), (0.985, 0.0, -pipe * 0.8, 0.40, trim), (1.0, 0.0, -0.55 * back, base - 0.02, colour), (0.90, 0.0, -back, base - 0.26, colour))):
            start = len(co)
            for (x, y, _), (gx, gy) in zip(R, grow([(x, y) for x, y, _ in R], d)):
                co.append((gx * k, gy * k, z))
                val.append(s)
            new = list(range(start, start + len(rim)))
            for i in range(len(rim)):
                i2 = (i + 1) % len(rim)
                faces.append((last[i], last[i2], new[i2], new[i]))
                own.append(ch)
            last = new
        faces.append(tuple(last))
        own.append(colour)
        mark = self.mark()
        self._sheet(co, faces, own, val)
        for (i, j), (x, y) in zip(tufts, spots):
            h = co[j * m + i][2]
            with self.on(trim):
                self.spin([(0.068, h - 0.015, 0.45), (0.062, h + 0.030, 0.92), (0.0, h + 0.05, 1.0)], (x, y, 0), sides=5)
        self.place(mark, matrix)
        return self.p

    def swirl(self, at, r, h, turns=2.4, way=(0, 0, 1), turn=0.0, sides=5, per=8, curl=0.12, colour="Trim"):
        """Piped cream: one rope that winds up in `turns`, thinner and thinner, to a tip that curls over."""
        m, path, rad = round(turns * per), [], []
        for i in range(m + 1):
            t = i / m
            q = r * (0.27 * (1 - t) ** 0.9 + 0.11)  # thickness of the rope
            c = 0.62 * r * (1 - t) ** 0.85
            a = turn + math.tau * turns * t
            path.append((c * math.cos(a), c * math.sin(a), 0.30 * r + (h - 0.30 * r) * t ** 0.95))
            rad.append(q)
        d = turn + math.tau * turns
        path.append((curl * r * math.cos(d + 1.0), curl * r * math.sin(d + 1.0), h + 0.20 * r))
        path.append((2.6 * curl * r * math.cos(d + 1.3), 2.6 * curl * r * math.sin(d + 1.3), h + 0.26 * r))
        rad += [0.095 * r, 0.035 * r]
        mark = self.mark()
        with self.on(colour):
            self.cord(path, rad, sides=sides, ref=(0, 0, 1), shade=lambda co, n: 1.0 - 0.42 * max(0.0, abs(n.z) - 0.35) / 0.65 * (co.z < 0.85 * h))
        self.place(mark, Matrix.Translation(at) @ frame(way))

    def fruit(self, at, way, r, L, sides=12, leaves=6, turn=0.0, flat=0.88, leaf=1.0, colour="Berry", seed="Trim"):
        """A whole strawberry: heart shoulders, a soft tip, seeds sunk in dimples, leaves that lift off
        and a short stem. at: the middle of its cap; way: from the cap to the tip."""
        prof = [(0.26, 0.055, 0.42), (0.66, 0.0, 0.66), (0.95, 0.13, 0.82), (1.0, 0.29, 0.88), (0.90, 0.48, 0.88), (0.70, 0.67, 0.86), (0.40, 0.87, 0.84)]
        rows, step = {2: 0, 3: 2, 4: 0, 5: 2}, 4
        spots, rings, shade = [], [], []
        for j, (q, z, s) in enumerate(prof):
            ring, line = [], []
            for i in range(sides):
                a = math.tau * i / sides
                hit = j in rows and (i + rows[j]) % step == 0
                k = q * r * (0.962 if hit else 1.0)
                c = (k * math.cos(a), flat * k * math.sin(a), z * L)
                ring.append(c)
                line.append(s - (0.20 if hit else 0.0))
                if hit:
                    spots.append((c, (math.cos(a), math.sin(a) / flat, 1.5 * (z - 0.30))))
            rings.append(ring)
            shade.append(line)
        rings.append([(0, 0, L)])
        shade.append([0.8])
        mark = self.mark()
        with self.on(colour):
            self.skin(rings)
            g = self.p.grid
            self._uv(self.p.last, "cloth", lambda f, v: (shade[g[v][2]][g[v][3]], 0.5))
        for c, w in spots:
            self.kernel(c, w, 0.21 * r, seed)
        with self.on("Leaf"):
            for i in range(leaves):
                a = math.tau * i / leaves + 0.3
                self.leaf((0.05 * r * math.cos(a), 0.05 * r * math.sin(a), -0.10 * r), (math.cos(a), math.sin(a), 0.06 - 0.30 * (i % 2)), r * (1.18 if i % 2 else 1.02) * leaf, 0.54, up=(0, 0, -1), droop=0.26, shade=0.72 + 0.09 * (i % 2))
            self.cord([(0, 0, 0.03 * r), (0.03 * r, 0, -0.26 * r), (0.15 * r, 0, -0.46 * r)], [0.12 * r, 0.09 * r, 0.11 * r], sides=5, shade=0.66)
        self.place(mark, Matrix.Translation(at) @ frame(way, turn))

    def felt(self, path, up, wide, thick, shade=0.74, tip=0.9, wave=0.0):
        """A soft stuffed leaf along a path of points: two full halves, a sunk midrib, a pointed end.
        up: which way it faces; wide: half its width at its fullest; wave: soft notches in its edge."""
        P, U = [Vector(q) for q in path], Vector(up)
        m, rings, val = len(P), [], []
        for i, q in enumerate(P):
            t = i / (m - 1)
            d = (P[min(i + 1, m - 1)] - P[max(i - 1, 0)]).normalized()
            s = d.cross(U).normalized()
            n = s.cross(d).normalized()
            if i == m - 1:
                rings.append([tuple(q)])
                val.append([shade + 0.14])
                continue
            w = wide * smooth([(0, 0.34), (0.22, 0.80), (0.45, 1.0), (0.70, 0.80), (tip, 0.34), (1.0, 0.0)], t) * (1 + wave * (1 if i % 2 else -1))
            h = thick * (0.55 + 0.45 * math.sin(math.pi * min(1.0, t + 0.25)))
            rings.append([tuple(q + s * w * a + n * h * b) for a, b in ((-1, 0.18), (-0.86, 0.66), (-0.42, 1.0), (0, 0.52), (0.42, 1.0), (0.86, 0.66), (1, 0.18), (0, 0.0))])
            low = -0.26 * (1 - t) ** 3
            val.append([shade + low + e for e in (-0.22, 0.08, 0.14, -0.20, 0.14, 0.08, -0.22, -0.3)])
        self.skin(rings)
        g = self.p.grid
        self._uv(self.p.last, "cloth", lambda f, v: (min(1.0, max(0.05, val[g[v][2]][g[v][3] if len(val[g[v][2]]) > 1 else 0])), 0.5))
        return self.p

    def stitch(self, a, b, out, r=0.02, lift=0.6, colour="Trim", shade=0.92):
        """One hand stitch from a to b on a surface that faces `out`: a short plump thread."""
        A, B, O = Vector(a), Vector(b), Vector(out).normalized()
        d = (B - A).normalized()
        s = d.cross(O).normalized()
        ring = lambda q, k: [tuple(q + s * r * k), tuple(q + O * r * (lift + k)), tuple(q - s * r * k), tuple(q - O * r * 0.8)]
        with self.on(colour):
            self.skin([[tuple(A - O * r * 0.8)], ring(A.lerp(B, 0.22), 0.95), ring(A.lerp(B, 0.78), 0.95), [tuple(B - O * r * 0.8)]])
            self.tone(shade)
