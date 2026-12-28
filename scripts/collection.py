"""One picture of a whole furniture collection, every piece at the same yaw, with its name and triangles.

    scripts/blender_queue.sh --python scripts/collection.py -- --name picnic [--what sheet,grey,scene] [--px 250]

Writes references/collection-<name>.jpg, -grey.jpg and -scene.jpg (the pieces together at their true
size, with a guest). A new collection adds its line to COLLECTIONS and, if wanted, to SCENES.
"""
import argparse
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "scripts")]
import bpy  # noqa: E402
import furniture  # noqa: E402
from contact_sheet import light  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import lowpoly as lp  # noqa: E402

COLLECTIONS = {
    # recipe without furn_; a star marks an older piece used as it is
    "picnic": "gingham_chair round_table side_table display_cabinet bookcase hamper picnic_blanket garden_lantern hanging_basket window_box curtains "
              "*dining_chair *armchair *bench *square_table *short_shelf *woven_basket flower_vase tea_set book_stack sewing_basket potted_succulent plush_picture".split(),
    "shortcake": "strawberry_armchair shortcake_sofa blossom_chair tea_table shortcake_cabinet vine_shelf strawberry_rug strawberry_pendant bow_mirror berry_pot berry_cushion".split(),
    "treasures": "friendship_bear_armchair ribbon_side_table love_letter_shelf strawberry_milk_lamp keepsake_cabinet picnic_couch honeybee_ottoman moonbeam_music_box "
                 "postcard_garland cloud_nine_rug flower_bicycle little_treasure_chest".split(),
    "petal": "petal_armchair petal_side_table".split(),  # Botanical Bloom, the first two of the content bible
    "banana": "banana_sofa crescent_shelf banana_pillow".split(),  # prototypes
    "cloud": "cloud_sofa puffy_table rainbow".split(),  # prototypes
}
# recipe: (x, y, z, yaw) in studs; the wall stands at y = 6
SCENES = {
    "picnic": [("display_cabinet", -6.6, 4.5, 0, 0), ("bookcase", -1.7, 5.25, 0, 0), ("hamper", 1.4, 4.9, 0, -8), ("window_box", 5.2, 5.2, 4.6, 0), ("bench", 5.2, 4.4, 0, 0),
               ("round_table", 2.6, -1.2, 0, 0), ("gingham_chair", 2.6, 2.2, 0, 0), ("gingham_chair", 6.1, -1.2, 0, -90), ("tea_set", 2.6, -1.1, 2.74, 25), ("picnic_blanket", -5.4, -3.2, 0, 8),
               ("side_table", -9.6, 4.6, 0, 0), ("flower_vase", -9.6, 4.6, 2.3, 0), ("sewing_basket", -5.4, 4.4, 4.81, 10), ("potted_succulent", -7.8, 4.5, 4.81, 0), ("book_stack", -1.75, 5.1, 0.52, 0),
               ("garden_lantern", 9.0, 4.2, 0, 0), ("plush_picture", -1.7, 5.75, 6.4, 0), ("hanging_basket", 9.0, 0.8, 4.6, 0)],
    "shortcake": [("shortcake_cabinet", -6.8, 4.5, 0, 0), ("shortcake_sofa", -0.4, 4.4, 0, 0), ("bow_mirror", -0.4, 5.75, 4.2, 0), ("vine_shelf", 4.9, 5.5, 4.1, 0), ("berry_pot", 4.5, 5.35, 5.12, 20),
                  ("berry_cushion", 0.95, 4.13, 1.72, 10), ("strawberry_rug", -2.2, -1.4, 0, 0), ("strawberry_armchair", -7.9, -2.6, 0, 42), ("tea_table", 5.8, -1.2, 0, 0), ("blossom_chair", 5.4, 1.8, 0, 0),
                  ("blossom_chair", 8.5, -1.6, 0, -84), ("strawberry_pendant", 8.6, 1.6, 5.6, 0), ("berry_pot", 5.6, -1.1, 2.73, -15)],
    "treasures": [("keepsake_cabinet", -7.2, 4.5, 0, 0), ("picnic_couch", -0.7, 4.4, 0, 0), ("postcard_garland", -0.7, 5.75, 4.7, 0), ("ribbon_side_table", 3.75, 4.5, 0, 0), ("strawberry_milk_lamp", 3.75, 4.5, 2.68, -12),
                  ("love_letter_shelf", 7.0, 5.5, 4.0, 0), ("little_treasure_chest", 7.0, 4.7, 0, 0), ("moonbeam_music_box", 6.2, 4.75, 2.05, 10), ("cloud_nine_rug", -0.6, -0.9, 0, 0), ("friendship_bear_armchair", -7.3, -1.6, 0, 38),
                  ("honeybee_ottoman", 3.9, 0.2, 0, -24), ("flower_bicycle", 6.6, -2.6, 0, -14)],
    "petal": [("petal_armchair", -1.2, 1.6, 0, 12), ("petal_side_table", 2.6, 2.2, 0, 0)],
}
# where the guest stands, x, y, z, yaw; and the colours of floor and wall
GUEST = {"petal": (-5.0, 0.6, 0.0, 24), "shortcake": (-2.0, -1.2, 0.17, 10), "treasures": (-0.8, -0.9, 0.17, 8)}
ROOM = {"petal": ((0.66, 0.47, 0.31), (0.78, 0.82, 0.72)), "shortcake": ((0.80, 0.62, 0.50), (0.90, 0.80, 0.72)), "treasures": ((0.66, 0.47, 0.31), (0.80, 0.80, 0.70))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", default="picnic")
    ap.add_argument("--what", default="sheet,grey,scene")
    ap.add_argument("--px", type=int, default=250)
    ap.add_argument("--cols", type=int, default=6)
    ap.add_argument("--game", default="cozy_bakery")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    scene = bpy.context.scene
    light(scene)
    assets = []
    for n in COLLECTIONS[a.name]:
        rep = lp.recipe("furn_" + n.lstrip("*"), seed=1, game=a.game)
        obj = bpy.data.objects[rep["name"]]
        obj.hide_render = True
        assets.append((n, obj, rep))
    n = len(assets)
    grey = bpy.data.materials.new("Grey")
    grey.use_nodes = True
    b = grey.node_tree.nodes["Principled BSDF"].inputs
    b["Base Color"].default_value, b["Roughness"].default_value = (0.30, 0.30, 0.31, 1), 1
    out = os.path.join(ROOT, "references", f"collection-{a.name}")
    cells = [(i, i % a.cols, i // a.cols, 32, 18, None) for i in range(n)]
    text = [(i % a.cols - 0.45, -(i // a.cols) - 0.43, f"{q.lstrip('*').replace('_', ' ')}{'  (existing)' if q[0] == '*' else ''}\n{r['tris']} tris", 0.042) for i, (q, _, r) in enumerate(assets)]
    for what in a.what.split(","):
        if what in ("sheet", "grey"):
            furniture.sheet(scene, assets, cells, a.cols, math.ceil(n / a.cols), a.px, out + ("-grey" if what == "grey" else "") + ".jpg", grey if what == "grey" else None, text)
    if "scene" not in a.what or a.name not in SCENES:
        return
    by = {q.lstrip("*"): o for q, o, _ in assets}
    for q, x, y, z, yaw in SCENES[a.name]:
        o = by[q].copy()
        o.hide_render = False
        scene.collection.objects.link(o)
        low = by[q].matrix_world.copy()
        o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ low
    for name, x, y, z, yaw in (("plush_walk_bear", *GUEST.get(a.name, (-4.0, -2.75, 0.42, 14))),):
        rep = lp.recipe(name, seed=1, game=a.game)
        o = bpy.data.objects[rep["name"]]
        o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ o.matrix_world

    def flat(name, rgb):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        i = m.node_tree.nodes["Principled BSDF"].inputs
        i["Base Color"].default_value, i["Roughness"].default_value = (*rgb, 1), 1
        return m

    floor, wall = ROOM.get(a.name, ((0.62, 0.42, 0.25), (0.84, 0.76, 0.62)))
    for at, rot, rgb in (((0, 0, -0.01), (0, 0, 0), floor), ((0, 6.02, 0), (math.radians(90), 0, 0), wall)):
        bpy.ops.mesh.primitive_plane_add(size=200, location=at, rotation=rot)
        bpy.context.object.data.materials.append(flat("Room", rgb))
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    cam.data.lens, cam.location = 36, (3.5, -21, 10.5)
    cam.rotation_euler = (Vector((0.0, 1.5, 2.6)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam
    R = scene.render
    R.resolution_x, R.resolution_y, R.filepath = 1400, 875, out + "-scene.jpg"
    R.image_settings.file_format, R.image_settings.quality = "JPEG", 90
    bpy.ops.render.render(write_still=True)


main()
