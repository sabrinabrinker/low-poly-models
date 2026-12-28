"""Pictures, checks and export for recolourable furniture (lowpoly/furnish.py).

    scripts/blender_queue.sh --python scripts/furniture.py -- --what views,grey --out references/furniture-pilot
    scripts/blender_queue.sh --python scripts/furniture.py -- --what export --only furn_armchair

--what   views      front, three-quarter, side, back, top of each asset, textured
         grey       the same without paint, to judge the geometry alone
         colors     every asset in every COMBOS pair, light and dark woods
         inventory  128 px icons
         close      one large three-quarter picture per asset
         export     GLB per asset: a root named after it with one mesh per channel,
                    a sidecar .json, and a re-import that compares them
Prints FURN <json> per asset: triangles, size, footprint, channels, problems.
"""

import argparse
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import bmesh  # noqa: E402
import bpy  # noqa: E402
from contact_sheet import light  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import lowpoly as lp  # noqa: E402
from lowpoly import config, exporter, furnish  # noqa: E402

PILOT = ["furn_dining_chair", "furn_square_table", "furn_armchair", "furn_short_shelf", "furn_woven_basket"]
VIEWS = [("front", 0, 6), ("three-quarter", 36, 22), ("side", 90, 6), ("back", 180, 6), ("top", 0, 90)]
COMBOS = [("honey", "sage"), ("birch", "rose"), ("ivory", "periwinkle"), ("cherry", "butter"), ("walnut", "teal"), ("walnut", "ivory")]


def label(scene, text, at, size, ink):
    t = bpy.data.curves.new("label", "FONT")
    t.body, t.size = text, size
    t.materials.append(ink)
    o = bpy.data.objects.new("label", t)
    o.location, o.rotation_euler = at, (math.radians(90), 0, 0)
    scene.collection.objects.link(o)


def sheet(scene, assets, cells, cols, rows, px, out, grey=None, text=None, ratio=1.0):
    """cells: (asset index, column, row, yaw, elevation, (primary, accent) or None)."""
    ink = bpy.data.materials.get("Ink") or bpy.data.materials.new("Ink")
    ink.use_nodes = True
    ink.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.05, 0.04, 0.04, 1)
    made = set(bpy.data.objects)
    for i, c, r, yaw, el, combo in cells:
        obj = assets[i][1]
        box = [Vector(q) for q in obj.bound_box]
        mid = (box[0] + box[6]) / 2
        o = obj.copy()
        o.hide_render = False
        scene.collection.objects.link(o)
        s = 0.84 / max(obj.dimensions.length * 0.80, max(obj.dimensions))
        turn = Matrix.Rotation(math.radians(el), 4, "X") @ Matrix.Rotation(math.radians(yaw), 4, "Z")
        o.matrix_world = Matrix.Translation((c, 0, -r * ratio + 0.03)) @ turn @ Matrix.Scale(s, 4) @ Matrix.Translation(-mid)
        for k, slot in enumerate(o.material_slots):
            if grey or combo:
                slot.link = "OBJECT"
                ch = obj["lp_channels"][k]
                slot.material = grey or furnish.material(furnish.Sheet(obj["lp_game"]), ch, combo[furnish.CHANNELS.index(ch)] if ch in furnish.CHANNELS else obj["lp_tints"][ch])  # fixed channels keep theirs
    for x, z, body, size in text or []:
        label(scene, body, (x, -2, z), size, ink)
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    cam.data.type, cam.data.clip_end = "ORTHO", 100
    cam.data.ortho_scale = max(cols, rows * ratio)
    cam.location, cam.rotation_euler = ((cols - 1) / 2, -20, -(rows - 1) / 2 * ratio), (math.radians(90), 0, 0)
    scene.collection.objects.link(cam)
    scene.camera = cam
    R = scene.render
    R.resolution_x, R.resolution_y = int(cols * px), int(rows * ratio * px)
    R.image_settings.file_format, R.image_settings.quality = ("JPEG", 92) if out.endswith("jpg") else ("PNG", 90)
    R.filepath = os.path.abspath(out)
    bpy.ops.render.render(write_still=True)
    for o in set(bpy.data.objects) - made:
        bpy.data.objects.remove(o, do_unlink=True)


