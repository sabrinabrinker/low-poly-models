"""The static plushies in other colours: another painted picture for the very same mesh.

    scripts/blender_queue.sh --python scripts/plush_decor_colors.py -- [--sheet out.jpg] [--only garden-frog picnic-duck]

A static plush has a picture of its own (lowpoly/velvet.py), not a shared sheet. This paints its
recipe once more with other cloths and compares corners and texture places with the exported GLB,
so the picture fits the model that is already uploaded. The approved picture is painted again too
and must come out as it is on disk. --only paints and draws some designs and the models they use. Writes games/cozy_bakery/plush/<name>.png; nothing else changes.
"""
import argparse
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "scripts")]
import bpy  # noqa: E402
import numpy as np  # noqa: E402

import lowpoly as lp  # noqa: E402

GAME = "cozy_bakery"
MODELS = {k: f"PlushDecor{k.capitalize()}_1" for k in ("cat", "penguin", "narwhal", "axolotl", "frog", "seal", "duck", "piglet", "hedgehog", "sheep", "bumblebee", "turtle", "whale", "panda", "bat", "calf", "dragon", "moth")}
COLOURS = {
    "velvet-bat": ("bat", {"cloth": "wine"}),
    "midnight-cat": ("cat", {"fur": "ink", "mark": "dusk", "lash": "cream"}),
    "tuxedo-penguin": ("penguin", {"coat": "ink"}),
    "garden-frog": ("frog", {"skin": "leaf", "light": "plum", "flowers": ("milk", "blossom", "butter")}),
    "picnic-duck": ("duck", {"down": "cream", "kerchief": ("cherry", "cream")}),
    "shortcake-piglet": ("piglet", {"icing": "snow"}),
    "flower-hedgehog": ("hedgehog", {"coat": "leaf", "flowers": ("milk", "blossom", "plum")}),
    "ribbon-lamb": ("sheep", {"wool": "vanilla", "skin": "milk", "lining": "blossom", "ribbon": "cherry", "bow": "cherry"}),
    "strawberry-sheep": ("sheep", {"wool": "blossom", "berries": True}),
    "lavender-sheep": ("sheep", {"wool": "lilac", "sprigs": "violet", "ribbon": "violet"}),
    "dreamy-whale": ("whale", {"skin": "twilight", "light": "lilac", "spout": "butter", "motif": "stars"}),
}


def corners(mesh):
    """Every face corner as place and texture place, in an order that does not depend on the file."""
    mesh.calc_loop_triangles()
    v = np.array([tuple(x.co) for x in mesh.vertices])
    uv = np.array([tuple(d.uv) for d in mesh.uv_layers.active.data])
    loops = np.array([t.loops[:] for t in mesh.loop_triangles]).ravel()
    verts = np.array([t.vertices[:] for t in mesh.loop_triangles]).ravel()
    return np.unique(np.round(np.hstack([v[verts], uv[loops]]), 3), axis=0)


def paint(kind, params):
    """(corners, picture) of one build; the approved picture on disk is put back."""
    path = os.path.join(ROOT, "games", GAME, "paint", MODELS[kind] + ".png")
    with open(path, "rb") as f:
        approved = f.read()
    try:
        report = lp.recipe(f"plush_decor_{kind}", seed=1, game=GAME, **params)
        with open(path, "rb") as f:
            made = f.read()
    finally:
        with open(path, "wb") as f:
            f.write(approved)
    if not report["ok"]:
        raise SystemExit(f"{kind}: {report}")
    return corners(bpy.data.objects[report["name"]].data), made, approved


def exported(kind):
    """A copy of the exported mesh; building a recipe clears the scene."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, "exports", "glb", GAME, MODELS[kind] + ".glb"))
    o = next(o for o in set(bpy.data.objects) - before if o.type == "MESH")
    mesh = o.data.copy()
    mesh.use_fake_user = True
    mesh.transform(o.matrix_world)
    return mesh


def same(a, b):
    """The largest distance from a corner of one to the nearest corner of the other."""
    return max(float(np.sqrt(((b - row) ** 2).sum(1)).min()) for row in a)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sheet")
    ap.add_argument("--only", nargs="+", choices=list(COLOURS))
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
    ok = True
    models = {}
    colours = {n: c for n, c in COLOURS.items() if not a.only or n in a.only}
    for kind in [k for k in MODELS if not a.only or k in {c[0] for c in colours.values()}]:
        models[kind] = exported(kind)
        got, made, approved = paint(kind, {})
        far = same(got, corners(models[kind]))
        print(f"PLUSH {kind}: repainted picture {'same as' if made == approved else 'DIFFERS from'} the approved one, corners within {far:.4f} of the GLB")
        ok &= made == approved and far < 0.004
    for name, (kind, params) in colours.items():
        got, made, _ = paint(kind, params)
        far = same(got, corners(models[kind]))
        print(f"PLUSH {name}: corners within {far:.4f} of the GLB")
        ok &= far < 0.004
        with open(os.path.join(ROOT, "games", GAME, "plush", name + ".png"), "wb") as f:
            f.write(made)
    if a.sheet:
        sheet(models, colours, a.sheet)
    print("PLUSH ok" if ok else "PLUSH FAILED")
    sys.exit(0 if ok else 1)


def sheet(models, colours, out):
    """The exported meshes themselves with their pictures on: approved ones, then the other designs,
    from the front, three-quarter, side, back and above."""
    import math

    from contact_sheet import light
    from mathutils import Matrix

    scene = bpy.context.scene
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    light(scene)
    shown = [(k, os.path.join("paint", MODELS[k] + ".png")) for k in models] + [(k, os.path.join("plush", n + ".png")) for n, (k, _) in colours.items()]
    views = [(8, 6), (38, 20), (90, 6), (180, 20), (30, 60)]
    for c, (kind, picture) in enumerate(shown):
        mat = bpy.data.materials.new(picture)
        mat.use_nodes = True
        tree = mat.node_tree
        body = tree.nodes["Principled BSDF"]
        body.inputs["Roughness"].default_value, body.inputs["Specular IOR Level"].default_value = 1, 0
        image = tree.nodes.new("ShaderNodeTexImage")
        image.image = bpy.data.images.load(os.path.join(ROOT, "games", GAME, picture))
        tree.links.new(image.outputs[0], body.inputs[0])
        for r, (yaw, el) in enumerate(views):
            mesh = models[kind].copy()
            mesh.materials.clear()
            mesh.materials.append(mat)
            o = bpy.data.objects.new(picture, mesh)
            scene.collection.objects.link(o)
            o.matrix_world = Matrix.Translation((c * 1.9, -6 * r - 40 * (c % 2), -r * 1.8)) @ Matrix.Rotation(math.radians(el), 4, "X") @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Translation((0, 0, -0.55))
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    w, h = 1.9 * len(shown), 1.8 * len(views)
    cam.data.type, cam.data.ortho_scale, cam.data.clip_end = "ORTHO", max(w, h), 1000
    cam.location, cam.rotation_euler = ((w - 1.9) / 2, -200, -(h - 1.8) / 2), (math.radians(90), 0, 0)
    scene.render.resolution_x, scene.render.resolution_y = round(w * 158), round(h * 158)
    scene.render.image_settings.file_format, scene.render.filepath = "JPEG", os.path.abspath(out)
    bpy.ops.render.render(write_still=True)


main()
