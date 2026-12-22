"""One padded body for a shelf plush: a single closed skin with small grown-out
parts.

For toys that only sit there (plush_decor_*): no bones, no weights. A form is a
distance field (eggs and tubes blended with sewn.blend), a Pod is the mesh:

    form = lambda q: pod.rest(sewn.egg(q, (0, 0, .4), (.4, .35, .4)), q.z)
    b = pod.Pod(form, centre=(0, 0, .4), pole=(0, 0, 1), rings=(0, 25, 50, ...), sides=18)
    b.grow("wing", at=(.4, 0, .4), cells=(2, 1), path=[...], radii=[...], side=(0, 1, 0))
    parts = b.sew(p)                                      # {part: faces}, then velvet.Look

- star body: each vert is where a ray from `centre` leaves the form, so one row
  of the net can follow any blended shape without folding. Put the pole where
  the detail is (the face of a curled cat), the net is densest there.
- grow() takes cells out of the net and carries their rim on along a path: an
  ear, a wing, a tail or a horn is the same skin, not a part stuck on.
- pad() turns a few hand-set points into an evenly rounded path with a domed tip.
- colours are painted on afterwards (velvet.py), so the net carries shape only.
- Face sets round button eyes, a drawn mouth and a small nose on the finished skin.

Define every volume first, then round it: blend head and body over a short
distance (k about 0.05), so each part keeps its own outline.
"""

import math

import bmesh
from mathutils import Euler, Vector
from mathutils.bvhtree import BVHTree

from .plush import UP, smoothstep


def rest(f, z, floor=0.0, k=0.06):
    """Let a form rest on z = floor: a flat contact patch with a rounded edge.
    Sink the form about 0.05 into the floor, or the patch shrinks to a point."""
    g = floor - z
    h = max(k - abs(f - g), 0.0) / k
    return max(f, g) + h * h * k / 4