def physics(meta, height):
    """What studio/FurniturePhysics.luau needs, in Roblox axes from the pivot:
    collision boxes, the footprint for building, and the surfaces for decorations."""
    r3 = lambda v: round(v, 3)
    return {
        "footprint": meta["footprint"], "height": r3(height), "wall": meta["wall"],
        "boxes": [[r3(-c[0]) + 0.0, r3(c[2]), r3(c[1]), r3(s[0]), r3(s[2]), r3(s[1])] for c, s in meta["collision"]],
        "surfaces": [[n, r3(-c[0]) + 0.0, r3(c[2]), r3(c[1]), r3(s[0]), r3(s[1]), r3(h) if h else 0] for n, c, s, h in meta["surfaces"]],
    }


def export(rep, obj):
    """GLB with one mesh per channel under a root at the pivot; sidecar; round trip."""
    out = os.path.join(config.EXPORTS_DIR, obj["lp_game"])
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, f"{obj.name}.glb")
    root = bpy.data.objects.new(obj.name + "_root", None)
    bpy.context.scene.collection.objects.link(root)
    parts, meta = furnish.split(obj), json.loads(obj["lp_furniture"])
    shown = obj.name
    obj.name = shown + "_src"
    root.name = shown
    info = []
    for ch, o in parts:
        o.parent = root
        o.name = o.data.name = ch
        co = [v.co for v in o.data.vertices]  # not bound_box: it still holds the whole asset here
        lo, hi = (Vector([fn(c[i] for c in co) for i in range(3)]) for fn in (min, max))
        o.data.calc_loop_triangles()
        info.append({"name": ch, "tris": len(o.data.loop_triangles), "color_attribute": ch + "Color", "default_tint": furnish.TINTS.get(obj["lp_tints"][ch], obj["lp_tints"][ch]),
                     "size_studs": roblox(hi - lo, size=True), "center_from_pivot": roblox((lo + hi) / 2)})
    for o in bpy.context.selected_objects:
        o.select_set(False)
    for o in [root] + [o for _, o in parts]:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=True, export_yup=True, export_texcoords=True, export_normals=True,
                              export_materials="EXPORT", export_image_format="NONE", export_cameras=False, export_lights=False, export_animations=False, export_extras=False)
    side = {
        "name": shown, "game": obj["lp_game"], "kind": "furniture", "sheet": furnish.SHEET, "glb": path, "tris": rep["tris"],
        "size_class": obj["lp_category"], "category": obj["lp_category"], "recipe": obj["lp_recipe"], "seed": obj["lp_seed"],
        "expected_size_studs": {"x": rep["size_studs"][0], "y": rep["size_studs"][2], "z": rep["size_studs"][1]},
        "texture": os.path.relpath(furnish.Sheet(obj["lp_game"]).image_path, ROOT), "roughness": os.path.relpath(furnish.Sheet(obj["lp_game"]).rough_path, ROOT), "alpha_mode": "TintMask",
        "channels": info, "footprint_studs": {"x": meta["footprint"][0], "z": meta["footprint"][1]}, "wall_side": "back (+Z)" if meta["wall"] else None,
        "front": "-Z", "pivot": "bottom centre of the footprint; every offset here is measured from it",
        "pivot_offset_studs": exporter._roblox_offset(obj.get("lp_pivot")),
        "attachments": {k: roblox(centre(obj) + Vector(v)) for k, v in (obj.get("lp_attachments") or {}).items()},
        "physics": physics(meta, rep["size_studs"][2]),
    }
    with open(path[:-4] + ".json", "w", encoding="utf-8") as f:
        json.dump(side, f, indent=2)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in set(bpy.data.objects) - before]
    back = {}
    for o in new:
        if o.type == "MESH":
            o.data.calc_loop_triangles()
            back[o.name.split(".")[0]] = (len(o.data.loop_triangles), [round(d, 3) for d in o.dimensions], len(o.data.uv_layers), o.parent.name.split(".")[0] if o.parent else None)
    want = {i["name"]: (i["tris"], [i["size_studs"][a] for a in "xzy"], 1, shown) for i in info}
    same = set(back) == set(want) and all(back[k][0] == want[k][0] and back[k][2:] == want[k][2:] and all(abs(a - b) < 0.005 for a, b in zip(back[k][1], want[k][1])) for k in want)
    for o in new + [o for _, o in parts] + [root]:
        bpy.data.objects.remove(o, do_unlink=True)
    obj.name = shown
    return {"glb": path, "round_trip": "same" if same else [back, want], "parts": [(i["name"], i["tris"]) for i in info]}


