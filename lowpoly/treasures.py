"""Shapes of the Little Treasures collection (furniture found in presents), on top of lowpoly/sweets.py.

    from lowpoly import treasures
    k = treasures.Kit(p, "seating", primary="cream", accent="dustyPink")
    k.applique(heart(0.6), k.front, 0.04)            # cloth or embroidery laid on whatever is there
    k.running(points, k.front)                       # a running stitch along a line on that surface
    k.plump(outline, front, back, matrix, "Accent")  # a stuffed or carved shape seen from both sides

Everything sewn on is cast onto the finished surface below it, so nothing floats and nothing sinks in:
make the surface first, then what lies on it. Hearts and stars: heart(w), star(r).
"""
import math

from mathutils import Vector
from mathutils.bvhtree import BVHTree

from . import sweets
from .cozy import curve, even, frame, rounded  # noqa: F401  (recipes take them from here)
from .sweets import grow, lobes, plan, smooth  # noqa: F401


def heart(w, x=0.0, y=0.0, n=20):
    """A full heart of width w, point down, its middle at x, y."""
    return sweets.heart(w, x, y, n)


def star(r, x=0.0, y=0.0, points=5, deep=0.58, turn=0.0, soft=True):
    """A star with blunt, soft points, one of them up."""
    out = []
    for i in range(points):
        a = math.pi / 2 + math.tau * i / points + turn
        for d, q in ((-0.10, 0.95), (0.10, 0.95), (0.5, deep)) if soft else ((0, 1.0), (0.5, deep)):
            b = a + d * math.tau / points
            out.append((x + r * q * math.cos(b), y + r * q * math.sin(b)))
    return out


def ellipse(a, b, x=0.0, y=0.0, n=14):
    return [(x + a * math.cos(math.tau * i / n), y + b * math.sin(math.tau * i / n)) for i in range(n)]