class Pod:
    def __init__(self, form, centre, pole, rings, sides=18, left=None, reach=2.0):
        """rings: degrees from the pole, or functions of a column's angle from the
        top (0 on the back's midline, 180 underneath) for a band() whose edges
        aren't round; end below 180 to leave the net open for end(). left:
        direction of column 0 (the toy's left if it can be)."""
        self.form, self.centre, self.reach = form, Vector(centre), reach
        self.bm = bmesh.new()
        self.part = self.bm.faces.layers.int.new("part")
        self.names = ["body"]
        axis = Vector(pole).normalized()
        a = Vector(left) if left else (Vector((1, 0, 0)) if abs(axis.x) < 0.9 else Vector((0, 1, 0)))
        a = (a - axis * a.dot(axis)).normalized()
        b = axis.cross(a)
        top = math.atan2(b.z, a.z)
        self.off = [abs(math.degrees(math.remainder(math.tau * i / sides - top, math.tau))) for i in range(sides)]
        self.rows = []
        for ring in rings:
            row = []
            for i in range(1 if ring in (0, 180) else sides):
                phi, th = math.tau * i / sides, math.radians(ring(self.off[i]) if callable(ring) else ring)
                d = axis * math.cos(th) + (a * math.cos(phi) + b * math.sin(phi)) * math.sin(th)
                row.append(self.bm.verts.new(self.skin(d)))
            self.rows.append(row)
        for lo, hi in zip(self.rows, self.rows[1:]):
            self._join(lo, hi)
        self.rim = self.rows[-1]
        self.pinned = set(self.rim) if len(self.rim) > 1 else set()  # rims that parts grow from
        self.openings = []

    def _join(self, lo, hi, part=0):
        n = max(len(lo), len(hi))
        if len(lo) == 2 * len(hi) > 2:
            for i, v in enumerate(hi):
                a, b, c, w = lo[2 * i], lo[2 * i + 1], lo[(2 * i + 2) % n], hi[(i + 1) % len(hi)]
                for vs in ((a, b, v), (b, w, v), (b, c, w)):
                    self.bm.faces.new(vs)[self.part] = part
            return
        for i in range(n):
            j = (i + 1) % n
            vs = (lo[0], hi[i], hi[j]) if len(lo) == 1 else (lo[i], lo[j], hi[0]) if len(hi) == 1 else (lo[i], lo[j], hi[j], hi[i])
            self.bm.faces.new(vs)[self.part] = part

    def skin(self, d):
        """Where the ray from the centre along d leaves the form."""
        d = Vector(d).normalized()
        hi, n = self.reach, 60
        lo = next((hi * (1 - i / n) for i in range(1, n) if self.form(self.centre + d * hi * (1 - i / n)) < 0), 0.0)
        hi = lo + self.reach / n
        for _ in range(18):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if self.form(self.centre + d * mid) < 0 else (lo, mid)
        return self.centre + d * lo

    def _outward(self):
        bmesh.ops.recalc_face_normals(self.bm, faces=list(self.bm.faces))
        if sum(f.calc_center_median().dot(f.normal) * f.calc_area() for f in self.bm.faces) < 0:
            bmesh.ops.reverse_faces(self.bm, faces=list(self.bm.faces))
        self.bm.normal_update()

    def _name(self, part):
        if part not in self.names:
            self.names.append(part)
        return self.names.index(part)

    # ---- grown parts -----------------------------------------------------

    def grow(self, part, at, cells, path, radii, side, seat=None, bend=None, tip=0.6, dip=None, collar=1.4):
        """Grow a part out of the block of `cells` = (rows, columns) nearest to
        `at`. path[0] lies on the body; radii are r or (along side, across).
        seat = (along side, across) first rounds the opening to that size, with a
        narrow collar of body cloth round it, so the turn into the part is
        shaded there and not across the whole next cell.
        dip = (name, row): from that row of the path on it is another cloth."""
        at = Vector(at)
        n = len(self.rows[1])
        best = None
        for r in range(1, len(self.rows) - 1 - cells[0]):
            for c in range(n):
                rim = self._rim(r, c, cells)
                if rim is None:
                    continue
                gap = (sum((v.co for v in rim), Vector()) / len(rim) - at).length
                if best is None or gap < best[0]:
                    best = (gap, r, c, rim)
        _, r, c, rim = best
        inside = [self.rows[r + i][(c + j) % n] for i in range(1, cells[0]) for j in range(1, cells[1])]
        block = {v for i in range(cells[0] + 1) for j in range(cells[1] + 1) for v in (self.rows[r + i][(c + j) % n],)}
        gone = [f for f in {f for v in block for f in v.link_faces} if all(v in block for v in f.verts)]
        bmesh.ops.delete(self.bm, geom=gone, context="FACES_ONLY")
        for v in inside:
            self.bm.verts.remove(v)
        if seat:
            t, s, u = self._frame(path, 0, side)
            turn, foot = self._angles(rim, Vector(path[0]), s, u), []
            for v, phi in zip(rim, turn):
                out = s * seat[0] * math.cos(phi) + u * seat[1] * math.sin(phi)
                v.co = self.skin(Vector(path[0]) + out * collar - self.centre)
                foot.append(self.bm.verts.new(self.skin(Vector(path[0]) + out - self.centre)))
            self._join(rim, foot)
            self.pinned |= set(foot)
            self.openings.append(rim)
            rim = foot
        self._carry(rim, part, path, radii, side, bend, tip, dip)
        return self

    def end(self, part, path, radii, side, bend=None, tip=0.6, half=False):
        """Carry the open end of the body itself on along a path (a tail). tip=None
        closes it flat, front sewn to back. half:
        with every second column only, enough for a part thinner than the body."""
        self._carry(self.rim, part, path, radii, side, bend, tip, half=half)
        return self

    def _ease(self, reach=3, rounds=6):
        """Even out the net round the openings, along the form: a rim drawn tight
        leaves long flat cells there, which show as dents. Once, after the last
        grow(), so that every part finds the cells it asked for."""
        ring, near = {v for rim in self.openings for v in rim}, set()
        self.pinned |= ring
        self.openings = []
        for _ in range(reach):
            ring = {e.other_vert(v) for v in ring for e in v.link_edges} - near
            near |= ring
        body = {v for row in self.rows for v in row if v.is_valid}
        near = {v for v in near & body if v not in self.pinned and all(f[self.part] == 0 for f in v.link_faces)}
        for _ in range(rounds):
            new = {v: v.co.lerp(sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges), 0.5) for v in near}
            for v, co in new.items():
                v.co = self.skin(co - self.centre)

    def _rim(self, r, c, cells):
        h, w, n = cells[0], cells[1], len(self.rows[1])
        rows = self.rows
        if any(len(rows[r + i]) == 1 for i in range(h + 1)):
            return None
        loop = ([rows[r][(c + j) % n] for j in range(w)] + [rows[r + i][(c + w) % n] for i in range(h)]
                + [rows[r + h][(c + w - j) % n] for j in range(w)] + [rows[r + h - i][c % n] for i in range(h)])
        if not all(v.is_valid for v in loop):
            return None
        block = {rows[r + i][(c + j) % n] for i in range(h + 1) for j in range(w + 1)}
        if not all(v.is_valid for v in block):
            return None
        whole = [f for f in {f for v in block for f in v.link_faces} if all(v in block for v in f.verts)]
        return loop if len(whole) == h * w else None

    def _frame(self, path, i, side):
        a, b = Vector(path[max(i - 1, 0)]), Vector(path[min(i + 1, len(path) - 1)])
        t = (b - a).normalized()
        s = side(i / (len(path) - 1)) if callable(side) else Vector(side)
        s = (s - t * s.dot(t)).normalized()
        return t, s, t.cross(s)

    @staticmethod
    def _angles(rim, c, s, u):
        return [math.atan2((v.co - c).dot(u), (v.co - c).dot(s)) for v in rim]

    def _carry(self, rim, part, path, radii, side, bend, tip, dip=None, half=False):
        k, n = self._name(part), len(rim)
        t, s, u = self._frame(path, 0, side)
        c = sum((v.co for v in rim), Vector()) / n
        ang = self._angles(rim, c, s, u)
        for i in range(1, n):  # unroll, so they run on without a jump
            while ang[i] - ang[i - 1] > math.pi:
                ang[i] -= math.tau
            while ang[i] - ang[i - 1] < -math.pi:
                ang[i] += math.tau
        turn = 1 if ang[-1] > ang[0] else -1
        start = sum(a - turn * math.tau * i / n for i, a in enumerate(ang)) / n
        last = rim
        if half:
            ang, n = ang[::2], n // 2
        for i in range(1, len(path)):
            t, s, u = self._frame(path, i, side)
            ra, rb = radii[i] if isinstance(radii[i], (tuple, list)) else (radii[i], radii[i])
            even = smoothstep(0, 2.5, i)
            row = []
            for j in range(n):
                phi = ang[j] + (start + turn * math.tau * j / n - ang[j]) * even
                x, y = math.cos(phi), math.sin(phi)
                q = Vector(path[i]) + s * ra * x + u * rb * y
                if bend:
                    q += t * bend(i / (len(path) - 1), x, y)
                row.append(self.bm.verts.new(q))
            k = self._name(dip[0]) if dip and i > dip[1] else k
            self._join(last, row, k)
            last = row
        if tip is None:  # flat end (a fluke's edge): sew front to back, not to one point
            m = round(-2 * start / (turn * math.tau / n))
            done = set()
            for j in range(n):
                vs = list(dict.fromkeys(last[i % n] for i in (j, j + 1, m - j - 1, m - j)))
                if len(vs) > 2 and frozenset(vs) not in done:
                    done.add(frozenset(vs))
                    self.bm.faces.new(vs)[self.part] = k
            return
        r = radii[-1]
        r = min(r) if isinstance(r, (tuple, list)) else r
        q = Vector(path[-1]) + t * (r * tip + (bend(1.0, 0, 0) if bend else 0))
        self._join(last, [self.bm.verts.new(q)], k)

    # ---- into the prop -------------------------------------------------------

    def sew(self, p, floor=0.0, grip=0.012):
        """Copy the skin into the Prop as one smooth piece: {part: faces}.
        Whatever lies within `grip` of the floor is pressed flat onto it, so the
        toy rests on a patch and not on a point."""
        self._ease()
        for v in self.bm.verts:
            if v.co.z < floor + grip:
                v.co.z = floor
        V = {v: p.bm.verts.new(v.co) for v in self.bm.verts if v.link_faces}
        out, new = {}, {}
        idx = p.palette.idx("cottage_cream")
        p.pieces += 1
        for f in self.bm.faces:
            g = p.bm.faces.new([V[v] for v in f.verts])
            g[p.color_layer], g[p.piece_layer], g[p.shade_layer] = idx, p.pieces, 1.0
            new[g] = self.names[f[self.part]]
        bmesh.ops.recalc_face_normals(p.bm, faces=list(new))
        if sum(f.calc_center_median().dot(f.normal) * f.calc_area() for f in new) < 0:
            bmesh.ops.reverse_faces(p.bm, faces=list(new))
        for f, name in new.items():
            out.setdefault(name, []).append(f)
        p.bm.normal_update()
        p.last = list(new)
        self.bm.free()
        p.smooth()
        return out


