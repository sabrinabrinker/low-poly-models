"""Render props side by side from the same six views, for a style review.

    blender -b --python scripts/contact_sheet.py -- --game cozy_bakery \
        --out references/plush-views.png plush_walk_bear plush_walk_rabbit

One row per recipe (name, or name:seed): front, three-quarter, side, back, top
and a 64 px thumbnail, all at one scale under one light, in a single render.
Prints each prop's check report. --grey also drops the colour, to test whether
the shape alone says what it is.
"""

import argparse
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import lowpoly as lp  # noqa: E402

VIEWS = [("front", 0, 6), ("three-quarter", 38, 20), ("side", 90, 6), ("back", 180, 6), ("top", 0, 90)]


def light(scene, strength=2.3, world=0.72):
    """The soft warm preview light every bakery render uses."""
    scene.render.engine = "BLENDER_EEVEE"
    scene.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("Preview")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (1, 0.97, 0.93, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = world
    scene.world = w
    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
    sun.data.energy, sun.data.angle = strength, 0.25
    sun.rotation_euler = (math.radians(42), math.radians(-18), math.radians(-25))
    scene.collection.objects.link(sun)


def main():
    argv = sys.argv[sys.argv.index("--") + 1 :]
    ap = argparse.ArgumentParser()
    ap.add_argument("recipes", nargs="+")
    ap.add_argument("--game", default="default")
    ap.add_argument("--out", required=True)
    ap.add_argument("--px", type=int, default=230, help="pixels per cell")
    ap.add_argument("--grey", action="store_true")
    a = ap.parse_args(argv)
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    scene = bpy.context.scene
    light(scene)
    props = []
    for item in a.recipes:
        name, _, seed = item.partition(":")
        rep = lp.recipe(name, seed=int(seed or 1), game=a.game)
        print("SHEET", json.dumps(rep))
        props.append((name, rep, bpy.data.objects[rep["name"]]))
    cell = 1.12 * max(max(o.dimensions) for _, _, o in props)
    cols, rows = len(VIEWS) + 1, len(props)
    ink = bpy.data.materials.new("Ink")
    ink.use_nodes = True
    ink.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.05, 0.04, 0.04, 1)
    grey = bpy.data.materials.new("Grey")
    grey.use_nodes = True
    grey.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.45, 0.45, 0.45, 1)
    grey.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1
    for r, (name, rep, obj) in enumerate(props):
        mid = Vector([(min(c[k] for c in obj.bound_box) + max(c[k] for c in obj.bound_box)) / 2 for k in range(3)])
        if a.grey:
            obj.data.materials[0] = grey
        for c in range(cols):
            _, yaw, el = VIEWS[c] if c < len(VIEWS) else VIEWS[1]
            s = 1.0 if c < len(VIEWS) else 64 / a.px * cell / max(obj.dimensions)
            o = obj.copy()
            scene.collection.objects.link(o)
            turn = Matrix.Rotation(math.radians(el), 4, "X") @ Matrix.Rotation(math.radians(yaw), 4, "Z")
            o.matrix_world = Matrix.Translation((c * cell, -3 * r * cell, -r * cell)) @ turn @ Matrix.Scale(s, 4) @ Matrix.Translation(-mid)
        t = bpy.data.curves.new("label", "FONT")
        t.body = f"{name}\n{rep['tris']} tris"
        t.size = cell * 0.058
        t.materials.append(ink)
        lab = bpy.data.objects.new("label", t)
        lab.location, lab.rotation_euler = (cell * 4.56, -cell * (2 + 3 * r), -r * cell - cell * 0.44), (math.radians(90), 0, 0)
        scene.collection.objects.link(lab)
        bpy.data.objects.remove(obj, do_unlink=True)
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    cam.data.type, cam.data.ortho_scale, cam.data.clip_end = "ORTHO", cell * max(cols, rows), 1000
    cam.location, cam.rotation_euler = ((cols - 1) / 2 * cell, -100, -(rows - 1) / 2 * cell), (math.radians(90), 0, 0)
    scene.collection.objects.link(cam)
    scene.camera = cam
    scene.render.resolution_x, scene.render.resolution_y = cols * a.px, rows * a.px
    scene.render.filepath = os.path.abspath(a.out)
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
