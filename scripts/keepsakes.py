"""Draw, check and export the present, the reading book and the reroll token (architecture/keepsakes.py)
and the grass pieces (architecture/meadow.py).

    scripts/blender_queue.sh --python scripts/keepsakes.py -- --what present,wraps,open,book,books,held,token,grass,lawn --out references/major-update/
    ... --check      triangles, open or inside-out pieces, gaps between parts
    ... --export     Present.glb, ReadingBook.glb, RerollToken.glb, MeadowGrass.glb with their .json (no upload)

present, book, token and grass are sheets: front, slant, side, back, top, and the same in grey below.
"""
import argparse
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for q in (ROOT, os.path.join(ROOT, "scripts"), os.path.join(ROOT, "architecture")):
    sys.path.insert(0, q)
import bmesh  # noqa: E402
import bpy  # noqa: E402
import keepsakes as K  # noqa: E402
import machinery as mach  # noqa: E402,F401  (the architecture module: scripts/machinery.py wants it by this name)
import meadow  # noqa: E402
from contact_sheet import light  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

from lowpoly import nature  # noqa: E402

PRESENT = ("Box", "Lid", *K.STRAPS, "Bow", "Tag")
ANGLES = [(0, 8), (35, 24), (90, 8), (180, 8), (0, 80)]
OUT = os.path.join(ROOT, "exports", "glb", "cozy_bakery")


def grey():
    m = bpy.data.materials.get("Grey") or bpy.data.materials.new("Grey")
    m.use_nodes = True
    q = m.node_tree.nodes["Principled BSDF"].inputs
    q["Base Color"].default_value, q["Roughness"].default_value = (0.36, 0.36, 0.37, 1), 1
    return m


def group(objs, M):
    """Copies of objs under a matrix."""
    out = []
    for o in objs:
        c = o.copy()
        c.hide_render = False
        bpy.context.scene.collection.objects.link(c)
        c.matrix_world = M @ o.matrix_world
        out.append(c)
    return out


def shoot(path, w, h, scale, at=(0, 0), plain=False):
    s = bpy.context.scene
    cam = s.camera
    if cam is None:
        cam = s.camera = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
        s.collection.objects.link(cam)
    cam.data.type, cam.data.ortho_scale, cam.data.clip_end = "ORTHO", scale, 200
    cam.location, cam.rotation_euler = (at[0], -60, at[1]), (math.radians(90), 0, 0)
    R = s.render
    R.resolution_x, R.resolution_y = w, h
    R.image_settings.file_format, R.image_settings.quality = "JPEG", 92
    R.filepath = os.path.abspath(path)
    s.view_layers[0].material_override = grey() if plain else None
    bpy.ops.render.render(write_still=True)


def sheet(rows, path, size, px=340, angles=ANGLES):
    """rows: lists of objects; each seen from every angle, and once more in grey."""
    made, n = [], len(rows)
    for r, objs in enumerate(rows + rows):
        co = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
        mid = sum((Vector([fn(q[i] for q in co) for i in range(3)]) for fn in (min, max)), Vector()) / 2
        for c, (yaw, el) in enumerate(angles):
            turn = Matrix.Rotation(math.radians(el), 4, "X") @ Matrix.Rotation(math.radians(yaw), 4, "Z")
            new = group(objs, Matrix.Translation((c * size, 0, -r * size)) @ turn @ Matrix.Translation(-mid))
            made += new
            if r >= n:
                for o in new:
                    for s in o.material_slots:
                        s.link = "OBJECT"
                        s.material = grey()
    w, h = len(angles), 2 * n
    shoot(path, w * px, h * px, max(w, h) * size, ((w - 1) / 2 * size, -(h - 1) / 2 * size))
    for o in made:
        bpy.data.objects.remove(o, do_unlink=True)


def pieces(names, **k):
    """Hidden originals."""
    out = []
    for n in names:
        o, r = K.piece(n, **k)
        o.hide_render = True
        for m in o.data.materials:
            m.use_backface_culling = True
        out.append(o)
        if r["problems"]:
            print("PROBLEM", n, r["problems"])
    return out


