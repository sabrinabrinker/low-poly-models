"""Furniture with guests on it: do the seats fit the customers of Build a Plushie Factory?

    scripts/blender_queue.sh --python scripts/furniture_guests.py -- --out references/furniture-seats

Poses the approved walkers as src/client/Controllers/CustomerController.luau does (legs straight
out, arms round what they carry), at the size and height the game uses, and writes
OUT-guests1..5.jpg (scenes), OUT-manners.jpg, OUT-closeups.jpg (the new pieces);
prints for each guest how far it reaches from the middle of its piece, to compare with the piece's
own size. The numbers above main() are copies of the game's: keep them the same.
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

import lowpoly as lp  # noqa: E402
from furniture import sheet  # noqa: E402

GLB = os.path.join(ROOT, "exports", "glb", "cozy_bakery")
SCALE, HIP = 1.4, 0.78  # Config/Plushies.customer, Config/Lounge.hip
AXES = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))  # the bones' directions (left, up, front) in Blender's


def turn(rx, ry):
    return AXES @ (Matrix.Rotation(math.radians(rx), 3, "X") @ Matrix.Rotation(math.radians(ry), 3, "Y")) @ AXES.transposed()


SIT = {"Thigh.L": turn(-86, 12), "Thigh.R": turn(-86, -12)}
HOLD = {"UpperArm.L": turn(-25, -62), "UpperArm.R": turn(-25, 62), "Forearm.L": turn(0, -25), "Forearm.R": turn(0, 25)}
SHEETS = {"Bear": "PlushWalkBear_1", "Rabbit": "PlushWalkRabbit_1", "Fox": "PlushWalkFox_1"}


def guest(animal, seat, at, quarter, holds=True):
    """seat: x, height, z, look of Config/Furniture; at, quarter: the piece's place (x, z) and turns."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(GLB, f"PlushWalk{animal}_1.glb"))
    new = set(bpy.data.objects) - before
    rig = next(o for o in new if o.type == "ARMATURE")
    rig.animation_data_clear()
    for b in rig.pose.bones:
        b.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
    for name, r in {**SIT, **(HOLD if holds else {})}.items():
        b = rig.pose.bones[name]
        world = (rig.matrix_world.to_3x3().normalized())
        local = world.transposed() @ r @ world
        m = b.matrix.copy()
        b.matrix = Matrix.Translation(m.translation) @ local.to_4x4() @ Matrix.Translation(-m.translation) @ m
        bpy.context.view_layer.update()
    a = math.radians(90 * quarter)
    x, z = seat[0] * math.cos(a) + seat[2] * math.sin(a), seat[2] * math.cos(a) - seat[0] * math.sin(a)
    # Roblox (x, z) is Blender (-x, z); a turn there is a turn here
    place = Matrix.Translation((-(at[0] + x), at[1] + z, seat[1] - HIP)) @ Matrix.Rotation(math.radians(90 * quarter + seat[3]), 4, "Z") @ Matrix.Scale(SCALE, 4)
    top = [o for o in new if o.parent is None or o.parent not in new]
    for o in top:
        o.matrix_world = place @ o.matrix_world
    bpy.context.view_layer.update()
    mesh = [o for o in new if o.type == "MESH" and o.name.startswith("PlushWalk")]  # not the ball the importer adds for bones
    for o in new:
        o.hide_render = o.type == "MESH" and o not in mesh
    mat = bpy.data.materials.get(animal) or bpy.data.materials.new(animal)
    mat.use_nodes = True
    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = {"Bear": (0.36, 0.17, 0.07, 1), "Rabbit": (0.55, 0.47, 0.42, 1), "Fox": (0.62, 0.22, 0.07, 1)}[animal]
    mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1
    pts = []
    for o in mesh:
        o.data.materials.clear()
        o.data.materials.append(mat)
        ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
        me = ev.to_mesh()
        pts += [ev.matrix_world @ v.co for v in me.vertices]
        ev.to_mesh_clear()
    return pts


