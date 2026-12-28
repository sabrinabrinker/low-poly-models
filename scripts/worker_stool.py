"""Pictures of the worker's stool: its eight cushion colours, and a bunny of the cashier's size on it.

    scripts/blender_queue.sh --python scripts/worker_stool.py

Writes references/worker-stool-colors.jpg and -worker.jpg, and prints how the feet meet the cushion.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "scripts")]
import bpy  # noqa: E402
import furniture  # noqa: E402
from contact_sheet import light  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import lowpoly as lp  # noqa: E402

# Config/Paints by hex; cream is woven a little deeper (Config/Stool.weave), or its checks would vanish
CUSHIONS = [("Sage", "#91BC9B"), ("Strawberry pink", "#EB8F9D"), ("Butter yellow", "#F0CF7E"), ("Lavender", "#B9A3D6"), ("Sky blue", "#9CC7E3"), ("Peach", "#F3B48F"), ("Cream", "#E6C99A"), ("Cocoa", "#7A5444")]
WOODS = ["#D9A76C", "#F6ECDA", "#D9A76C", "#F0D6AA", "#F6ECDA", "#C08A54", "#8E5B3A", "#D9A76C"]
TOP, SIZE = 1.30, 1.4

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
scene = bpy.context.scene
light(scene)
rep = lp.recipe("furn_worker_stool", seed=1, game="cozy_bakery")
stool = bpy.data.objects[rep["name"]]
stool.hide_render = True
assets = [("stool", stool, rep)]
out = os.path.join(ROOT, "references", "worker-stool")
cells = [(0, i % 4, i // 4, 36, 24, (WOODS[i], CUSHIONS[i][1])) for i in range(8)]
furniture.sheet(scene, assets, cells, 4, 2, 330, out + "-colors.jpg", None, [(i % 4 - 0.45, -(i // 4) - 0.46, q[0], 0.05) for i, q in enumerate(CUSHIONS)])

rab = lp.recipe("plush_walk_rabbit", seed=1, game="cozy_bakery")
bunny = bpy.data.objects[rab["name"]]
meshes = [o for o in [bunny, *bunny.children_recursive] if o.type == "MESH"]
co = [o.matrix_world @ v.co for o in meshes for v in o.data.vertices]
floor = min(c.z for c in co)
flat = [c * SIZE for c in co if c.z - floor < 0.03]
print("FEET lowest", round(floor * SIZE, 3), "reach x", round(max(abs(c.x) for c in flat), 2), "y", round(min(c.y for c in flat), 2), round(max(c.y for c in flat), 2))
M = Matrix.Translation((0, 0, TOP - floor * SIZE)) @ Matrix.Scale(SIZE, 4)
for o in meshes:
    o.data = o.data.copy()
stool.hide_render = False
root = [o for o in [bunny, *bunny.children_recursive] if o.parent is None or o is bunny][0]
root.matrix_world = M @ root.matrix_world
bpy.context.view_layer.update()
group = [stool, bunny, *bunny.children_recursive]
for i, yaw in enumerate((0, 40, 90, 180)):
    if i == 0:
        copies = group
    turn = Matrix.Translation((i * 4.6, 0, 0)) @ Matrix.Rotation(__import__("math").radians(yaw), 4, "Z")
    for o in (stool, *meshes):
        c = bpy.data.objects.new("c", o.data)
        for k, s in enumerate(o.material_slots):
            c.material_slots[k].link = s.link
            c.material_slots[k].material = s.material
        scene.collection.objects.link(c)
        c.matrix_world = turn @ o.matrix_world
for o in group:
    o.hide_render = True
bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -0.005))
m = bpy.data.materials.new("Floor")
m.use_nodes = True
m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.72, 0.62, 0.50, 1)
bpy.context.object.data.materials.append(m)
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
cam.data.lens, cam.location = 42, (6.9, -24, 6.0)
cam.rotation_euler = (Vector((6.9, 0, 3.0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.collection.objects.link(cam)
scene.camera = cam
R = scene.render
R.resolution_x, R.resolution_y, R.filepath = 1300, 520, out + "-worker.jpg"
R.image_settings.file_format, R.image_settings.quality = "JPEG", 90
bpy.ops.render.render(write_still=True)
