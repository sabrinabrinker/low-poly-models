"""Build villagers, draw the pictures the standards ask for, check, export.

    scripts/blender_queue.sh --python scripts/villager.py -- clover mochi --views --quick
        --quick         coarse net and a 512 picture, for trying things out
        --views         <id>-views.jpg   front, three-quarter, side, back
        --grey          <id>-grey.jpg    the same without colour
        --close         <id>-close.jpg   the face large; <id>-cloth.jpg   the clothes, front and back
        --walk          <id>-walk.jpg    four moments of the Walk, two sides (for checking)
        --clip Wave     the same of another clip: <id>-wave.jpg
        --lineup a      lineup-a.jpg     all that were named, in colour and grey, at one scale
        --compare       comparison.jpg and comparison-faces.jpg (--name x: x.jpg, x-faces.jpg; style-comparison is
                        the approved picture, leave it alone): the approved bear, bunny and fox, then all that were named
        --check         weights, feet, skin through cloth
        --export        GLB and sidecar to exports/glb/cozy_bakery/
        --out folder    where the pictures go (default references/villagers)
        --px 420        width of one figure in the picture
Recipes are recipes/villager_<id>.py with build(V) that returns a built Villager.
"""

import argparse
import importlib.util
import json
import math
import os
import sys
import time
import traceback

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import lowpoly as lp  # noqa: E402
from lowpoly import rig  # noqa: E402
from lowpoly import villager as V  # noqa: E402

YAWS = (0, -38, -90, 180)


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def grey():
    m = bpy.data.materials.get("VillagerGrey")
    if not m:
        m = bpy.data.materials.new("VillagerGrey")
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (0.27, 0.27, 0.28, 1), 1.0
    return m


def still(v, x, yaw, z=0.0, plain=False):
    ev = v.obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    o = bpy.data.objects.new("still", bpy.data.meshes.new_from_object(ev))
    if plain:
        o.data.materials.clear()
        o.data.materials.append(grey())
    bpy.context.scene.collection.objects.link(o)
    o.matrix_world = Matrix.Translation((x, 0, z)) @ Matrix.Rotation(math.radians(yaw), 4, "Z")
    return o


def shoot(path, stills, centre, width, high, px, tip=6):
    """One picture `width` studs wide and `high` tall round `centre`."""
    sc = bpy.context.scene
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    cam.data.type, cam.data.ortho_scale, cam.data.clip_end = "ORTHO", max(width, high), 500
    d = Vector((0, -60, 60 * math.tan(math.radians(tip))))
    cam.location = Vector(centre) + d
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(cam)
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = int(px), int(px * high / width)
    sc.render.image_settings.file_format, sc.render.image_settings.quality = "JPEG", 92
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    for o in stills + [cam]:
        bpy.data.objects.remove(o, do_unlink=True)
    print("PICTURE", path)


class Walker:
    """An approved plushie from its own, unchanged recipe."""
    def __init__(self, name):
        rep = lp.recipe(name, seed=1, game="cozy_bakery")
        self.obj, self.height = bpy.data.objects[rep["name"]], 2.6
        self.obj.hide_render = True


