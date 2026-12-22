"""Building blocks for low-poly props.

A Prop collects pieces (boxes, cylinders, cones, spheres) into one bmesh,
tagging each face with a palette color. finish() turns it into a single
flat-shaded Blender mesh object, UV-mapped onto the game's palette image.

Units are studs (1 Blender unit = 1 stud). Z is up, and the front of a prop
faces -Y (Blender's front view). Positions given as `at` are the BASE center
of boxes, cylinders and cones, and the CENTER of spheres.

Style (games/<game>/game.json "style", see references/STYLE.md):
  gradient  0..0.4  swatches shade light (top) to dark (bottom); each face's
                    shade follows its height within its piece (or the whole
                    prop with gradient_span "prop")
  outline   studs   a black cartoon outline built into the mesh (inverted
                    hull); doubles the triangle count, so budget for it
Held and wall-mounted props set where Studio should put their pivot with
p.pivot(at) (a grip, a hinge, a wall bracket); geometry still sits on z=0.
p.attach(name, at) records named attachment points (a seat, a tabletop
plane, shelf slots) that place_prop.luau creates as Attachments.

Not everything is faceted (references/cozy-bakery-guide.md 3.5): rigid
parts stay flat-shaded; p.smooth() marks a curved piece (dough, cushions,
bowls) smooth, with edges sharper than the game's sharp_angle kept crisp.
p.shade(k) scales how much of the palette gradient a piece uses (1 = all,
0 = flat), so furniture can stay clean while food gets the full bake.
p.lathe(profile) spins an (r, z) profile into a round solid: pies, buns,
macaron shells, cups, bowls, turned legs; squareness > 2 makes rounded-square
rings (cushions), arc < 360 a cut solid (a halved strawberry) whose flat cut
face can carry a painted pattern. p.prism(outline) extrudes a flat outline,
with holes: an arched chair back with a heart cut out, a scalloped apron, a
leaf, a bow.

Low-poly is not low-detail. Where the palette has painted tiles
(palette.py), p.ramp(name, fn) paints a piece with a smooth colour ramp
(golden-to-toasted crust, glossy custard, berries lit from above) and
p.pattern(name) projects a texture tile onto it (gingham, planks, a berry's
cut face). Furniture stays simple geometry with patterned textiles; food gets
richer geometry and paint.

    import lowpoly as lp
    p = lp.Prop("PineTree")
    p.cylinder(r=0.5, h=4, sides=6, color="bark")
    p.cone(r=3, h=4, at=(0, 0, 3), sides=7, color="leaf")
    p.jitter(0.15, seed=1)
    report = p.finish()
"""

import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

from . import checks as _check
from .palette import Palette

COLLECTION = "LowPoly"
MATERIAL = "LP_Palette"
COLOR_LAYER = "lp_color"
PIECE_LAYER = "lp_piece"
SMOOTH_LAYER = "lp_smooth"
SHADE_LAYER = "lp_shade"
TILE_LAYER = "lp_tile"  # 0 = palette swatch, n = painted tile n-1
TU_LAYER, TV_LAYER = "lp_tu", "lp_tv"


