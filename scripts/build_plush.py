"""Build a walking plush, give it the shared biped skeleton and its Walk and
Idle clips, test them, and export.

    blender -b --python scripts/build_plush.py -- plush_walk_bear --game cozy_bakery --export
        --sheet out.png    contact sheet of the walk, front and side
        --stroll folder    frames of the toy crossing a marked floor, seen from the
                           side by a camera that doesn't move (scripts/gif.swift
                           joins them); a peg stands where each near foot landed
        --around folder    frames of one clip (--clip Walk) on the spot, from the
                           front, three-quarter, side and back at once
        --poses out.png    rest, the walk and joint extremes, each from the front,
                           three-quarter and side, to look for gaps and pinched cloth
        --plain out.glb    only the neutral mesh, no bones, for Studio's Avatar Setup
        --verify           instead of building: import the exported GLB and FBX
                           files next to the saved .blend and compare them

Prints PLUSH <json> per check. Exits 1 if a check fails. --export writes the
bound toy to exports/glb/<game>/, clips to exports/anim/<game>/ and an editable
.blend to models/<game>/.
"""

import argparse
import importlib.util
import json
import math
import os
import sys
import traceback

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
from mathutils.kdtree import KDTree  # noqa: E402

import lowpoly as lp  # noqa: E402
from lowpoly import exporter, rig  # noqa: E402


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def freeze(obj, at, yaw, scene):
    """A still copy of the posed toy."""
    ev = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    o = bpy.data.objects.new("still", bpy.data.meshes.new_from_object(ev))
    scene.collection.objects.link(o)
    o.matrix_world = Matrix.Translation(at) @ Matrix.Rotation(math.radians(yaw), 4, "Z")
    return o


def label(scene, text, at, size):
    t = bpy.data.curves.new("label", "FONT")
    t.body, t.size, t.align_x = text, size, "CENTER"
    ink = bpy.data.materials.get("Ink") or bpy.data.materials.new("Ink")
    ink.use_nodes = True
    ink.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.05, 0.04, 0.04, 1)
    t.materials.append(ink)
    o = bpy.data.objects.new("label", t)
    o.location, o.rotation_euler = at, (math.radians(90), 0, 0)
    scene.collection.objects.link(o)
    return o


def shoot(scene, path, stills, cell, cols, rows, px, high):
    for o in list(bpy.data.objects):
        if o.name.startswith(("Cam", "floor")):
            bpy.data.objects.remove(o, do_unlink=True)
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    cam.data.type, cam.data.ortho_scale, cam.data.clip_end = "ORTHO", cell * (cols + 0.3), 1000
    # each toy stands a little above the bottom of its cell
    cam.location = ((cols - 1) / 2 * cell, -100, -(rows - 1) / 2 * cell * high + cell * high * 0.45)
    cam.rotation_euler = (math.radians(90), 0, 0)
    scene.collection.objects.link(cam)
    scene.camera = cam
    scene.render.resolution_x, scene.render.resolution_y = cols * px, int(rows * px * high)
    scene.render.filepath = os.path.abspath(path)
    bpy.ops.render.render(write_still=True)
    for o in stills:
        bpy.data.objects.remove(o, do_unlink=True)


