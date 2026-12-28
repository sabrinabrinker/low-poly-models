"""Draw, check and export the money of architecture/money.py.

    scripts/blender_queue.sh --python scripts/money.py -- --out references/money [--grey] [--px 1000]      the five pieces
    ... --piles FILE    piles as the game lays them, in the checkout's own tray, one for every entry;
                        FILE comes from tools/pile_layout.luau in the game's folder
    ... --check         budgets, sizes, channels, piles against the tray and their triangles
    ... --export        exports/static/cozy_bakery/Money.glb and its sidecar (no upload)
"""
import argparse
import importlib.util
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for q in (ROOT, os.path.join(ROOT, "scripts"), os.path.join(ROOT, "architecture")):
    sys.path.insert(0, q)
import bpy  # noqa: E402
import money as M  # noqa: E402
import retail as R  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

from lowpoly import architecture as arch  # noqa: E402

spec = importlib.util.spec_from_file_location("machines_tool", os.path.join(ROOT, "scripts", "machinery.py"))
T = importlib.util.module_from_spec(spec)
spec.loader.exec_module(T)


def make(name, M0=Matrix.Identity(4)):
    obj, rep = M.build(name)
    obj.matrix_world = M0
    if rep["problems"]:
        print("PROBLEM", name, rep["problems"])
    return obj, rep


def copies(pieces, M0):
    """A pile from the game's numbers: its x to the right of the owner, y up, z away from them."""
    first = {}
    for q in pieces:
        N = M0 @ Matrix.Translation((-q["x"], q["z"], q["y"])) @ Matrix.Rotation(q["turn"], 4, "Z")
        if q["kind"] not in first:
            first[q["kind"]] = make("Money" + q["kind"], N)[0]
            continue
        o = first[q["kind"]].copy()  # the same mesh again
        bpy.context.scene.collection.objects.link(o)
        o.matrix_world = N


def tray(M0):
    b = arch.Build("Tray", {**R.TINT, "Accent": R.ACCENT["Checkout"]}, seed=7)
    R.tray(b)
    obj, _ = b.finish()
    x, y, z = R.SPOT["Checkout"]["Money"]
    obj.matrix_world = M0 @ Matrix.Translation((-x, -y, -z))


def clear():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)


def check():
    bad, tris = [], {}
    for name in M.PIECES:
        obj, rep = make(name)
        tris[name[5:]] = rep["tris"]
        size = [round(q, 3) for q in T.size_of(obj)]
        print("PIECE", name, rep["tris"], "of", M.BUDGET[name], rep["channels"], "size", size, "of", M.SIZE[name], rep["lo"], rep["hi"])
        bad += [f"{name}: {q}" for q in rep["problems"]]
        for k in range(3):
            co = [v.co[k] for v in obj.data.vertices]
            if max(max(co), -min(co)) > M.SIZE[name][k] / 2 + 0.012:
                bad.append(f"{name} is larger than its SIZE along {'xyz'[k]}: {min(co):.3f} to {max(co):.3f}")
    print("CHECK", bad or "no problems")
    return bad


def export():
    path = os.path.join(ROOT, "exports", "static", "cozy_bakery", "Money.glb")
    info, groups = T.write_glb(path, M.PIECES, make)
    side = {"name": "Money", "game": "cozy_bakery", "kind": "money", "sheet": "furniture", "glb": os.path.relpath(path, ROOT), "tints": M.TINT, "groups": groups, "meshes": info,
            "size": {n: [s[0], s[2], s[1]] for n, s in M.SIZE.items()}, "tray": [2 * R.TRAY_HALF[0], 2 * R.TRAY_HALF[1]]}
    with open(path[:-4] + ".json", "w", encoding="utf-8") as f:
        json.dump(side, f, indent=1)
    print("EXPORT " + json.dumps({"kb": os.path.getsize(path) // 1024, "meshes": len(info), "tris": {g: q["tris"] for g, q in groups.items()}}))


def draw(a):
    clear()
    scene = bpy.context.scene
    T.light(scene, 2.3, 0.82)
    bpy.data.lights[-1].color = (1.0, 0.95, 0.86)
    scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.97, 0.96, 0.95, 1)
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -0.075 if a.piles else 0))
    bpy.context.object.data.materials.append(T.flat("Floor", (0.62, 0.42, 0.24)))
    if a.piles:
        with open(a.piles, encoding="utf-8") as f:
            shown = json.load(f)
        cols = a.cols or len(shown)
        rows = math.ceil(len(shown) / cols)
        for i, pieces in enumerate(shown):
            M0 = Matrix.Translation(((i % cols - (cols - 1) / 2) * 2.35, -(i // cols - (rows - 1) / 2) * 2.3, 0))
            tray(M0)
            copies(pieces, M0)
        wide, tall, to, d = cols * 2.35, rows * 2.3 * 0.75 + 0.6, Vector((0, 0, 0.25)), Vector((0.0, -1, 0.95))
    else:
        x = -1.62
        for name, turn in zip(M.PIECES, (18, 0, 24, 24, 10)):
            w, d, h = M.SIZE[name]
            make(name, Matrix.Translation((x + w / 2, 0, h / 2)) @ Matrix.Rotation(math.radians(turn), 4, "Z"))
            x += w + 0.16
        o, _ = make("MoneyCoin", Matrix.Translation((-1.38, -0.42, 0.148)) @ Matrix.Rotation(math.radians(-28), 4, "Z") @ Matrix.Rotation(math.radians(78), 4, "X"))  # its rim and its back
        wide, tall, to, d = 4.0, 1.15, Vector((0.16, -0.05, 0.13)), Vector((0.10, -1, 0.80))
    for o in scene.objects:
        if o.type == "MESH":
            for m in o.data.materials:
                if m:
                    m.use_backface_culling = True
    scene.view_layers[0].material_override = T.flat("Grey", (0.42, 0.42, 0.43)) if a.grey else None
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.lens = 60
    if a.back:
        d = Vector((d.x, -d.y, d.z))
    d = d.normalized()
    ratio = wide / tall if a.piles else 2.6
    cam.location = to + d * wide * 60 / 36 * 1.10
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    scene.render.resolution_x, scene.render.resolution_y = a.px, int(a.px / ratio)
    scene.render.image_settings.file_format, scene.render.image_settings.quality = "JPEG", 90
    scene.render.filepath = os.path.abspath(f"{a.out}{'-grey' if a.grey else ''}.jpg")
    bpy.ops.render.render(write_still=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--export", action="store_true")
    ap.add_argument("--piles")
    ap.add_argument("--cols", type=int, default=0)
    ap.add_argument("--back", action="store_true", help="from the customer's side")
    ap.add_argument("--out")
    ap.add_argument("--px", type=int, default=1000)
    ap.add_argument("--grey", action="store_true")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    bad = []
    if a.check:
        clear()
        bad = check()
    if a.export:
        clear()
        export()
    if a.out:
        draw(a)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