def inside_out(obj):
    """Closed pieces whose faces point inwards (negative volume), and open edges."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    seen, bad = set(), 0
    for f in bm.faces:
        if f in seen:
            continue
        stack, piece = [f], []
        seen.add(f)
        while stack:
            g = stack.pop()
            piece.append(g)
            for e in g.edges:
                for q in e.link_faces:
                    if q not in seen:
                        seen.add(q)
                        stack.append(q)
        vol = 0.0
        for g in piece:
            v = [x.co for x in g.verts]
            vol += sum(v[0].dot(v[i].cross(v[i + 1])) for i in range(1, len(v) - 1)) / 6
        bad += vol <= 0
    bm.free()
    return bad


def centre(obj):
    return (Vector(obj.bound_box[0]) + Vector(obj.bound_box[6])) / 2


def roblox(p, size=False):
    x, y, z = (float(c) for c in p)
    # half a turn, as the importer does: Blender's front (-Y) arrives at Roblox's -Z
    return {"x": round(x if size else -x, 3) + 0.0, "y": round(z, 3), "z": round(y, 3)}


def main():
    argv = sys.argv[sys.argv.index("--") + 1 :]
    ap = argparse.ArgumentParser()
    ap.add_argument("--what", default="views")
    ap.add_argument("--only", action="append")
    ap.add_argument("--game", default="cozy_bakery")
    ap.add_argument("--out", default="furniture")
    ap.add_argument("--ext", default="jpg")
    ap.add_argument("--px", type=int, default=300)
    a = ap.parse_args(argv)
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    scene = bpy.context.scene
    light(scene)
    assets, bad = [], False
    for name in a.only or PILOT:
        rep = lp.recipe(name, seed=1, game=a.game)
        obj = bpy.data.objects[rep["name"]]
        obj.hide_render = True
        assets.append((name, obj, rep))
        rep["inside_out_pieces"] = inside_out(obj)
        rep["materials"] = len(obj.data.materials)
        bad |= not rep["ok"] or rep["inside_out_pieces"] > 0
        print("FURN " + json.dumps(rep))
    n = len(assets)
    grey = bpy.data.materials.new("Grey")
    grey.use_nodes = True
    b = grey.node_tree.nodes["Principled BSDF"].inputs
    b["Base Color"].default_value, b["Roughness"].default_value = (0.30, 0.30, 0.31, 1), 1
    for what in a.what.split(","):
        out = f"{a.out}-{what}.{a.ext}"
        if what in ("views", "grey"):
            cells = [(i, c, i, yaw, el, None) for i in range(n) for c, (_, yaw, el) in enumerate(VIEWS)]
            text = [(-0.47, -i - 0.43, f"{name.replace('furn_', '').replace('_', ' ')}\n{rep['tris']} tris, {rep['size_studs'][0]} x {rep['size_studs'][1]} x {rep['size_studs'][2]}", 0.045) for i, (name, _, rep) in enumerate(assets)]
            sheet(scene, assets, cells, len(VIEWS), n, a.px, out, grey if what == "grey" else None, text)
        elif what == "colors":
            cells = [(i, i, r, 36, 22, combo) for i in range(n) for r, combo in enumerate(COMBOS)]
            text = [(-0.47, -r - 0.44, f"{p} + {q}", 0.05) for r, (p, q) in enumerate(COMBOS)]
            sheet(scene, assets, cells, n, len(COMBOS), a.px, out, None, text)
        elif what == "inventory":
            sheet(scene, assets, [(i, i, r, 36, 22, c) for i in range(n) for r, c in enumerate((None, ("walnut", "teal")))], n, 2, 128, out)
        elif what == "close":
            sheet(scene, assets, [(i, i % 3, i // 3, 36, 22, None) for i in range(n)], min(n, 3), (n + 2) // 3, a.px * 2, out)
        elif what == "export":
            for _, obj, rep in assets:
                r = export(rep, obj)
                bad |= r["round_trip"] != "same"
                print("EXPORT " + json.dumps(r))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
