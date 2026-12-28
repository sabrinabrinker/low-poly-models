"""Draw the notice board from all sides, or export it alone (the other scenes keep their file).

    scripts/blender_queue.sh --python scripts/notice_board.py -- --out PREFIX [--what front,roof,...] [--px 800]
    scripts/blender_queue.sh --python scripts/notice_board.py -- --export | --inspect
"""
import argparse
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("draw", os.path.join(HERE, "market.py"))
draw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(draw)
import bpy  # noqa: E402
import scenes  # noqa: E402
from mathutils import Vector  # noqa: E402

VIEW = {  # camera, target, lens
    "front": ((0, -13, 5.2), (0, 0, 3.1), 60), "eye": ((3.4, -8.5, 6.2), (0, 0, 3.3), 45), "papers_left": ((-1.0, -4.4, 3.5), (-0.95, 0, 3.15), 50), "papers_right": ((1.0, -4.4, 3.5), (0.95, 0, 3.15), 50),
    "roof": ((2.0, -5.5, 8.6), (0.2, -0.2, 5.4), 50), "gable": ((6.5, -2.4, 6.0), (2.2, 0, 5.4), 60), "below": ((1.8, -3.4, 2.6), (1.2, 0, 5.2), 32), "graze": ((-4.6, -1.5, 3.4), (0, -0.2, 3.2), 40),
    "back": ((-3.5, 10, 6.5), (0, 0, 3.2), 45), "spool": ((3.6, -2.6, 2.9), (2.1, -0.3, 2.2), 50), "over": ((0.5, 1.0, 13), (0, 0, 5), 50), "sign": ((-0.8, -4.0, 4.6), (0, 0, 4.7), 50), "low_back": ((-2.6, 3.0, 2.2), (-0.8, 0, 5.0), 32),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--inspect", action="store_true")
    ap.add_argument("--export", action="store_true")
    ap.add_argument("--out", default="board")
    ap.add_argument("--what", default=",".join(VIEW))
    ap.add_argument("--px", type=int, default=700)
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    if a.export:
        m = draw.market
        draw.MORE["board"], draw.FILE["board"] = {"NoticeBoard": ("own", "NoticeBoard")}, "NoticeBoard"
        draw.made = scenes.build
        m.TINT.update(scenes.TINT)
        m.NAMES["board"], m.SIGN["board"], m.SOLID["board"] = "Notice board", ((0, 0, 0), 1), list(scenes.SOLID["NoticeBoard"])
        sys.exit(1 if draw.export("board") else 0)
    obj, rep = scenes.build("NoticeBoard")
    print("PIECE", json.dumps(rep))
    if a.inspect:
        print("in the air:", draw.loose(obj, 0.012) or "nothing")
        return
    scene = bpy.context.scene
    draw.light(scene, 2.3, 0.82)
    scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.97, 0.96, 0.95, 1)
    bpy.ops.mesh.primitive_plane_add(size=500, location=(0, 0, 0))
    bpy.context.object.data.materials.append(draw.flat("Ground", (0.36, 0.52, 0.19)))
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    scene.render.resolution_x = scene.render.resolution_y = a.px
    scene.render.image_settings.file_format, scene.render.image_settings.quality = "JPEG", 92
    for n in a.what.split(","):
        at, to, cam.data.lens = VIEW[n]
        cam.location = at
        cam.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.abspath(f"{a.out}-{n}.jpg")
        bpy.ops.render.render(write_still=True)


main()