def curve(points, steps=6):
    """A smooth line through the points (Catmull-Rom)."""
    q = [Vector(c) for c in points]
    q = [2 * q[0] - q[1], *q, 2 * q[-1] - q[-2]]
    out = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        for t in (i / steps for i in range(steps)):
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3))
    return out + [q[-2]]


def pad(path, radii, rows, cap=0.9, dome=(38, 66)):
    """Path and radii for grow() or end(): the hand-set points drawn as a curve,
    `rows` even steps along it and a domed tip like a stuffed one. radii are
    (along side, across); cap: height of the dome against the larger one."""
    rr = [r if isinstance(r, (tuple, list)) else (r, r) for r in radii]
    line, wide = curve(path, 12), curve([(a, b, 0) for a, b in rr], 12)
    far = [0.0]
    for a, b in zip(line, line[1:]):
        far.append(far[-1] + (b - a).length)

    def at(s):
        i = next((i for i in range(1, len(far)) if far[i] >= s - 1e-9), len(far) - 1)
        t = (s - far[i - 1]) / ((far[i] - far[i - 1]) or 1)
        return line[i - 1].lerp(line[i], t), wide[i - 1].lerp(wide[i], t)

    out = [at(far[-1] * i / rows) for i in range(rows + 1)]
    end, w = out[-1]
    t = (line[-1] - line[-3]).normalized()
    h = cap * max(w.x, w.y)
    for a in dome:
        k = math.radians(a)
        out.append((end + t * h * math.sin(k), w * math.cos(k)))
    last = out[-1][1]
    tip = h * (1 - math.sin(math.radians(dome[-1]))) / min(last.x, last.y)
    return {"path": [tuple(c) for c, _ in out], "radii": [(q.x, q.y) for _, q in out], "tip": tip}


