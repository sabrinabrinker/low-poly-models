"""Close-ups of The Cozy Corner's couch emblem and roof lamp, from all sides.

    scripts/blender_queue.sh --python scripts/shop_details.py -- --what lamp,emblem,front,bay,eaves,shade --out references/major-update/corner

Each picture is a strip: front, side, back (for the emblem: front, both slants, from the street) and
the same in grey. Builds only the walls, roof and sign; scripts/cozy_corner.py checks and exports.
"""
import argparse
import importlib.util
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for q in (ROOT, os.path.join(ROOT, "scripts")):
    sys.path.insert(0, q)
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from contact_sheet import light  # noqa: E402
from mathutils import Vector  # noqa: E402

LAMP, SIGN, BAY = Vector((-7.6, -8.6, 21.6)), Vector((0, -14.6, 17.0)), Vector((9.7, -15.5, 9.2))
VIEWS = {
    "lamp": [(LAMP + Vector(d), LAMP, 60) for d in ((0, -17, 1.5), (-14, -9, -2), (-17, 1, 3), (3, 17, 3))],
    "foot": [(LAMP + Vector(d), LAMP + Vector((0, 0, -3.2)), 60) for d in ((0, -14, 1.5), (-13, -5, 1), (8, -9, 6), (3, 13, 3))],
    "emblem": [(SIGN + Vector(d), SIGN, 60) for d in ((0, -11, 0), (-8, -7.5, 1), (8, -7.5, -3), (0.5, -6, -9))],
    "bay": [(BAY + Vector(d), BAY + Vector((0, 1, -0.6)), 45) for d in ((0, -13, -1.5), (9, -8, 1), (-9, -8, -2.5), (4, -8, 7))],
    "eaves": [((3, 1, 8.5), (14, 5, 12), 24), ((-3, 1, 8.5), (-14, 5, 12), 24), ((0, -11, 6), (0, 12, 14), 20)],
    "shade": [((4.8, -10.5, 8.6), (9.4, -6.6, 9.5), 45), ((7.6, -9.0, 6.2), (9.4, -6.6, 9.4), 45), ((8.0, -9.4, 12.2), (9.4, -6.6, 9.6), 45), ((-1.4, 4.4, 4.9), (-3.2, 7.7, 4.4), 50)],
    "front": [((-21.0, -58.0, 17.0), (-2.2, -4.0, 12.6), 34), ((0.0, -70.0, 5.2), (0.0, 0.0, 11), 38), ((26, 40, 20), (0, 0, 10), 34)],
}


def strip(paths, out):
    rows = []
    for p in paths:
        i = bpy.data.images.load(p)
        a = np.array(i.pixels[:]).reshape(i.size[1], i.size[0], 4)
        rows.append(a)
        bpy.data.images.remove(i)
        os.remove(p)
    n = len(rows) // 2 if len(rows) > 4 else len(rows)
    a = np.concatenate([np.concatenate(rows[k:k + n], 1) for k in range(len(rows) - n, -1, -n)], 0)
    i = bpy.data.images.new("strip", a.shape[1], a.shape[0])
    i.pixels = a.ravel()
    i.filepath_raw, i.file_format = os.path.abspath(out), "JPEG"
    i.save()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--what", default="lamp,emblem")
    ap.add_argument("--out", default="corner")
    ap.add_argument("--px", type=int, default=460)
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    scene = bpy.context.scene
    light(scene, 2.3, 0.82)
    spec = importlib.util.spec_from_file_location("cozy_corner", os.path.join(ROOT, "architecture", "cozy_corner.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    glass = []
    made = mod.build("cozy", glass) if {"front", "bay", "eaves", "shade"} & set(a.what.split(",")) else {"Roof": mod.roof("cozy", glass), "Sign": mod.sign("cozy", glass)}
    for n, (o, r) in made.items():
        print("GROUP", n, r["tris"], r["channels"], r["problems"])
        for m in o.data.materials:
            m.use_backface_culling = True
        if o.name not in scene.collection.all_objects:
            scene.collection.objects.link(o)
    grey = bpy.data.materials.new("Grey")
    grey.use_nodes = True
    q = grey.node_tree.nodes["Principled BSDF"].inputs
    q["Base Color"].default_value, q["Roughness"].default_value = (0.42, 0.42, 0.43, 1), 1
    cam = scene.camera = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    scene.collection.objects.link(cam)
    cam.data.clip_end = 400
    R = scene.render
    R.image_settings.file_format = "PNG"
    for what in a.what.split(","):
        paths = []
        for plain in (False, True):
            scene.view_layers[0].material_override = grey if plain else None
            for i, (src, to, lens) in enumerate(VIEWS[what]):
                cam.location, cam.data.lens = src, lens
                cam.rotation_euler = (Vector(to) - Vector(src)).to_track_quat("-Z", "Y").to_euler()
                R.resolution_x, R.resolution_y = (a.px, a.px) if what != "front" else (int(a.px * 1.4), a.px)
                R.filepath = os.path.join(os.environ.get("TMPDIR", "/tmp"), f"sd-{what}-{plain}-{i}.png")
                bpy.ops.render.render(write_still=True)
                paths.append(R.filepath)
        strip(paths, f"{a.out}-{what}.jpg")


main()
