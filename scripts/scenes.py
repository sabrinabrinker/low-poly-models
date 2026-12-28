"""Draw, check or export the village's small scenes (architecture/scenes.py).

    scripts/blender_queue.sh --python scripts/scenes.py -- --out PREFIX [--what NoticeBoard,...] [--back] [--px 900]
    scripts/blender_queue.sh --python scripts/scenes.py -- --inspect | --export
"""
import argparse
import importlib.util
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("draw", os.path.join(HERE, "market.py"))
draw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(draw)
import bpy  # noqa: E402
import scenes  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

draw.MORE["scenes"], draw.FILE["scenes"] = {n: ("own", n) for n in scenes.GROUPS}, "VillageScenes"
others = draw.made
draw.made = lambda n: scenes.build(n) if n in scenes.GROUPS else others(n)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--inspect", action="store_true")
    ap.add_argument("--export", action="store_true")
    ap.add_argument("--back", action="store_true")
    ap.add_argument("--out", default="scene")
    ap.add_argument("--what", default=",".join(scenes.GROUPS))
    ap.add_argument("--px", type=int, default=460)
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    if a.export:
        m = draw.market
        m.TINT.update(scenes.TINT)
        m.NAMES["scenes"], m.SIGN["scenes"], m.SOLID["scenes"] = "Village scenes", ((0, 0, 0), 1), [(c, s) for q in scenes.SOLID.values() for c, s in q]
        sys.exit(1 if draw.export("scenes") else 0)
    scene = bpy.context.scene
    draw.light(scene, 2.3, 0.82)
    bpy.data.lights[-1].color = (1.0, 0.95, 0.86)
    scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.97, 0.96, 0.95, 1)
    bpy.ops.mesh.primitive_plane_add(size=500, location=(0, 0, -0.02))
    ground = bpy.context.object
    ground.data.materials.append(draw.flat("Ground", (0.36, 0.52, 0.19)))
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    scene.collection.objects.link(cam)
    scene.camera, cam.data.lens = cam, 50
    scene.render.resolution_x = scene.render.resolution_y = a.px
    scene.render.image_settings.file_format, scene.render.image_settings.quality = "JPEG", 92
    for n in a.what.split(","):
        obj, rep = scenes.build(n)
        co = [v.co for v in obj.data.vertices]
        lo, hi = (Vector([f(c[k] for c in co) for k in range(3)]) for f in (min, max))
        print("PIECE", n, rep["tris"], rep["problems"], "channels", len(obj["lp_channels"]), "size", [round(q, 1) for q in hi - lo], "in the air:", (draw.loose(obj) if a.inspect else "not asked") or "nothing", flush=True)
        for m in obj.data.materials:
            m.use_backface_culling = True
        ground.location.z = lo.z - 3 if n == "HangBasket" else -0.02
        to, far = (lo + hi) / 2, (hi - lo).length * 1.55 + 1
        way = Vector((0.38, 1.0 if a.back else -1.0, 0.36 if (hi - lo).z > 0.8 else 1.1)).normalized()
        cam.location = to + way * far
        cam.rotation_euler = (-way).to_track_quat("-Z", "Y").to_euler()
        if not a.inspect:
            scene.render.filepath = os.path.abspath(f"{a.out}-{n}.jpg")
            bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(obj, do_unlink=True)


main()