def compare(out, made, px, name):
    everyone = [Walker(f"plush_walk_{k}") for k in ("bear", "rabbit", "fox")] + made
    H, n = 4.5, len(everyone)
    wide = 1.0 * H

    def put(v, x, yaw, z, plain=False):
        o = still(v, 0, 0, plain=plain)
        o.matrix_world = Matrix.Translation((x, 0, z)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Scale(H / v.height, 4)
        return o
    rows, high = [(0, False), (-38, False), (-90, False), (180, False), (0, True)], 1.42 * H
    st = [put(v, i * wide, yaw, -r * high, plain) for r, (yaw, plain) in enumerate(rows) for i, v in enumerate(everyone)]
    shoot(os.path.join(out, f"{name}.jpg"), st, ((n - 1) / 2 * wide, 0, 0.65 * H - (len(rows) - 1) / 2 * high), n * wide, len(rows) * high, n * px, tip=0)
    st = [put(v, i * 0.98 * H, 0, 0) for i, v in enumerate(everyone)] + [put(v, i * 0.98 * H, -38, -1.0 * H) for i, v in enumerate(everyone)]
    # the bodies of the upper row would hang into the lower one: cut them off below the neck
    for o in st:
        z0 = o.matrix_world.translation.z + 0.4 * H
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.transform(o.matrix_world)
        bmesh.ops.bisect_plane(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces), plane_co=(0, 0, z0), plane_no=(0, 0, -1), clear_outer=True)
        bm.to_mesh(o.data)
        bm.free()
        o.matrix_world = Matrix.Identity(4)
    shoot(os.path.join(out, f"{name}-faces.jpg"), st, ((n - 1) / 2 * 0.98 * H, 0, 0.38 * H), n * 0.98 * H, 2.0 * H, n * int(px * 1.15), tip=0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ids", nargs="+")
    for f in ("quick", "views", "grey", "close", "walk", "check", "export", "compare"):
        ap.add_argument(f"--{f}", action="store_true")
    ap.add_argument("--lineup")
    ap.add_argument("--name", default="comparison")
    ap.add_argument("--clip")
    ap.add_argument("--out", default=os.path.join(ROOT, "references", "villagers"))
    ap.add_argument("--px", type=int, default=420)
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    if a.compare and a.name.startswith("style-comparison") and os.path.abspath(a.out) == os.path.join(ROOT, "references", "villagers"):
        ap.error("style-comparison is the picture the user approved: give --name another name")
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    sc = bpy.context.scene
    sc.render.fps = rig.FPS
    load(os.path.join(ROOT, "scripts", "contact_sheet.py"), "sheet").light(sc)  # the light the approved plushies were judged in
    sc.eevee.taa_render_samples = 12 if a.quick else 32
    V.QUICK = a.quick
    made = []
    for name in a.ids:
        t = time.time()
        path = name if name.endswith(".py") else os.path.join(ROOT, "recipes", f"villager_{name}.py")
        name = os.path.basename(path)[:-3].replace("villager_", "")
        v = load(path, f"villager_{name}").build(V)
        v.obj.hide_render = v.arm.hide_render = True
        made.append(v)
        bpy.context.view_layer.update()
        s = v.obj.dimensions.copy()
        print("VILLAGER", json.dumps({"id": v.name, **v.note, "size": [round(c, 2) for c in s], "seconds": round(time.time() - t, 1)}))
        if a.check:
            print("CHECK", json.dumps({"id": v.name, **v.check()}))
        H, wide, tall = v.height, max(s.x, 0.8 * v.height) * 1.04, s.z * 1.1
        stem = os.path.join(out, name)
        for plain in [k for k, on in ((False, a.views), (True, a.grey)) if on]:
            st = [still(v, i * wide, y, plain=plain) for i, y in enumerate(YAWS)]
            shoot(f"{stem}-{'grey' if plain else 'views'}.jpg", st, (1.5 * wide, 0, 0.5 * s.z), 4 * wide, tall, 4 * a.px)
        if a.close:
            shoot(f"{stem}-close.jpg", [still(v, 0, 0), still(v, 0.95 * H, -38)], (0.475 * H, 0, 0.74 * H), 1.9 * H, 0.82 * H, 4 * a.px)
            shoot(f"{stem}-cloth.jpg", [still(v, 0, 0), still(v, 0.72 * H, -32), still(v, 1.44 * H, 180)], (0.72 * H, 0, 0.28 * H), 2.16 * H, 0.64 * H, 4 * a.px)
        for clip in [c for c in v.clips if (a.walk and c["name"] == "Walk") or c["name"] == a.clip]:
            v.arm.animation_data.action = bpy.data.actions[clip["action"]]
            n, st = clip["frames"], []
            for i in range(4):
                sc.frame_set(1 + round(i * n / 4 + 0.08 * n))
                bpy.context.view_layer.update()
                st += [still(v, i * wide, 0, z=tall), still(v, i * wide, -80)]
            shoot(f"{stem}-{clip['name'].lower()}.jpg", st, (1.5 * wide, 0, 0.98 * tall), 4 * wide, 2.02 * tall, 4 * a.px)
            v.arm.animation_data.action = None
            rig.pose(v.arm, {})
        if a.export:
            print("EXPORT", V.export(v))
    if a.compare:
        compare(out, made, a.px, a.name)
    if a.lineup:
        x, spots = 0.0, []
        for i, v in enumerate(made):
            if i:
                x += (made[i - 1].obj.dimensions.x + v.obj.dimensions.x) / 2 * 1.03
            spots.append((v, x))
        left, right = -made[0].obj.dimensions.x / 2, x + made[-1].obj.dimensions.x / 2
        width, tall = (right - left) * 1.04, max(v.obj.dimensions.z for v in made) * 1.12
        stills = [still(v, q, -12, z=tall) for v, q in spots] + [still(v, q, -12, plain=True) for v, q in spots]
        shoot(os.path.join(out, f"lineup-{a.lineup}.jpg"), stills, ((left + right) / 2, 0, 0.98 * tall), width, 2.02 * tall, min(2400, a.px * len(made)), tip=3)


try:
    main()
except Exception:
    traceback.print_exc()
    sys.exit(1)