class Kit(sweets.Kit):
    _tree = None

    # ---- on a surface

    def cast(self, start, way):
        """Where a ray meets what has been made so far: (point, normal towards the viewer)."""
        n = len(self.p.bm.faces)
        if not self._tree or self._tree[0] != n:
            self.p.bm.normal_update()
            self._tree = (n, BVHTree.FromBMesh(self.p.bm))
        d = Vector(way).normalized()
        q, m, _, _ = self._tree[1].ray_cast(Vector(start), d)
        if q is None:
            raise ValueError(f"nothing to lay it on from {tuple(start)} along {tuple(way)}")
        return q, m if m.dot(d) < 0 else -m

    def front(self, x, z):
        return self.cast((x, -9, z), (0, 1, 0))

    def rear(self, x, z):
        return self.cast((-x, 9, z), (0, -1, 0))

    def above(self, x, y):
        return self.cast((x, y, 9), (0, 0, -1))

    def applique(self, outline, on, thick=0.035, channel="Accent", shade=0.84, steps=((0.86, 1.0),), sink=0.02, middle=1.1):
        """A sewn-on shape that follows the surface below it. on(u, v) -> (point, normal). thick: how far
        it stands out; steps: (scale, share of thick) from the edge inwards."""
        cx, cy = sum(x for x, _ in outline) / len(outline), sum(y for _, y in outline) / len(outline)
        at = lambda s: [on(cx + (x - cx) * s, cy + (y - cy) * s) for x, y in outline]
        rim = at(1.0)
        rings = [[tuple(q - n * sink) for q, n in rim], [tuple(q + n * thick * 0.55) for q, n in rim]]
        rings += [[tuple(q + n * thick * h) for q, n in at(s)] for s, h in steps]
        q, n = on(cx, cy)
        rings.append([tuple(q + n * thick * middle)])
        with self.on(channel):
            self.skin(rings)
            g, last = self.p.grid, len(rings) - 1
            val = [shade - 0.34, shade - 0.10] + [shade + 0.06] * (last - 1)
            self._uv(self.p.last, "cloth", lambda f, v: (min(1.0, max(0.03, val[g[v][2]])), 0.5 + 0.35 * math.sin(v.co.x * 5) * math.cos(v.co.z * 5)))
        return self.p

    def running(self, points, on=None, long=0.10, gap=0.07, r=0.017, channel="Trim", shade=0.94, closed=False, lift=0.0):
        """A running stitch along a line: short plump threads with gaps. on(u, v) lays it on a surface;
        without it points are (point, outward) in space."""
        P = [(on(*q) if on else (Vector(q[0]), Vector(q[1]).normalized())) for q in points]
        if closed:
            P.append(P[0])
        L = [0.0]
        for (a, _), (b, _) in zip(P, P[1:]):
            L.append(L[-1] + (b - a).length)
        m = max(1, round(L[-1] / (long + gap)))
        step = L[-1] / m

        def spot(s):
            j = min(len(L) - 2, max(i for i in range(len(L)) if L[i] <= s + 1e-9))
            t = (s - L[j]) / max(1e-9, L[j + 1] - L[j])
            return P[j][0].lerp(P[j + 1][0], t), P[j][1].lerp(P[j + 1][1], t).normalized()

        for i in range(m):
            (a, n), (b, o) = spot(step * (i + 0.5) - step * 0.29), spot(step * (i + 0.5) + step * 0.29)
            u = (n + o).normalized()
            self.stitch(tuple(a + u * lift), tuple(b + u * lift), tuple(u), r=r, colour=channel, shade=shade)

    def thread(self, points, on, r=0.03, channel="Cocoa", shade=0.55, sides=5, taper=True):
        """One thick embroidered line on a surface: a closed eye, a stem."""
        P = [on(*q) for q in points]
        m = len(P)
        rad = [r * (0.55 if taper and i in (0, m - 1) else 1.0) for i in range(m)]
        with self.on(channel):
            self.cord([tuple(q + n * r * 0.35) for q, n in P], rad, sides=sides, shade=shade)

    # ---- in the round

    def plump(self, outline, front, back, matrix, channel="Accent", steps=((0.60, 0.90), (0.88, 0.62)), shade=0.84, edge=0.0, tile=None):
        """A shape swelling `front` along its own +z and `back` along -z. edge: a straight rim that high."""
        c = Vector((sum(x for x, _ in outline) / len(outline), sum(y for _, y in outline) / len(outline), 0))
        ring = lambda s, z: [(c.x + (x - c.x) * s, c.y + (y - c.y) * s, z) for x, y in outline]
        h = edge / 2
        rings = [[(c.x, c.y, -back - h)]] if back else []
        val = [shade - 0.16] if back else []
        if back:
            rings += [ring(s, -back * q - h) for s, q in steps]
            val += [shade - 0.16] * len(steps)
        rings += [ring(1.0, -h)] + ([ring(1.0, h)] if edge else [])
        val += [shade - 0.18] + ([shade - 0.04] if edge else [])
        rings += [ring(s, front * q + h) for s, q in reversed(steps)] + [[(c.x, c.y, front + h)]]
        val += [shade + 0.08] * (len(steps) + 1)
        mark = self.mark()
        with self.on(channel):
            self.skin(rings)
            if tile:
                self.lay(lambda co: (co.x, co.y), tile)
            else:
                g = self.p.grid
                self._uv(self.p.last, "cloth", lambda f, v: (min(1.0, max(0.03, val[g[v][2]])), 0.5 + 0.4 * math.sin(v.co.x * 4.1) * math.cos(v.co.y * 3.7)))
        self.place(mark, matrix)
        return self.p

    def dome(self, at, way, a, b, h, channel="Accent", sides=12, shade=0.86, sink=0.03):
        """A soft oval button or pad that rests on a point."""
        self.plump(ellipse(a, b, n=sides), h, sink, _at(at, way), channel, steps=((0.62, 0.80), (0.90, 0.46)), shade=shade)


def _at(at, way):
    from mathutils import Matrix

    return Matrix.Translation(at) @ frame(way)