def reader():
    """The approved bear, 2.6 studs tall, its arms and head as the game poses a reader (READ in the
    CustomerController): a posed copy, and the middle between its paws."""
    import lowpoly as lp
    from lowpoly import rig, sewn
    o = bpy.data.objects[lp.recipe("plush_walk_bear", seed=1, game="cozy_bakery")["name"]]
    h = o.dimensions.z
    arm = rig.armature(o, h)  # the bear's joints are the rig's own
    q = lambda x, z: rig.rot(rig.X, x) @ rig.rot(rig.Z, z)
    basis = arm.data.bones["Root"].matrix_local.to_3x3().to_quaternion()
    for b, turn in {"UpperArm.L": q(-10, -52), "UpperArm.R": q(-10, 52), "Forearm.L": q(0, -20), "Forearm.R": q(0, 20), "Head": q(15, 0)}.items():
        arm.pose.bones[b].rotation_quaternion = basis.inverted() @ turn @ basis
    bpy.context.view_layer.update()
    big = Matrix.Scale(2.6 / h, 4)
    paws = []
    for s, side in ((1, "L"), (-1, "R")):
        pb, at = arm.pose.bones["Forearm." + side], Vector(sewn.ARM[-1]) * h
        at.x *= s
        paws.append(big @ arm.matrix_world @ pb.matrix @ pb.bone.matrix_local.inverted() @ at)
    print("PAWS", [[round(c, 2) for c in p] for p in paws])
    c = bpy.data.objects.new("reader", bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())))
    bpy.context.scene.collection.objects.link(c)
    c.matrix_world = big @ o.matrix_world
    o.hide_render = c.hide_render = True
    return c, (paws[0] + paws[1]) / 2


def draw(what, out):
    path = lambda t: f"{out}{t}.jpg"
    tilt = Matrix.Rotation(math.radians(20), 4, "X")
    if what == "present":
        sheet([pieces(PRESENT, wrap="cream")], path("present"), 2.9)
    if what == "wraps":
        new = []
        for i, w in enumerate(K.WRAPS):
            c, r = (i, 0) if i < 4 else (i - 3.5, 1)
            new += group(pieces(PRESENT, wrap=w), Matrix.Translation((c * 3.1, 0, -r * 3.0)) @ tilt @ Matrix.Rotation(math.radians(28), 4, "Z"))
        shoot(path("present-wrappings"), 1500, 760, 12.6, (4.65, -0.65))
    if what == "open":
        # how it comes apart: the bow up, the straps outwards, the lid tipped back about its rear edge
        new = []
        for i, (w, t) in enumerate((("strawberry", 0.0), ("strawberry", 0.5), ("strawberry", 1.0))):
            base = Matrix.Translation((i * 3.9, 0, 0)) @ tilt @ Matrix.Rotation(math.radians(28), 4, "Z")
            hinge = Vector(K_HINGE)
            for o in pieces(PRESENT, wrap=w):
                M = Matrix.Identity(4)
                if o.name.startswith("Lid"):
                    M = Matrix.Translation(hinge) @ Matrix.Rotation(math.radians(-105 * max(0, t - 0.5) * 2), 4, "X") @ Matrix.Translation(-hinge)
                elif o.name.startswith("Ribbon"):
                    g = Matrix.Rotation(math.radians(K.SIDES[o.name.split(".")[0][6:]]), 4, "Z")
                    foot = Vector((K.W / 2, 0, 0))
                    M = g @ Matrix.Translation(foot) @ Matrix.Rotation(math.radians((0, 38, 82)[i]), 4, "Y") @ Matrix.Translation(-foot) @ g.inverted()
                elif t == 1.0 and not o.name.startswith("Box"):
                    continue
                elif t and not o.name.startswith("Box"):
                    M = Matrix.Translation((0, 0, 0.75))
                new += group([o], base @ M)
        shoot(path("present-opening"), 1500, 640, 12.6, (3.9, 1.15))
    if what == "book":
        sheet([pieces(["Book"], tint={"Cover": K.BOOKS["strawberry"]})], path("book"), 1.25)
    if what == "books":
        new = []
        for i, c in enumerate(K.BOOKS.values()):
            for j, yaw in enumerate((-25, 155)):
                new += group(pieces(["Book"], tint={"Cover": c}), Matrix.Translation((i * 1.35, 0, -j * 1.05)) @ Matrix.Rotation(math.radians(22), 4, "X") @ Matrix.Rotation(math.radians(yaw), 4, "Z"))
        shoot(path("book-colors"), 1100, 700, 4.1, (1.35, -0.25))
    if what == "held":
        made = pieces(["Book"], tint={"Cover": K.BOOKS["sage"]})
        o, paws = reader()
        lean = Matrix.Rotation(math.radians(TILT), 4, "X")
        grip = lean @ ((Vector(K.GRIP["Left"]) + Vector(K.GRIP["Right"])) / 2)
        for i, yaw in enumerate((0, 50, 155)):
            base = Matrix.Translation((i * 2.9, 0, 0)) @ Matrix.Rotation(math.radians(12), 4, "X") @ Matrix.Rotation(math.radians(yaw), 4, "Z")
            group([o], base)
            group(made, base @ Matrix.Translation(paws - grip) @ lean)
        shoot(path("book-size"), 1300, 520, 8.6, (2.9, 1.2))
    if what == "token":
        sheet([pieces(["Token"])], path("token"), 1.95)
    if what == "grass":
        rows = []
        for n in meadow.PIECES:
            o = meadow.build(n)
            o.hide_render = True
            rows.append([o])
        for m in bpy.data.materials:  # as in the game, where grass parts are DoubleSided
            m.use_backface_culling = False
        sheet(rows, path("grass"), 2.5, px=230, angles=[(0, 14), (90, 14), (180, 14), (35, 35), (0, 80)])
    if what == "lawn":
        meadow.lawn()
        s = bpy.context.scene
        cam = s.camera or bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
        if s.camera is None:
            s.collection.objects.link(cam)
            s.camera = cam
        for name, src, to, lens in (("near", (3, -12, 5.0), (0, 0, 0.3), 38), ("game", (6, -26, 14), (0, 2, 0), 40)):
            cam.data.type, cam.data.lens, cam.data.clip_end = "PERSP", lens, 300
            cam.location, cam.rotation_euler = src, (Vector(to) - Vector(src)).to_track_quat("-Z", "Y").to_euler()
            s.render.resolution_x, s.render.resolution_y = 1200, 700
            s.render.image_settings.file_format = "JPEG"
            s.view_layers[0].material_override = None
            s.render.filepath = os.path.abspath(path("grass-" + name))
            bpy.ops.render.render(write_still=True)