# ---- face --------------------------------------------------------------------------


class Face:
    """A head's front as a flat sheet: x to the toy's left, y up, from `centre`.
    turn = degrees (pitch, roll, yaw): looking up, tilted, turned to its left."""

    def __init__(self, p, centre, turn=(0, 0, 0)):
        self.p, self.c = p, Vector(centre)
        m = Euler([math.radians(a) for a in turn]).to_matrix()
        self.x, self.front, self.y = m @ Vector((1, 0, 0)), m @ Vector((0, -1, 0)), m @ Vector((0, 0, 1))
        p.bm.normal_update()
        self.tree = BVHTree.FromBMesh(p.bm)

    def at(self, x, y):
        """(point, normal) of the skin at sheet position x, y."""
        o = self.c + self.x * x + self.y * y
        hit = self.tree.ray_cast(o + self.front * 3, -self.front)
        if hit[0] is None:
            raise ValueError(f"no face at {x:.2f}, {y:.2f}")
        return hit[0], hit[1] if hit[1].dot(self.front) > 0 else -hit[1]

    def eye(self, x, y, r, tall=1.15, sides=12):
        """Glossy-looking button painted matte: an oval bead with two soft lights."""
        p = self.p
        c, n = self.at(x, y)
        n = (n + self.front * 1.4).normalized()
        up = (self.y - n * self.y.dot(n)).normalized()
        side = up.cross(n)

        def dome(c, r, rows, ramp, u):
            rings = [[tuple(c + (side * math.cos(a) + up * tall * math.sin(a)) * r * k + n * r * h) for a in (math.tau * i / m for i in range(m))]
                     if k else [tuple(c + n * r * h)] for k, h, m in rows]
            p.loft(rings, color="cottage_cream").smooth()
            p._map(p.last, ramp, lambda v: (u + 0.25 * max(0.0, v.normal.dot(UP)), 0.5))

        dome(c, r, [(0.96, -0.5, sides), (1.0, 0.1, sides), (0.74, 0.42, sides), (0, 0.56, 1)], "ink", 0.05)
        dome(c + up * r * 0.42 + side * r * 0.3 + n * r * 0.36, r * 0.33, [(1, -0.4, 7), (0.8, 0.2, 7), (0, 0.35, 1)], "milk", 0.7)
        dome(c - up * r * 0.42 - side * r * 0.3 + n * r * 0.36, r * 0.17, [(1, -0.4, 5), (0, 0.4, 1)], "milk", 0.4)

    def line(self, points, r, ramp="cocoa", lift=0.25, sides=5, steps=3):
        """A soft drawn line (a mouth, a sleeping eye): round, tapering a little to
        blunt ends."""
        flat = curve([(x, y, 0) for x, y in points], steps)
        path = [self.at(q[0], q[1])[0] + self.front * r * lift for q in flat]
        rings, n = [], len(path) - 1
        for i, c in enumerate(path):
            t = (path[min(i + 1, n)] - path[max(i - 1, 0)]).normalized()
            s = t.cross(self.front).normalized()
            w = r * (0.62 + 0.38 * math.sin(math.pi * i / n))
            rings.append([tuple(c + (s * math.cos(a) + self.front * 0.7 * math.sin(a)) * w) for a in (math.tau * k / sides for k in range(sides))])
        a, b = (path[0] - path[1]).normalized(), (path[-1] - path[-2]).normalized()
        rings = [[tuple(path[0] + a * r * 0.45)], *rings, [tuple(path[-1] + b * r * 0.45)]]
        self.p.loft(rings, color="cottage_cream").smooth()
        self.p._map(self.p.last, ramp, lambda v: (0.3, 0.5))

    def button(self, x, y, size, ramp, sides=10, sink=0.35, light=(0.35, 0.5), shape=None):
        """A small padded oval (a nose, a beak): size = (half width, half height, depth)."""
        c, n = self.at(x, y)
        n = (n + self.front).normalized()
        up = (self.y - n * self.y.dot(n)).normalized()
        side, (w, h, d) = up.cross(n), size
        rings = []
        for k, z in ((0.9, -0.5), (1.0, 0.0), (0.82, 0.55), (0.45, 0.88), (0, 1.0)):
            ring = []
            for a in [math.tau * i / sides for i in range(sides)] if k else [0]:
                u, v = math.cos(a) * k, math.sin(a) * k
                if shape:
                    u, v = shape(u, v)
                ring.append(tuple(c + side * w * u + up * h * v + n * d * (z - sink)))
            rings.append(ring)
        self.p.loft(rings, color="cottage_cream").smooth()
        self.p._map(self.p.last, ramp, lambda v: (light[0] + light[1] * (0.5 + 0.5 * v.normal.dot(UP)), 0.5))
