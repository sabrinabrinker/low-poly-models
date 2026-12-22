"""Stage recipes together in one room, to judge a whole set at a glance.

    blender -b --python scripts/room_scene.py -- games/cozy_bakery/room.json --out references/plush-room.png

The layout file lists items: {"id", "recipe", "seed", "params", "yaw"} plus
either "at": [x, y, z] in studs or "on": "<id>.<attachment>" to set it on
another item's named slot. "pose": ["Walk", 9] puts a walking plush in that
frame of its clip. "camera" holds "from", "to" and "lens" (or several, one
picture each). Prints ROOM <json>: size and triangles per item, and every pair
of items that cut into each other, so a slot that is too small shows up as a
fact and not as a matter of taste.
"""

import argparse
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import bpy  # noqa: E402
from contact_sheet import light  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import lowpoly as lp  # noqa: E402


def flat(name, rgb):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = 1
    return m


def slab(scene, name, lo, hi, mat):
    v = [(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)


def make(item, game):
    """Build an item once at the origin and return it as one still object."""
    rep = lp.recipe(item["recipe"], seed=item.get("seed", 1), game=game, **item.get("params", {}))
    obj = bpy.data.objects[rep["name"]]
    if item.get("pose"):
        import importlib.util

        from lowpoly import rig

        spec = importlib.util.spec_from_file_location("r", os.path.join(ROOT, "recipes", f"{item['recipe']}.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        arm = rig.armature(obj, mod.build.__defaults__[0], mod.JOINTS)
        clip = next(c for c in rig.animate(arm, item["recipe"]) if c["name"] == item["pose"][0])
        arm.animation_data.action = bpy.data.actions[clip["action"]]
        bpy.context.scene.frame_set(item["pose"][1])
        still = bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        o = bpy.data.objects.new(item["id"], still)
        bpy.context.scene.collection.objects.link(o)
        bpy.data.objects.remove(obj, do_unlink=True)
        bpy.data.objects.remove(arm, do_unlink=True)
        return rep, o, {}
    mid = (Vector(obj.bound_box[0]) + Vector(obj.bound_box[6])) / 2
    slots = {k: mid + Vector(v) for k, v in (obj.get("lp_attachments") or {}).items()}
    obj.name = item["id"]
    return rep, obj, slots


def main():
    argv = sys.argv[sys.argv.index("--") + 1 :]
    ap = argparse.ArgumentParser()
    ap.add_argument("layout")
    ap.add_argument("--out", required=True)
    ap.add_argument("--px", type=int, default=1500)
    a = ap.parse_args(argv)
    with open(a.layout, encoding="utf-8") as f:
        room = json.load(f)
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    scene = bpy.context.scene
    light(scene, room.get("sun", 2.3), room.get("sky", 0.7))
    placed, report = {}, []
    for item in room["items"]:
        rep, obj, slots = make(item, room["game"])
        at = Vector(item.get("at", (0, 0, 0)))
        yaw = item.get("yaw", 0)
        if item.get("on"):
            holder, _, slot = item["on"].partition(".")
            if slot not in placed[holder][1]:
                raise SystemExit(f"{holder} has no slot {slot!r}; it has {sorted(placed[holder][1])}")
            at = placed[holder][1][slot] + Vector(item.get("offset", (0, 0, 0)))
            yaw += placed[holder][2]
        m = Matrix.Translation(at) @ Matrix.Rotation(math.radians(yaw), 4, "Z")
        obj.matrix_world = m
        placed[item["id"]] = (obj, {k: m @ v for k, v in slots.items()}, yaw)
        report.append({"id": item["id"], "ok": rep["ok"], "tris": rep["tris"], "size": rep["size_studs"]})
    trees = {}
    for k, (o, _, _) in placed.items():  # lifted a hair, so resting on a slot isn't a clash
        lift = Vector((0, 0, 0.012 if next(i for i in room["items"] if i["id"] == k).get("on") else 0))
        trees[k] = BVHTree.FromPolygons([o.matrix_world @ v.co + lift for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
    names = list(trees)
    clashes = [[x, y, len(hits)] for i, x in enumerate(names) for y in names[i + 1 :] if (hits := trees[x].overlap(trees[y]))]
    print("ROOM " + json.dumps({"items": report, "tris": sum(r["tris"] for r in report), "clashes": clashes}))

    w, d, h = room.get("size", (18, 12, 9))
    slab(scene, "floor", (-w / 2, -d, -0.3), (w / 2, d / 2, 0), flat("Floor", (0.55, 0.36, 0.21)))
    slab(scene, "wall", (-w / 2, d / 2, 0), (w / 2, d / 2 + 0.3, h), flat("Wall", (0.83, 0.74, 0.6)))
    slab(scene, "wainscot", (-w / 2, d / 2 - 0.12, 0), (w / 2, d / 2, 2.6), flat("Panel", (0.5, 0.6, 0.45)))
    slab(scene, "rail", (-w / 2, d / 2 - 0.22, 2.6), (w / 2, d / 2, 2.8), flat("Rail", (0.86, 0.79, 0.68)))
    cams = room["camera"] if isinstance(room["camera"], list) else [room["camera"]]
    for i, c in enumerate(cams):
        cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
        cam.data.lens = c.get("lens", 50)
        cam.location = c["from"]
        cam.rotation_euler = (Vector(c["to"]) - Vector(c["from"])).to_track_quat("-Z", "Y").to_euler()
        scene.collection.objects.link(cam)
        scene.camera = cam
        scene.render.resolution_x, scene.render.resolution_y = a.px, int(a.px * c.get("ratio", 0.62))
        stem, ext = os.path.splitext(os.path.abspath(a.out))
        scene.render.filepath = stem + (f"-{i + 1}" if i else "") + ext
        bpy.ops.render.render(write_still=True)


main()