TILT = 28  # degrees the book leans, its top away from the reader
K_HINGE = (0, K.LID / 2, K.TOP - K.SKIRT)


def shells(obj):
    """Loose pieces of a mesh: (closed, volume, triangles)."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    seen, out = set(), []
    for f in bm.faces:
        if f in seen:
            continue
        stack, part = [f], []
        seen.add(f)
        while stack:
            g = stack.pop()
            part.append(g)
            for e in g.edges:
                for q in e.link_faces:
                    if q not in seen:
                        seen.add(q)
                        stack.append(q)
        vol = 0.0
        for g in part:
            v = [x.co for x in g.verts]
            vol += sum(v[0].dot(v[i].cross(v[i + 1])) for i in range(1, len(v) - 1)) / 6
        out.append((all(len(e.link_faces) == 2 for g in part for e in g.edges), vol, len(part)))
    bm.free()
    return out


def check():
    bad = []
    for n in K.PIECES:
        o, r = K.piece(n)
        s = shells(o)
        print("PIECE", n, r["tris"], r["channels"], r["lo"], r["hi"], "shells", len(s), "open", sum(not q[0] for q in s))
        bad += [f"{n}: {q}" for q in r["problems"]] + [f"{n}: a shell is inside out ({q[2]} faces)" for q in s if q[0] and q[1] <= 0]
    for n in meadow.PIECES:
        o = meadow.build(n)
        print("PIECE", n, o["tris"], [round(q, 2) for q in o.dimensions])
        bad += [f"{n}: {o['tris']} triangles"] if o["tris"] > 400 else []
    print("CHECK", bad or "ok")
    return bad


def rb(v):
    return [round(-v[0], 4) + 0.0, round(v[2], 4) + 0.0, round(v[1], 4) + 0.0]


def write(title, objs, extra):
    """One GLB: a mesh <Piece>_<Channel> each round the common origin, or <Piece> for plants; sidecar; read back."""
    bpy.ops.object.select_all(action="DESELECT")
    parts, info = [], {}
    for name, obj in objs:
        channels = list(obj.get("lp_channels") or [None])
        for i, ch in enumerate(channels):
            o = obj.copy()
            o.data = obj.data.copy()
            bpy.context.scene.collection.objects.link(o)
            if ch:
                bm = bmesh.new()
                bm.from_mesh(o.data)
                bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index != i], context="FACES")
                bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
                bm.to_mesh(o.data)
                bm.free()
                m = obj.data.materials[i]
                o.data.materials.clear()
                o.data.materials.append(m)
                o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))
            key = f"Ribbon_{ch}_{name[6:]}" if name.startswith("Ribbon") else f"{name}_{ch}" if ch else name
            parts.append((key, o))
        bpy.data.objects.remove(obj, do_unlink=True)
    for key, o in parts:
        o.hide_render = False
        o.name = o.data.name = key
        assert o.name == key, o.name
        co = [v.co for v in o.data.vertices]
        lo, hi = (Vector([fn(c[k] for c in co) for k in range(3)]) for fn in (min, max))
        o.data.calc_loop_triangles()
        info[key] = {"center": rb((lo + hi) / 2), "size": [round(q, 4) for q in ((hi - lo).x, (hi - lo).z, (hi - lo).y)], "tris": len(o.data.loop_triangles)}
        o.select_set(True)
    path = os.path.join(OUT, title + ".glb")
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=True, export_yup=True, export_texcoords=True, export_normals=True,
                              export_materials="EXPORT", export_image_format="NONE", export_cameras=False, export_lights=False, export_animations=False, export_extras=False)
    before, back = set(bpy.data.objects), {}
    bpy.ops.import_scene.gltf(filepath=path)
    for o in set(bpy.data.objects) - before:
        if o.type == "MESH":
            o.data.calc_loop_triangles()
            back[o.name.rsplit(".", 1)[0] if o.name[-4:-3] == "." else o.name] = len(o.data.loop_triangles)
    same = back == {k: v["tris"] for k, v in info.items()}
    side = {"name": title, "game": "cozy_bakery", "glb": os.path.relpath(path, ROOT), "front": "-Z", "tris": sum(q["tris"] for q in info.values()), "meshes": info, **extra}
    with open(path[:-4] + ".json", "w", encoding="utf-8") as f:
        json.dump(side, f, indent=1)
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    print("EXPORT", title, len(info), "meshes", side["tris"], "tris", os.path.getsize(path) // 1024, "kB, round trip", "same" if same else back)
    return same


def export():
    tints = lambda names: {c: K.TINT[c] for n in names for c in K.USES[n].split()}
    furn = {"kind": "keepsake", "sheet": "furniture", "texture": "games/cozy_bakery/palette_furniture.png", "roughness": "games/cozy_bakery/palette_furniture_rough.png", "alpha_mode": "TintMask"}
    ok = write("Present", [(n, K.piece(n)[0]) for n in PRESENT],
               {**furn, "pivot": "middle of the box's floor, shared by all parts", "tints": tints(PRESENT), "paper_mesh": ["Box_Paper", "Lid_Paper"],
                "wrappings": {w: {"picture": os.path.relpath(K.paper_picture(w), ROOT), "ribbon": c} for w, c in K.WRAPS.items()}, "daily": "cream",
                "hinge": rb(K_HINGE), "knot": rb((0, 0, K.TOP + 0.2)), "reward": rb((0, 0, 0.3)), "opening": ["Bow and Tag", "Ribbon", "Lid"],
                "straps": {f"Ribbon_Ribbon_{s}": rb(Matrix.Rotation(math.radians(g), 3, "Z") @ Vector((K.W / 2, 0, 0))) for s, g in K.SIDES.items()}, "strap_tip": 82})
    ok &= write("ReadingBook", [("Book", K.piece("Book")[0])], {**furn, "pivot": "foot of the spine; the reader sits at +Z", "tints": tints(["Book"]), "covers": K.BOOKS, "grip": {n: rb(q) for n, q in K.GRIP.items()}, "tilt": TILT})
    ok &= write("RerollToken", [("Token", K.piece("Token")[0])], {**furn, "pivot": "middle of the lower edge", "tints": tints(["Token"])})
    ok &= write("MeadowGrass", [(n, meadow.build(n)) for n in meadow.PIECES], {"kind": "nature", "sheet": "nature", "texture": "games/cozy_bakery/nature/nature.png", "pivot": "on the ground, middle", "petals": meadow.PETALS, "wind": meadow.WIND, "use": meadow.USE})
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--what", default="")
    ap.add_argument("--out", default="keepsakes-")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--export", action="store_true")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    light(bpy.context.scene, 2.3, 0.78)
    bad = check() if a.check else []
    for o in list(bpy.data.objects) if a.check else []:
        if o.type == "MESH":
            bpy.data.objects.remove(o, do_unlink=True)
    for what in [q for q in a.what.split(",") if q]:
        draw(what, a.out)
        for o in list(bpy.data.objects):
            if o.type == "MESH":
                bpy.data.objects.remove(o, do_unlink=True)
    if a.export and not export():
        bad.append("round trip")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