def verify(name, game):
    """Compare every exported file with the .blend it came from: bones, rest
    positions, weights, size, clip length and where each vertex goes."""
    bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, "models", game, f"{name}.blend"))
    scene, src, arm = bpy.context.scene, bpy.data.objects[name], bpy.data.objects[f"{name}_Rig"]
    groups = [g.name for g in src.vertex_groups]
    held = [{groups[g.group]: g.weight for g in v.groups if g.weight > 1e-4} for v in src.data.vertices]
    tree = KDTree(len(src.data.vertices))
    for v in src.data.vertices:
        tree.insert(v.co, v.index)
    tree.balance()

    def posed(obj):
        ev = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
        m = ev.to_mesh()
        out = [obj.matrix_world @ v.co for v in m.vertices]
        ev.to_mesh_clear()
        return out

    good = True
    saved = [a.name[len(name) + 1:] for a in bpy.data.actions if a.name.startswith(name + "_")]
    folder = os.path.join(ROOT, "exports", "anim", game)
    sent = {f[len(name) + 1:-4] for f in os.listdir(folder) if f.startswith(name + "_") and f.endswith((".glb", ".fbx"))}
    if not saved or sent != set(saved):  # a clip with no file, or a file left over from a clip that is gone
        good = False
        print("PLUSH " + json.dumps({"check": "clips", "ok": False, "in_blend": sorted(saved), "exported": sorted(sent)}))
    for clip in (None, *saved):
        for kind in ("glb", "fbx"):
            path = os.path.join(ROOT, "exports", "anim" if clip else kind.replace("fbx", "glb"), game, f"{name}{'_' + clip if clip else ''}.{kind}")
            before = set(bpy.data.objects)
            if kind == "glb":
                bpy.ops.import_scene.gltf(filepath=path)
            else:
                bpy.ops.import_scene.fbx(filepath=path)
            new = [o for o in bpy.data.objects if o not in before]
            rig2 = next(o for o in new if o.type == "ARMATURE")
            mesh2 = next(o for o in new if o.type == "MESH" and o.find_armature() == rig2)
            act = rig2.animation_data.action if rig2.animation_data else None
            if any(b.use_connect for b in rig2.data.bones):  # Blender's FBX importer glues a lone child to its parent, which hides its movement
                bpy.context.view_layer.objects.active = rig2
                bpy.ops.object.mode_set(mode="EDIT")
                for b in rig2.data.edit_bones:
                    b.use_connect = False
                bpy.ops.object.mode_set(mode="OBJECT")
            row = {"file": os.path.relpath(path, ROOT), "same_bones": {b.name: b.parent and b.parent.name for b in rig2.data.bones} == {b.name: b.parent and b.parent.name for b in arm.data.bones}}
            rig2.data.pose_position = arm.data.pose_position = "REST"
            bpy.context.view_layer.update()
            row["bone_offset"] = max(((rig2.matrix_world @ b.head_local) - (arm.matrix_world @ arm.data.bones[b.name].head_local)).length for b in rig2.data.bones if b.name in arm.data.bones)
            rest, names2, twin, off, dw = posed(mesh2), [g.name for g in mesh2.vertex_groups], [], 0.0, 0.0
            for v, co in zip(mesh2.data.vertices, rest):
                w = {names2[g.group]: g.weight for g in v.groups if g.weight > 1e-4}
                best = None
                for _, i, d in tree.find_n(co, 6):  # pieces can share a point, so match the weights too
                    e = max([abs(w.get(k, 0) - held[i].get(k, 0)) for k in {*w, *held[i]}] or [1])
                    if best is None or (d > 1e-3, e, d) < best[0]:
                        best = ((d > 1e-3, e, d), i)
                twin.append(best[1])
                off, dw = max(off, best[0][2]), max(dw, best[0][1])
            size = [max(c[a] for c in rest) - min(c[a] for c in rest) for a in range(3)]
            row.update(vertex_offset=off, weight_error=dw, size=[round(x, 3) for x in size], size_error=max(abs(x - y) for x, y in zip(size, src.dimensions)), tris=sum(len(q.vertices) - 2 for q in mesh2.data.polygons))
            rig2.data.pose_position = arm.data.pose_position = "POSE"
            if clip:
                own = bpy.data.actions[f"{name}_{clip}"]
                arm.animation_data.action = own
                n = int(own.frame_end - own.frame_start)
                start = act.frame_range[0]
                row["frames"], row["frames_match"] = act.frame_range[1] - start, abs(act.frame_range[1] - start - n) < 0.01
                worst = 0.0
                for k in (0, n // 5, n // 2, (3 * n) // 4, n):
                    scene.frame_set(int(own.frame_start) + k)
                    want = posed(src)
                    scene.frame_set(int(start) + k, subframe=start % 1)
                    worst = max(worst, max((p - want[i]).length for p, i in zip(posed(mesh2), twin)))
                row["posed_offset"] = worst
            row["ok"] = row["same_bones"] and row.get("frames_match", True) and max(row["bone_offset"], off, row["size_error"], row.get("posed_offset", 0)) < 2e-3 and dw < 0.01
            good = good and row["ok"]
            print("PLUSH " + json.dumps({k: round(v, 6) if isinstance(v, float) else v for k, v in row.items()}))
            for o in new:
                bpy.data.objects.remove(o, do_unlink=True)
    sys.exit(0 if good else 1)


def matte(name, color):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (*color, 1), 1
    return m


def slab(scene, lo, hi, mat):
    v = [(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
    me = bpy.data.meshes.new("slab")
    me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    me.materials.append(mat)
    o = bpy.data.objects.new("slab", me)
    scene.collection.objects.link(o)
    return o


def stroll(scene, obj, arm, walk, height, folder, loops):
    """The Walk, moved over the floor at its own speed. The pegs and the joints
    between the boards stay put, so any slide of a planted foot shows."""
    os.makedirs(folder, exist_ok=True)
    arm.animation_data.action = bpy.data.actions[walk["action"]]
    n, step = walk["frames"], walk["speed"] / rig.FPS
    far = step * n * loops
    boards = [matte("Board1", (0.60, 0.43, 0.28)), matte("Board2", (0.53, 0.37, 0.235))]
    for i in range(-8, 20):  # half a stud each; the toy walks towards -Y
        slab(scene, (-2.2, 2.0 - 0.5 * (i + 1), -0.4), (3, 2.0 - 0.5 * i, 0), boards[i % 2])
    J, s = rig.joints(arm.get("lp_joints") and {k: tuple(v) for k, v in arm["lp_joints"].items()}), rig.GAITS[arm["lp_recipe"]]
    peg = matte("Peg", (0.72, 0.16, 0.2))
    lands = [(k + 0.5) * n + 0.06 * n for k in range(loops)]  # the right foot is the near one
    pegs = []
    for f in lands:
        y = (J["Foot.R"].y - s["stride"] / 2 + s["stride"] * 0.06 / s["stance"]) * height - step * f
        o = slab(scene, (-0.62 * height / 2.6, y - 0.018, 0), (-0.58 * height / 2.6, y + 0.018, 0.12), peg)
        pegs.append((f, o))
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    cam.data.type, cam.data.ortho_scale, cam.data.clip_end = "ORTHO", max(far + max(0.95 * height, 1.15 * obj.dimensions.y), 1.72 * obj.dimensions.z), 200
    cam.location = (-40, -far / 2 - 0.04 * height, 5.5)
    cam.rotation_euler = (Vector((0, cam.location.y, 0.47 * obj.dimensions.z)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam
    scene.eevee.taa_render_samples = 8
    scene.render.resolution_x, scene.render.resolution_y = 800, 500
    for f in range(n * loops):
        scene.frame_set(1 + f % n)
        arm.location.y = -step * f
        for at, o in pegs:
            o.hide_render = f < at
        scene.render.filepath = os.path.join(folder, f"{f:04d}.png")
        bpy.ops.render.render(write_still=True)
    arm.location.y = 0


def turntable(scene, obj, arm, info, height, folder):
    """One clip on the spot from the front, three-quarter, side and back at
    once, as numbered frames."""
    os.makedirs(folder, exist_ok=True)
    arm.animation_data.action = bpy.data.actions[info["action"]]
    cell = 1.0 * height
    obj.hide_render = arm.hide_render = True
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    cam.data.type, cam.data.ortho_scale, cam.data.clip_end = "ORTHO", 4.05 * cell, 500
    cam.location, cam.rotation_euler = (1.5 * cell, -60, 0.5 * obj.dimensions.z), (math.radians(90), 0, 0)
    scene.collection.objects.link(cam)
    scene.camera, scene.eevee.taa_render_samples = cam, 8
    scene.render.resolution_x, scene.render.resolution_y = 1200, round(1200 * 1.085 * obj.dimensions.z / (4.05 * cell))
    for f in range(info["frames"]):
        scene.frame_set(1 + f)
        stills = [freeze(obj, Vector((k * cell, 0, 0)), yaw, scene) for k, yaw in enumerate((0, -35, -90, 180))]
        scene.render.filepath = os.path.join(folder, f"{f:04d}.png")
        bpy.ops.render.render(write_still=True)
        for o in stills:
            bpy.data.meshes.remove(o.data)


def plain(obj, path):
    """Save the unrigged mesh, named after the file, without vertex weights."""
    obj.vertex_groups.clear()
    obj.name = obj.data.name = os.path.splitext(os.path.basename(path))[0]
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=os.path.abspath(path), export_format="GLB", use_selection=True, export_yup=True,
                              export_image_format="NONE", export_animations=False, export_skins=False)


def main():
    argv = sys.argv[sys.argv.index("--") + 1 :]
    ap = argparse.ArgumentParser()
    ap.add_argument("recipe")
    ap.add_argument("--game", default="cozy_bakery")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--export", action="store_true")
    ap.add_argument("--sheet")
    ap.add_argument("--poses")
    ap.add_argument("--stroll")
    ap.add_argument("--loops", type=int, default=4)
    ap.add_argument("--around")
    ap.add_argument("--clip", default="Walk")
    ap.add_argument("--plain")
    ap.add_argument("--verify", action="store_true")
    a = ap.parse_args(argv)
    if a.verify:
        verify(f"{''.join(w.title() for w in a.recipe.split('_'))}_{a.seed}", a.game)
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    scene = bpy.context.scene
    scene.render.fps = rig.FPS
    mod = load(os.path.join(ROOT, "recipes", f"{a.recipe}.py"), "recipe")
    report = lp.recipe(a.recipe, seed=a.seed, game=a.game)
    obj = bpy.data.objects[report["name"]]
    if a.plain:
        if report["ok"]:
            plain(obj, a.plain)
        print("PLUSH " + json.dumps({"check": "mesh", **report, "plain": a.plain}))
        sys.exit(0 if report["ok"] else 1)
    height = mod.build.__defaults__[0]
    if a.export and report["ok"]:
        exporter.export(obj)  # still GLB plus the sidecar; the bound GLB then replaces it
    arm = rig.armature(obj, height, mod.JOINTS)
    clips = rig.animate(arm, a.recipe)
    checks = [{"check": "mesh", **report}, {"check": "ratios", "ok": True, **rig.proportions(obj, height)}, {"check": "rig", **rig.check_rig(obj, arm)}, {"check": "skin", **rig.check_skin(obj, arm)}] + [
        {"check": "clip", **rig.check_clip(obj, arm, c)} for c in clips]
    for c in checks:
        print("PLUSH " + json.dumps(c))

    if (a.stroll or a.around) and (a.sheet or a.poses or (a.stroll and a.around)):
        sys.exit("--stroll and --around set up their own scene: run each on its own")
    if a.stroll:
        load(os.path.join(ROOT, "scripts", "contact_sheet.py"), "sheet").light(scene)
        arm["lp_recipe"] = a.recipe
        stroll(scene, obj, arm, clips[0], height, os.path.abspath(a.stroll), a.loops)
    if a.around:
        load(os.path.join(ROOT, "scripts", "contact_sheet.py"), "sheet").light(scene)
        turntable(scene, obj, arm, next(c for c in clips if c["name"] == a.clip), height, os.path.abspath(a.around))
    if a.sheet or a.poses:
        load(os.path.join(ROOT, "scripts", "contact_sheet.py"), "sheet").light(scene)
        cell = 0.92 * height
        high = 1.14 * obj.dimensions.z / cell
        obj.hide_render = arm.hide_render = True
    if a.sheet:
        arm.animation_data.action = bpy.data.actions[clips[0]["action"]]
        n, stills = clips[0]["frames"], []
        for k in range(8):
            scene.frame_set(1 + round(k * n / 8))
            for r, yaw in enumerate((0, -90)):
                stills.append(freeze(obj, Vector((k * cell, 0, -r * cell * high)), yaw, scene))
            stills.append(label(scene, f"frame {scene.frame_current} of {n + 1}", (k * cell, -3 * cell, -0.045 * cell * high), cell * 0.055))
        shoot(scene, a.sheet, stills, cell, 8, 2, 230, high)
    if a.poses:  # rest, three moments of the walk, then joints turned further than any clip does
        act, n = bpy.data.actions[clips[0]["action"]], clips[0]["frames"]
        turns = [("at rest", {}), ("landing", 0.0), ("pushing off", 0.6), ("foot lifted", 0.78)]
        turns += [(c["name"].lower(), (c, 0.5)) for c in clips if c["name"] in rig.GESTURES] + list(rig.EXTREMES.items())
        stills = []
        for k, (name, t) in enumerate(turns):
            arm.animation_data.action = None if isinstance(t, dict) else bpy.data.actions[t[0]["action"]] if isinstance(t, tuple) else act
            if isinstance(t, dict):
                rig.pose(arm, t)
            else:
                scene.frame_set(1 + round(t[1] * t[0]["frames"] if isinstance(t, tuple) else t * n))
            bpy.context.view_layer.update()
            stills.append(label(scene, name, (k * cell * 1.05, -3 * cell, -0.045 * cell * high), cell * 0.055))
            for r, yaw in enumerate((0, -35, -90)):
                stills.append(freeze(obj, Vector((k * cell * 1.05, 0, -r * cell * high)), yaw, scene))
        shoot(scene, a.poses, stills, cell * 1.05, len(turns), 3, 250, high / 1.05)
        for pb in arm.pose.bones:
            pb.matrix_basis = Matrix()
    if a.export:
        obj.hide_render = arm.hide_render = False
        files = rig.export(obj, arm, clips)
        folder = os.path.join(ROOT, "models", a.game)
        os.makedirs(folder, exist_ok=True)
        arm.animation_data.action = bpy.data.actions[clips[0]["action"]]
        path = os.path.join(folder, f"{obj.name}.blend")
        bpy.context.preferences.filepaths.save_version = 0  # no .blend1 beside it
        bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
        print("PLUSH " + json.dumps({"files": [os.path.relpath(f, ROOT) for f in files + [path]]}))
    sys.exit(0 if all(c["ok"] for c in checks) else 1)


try:
    main()
except Exception:  # Blender alone would report a crashed script as success
    traceback.print_exc()
    sys.exit(1)
