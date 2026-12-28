"""Shape and paint of several toys apart: every toy grey above and painted below, same view, same light.

    scripts/blender_queue.sh --python scripts/shape_paint.py -- plush_decor_cat plush_decor_frog \\
        --game cozy_bakery --out references/x.jpg --views front three-quarter

One column per recipe, two rows per view (grey, painted), all at one scale. Seen from slightly
above, each toy on its own, so that no neighbour throws a shadow on it. --max 3 breaks the
columns into blocks of three. For disc.shape-vs-paint.
"""

import argparse
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "scripts")]
import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import lowpoly as lp  # noqa: E402
from contact_sheet import light  # noqa: E402

VIEWS = {"front": (0, 8), "three-quarter": (38, 20), "side": (90, 8), "back": (180, 8), "top": (0, 90), "back-quarter": (145, 25)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("recipes", nargs="+")
    ap.add_argument("--game", default="default")
    ap.add_argument("--out", required=True)
    ap.add_argument("--views", nargs="+", default=["front", "three-quarter"], choices=list(VIEWS))
    ap.add_argument("--px", type=int, default=300, help="pixels per cell")
    ap.add_argument("--cell", type=float, default=1.95, help="studs per cell")
    ap.add_argument("--max", type=int, default=99, help="toys per block")
    ap.add_argument("--labels", nargs="*", help="a name under each toy")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    scene = bpy.context.scene
    light(scene)
    mats = {}
    for name, rgb in (("grey", 0.45), ("ink", 0.05)):
        m = mats[name] = bpy.data.materials.new(name)
        m.use_nodes = True
        n = m.node_tree.nodes["Principled BSDF"]
        n.inputs["Base Color"].default_value = (rgb, rgb, rgb, 1)
        n.inputs["Roughness"].default_value = 1
    cols = min(a.max, len(a.recipes))
    rows = 2 * len(a.views) * math.ceil(len(a.recipes) / cols)
    c, tall = a.cell, a.cell * 0.86
    for i, name in enumerate(a.recipes):
        rep = lp.recipe(name, seed=1, game=a.game)
        print("SHAPE", json.dumps(rep), flush=True)
        obj = bpy.data.objects[rep["name"]]
        mid = Vector([(min(v[k] for v in obj.bound_box) + max(v[k] for v in obj.bound_box)) / 2 for k in range(3)])
        bare = obj.copy()
        bare.data = obj.data.copy()
        bare.data.materials.clear()
        bare.data.materials.append(mats["grey"])
        block = i // cols * 2 * len(a.views)
        for v, view in enumerate(a.views):
            yaw, el = VIEWS[view]
            for k, src in enumerate((bare, obj)):
                o = src.copy()
                scene.collection.objects.link(o)
                r = block + 2 * v + k
                turn = Matrix.Rotation(math.radians(el), 4, "X") @ Matrix.Rotation(math.radians(yaw), 4, "Z")
                o.matrix_world = Matrix.Translation(((i % cols) * c, -5 * r - 25 * (i % cols % 2), -r * tall)) @ turn @ Matrix.Translation(-mid)
        if a.labels:
            t = bpy.data.curves.new("label", "FONT")
            t.body, t.size, t.align_x = a.labels[i], c * 0.06, "CENTER"
            t.materials.append(mats["ink"])
            lab = bpy.data.objects.new("label", t)
            lab.location, lab.rotation_euler = ((i % cols) * c, -5 * rows - 60, -block * tall + 0.45 * tall), (math.radians(90), 0, 0)
            scene.collection.objects.link(lab)
        bpy.data.objects.remove(obj, do_unlink=True)
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    w, h = cols * c, rows * tall
    cam.data.type, cam.data.ortho_scale, cam.data.clip_end = "ORTHO", max(w, h), 2000
    cam.location, cam.rotation_euler = ((cols - 1) / 2 * c, -400, -(rows - 1) / 2 * tall), (math.radians(90), 0, 0)
    scene.render.resolution_x, scene.render.resolution_y = round(cols * a.px), round(rows * a.px * 0.86)
    if a.out.lower().endswith((".jpg", ".jpeg")):
        scene.render.image_settings.file_format, scene.render.image_settings.quality = "JPEG", 92
    scene.render.filepath = os.path.abspath(a.out)
    bpy.ops.render.render(write_still=True)


main()
