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


def _matrix(at=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
    euler = Euler([math.radians(a) for a in rot], "XYZ")
    return Matrix.LocRotScale(Vector(at), euler, Vector(scale))


class Prop:
    def __init__(self, name, game="default"):
        self.name = name
        self.game = game
        self.palette = Palette(game)
        self.bm = bmesh.new()
        self.color_layer = self.bm.faces.layers.int.new(COLOR_LAYER)
        self.piece_layer = self.bm.faces.layers.int.new(PIECE_LAYER)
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

    # ---- shaping ------------------------------------------------------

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

    def bevel(self, width=0.1, piece="last"):
        """Bevel the edges of a piece with one segment (cheap chamfer)."""
        faces = self._faces(None if piece == "last" else piece)
        if not faces:
            return self
        idx = faces[0][self.color_layer]  # read before bevel replaces faces
        piece_id = faces[0][self.piece_layer]
        edges = list({e for f in faces for e in f.edges})
        res = bmesh.ops.bevel(
            self.bm, geom=edges, offset=width, offset_type="OFFSET", segments=1, profile=0.5, affect="EDGES",
            clamp_overlap=True,
        )
        new_faces = [f for f in res.get("faces", []) if f.is_valid]
        for f in new_faces:
            f[self.color_layer] = idx
            f[self.piece_layer] = piece_id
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
            for loop in f.loops:
                t = (loop.vert.co.z - lo) / h if h > 1e-6 else 0.5
                loop[uv_layer].uv = self.palette.uv(f[self.color_layer], t)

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

        outline = float(self.style.get("outline", 0.0))
        if outline > 0:
            hull = self._outline(outline, self.style.get("outline_color", "black"))
            uv = None
            for f in hull:
                uv = uv or self.palette.uv(f[self.color_layer])
                for loop in f.loops:
                    loop[uv_layer].uv = uv

        # Origin at bottom center.
        offset = Vector((0, 0, 0))
        height = 0.0
        if bm.verts:
            xs = [v.co.x for v in bm.verts]
            ys = [v.co.y for v in bm.verts]
            zs = [v.co.z for v in bm.verts]
            offset = Vector((-(min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2, -min(zs)))
            bmesh.ops.translate(bm, vec=offset, verts=list(bm.verts))
            height = max(zs) - min(zs)

        mesh_name = self.name
        old = bpy.data.objects.get(self.name)
        if old is not None:
            old_mesh = old.data if old.type == "MESH" else None
            bpy.data.objects.remove(old, do_unlink=True)
            if old_mesh is not None and old_mesh.users == 0:
                bpy.data.meshes.remove(old_mesh)
        mesh = bpy.data.meshes.new(mesh_name)
        bm.to_mesh(mesh)
        bm.free()
        for poly in mesh.polygons:
            poly.use_smooth = False
        mesh.materials.append(_palette_material(self.palette))

        obj = bpy.data.objects.new(self.name, mesh)
        _collection().objects.link(obj)
        obj["lp_game"] = self.game
        if self._pivot is not None:
            p = self._pivot + offset
            # Offset from the bounding-box center, which is where Roblox puts a MeshPart.
            obj["lp_pivot"] = [p.x, p.y, p.z - height / 2]
        if outline > 0:
            obj["lp_outline"] = outline
        if recipe:
            obj["lp_recipe"] = recipe
        if seed is not None:
            obj["lp_seed"] = seed
        if params:
            obj["lp_params"] = repr(params)
        return _check.check(obj, self.game)


def _collection():
    coll = bpy.data.collections.get(COLLECTION)
    if coll is None:
        coll = bpy.data.collections.new(COLLECTION)
        bpy.context.scene.collection.children.link(coll)
    return coll


def _palette_material(palette):
    """One material per game: an unlit-looking palette image with nearest sampling."""
    name = f"{MATERIAL}_{palette.game}"
    mat = bpy.data.materials.get(name)
    img_path = palette.write_png()
    img = bpy.data.images.get(f"palette_{palette.game}.png")
    if img is None:
        img = bpy.data.images.load(img_path)
        img.name = f"palette_{palette.game}.png"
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
    tex.interpolation = "Closest"
    tex.location = (-350, 0)
    links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    return mat