def _matrix(at=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
    euler = Euler([math.radians(a) for a in rot], "XYZ")
    return Matrix.LocRotScale(Vector(at), euler, Vector(scale))


class Prop:
    def __init__(self, name, game="default", category=None, sheet=None):
        self.name = name
        self.game = game
        self.category = category  # picks a budget from game.json "category_budgets"
        self.palette = Palette(game, sheet)
        self.keep_origin = False  # True: (0, 0) stays the origin (a rig's root) instead of the box centre
        self.bones = {}  # bone name -> deform group index, filled by Prop.bind
        self.bm = bmesh.new()
        self.color_layer = self.bm.faces.layers.int.new(COLOR_LAYER)
        self.piece_layer = self.bm.faces.layers.int.new(PIECE_LAYER)
        self.smooth_layer = self.bm.faces.layers.int.new(SMOOTH_LAYER)
        self.shade_layer = self.bm.faces.layers.float.new(SHADE_LAYER)
        self.tile_layer = self.bm.faces.layers.int.new(TILE_LAYER)
        self.tu = self.bm.loops.layers.float.new(TU_LAYER)
        self.tv = self.bm.loops.layers.float.new(TV_LAYER)
        self.painter = None  # velvet.Look: gives the prop a painted picture of its own
        self.cut = []  # the flat cut face(s) of the last partial lathe
        self.grid = {}  # vertex -> (s, t, ring, side) of the last lathe or loft
        self.warnings = []
        self._attachments = {}
        self.pieces = 0
        self.last = []  # faces of the most recent piece
        self.meta = {}
        self._pivot = None
        self.style = dict(self.palette.cfg.get("style", {}))

    # ---- pieces -------------------------------------------------------

    def _piece(self, verts, color):
        faces = list({f for v in verts for f in v.link_faces})
        idx = self.palette.idx(color)
        self.pieces += 1
        for f in faces:
            f[self.color_layer] = idx
            f[self.piece_layer] = self.pieces
            f[self.shade_layer] = 1.0
        self.last = faces
        return self

    def box(self, size=(1, 1, 1), at=(0, 0, 0), rot=(0, 0, 0), color="wood"):
        """Box of `size` (x, y, z) standing on `at`."""
        sx, sy, sz = size
        m = _matrix(at, rot) @ Matrix.Translation((0, 0, sz / 2)) @ Matrix.Diagonal((sx, sy, sz, 1))
        res = bmesh.ops.create_cube(self.bm, size=1.0, matrix=m)
        return self._piece(res["verts"], color)

    def cylinder(self, r=0.5, h=1, sides=8, at=(0, 0, 0), rot=(0, 0, 0), color="wood", r_top=None, scale=(1, 1, 1)):
        """Cylinder (or frustum, with r_top) standing on `at`. Use 5-8 sides for low-poly."""
        r_top = r if r_top is None else r_top
        m = _matrix(at, rot, scale) @ Matrix.Translation((0, 0, h / 2))
        res = bmesh.ops.create_cone(
            self.bm, cap_ends=True, cap_tris=False, segments=sides, radius1=r, radius2=r_top, depth=h, matrix=m
        )
        verts = res["verts"]
        if r_top == 0 or r == 0:
            # A zero radius leaves coincident verts at the tip; weld them.
            bmesh.ops.remove_doubles(self.bm, verts=verts, dist=1e-5)
            verts = [v for v in verts if v.is_valid]
        return self._piece(verts, color)

    def cone(self, r=0.5, h=1, sides=8, at=(0, 0, 0), rot=(0, 0, 0), color="leaf", scale=(1, 1, 1)):
        """Cone standing on `at`, tip up."""
        return self.cylinder(r=r, h=h, sides=sides, at=at, rot=rot, color=color, r_top=0, scale=scale)

    def sphere(self, r=0.5, detail=1, at=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), color="stone"):
        """Icosphere centered on `at`. detail 0 = 20 tris, 1 = 80, 2 = 320."""
        m = _matrix(at, rot, scale)
        res = bmesh.ops.create_icosphere(self.bm, subdivisions=detail + 1, radius=r, matrix=m)
        return self._piece(res["verts"], color)

    def lathe(self, profile, sides=16, at=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), color="wood", phase=0.0,
              squareness=2.0, arc=360.0, cut_pattern=None):
        """Spin a profile of (radius, z) points, listed bottom to top, around Z.
        A radius of 0 at either end closes it to a point; otherwise that end
        gets a flat cap. Use 10-16 sides for small round things, 16-24 for
        hero food and bowls, 6-8 for turned furniture legs. phase turns the
        rings (degrees). squareness 2 is a circle; 4-6 a rounded square (with
        scale, a rounded rectangle: cushions). arc < 360 spins only part way
        and closes the solid with a flat cut face (kept in p.cut); cut_pattern
        paints that face with a pattern tile fitted to the profile."""
        m = _matrix(at, rot, scale)
        full = arc >= 360.0
        n = sides if full else sides + 1
        e = 2.0 / squareness

        def unit(a):
            c, s_ = math.cos(a), math.sin(a)
            return (math.copysign(abs(c) ** e, c), math.copysign(abs(s_) ** e, s_))

        rings, local = [], {}
        self.grid = {}
        for r, z in profile:
            if r <= 1e-6:
                v = self.bm.verts.new(m @ Vector((0, 0, z)))
                local[v] = (0.0, z)
                rings.append([v])
                continue
            ring = []
            for i in range(n):
                a = math.radians(phase) + math.radians(arc) * i / sides
                cx, cy = unit(a)
                v = self.bm.verts.new(m @ Vector((r * cx, r * cy, z)))
                local[v] = (r if i == 0 else -r if i == n - 1 else 0.0, z)
                ring.append(v)
            rings.append(ring)
        verts = [v for ring in rings for v in ring]
        steps = sides if full else n - 1
        self._grid(rings, steps)
        for lo, hi in zip(rings, rings[1:]):
            if len(lo) == 1 and len(hi) == 1:
                continue
            for i in range(steps):
                j = (i + 1) % n
                if len(lo) == 1:
                    self.bm.faces.new((lo[0], hi[i], hi[j]))
                elif len(hi) == 1:
                    self.bm.faces.new((lo[i], lo[j], hi[0]))
                else:
                    self.bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
        if len(rings[0]) > 1:
            self.bm.faces.new(list(reversed(rings[0])))
        if len(rings[-1]) > 1:
            self.bm.faces.new(rings[-1])
        self.cut = []
        if not full:
            left = [ring[0] for ring in rings]
            right = [ring[-1] for ring in reversed(rings) if len(ring) > 1]
            loop = left + [v for v in right if v not in left]
            if len(loop) >= 3:
                self.cut = [self.bm.faces.new(loop)]
        self.bm.normal_update()
        self._piece(verts, color)
        if cut_pattern and self.cut:
            rmax = max(r for r, _ in profile) or 1.0
            zs = [z for _, z in profile]
            z0, z1 = min(zs), max(zs)
            self._map(self.cut, cut_pattern, lambda v: ((local[v][0] + rmax) / (2 * rmax), (local[v][1] - z0) / ((z1 - z0) or 1)))
        return self

    def _grid(self, rings, steps):
        k = max(1, len(rings) - 1)
        self.grid = {v: (i / steps if len(ring) > 1 else 0.5, j / k, j, i)
                     for j, ring in enumerate(rings) for i, v in enumerate(ring)}

    def loft(self, rings, at=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), color="wood"):
        """Skin a solid over closed cross-sections: rings of (x, y, z) points,
        all the same length (a one-point ring closes to a tip). For shapes a
        lathe can't spin: a croissant, a coiled roll, a rounded cake wedge.
        Flat caps close the ends."""
        m = _matrix(at, rot, scale)
        R = [[self.bm.verts.new(m @ Vector(c)) for c in ring] for ring in rings]
        n = max(len(r) for r in R)
        new = []
        for lo, hi in zip(R, R[1:]):
            for i in range(n):
                j = (i + 1) % n
                if len(lo) == 1:
                    new.append(self.bm.faces.new((lo[0], hi[i], hi[j])))
                elif len(hi) == 1:
                    new.append(self.bm.faces.new((lo[i], lo[j], hi[0])))
                else:
                    new.append(self.bm.faces.new((lo[i], lo[j], hi[j], hi[i])))
        for end in (R[0], R[-1]):
            if len(end) > 1:
                new.append(self.bm.faces.new(end))
        bmesh.ops.recalc_face_normals(self.bm, faces=new)
        self.bm.normal_update()
        self.cut = []
        self._grid(R, n)
        return self._piece([v for r in R for v in r], color)

    def band(self, first, last):
        """Faces of the last lathe or loft between two ring numbers."""
        return [f for f in self.last if f.is_valid and all(first <= self.grid[v][2] <= last for v in f.verts)]

    def prism(self, outline, depth=0.2, holes=(), at=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), color="wood",
              pattern=None):
        """Extrude a flat outline of (x, z) points, drawn in the front (XZ)
        plane, by `depth` along Y (centred on at.y), with optional holes (lists
        of points inside it). For cut-out chair backs, scalloped aprons,
        arched signs, leaves and bows. pattern paints both faces with a tile
        fitted to the outline's bounds."""
        m = _matrix(at, rot, scale)
        loops = [list(outline)] + [list(h) for h in holes]
        xs = [x for x, _ in outline]
        zs = [z for _, z in outline]
        x0, x1, z0, z1 = min(xs), max(xs), min(zs), max(zs)
        local, verts, fronts, backs = {}, [], [], []
        for pts in loops:
            F = [self.bm.verts.new(m @ Vector((x, -depth / 2, z))) for x, z in pts]
            B = [self.bm.verts.new(m @ Vector((x, depth / 2, z))) for x, z in pts]
            for v, (x, z) in zip(F + B, pts + pts):
                local[v] = ((x - x0) / ((x1 - x0) or 1), (z - z0) / ((z1 - z0) or 1))
            k = len(pts)
            for i in range(k):
                j = (i + 1) % k
                self.bm.faces.new((F[i], F[j], B[j], B[i]))
            fronts += [self.bm.edges.get((F[i], F[(i + 1) % k])) for i in range(k)]
            backs += [self.bm.edges.get((B[i], B[(i + 1) % k])) for i in range(k)]
            verts += F + B
        caps = []
        for edges in (fronts, backs):
            res = bmesh.ops.triangle_fill(self.bm, use_beauty=True, use_dissolve=False, edges=edges)
            caps += [g for g in res["geom"] if isinstance(g, bmesh.types.BMFace)]
        self.bm.normal_update()
        self._piece(verts, color)
        if pattern:
            self._map(self._faces(None), pattern, lambda v: local[v])
        return self

    # ---- shaping ------------------------------------------------------

    def smooth(self, piece="last", on=True):
        """Smooth-shade a curved piece; flat is the default for rigid parts."""
        for f in self._faces(None if piece == "last" else piece):
            f[self.smooth_layer] = 1 if on else 0
        return self

    def shade(self, amount, piece="last"):
        """How much of the palette gradient the piece spans: 1 full, 0 flat."""
        for f in self._faces(None if piece == "last" else piece):
            f[self.shade_layer] = float(amount)
        return self

    # ---- painted tiles ----------------------------------------------

    def _map(self, faces, tile_name, uv_of):
        t = self.palette.tile(tile_name) + 1
        for f in faces:
            if not f.is_valid:
                continue
            f[self.tile_layer] = t
            for loop in f.loops:
                u, v = uv_of(loop.vert)
                loop[self.tu], loop[self.tv] = u, v

    def ramp(self, name, fn="up", across=None, piece="last"):
        """Paint a piece with ramp `name` (left stop at u=0, right at u=1).
        fn(co, normal) -> u per vertex, or "up" (lit from above: undersides
        take the first stops, tops the last) or "height" (bottom to top of
        the piece). across(co) -> v picks the row of the strip (brush streaks
        and speckle vary along it); by default it varies around the Z axis."""
        faces = self._faces(None if piece == "last" else piece)
        if not faces:
            return self
        self.bm.normal_update()
        zs = [v.co.z for f in faces for v in f.verts]
        z0, z1 = min(zs), max(zs)
        t = self.palette.tile(name) + 1
        for f in faces:
            f[self.tile_layer] = t
            sm = f[self.smooth_layer]
            for loop in f.loops:
                co = loop.vert.co
                n = loop.vert.normal if sm else f.normal
                if fn == "up":
                    u = 0.5 + 0.5 * n.z
                elif fn == "height":
                    u = (co.z - z0) / ((z1 - z0) or 1)
                else:
                    u = fn(co.copy(), n.copy())
                if across is not None:
                    v = across(co.copy())
                else:
                    a = math.atan2(co.y, co.x) / math.pi  # -1..1
                    v = abs((a * 2) % 2 - 1)  # continuous all the way round
                loop[self.tu], loop[self.tv] = u, v
        return self

    def ramp_grid(self, name, fn, piece="last"):
        """Paint the last lathe or loft by its own grid: fn(s, t, co, normal)
        -> (u, v) in the tile, with s 0..1 around and t 0..1 from the first
        ring to the last. For paint that follows the form (a coil's cinnamon
        edge, seeds on a berry). At the seam s jumps from near 1 to 0, so use
        a function that wraps, such as food.mirror."""
        faces = self._faces(None if piece == "last" else piece)
        self.bm.normal_update()
        t = self.palette.tile(name) + 1
        for f in faces:
            f[self.tile_layer] = t
            for loop in f.loops:
                v = loop.vert
                g = self.grid[v]
                loop[self.tu], loop[self.tv] = fn(g[0], g[1], v.co.copy(), v.normal.copy())
        return self

    def pattern(self, name, axis="auto", cell=None, angle=0.0, piece="last"):
        """Project pattern tile `name` onto a piece. axis "z" maps from above,
        "x"/"y" from the side, "auto" picks per face (box mapping). cell is
        the size of one pattern cell in studs (checks, boards, dots), so
        gingham stays the same size on a cushion and a tablecloth; None fits
        the tile to the piece. angle turns the pattern about Z (degrees)."""
        faces = self._faces(None if piece == "last" else piece)
        if not faces:
            return self
        spec = self.palette.patterns.get(name, {})
        cells = spec.get("cells", spec.get("boards", 12))
        ca, sa = math.cos(math.radians(-angle)), math.sin(math.radians(-angle))

        def rot(c):
            return Vector((c.x * ca - c.y * sa, c.x * sa + c.y * ca, c.z))

        pairs = {"z": (0, 1), "x": (1, 2), "y": (0, 2)}
        verts = {v for f in faces for v in f.verts}
        rc = {v: rot(v.co) for v in verts}
        lo = [min(c[k] for c in rc.values()) for k in range(3)]
        hi = [max(c[k] for c in rc.values()) for k in range(3)]
        span = [(hi[k] - lo[k]) or 1 for k in range(3)]
        if cell:
            tile = cells * cell
            if max(span) > tile + 1e-6:
                self.warnings.append(f"pattern {name}: piece spans {max(span):.2f} studs, the tile only {tile:.2f}; edges clamp")
            span = [tile] * 3
        t = self.palette.tile(name) + 1
        for f in faces:
            n = rot(f.normal)
            ax = axis if axis != "auto" else "xyz"[max(range(3), key=lambda k: abs(n[k]))]
            a, b = pairs[ax]
            f[self.tile_layer] = t
            for loop in f.loops:
                c = rc[loop.vert]
                loop[self.tu] = (c[a] - lo[a]) / span[a]
                loop[self.tv] = (c[b] - lo[b]) / span[b]
        return self

    def attach(self, name, at):
        """A named attachment point, in the same coordinates as the pieces."""
        self._attachments[name] = Vector(at)
        return self

    def bind(self, weights, piece="last"):
        """Skin a piece to bones: a bone name (rigid), or fn(co) -> {bone: weight}.
        Weights are normalised; Roblox reads at most four bones per vertex."""
        layer = self.bm.verts.layers.deform.verify()
        for v in self._verts(None if piece == "last" else piece):
            w = {weights: 1.0} if isinstance(weights, str) else {b: x for b, x in weights(v.co.copy()).items() if x > 1e-3}
            if len(w) > 4:
                raise ValueError(f"{len(w)} bones on one vertex; Roblox reads four")
            total = sum(w.values())
            v[layer].clear()
            for b, x in w.items():
                v[layer][self.bones.setdefault(b, len(self.bones))] = x / total
        return self

    def _faces(self, piece):
        if piece == "all":
            return list(self.bm.faces)
        return [f for f in (piece if piece is not None else self.last) if f.is_valid]

    def _verts(self, piece):
        return list({v for f in self._faces(piece) for v in f.verts})

    def jitter(self, amount=0.1, seed=0, piece="last", vertical=True):
        """Nudge vertices randomly for an organic look. Deterministic for a given seed."""
        rng = random.Random(seed)
        verts = sorted(self._verts(None if piece == "last" else piece), key=lambda v: tuple(round(c, 4) for c in v.co))
        for v in verts:
            dz = rng.uniform(-amount, amount) if vertical else 0.0
            v.co += Vector((rng.uniform(-amount, amount), rng.uniform(-amount, amount), dz))
        return self

    def bevel(self, width=0.1, piece="last", segments=1):
        """Bevel the edges of a piece. One segment is a cheap chamfer (rigid
        parts); 2-3 segments round soft parts such as cushions."""
        faces = self._faces(None if piece == "last" else piece)
        if not faces:
            return self
        idx = faces[0][self.color_layer]  # read before bevel replaces faces
        piece_id = faces[0][self.piece_layer]
        smooth_flag = faces[0][self.smooth_layer]
        shade_amt = faces[0][self.shade_layer]
        # Only real creases: flat edges inside a triangulated cap stay put.
        edges = [e for e in {e for f in faces for e in f.edges}
                 if len(e.link_faces) < 2 or e.calc_face_angle(0.0) > math.radians(5)]
        res = bmesh.ops.bevel(
            self.bm, geom=edges, offset=width, offset_type="OFFSET", segments=segments, profile=0.5, affect="EDGES",
            clamp_overlap=True,
        )
        new_faces = [f for f in res.get("faces", []) if f.is_valid]
        for f in new_faces:
            f[self.color_layer] = idx
            f[self.piece_layer] = piece_id
            f[self.smooth_layer] = smooth_flag
            f[self.shade_layer] = shade_amt
        self.last = [f for f in faces if f.is_valid] + new_faces
        return self

    def paint(self, color, piece="last", up=None, down=None, where=None):
        """Repaint faces. up=0.7 paints faces whose normal points up (z > 0.7);
        down likewise; where(face_center, normal) -> bool for anything else."""
        idx = self.palette.idx(color)
        for f in self._faces(None if piece == "last" else piece):
            n = f.normal
            if up is not None and n.z <= up:
                continue
            if down is not None and n.z >= -down:
                continue
            if where is not None and not where(f.calc_center_median(), n):
                continue
            f[self.color_layer] = idx
        return self

    def warp(self, fn, piece="last"):
        """Move every vertex of a piece through fn(co) -> new co (a mathutils
        Vector in, any 3-sequence out): crimped pie rims, bulges, tapers."""
        for v in self._verts(None if piece == "last" else piece):
            v.co = Vector(fn(v.co.copy()))
        return self

    def move(self, offset, piece="last"):
        bmesh.ops.translate(self.bm, vec=Vector(offset), verts=self._verts(None if piece == "last" else piece))
        return self

    def rotate(self, rot, piece="last", center=(0, 0, 0)):
        m = _matrix(rot=rot)
        bmesh.ops.rotate(self.bm, cent=Vector(center), matrix=m, verts=self._verts(None if piece == "last" else piece))
        return self

    def scale(self, s, piece="last", center=(0, 0, 0)):
        s = (s, s, s) if isinstance(s, (int, float)) else s
        bmesh.ops.scale(self.bm, vec=Vector(s), space=Matrix.Translation(-Vector(center)),
                        verts=self._verts(None if piece == "last" else piece))
        return self

    def pivot(self, at):
        """Where Studio should put this prop's pivot, in the same coordinates
        as the pieces (for example the grip of a sword or a sign's wall
        bracket). Recorded in the export sidecar; place_prop.luau applies it."""
        self._pivot = Vector(at)
        return self

    # ---- output -------------------------------------------------------

    def _gradient_uvs(self, uv_layer):
        span = self.style.get("gradient_span", "piece")
        ranges = {}
        for f in self.bm.faces:
            key = f[self.piece_layer] if span == "piece" else 0
            lo, hi = ranges.get(key, (math.inf, -math.inf))
            for v in f.verts:
                lo, hi = min(lo, v.co.z), max(hi, v.co.z)
            ranges[key] = (lo, hi)
        for f in self.bm.faces:
            lo, hi = ranges[f[self.piece_layer] if span == "piece" else 0]
            h = hi - lo
            k = f[self.shade_layer]
            for loop in f.loops:
                t = (loop.vert.co.z - lo) / h if h > 1e-6 else 0.5
                loop[uv_layer].uv = self.palette.uv(f[self.color_layer], 0.5 + (t - 0.5) * k)

    def _outline(self, width, color):
        """Inverted hull: a copy of every piece pushed out along its vertex
        normals with flipped faces. Back-face culling hides the copy except
        where it shows past the silhouette, which reads as a drawn outline."""
        idx = self.palette.idx(color)
        src = list(self.bm.faces)
        floor = min((v.co.z for v in self.bm.verts), default=0.0)
        dup = bmesh.ops.duplicate(self.bm, geom=src)
        new_faces = [g for g in dup["geom"] if isinstance(g, bmesh.types.BMFace)]
        new_verts = [g for g in dup["geom"] if isinstance(g, bmesh.types.BMVert)]
        self.bm.normal_update()
        for v in new_verts:
            v.co += v.normal * width
            v.co.z = max(v.co.z, floor)  # no outline under the base: it stays on the ground
        bmesh.ops.reverse_faces(self.bm, faces=new_faces)
        for f in new_faces:
            f[self.color_layer] = idx
            f[self.piece_layer] = -1
            f[self.tile_layer] = 0
        return new_faces


    def finish(self, recipe=None, seed=None, params=None):
        """Build the Blender object (replacing one with the same name) and check it.
        Returns the check report (a small dict)."""
        bm = self.bm
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))

        # Palette UVs: flat swatch centers, or a light-to-dark gradient by height.
        uv_layer = bm.loops.layers.uv.verify()
        if self.palette.gradient > 0:
            self._gradient_uvs(uv_layer)
        else:
            for f in bm.faces:
                uv = self.palette.uv(f[self.color_layer])
                for loop in f.loops:
                    loop[uv_layer].uv = uv
        # Painted tiles (ramps, patterns) replace the swatch UVs of their faces.
        for f in bm.faces:
            t = f[self.tile_layer]
            if t > 0:
                for loop in f.loops:
                    loop[uv_layer].uv = self.palette.tile_uv(t - 1, loop[self.tu], loop[self.tv])

        outline = float(self.style.get("outline", 0.0))
        if outline > 0:
            hull = self._outline(outline, self.style.get("outline_color", "black"))
            uv = None
            for f in hull:
                uv = uv or self.palette.uv(f[self.color_layer])
                for loop in f.loops:
                    loop[uv_layer].uv = uv

        # Origin at bottom center.
        offset, box_center = Vector((0, 0, 0)), Vector((0, 0, 0))
        height = 0.0
        if bm.verts:
            xs = [v.co.x for v in bm.verts]
            ys = [v.co.y for v in bm.verts]
            zs = [v.co.z for v in bm.verts]
            offset = Vector((-(min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2, -min(zs)))
            if self.keep_origin:
                offset.x = offset.y = 0.0
                box_center = Vector(((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, 0))
                if self._pivot is None:
                    self._pivot = Vector((0, 0, min(zs)))
            bmesh.ops.translate(bm, vec=offset, verts=list(bm.verts))
            height = max(zs) - min(zs)

        mesh_name = self.name
        old = bpy.data.objects.get(self.name)
        if old is not None:
            old_mesh = old.data if old.type == "MESH" else None
            bpy.data.objects.remove(old, do_unlink=True)
            if old_mesh is not None and old_mesh.users == 0:
                bpy.data.meshes.remove(old_mesh)
        stale = bpy.data.meshes.get(mesh_name)
        if stale is not None and stale.users == 0:
            bpy.data.meshes.remove(stale)  # an orphan would push the new mesh to "<name>.001"
        mesh = bpy.data.meshes.new(mesh_name)
        bm.to_mesh(mesh)
        bm.free()
        smooth = [0] * len(mesh.polygons)
        attr = mesh.attributes.get(SMOOTH_LAYER)
        if attr is not None:
            attr.data.foreach_get("value", smooth)
        if any(smooth):
            # Keep rims and creases crisp inside smooth pieces. This also marks
            # every face smooth, so the per-face flags are applied after it.
            mesh.set_sharp_from_angle(angle=math.radians(float(self.style.get("sharp_angle", 50))))
        for poly, sm in zip(mesh.polygons, smooth):
            poly.use_smooth = bool(sm)
        mesh.materials.append(_palette_material(self.palette))

        obj = bpy.data.objects.new(self.name, mesh)
        _collection().objects.link(obj)
        for b in self.bones:  # in index order, as the weights refer to them
            obj.vertex_groups.new(name=b)
        obj["lp_game"] = self.game
        if self.palette.sheet:
            obj["lp_sheet"] = self.palette.sheet
        if self._pivot is not None:
            p = self._pivot + offset - box_center
            # Offset from the bounding-box center, which is where Roblox puts a MeshPart.
            obj["lp_pivot"] = [p.x, p.y, p.z - height / 2]
        if outline > 0:
            obj["lp_outline"] = outline
        center = box_center + Vector((0, 0, height / 2))
        if self._attachments:
            obj["lp_attachments"] = {k: list(v + offset - center) for k, v in self._attachments.items()}
        if self.category:
            obj["lp_category"] = self.category
        if self.warnings:
            obj["lp_warnings"] = self.warnings
        if recipe:
            obj["lp_recipe"] = recipe
        if seed is not None:
            obj["lp_seed"] = seed
        if params:
            obj["lp_params"] = repr(params)
        if self.painter:
            self.painter.bake(obj, self.name)
        return _check.check(obj, self.game)


def _collection():
    coll = bpy.data.collections.get(COLLECTION)
    if coll is None:
        coll = bpy.data.collections.new(COLLECTION)
        bpy.context.scene.collection.children.link(coll)
    return coll


def _palette_material(palette):
    """One material per game: an unlit-looking palette image with nearest sampling."""
    name = f"{MATERIAL}_{palette.key}"
    mat = bpy.data.materials.get(name)
    img_path = palette.write_png()
    img = bpy.data.images.get(f"palette_{palette.key}.png")
    if img is None:
        img = bpy.data.images.load(img_path)
        img.name = f"palette_{palette.key}.png"
    else:
        img.filepath = img_path
        img.reload()
    if mat is not None:
        return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 0.9
    # Exported without the image, so keep the base factor white and
    # single-sided: no tint and no back-face rendering cost in Roblox.
    bsdf.inputs["Base Color"].default_value = (1, 1, 1, 1)
    mat.use_backface_culling = True
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = "Linear"  # Roblox filters bilinearly; preview the same
    tex.location = (-350, 0)
    links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    return mat