def toy(name, scale, seat, at, quarter, lift, near, spin, table=None):
    """The plushie a guest holds (Config/Plushies: toy times carried), or on the table: Rules/Cuddle."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(GLB, f"{name}.glb"))
    new = set(bpy.data.objects) - before
    a = 90 * quarter
    if table:  # where, and the guest it looks at
        frame = Matrix.Translation((-table[0], table[2], table[1])) @ Matrix.Rotation(math.radians(a + seat[3] + 180), 4, "Z")
    else:
        r = math.radians(a)
        x, z = seat[0] * math.cos(r) + seat[2] * math.sin(r), seat[2] * math.cos(r) - seat[0] * math.sin(r)
        guest_at = Matrix.Translation((-(at[0] + x), at[1] + z, seat[1] - HIP)) @ Matrix.Rotation(math.radians(a + seat[3]), 4, "Z")
        frame = guest_at @ Matrix.Translation((0, -0.8 + near, 0.85 + 0.42 + lift)) @ Matrix.Rotation(math.radians(spin), 4, "Z")
    for o in [o for o in new if o.parent is None or o.parent not in new]:
        o.matrix_world = frame @ Matrix.Scale(scale, 4) @ o.matrix_world
    mat = bpy.data.materials.get("Toy") or bpy.data.materials.new("Toy")
    mat.use_nodes = True
    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.75, 0.55, 0.60, 1)
    for o in new:
        if o.type == "MESH":
            o.hide_render = o.name.startswith("Ico")
            o.data.materials.clear()
            o.data.materials.append(mat)


def piece(obj, at, quarter):
    o = obj.copy()
    o.hide_render = False
    bpy.context.scene.collection.objects.link(o)
    o.matrix_world = Matrix.Translation((-at[0], at[1], 0)) @ Matrix.Rotation(math.radians(90 * quarter), 4, "Z") @ obj.matrix_world
    return o


def shoot(out, target, dist, yaw, el, px):
    scene = bpy.context.scene
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    cam.data.lens = 50
    d = Vector((math.sin(math.radians(yaw)) * math.cos(math.radians(el)), -math.cos(math.radians(yaw)) * math.cos(math.radians(el)), math.sin(math.radians(el))))
    cam.location = Vector(target) + d * dist
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam
    R = scene.render
    R.resolution_x, R.resolution_y = px
    R.image_settings.file_format, R.image_settings.quality = "JPEG", 90
    R.filepath = os.path.abspath(out)
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="references/furniture-seats")
    ap.add_argument("--seats", default="{}")
    ap.add_argument("--tail", type=float, nargs=2, default=(95, 0), help="degrees up and to the side")
    ap.add_argument("--inspect", type=float, nargs=3, default=(0.3, -0.6, 215), help="lift, near and turn of a plushie that is held up")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
    SIT["Tail"] = turn(*a.tail)
    seats = {"DiningChair": [[0, 1.7, -0.23, 0]], "Armchair": [[0, 1.7, -0.42, 0]],
             "Couch": [[-1.17, 1.7, -0.42, 0], [1.17, 1.7, -0.42, 0]], "Bench": [[-1.17, 1.7, 0, 0], [1.17, 1.7, 0, 0]]}
    seats.update(json.loads(a.seats))
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    scene = bpy.context.scene
    light(scene)
    made = {}
    for name, item in (("furn_couch", "Couch"), ("furn_bench", "Bench"), ("furn_dining_chair", "DiningChair"), ("furn_square_table", "SquareTable"), ("furn_armchair", "Armchair")):
        rep = lp.recipe(name, seed=1, game="cozy_bakery")
        made[item] = bpy.data.objects[rep["name"]]
        made[item].hide_render = True
    # close-ups of the new pieces
    assets = [(n, made[n], None) for n in ("Couch", "Bench")]
    cells = [(i, c, i, yaw, el, None) for i in range(2) for c, (yaw, el) in enumerate(((30, 18), (0, 30), (205, 18)))]
    sheet(scene, assets, cells, 3, 2, 460, a.out + "-closeups.jpg", ratio=0.8)

    floor = bpy.data.objects.new("Floor", bpy.data.meshes.new("Floor"))
    floor.data.from_pydata([(-40, -40, 0), (40, -40, 0), (40, 40, 0), (-40, 40, 0)], [], [(0, 1, 2, 3)])
    fm = bpy.data.materials.new("Floor")
    fm.use_nodes = True
    fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.55, 0.42, 0.28, 1)
    floor.data.materials.append(fm)
    scene.collection.objects.link(floor)
    # (piece, place, turns, guests)
    scenes = [
        [("Couch", (0, 0), 0, ["Bear", "Rabbit"])],
        [("Bench", (0, 0), 0, ["Fox", "Bear"])],
        [("SquareTable", (0, 0), 0, []), ("DiningChair", (0, 3.25), 0, ["Bear"]), ("DiningChair", (-3.25, 0), 3, ["Rabbit"]), ("Bench", (0, -3), 2, ["Fox", "Bear"])],
        [("Armchair", (0, 0), 0, ["Fox"]), ("DiningChair", (4.5, 0), 0, ["Fox"])],
    ]
    shots = [((0, 0, 1.6), 13, 28, 16), ((0, 0, 1.6), 13, 152, 22), ((0, 0, 1.6), 19, 40, 30), ((-2, 0, 1.6), 15, 28, 16)]
    shots.append(((-2, 0, 1.6), 15, 150, 20))
    scenes.append(scenes[3])
    for n, (what, shot) in enumerate(zip(scenes, shots)):
        old = set(bpy.data.objects)
        everyone = []
        for item, at, quarter, who in what:
            piece(made[item], at, quarter)
            for animal, seat in zip(who, seats.get(item, [])):
                pts = guest(animal, seat, at, quarter)
                box = [(round(min(p[i] for p in pts), 2), round(max(p[i] for p in pts), 2)) for i in range(3)]
                everyone.append((animal, item, box))
                rot = Matrix.Rotation(math.radians(-(90 * quarter + seat[3])), 3, "Z")
                own = [rot @ (p - Vector((-at[0], at[1], 0))) for p in pts]
                print("GUEST " + json.dumps({"scene": n, "animal": animal, "item": item, "reach_front": round(-min(p.y for p in own), 2), "back": round(max(p.y for p in own), 2),
                                             "side": [round(min(p.x for p in own), 2), round(max(p.x for p in own), 2)], "low": round(min(p.z for p in own), 2), "high": round(max(p.z for p in own), 2),
                                             "legs": [round(f(p.z for p in own if p.y < -1.0) if any(p.y < -1.0 for p in own) else 0, 2) for f in (min, max)]}))
        shoot(f"{a.out}-guests{n + 1}.jpg", *shot, (560, 440))
        for o in set(bpy.data.objects) - old:
            bpy.data.objects.remove(o, do_unlink=True)

    # what guests do with their plushies: hug, hold up and inspect, stand on the table
    old = set(bpy.data.objects)
    bear, chair = ("PlushWalkBear_1", 0.5 * 0.84), seats["DiningChair"][0]
    for n, (animal, pose) in enumerate((("Bear", (0, -0.12, 0)), ("Rabbit", tuple(a.inspect)), ("Fox", tuple(a.inspect[:2]) + (140,)))):
        at = (4.2 - 3.6 * n, 0)
        piece(made["DiningChair"], at, 0)
        guest(animal, chair, at, 0)
        toy(*bear, chair, at, 0, *pose)
    piece(made["SquareTable"], (-7.5, -3.25), 0)
    piece(made["DiningChair"], (-7.5, 0), 0)
    guest("Bear", chair, (-7.5, 0), 0, holds=False)
    toy(*bear, chair, (-7.5, 0), 0, 0, 0, 0, table=(-7.5, 2.7, -0.23 - 1.6))
    shoot(a.out + "-manners.jpg", (1.4, 0, 2.2), 24, 32, 14, (1100, 460))
    for o in set(bpy.data.objects) - old:
        bpy.data.objects.remove(o, do_unlink=True)


if __name__ == "__main__":
    main()
