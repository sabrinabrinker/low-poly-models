"""Puts several finished furniture exports into one file, so that a collection is one upload.

    scripts/blender_queue.sh --python scripts/furniture_pack.py -- Picnic FurnGinghamChair_1 FurnSideTable_1 ...

Every mesh is renamed "<Item>-<Channel>" and stays where it was from the item's pivot; nothing else is
changed. Writes exports/static/cozy_bakery/<Name>.glb.
"""
import sys
from pathlib import Path

import bpy

REPO = Path(__file__).resolve().parents[1]
name, *items = sys.argv[sys.argv.index("--") + 1 :]
bpy.ops.wm.read_factory_settings(use_empty=True)
total = 0
for item in items:
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(REPO / f"exports/glb/cozy_bakery/{item}.glb"))
    fresh = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    for o in [o for o in fresh if o.type == "MESH"]:
        world = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = world
        label = f"{item}-{o.name.split('.')[0]}"
        o.name = label
        o.data.name = label
        total += 1
    for o in fresh:
        if o.type != "MESH":
            bpy.data.objects.remove(o)
out = REPO / f"exports/static/cozy_bakery/{name}.glb"
bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", export_image_format="NONE", export_vertex_color="ACTIVE", export_all_vertex_colors=True)
print("PACK", name, len(items), "items", total, "meshes", out.stat().st_size, "bytes")
