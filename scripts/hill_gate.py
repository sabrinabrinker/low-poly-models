"""Draw, check or export the gate of Flower Hill (architecture/hill_gate.py).

    scripts/blender_queue.sh --python scripts/hill_gate.py -- --out PREFIX [--view front,open,back,left,near] [--px 900]
    scripts/blender_queue.sh --python scripts/hill_gate.py -- --inspect | --export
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
import hill_gate as gate  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

VIEW = {"front": ((0, -21, 5.6), (0, 0, 5.0), 34, 0), "open": ((-7.5, -17, 5.6), (0, 0, 4.8), 34, 100), "back": ((4, 21, 7), (0, 0, 5.0), 34, 0), "left": ((-21, -4, 7), (0, 0, 5), 34, 0),
        "near": ((2.5, -10, 4.2), (0.6, 0, 3.0), 34, 0), "above": ((6, -14, 17), (0, 0, 5), 34, 0), "arch": ((-3.5, -11, 7.4), (-1.5, 0, 7.6), 34, 0)}
draw.MORE["gate"], draw.FILE["gate"] = {n: ("own", n) for n in gate.GROUPS}, "HillGate"
others = draw.made
draw.made = lambda n: gate.build(n) if n in gate.GROUPS else others(n)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--inspect", action="store_true")
    ap.add_argument("--export", action="store_true")
    ap.add_argument("--out", default="gate")
    ap.add_argument("--view", default="front,open,back,left")
    ap.add_argument("--px", type=int, default=900)
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    if a.inspect:
        for n in gate.GROUPS:
            obj, rep = gate.build(n)
            print("INSPECT", n, rep["tris"], rep["problems"], "in the air:", draw.loose(obj) or "nothing")
        return
    if a.export:
        m = draw.market
        m.TINT.update(gate.TINT)
        m.NAMES["gate"], m.SIGN["gate"], m.SOLID["gate"] = "Flower Hill", gate.SIGN, gate.SOLID
        sys.exit(1 if draw.export("gate") else 0)
    scene = bpy.context.scene
    draw.light(scene, 2.3, 0.82)
    bpy.data.lights[-1].color = (1.0, 0.95, 0.86)
    scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.97, 0.96, 0.95, 1)
    bpy.ops.mesh.primitive_plane_add(size=500, location=(0, 0, -0.02))
    bpy.context.object.data.materials.append(draw.flat("Ground", (0.36, 0.52, 0.19)))
    b = draw.arch.Build("Paving", {"Path": "#D9CBB4", "Grout": "#B9A88F"}, seed=2)
    b.use("Path").paving(-5, 5, -14, 10, cell=2.4)
    b.finish()
    made = {}
    for n in gate.GROUPS:
        made[n], rep = gate.build(n)
        print("PIECE", n, rep["tris"], rep["problems"])
    two = made["HillDoor"].copy()
    scene.collection.objects.link(two)
    before = set(bpy.data.objects)
    (x, y, z), _ = gate.SIGN
    draw.words([("Flower Hill", (x, y - 0.19, z), 1.05, "Trim")], Matrix.Identity(4))
    draw.words([(t, (0, gate.NOTICE[0][1] - 0.19, gate.NOTICE[0][2] + h), s, "Dark") for t, h, s in (("20 Plushies", 0.50, 0.56), ("and $1,500", -0.06, 0.50), ("to Open", -0.56, 0.44))], Matrix.Identity(4))
    texts = [o for o in set(bpy.data.objects) - before if "20" in o.data.body or "1,500" in o.data.body or "Open" in o.data.body]
    draw.guest("plush_walk_bear", (2.4, -6.5, 0), 25)
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    for o in scene.objects:
        if o.type == "MESH":
            for m in o.data.materials:
                if m:
                    m.use_backface_culling = True
    scene.render.resolution_x, scene.render.resolution_y = a.px, int(a.px / 1.12)
    scene.render.image_settings.file_format, scene.render.image_settings.quality = "JPEG", 92
    for v in a.view.split(","):
        src, to, cam.data.lens, swing = VIEW[v]
        made["HillDoor"].matrix_world = Matrix.Translation((-gate.HINGE, 0, 0)) @ Matrix.Rotation(math.radians(swing), 4, "Z")
        two.matrix_world = Matrix.Translation((gate.HINGE, 0, 0)) @ Matrix.Rotation(math.radians(180 - swing), 4, "Z")
        for o in [made["HillNotice"], *texts]:
            o.hide_render = swing > 0
        cam.location, cam.rotation_euler = src, (Vector(to) - Vector(src)).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.abspath(f"{a.out}-{v}.jpg")
        bpy.ops.render.render(write_still=True)


main()
