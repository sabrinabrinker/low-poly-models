"""Portraits of the village friends for the Collection Book, from their finished models.

    scripts/blender_queue.sh --python scripts/villager_portraits.py -- petal maple --sheet
        --all           everybody whose model is exported
        --recipe        build villagers from their recipe instead (before the first export)
        --sheet         also _sheet.png: these side by side on two of the book's colours, large and as
                        small as a phone shows them
        --out folder    default references/villagers/portraits

Writes <Id>.png, 512 px, transparent, with an even white outline round the whole bust. The ids are the
game's (Config/Friends): maple is the bear, maplepanda the red panda.

A picture shows the exported GLB, which is what is uploaded, and warns when the recipe is newer. The
framing is one rule for all, measured on the model itself: h is the height of the head without ears
(what hangs on the bone Head, chin to crown). The bust ends in a soft bow CUT * h below the chin, the
picture is WIDE * h across, and only for ears that need more room it grows until they fit.
"""

import argparse
import importlib.util
import json
import math
import os
import struct
import sys
import traceback
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

GLB = os.path.join(ROOT, "exports", "glb", "cozy_bakery")
# the two approved friends: a walking plush in the colours of a sheet (the game's Config/Friends, look)
WALKERS = {"Petal": ("PlushWalkRabbit_1", "cherry"), "Maple": ("PlushWalkBear_1", "honey")}
IDS = "Clover Mochi Miso Bonbon Sprout Waffles Meringue MaplePanda Pebble Pip Bubbles Pickles Pudding Honey Fable".split()

SIZE, FINE = 512, 2  # pixels of a picture; it is drawn FINE times as large
YAW, TIP = -20, 4  # degrees: turned a little aside, seen from slightly above
CUT, BOW = 0.5, 0.3  # the lower edge of the bust in its middle, and how much higher it ends at the sides
WIDE = 1.72
LINE, AIR = 11, 5  # pixels: the white outline, and the free edge outside it


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def model(name, recipe):
    """The figure's meshes, in the rest pose."""
    source = os.path.join(ROOT, "recipes", f"villager_{name.lower()}.py")
    if recipe and name not in WALKERS:
        from lowpoly import villager as V

        return [load(source, "recipe").build(V).obj]
    glb, dye = WALKERS.get(name, (f"Villager{name}", None))
    path = os.path.join(GLB, glb + ".glb")
    if name not in WALKERS and os.path.exists(source) and os.path.getmtime(source) > os.path.getmtime(path):
        print("WARNING", name, "the recipe is newer than the export: this picture shows the export")
    bpy.ops.import_scene.gltf(filepath=path)
    everything = list(bpy.context.scene.objects)
    for arm in [o for o in everything if o.type == "ARMATURE"]:
        arm.animation_data_clear()
        for b in arm.pose.bones:
            b.matrix_basis = Matrix()
    meshes = [o for o in everything if o.type == "MESH" and any(m.type == "ARMATURE" for m in o.modifiers)]
    for o in everything:
        if o.type != "LIGHT":
            o.hide_render = o not in meshes
    sheet = bpy.data.images.load(os.path.join(ROOT, "games", "cozy_bakery", "plush", dye + ".png")) if dye else None
    for m in {s.material for o in meshes for s in o.material_slots}:
        for n in m.node_tree.nodes:
            if n.type == "BSDF_PRINCIPLED":
                n.inputs["Roughness"].default_value, n.inputs["Specular IOR Level"].default_value = 1.0, 0.0
        if sheet:  # the walkers' own files carry no picture: the game gives them their colours too
            n = m.node_tree.nodes.new("ShaderNodeTexImage")
            n.image = sheet
            skin = next(k for k in m.node_tree.nodes if k.type == "BSDF_PRINCIPLED")
            m.node_tree.links.new(n.outputs["Color"], skin.inputs["Base Color"])
    return meshes


def points(meshes):
    """Where every corner is, and the bone it hangs on most."""
    at, bone = [], []
    graph = bpy.context.evaluated_depsgraph_get()
    for o in meshes:
        ev = o.evaluated_get(graph)
        mesh, names = ev.to_mesh(), [g.name for g in o.vertex_groups]
        for v in mesh.vertices:
            at.append(ev.matrix_world @ v.co)
            bone.append(names[max(v.groups, key=lambda g: g.weight).group].split(".")[0] if v.groups else "")
        ev.to_mesh_clear()
    return np.array(at), np.array(bone)


def pixels(path):
    img = bpy.data.images.load(path)
    w, h = img.size
    a = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1]
    bpy.data.images.remove(img)
    return a


def render(name, meshes):
    """The bust at FINE times the size, and what was measured."""
    sc = bpy.context.scene
    tops = set()
    for o in meshes:
        while o.parent:
            o = o.parent
        tops.add(o)
    for o in tops:
        o.matrix_world = Matrix.Rotation(math.radians(YAW), 4, "Z") @ o.matrix_world
    bpy.context.view_layer.update()
    P, bone = points(meshes)
    skull = P[bone == "Head"]
    chin, crown = np.percentile(skull[:, 2], (1, 98))  # a tuft or a hat is not the head's height
    h = crown - chin
    tip = math.radians(TIP)
    up = Vector((0, math.sin(tip), math.cos(tip)))
    x, y = P[:, 0], P @ np.array(up)
    head = (bone == "Head") | (bone == "Ear")
    left, right = x[head].min(), x[head].max()
    top, bottom = y[head].max(), y[bone == "Head"].min() - CUT * h
    edge = 2 * (LINE + AIR + 1) / SIZE
    side = max(WIDE * h, max(right - left, top - bottom) / (1 - edge))
    middle, centre = (left + right) / 2, bottom - side * edge / 2 + side / 2
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    cam.data.type, cam.data.ortho_scale, cam.data.clip_end = "ORTHO", side, 500
    away = Vector((0, -math.cos(tip), math.sin(tip)))
    cam.location = Vector((middle, 0, 0)) + up * centre + away * 60
    cam.rotation_euler = (-away).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(cam)
    sc.camera = cam
    sc.render.film_transparent = True
    sc.render.resolution_x = sc.render.resolution_y = SIZE * FINE
    sc.render.image_settings.file_format, sc.render.image_settings.color_mode = "PNG", "RGBA"
    raw = os.path.join(bpy.app.tempdir, f"{name}.png")
    sc.render.filepath = raw
    bpy.ops.render.render(write_still=True)
    a = pixels(raw)
    # the bow, instead of a hard cut, and arms that end where the outline still has room
    n = SIZE * FINE
    u = (np.arange(n) + 0.5) / n * 2 - 1
    v = (np.arange(n)[::-1] + 0.5) / n * side + centre - side / 2
    seen = np.abs(u[a[np.abs(v - bottom - BOW * h / 2).argmin(), :, 3] > 0.5])
    bow = bottom + BOW * h * (np.abs(u) / (seen.max() if len(seen) else 1)) ** 5
    a[..., 3] *= np.clip((v[:, None] - bow[None, :]) / (side / n) + 0.5, 0, 1)
    a[..., 3] *= np.clip((1 - edge - np.abs(u)) * n / 2 + 0.5, 0, 1)[None, :]
    return a, {"id": name, "head": round(float(h), 2), "side_in_heads": round(float(side / h), 2)}


def outline(a, r):
    """White under the bust, r pixels further than its alpha on every side."""
    alpha = a[..., 3]
    n, (h, w), grown = int(math.ceil(r)) + 1, alpha.shape, alpha.copy()
    for dy in range(-n, n + 1):
        for dx in range(-n, n + 1):
            k = min(1.0, r + 0.5 - math.hypot(dx, dy))  # soft at the rim
            if k > 0:
                to = grown[max(dy, 0) : h + min(dy, 0), max(dx, 0) : w + min(dx, 0)]
                np.maximum(to, k * alpha[max(-dy, 0) : h + min(-dy, 0), max(-dx, 0) : w + min(-dx, 0)], out=to)
    rgb = (a[..., :3] * alpha[..., None] + (grown - alpha)[..., None]) / np.maximum(grown, 1e-6)[..., None]
    rgb[grown < 1e-4] = 1.0  # white where nothing is: no dark seam when the picture is scaled
    return np.dstack([rgb, grown])


def smaller(a, k):
    h, w = a.shape[0] // k, a.shape[1] // k
    cover = a[: h * k, : w * k, 3:].reshape(h, k, w, k, 1)
    alpha = cover.mean((1, 3))
    rgb = (a[: h * k, : w * k, :3].reshape(h, k, w, k, 3) * cover).sum((1, 3)) / np.maximum(cover.sum((1, 3)), 1e-6)
    rgb[alpha[..., 0] < 1e-4] = 1.0
    return np.dstack([rgb, alpha])


def png(path, a):
    a = (np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)
    h, w, d = a.shape

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    raw = b"".join(b"\x00" + a[y].tobytes() for y in range(h))
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, {3: 2, 4: 6}[d], 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def sheet(path, made):
    rows = []
    for colour in ("#F6E2C6", "#91B79B"):
        row = []
        for a in made:
            for k, wide in ((2, 272), (8, 88)):
                s = smaller(a, k)
                box = np.ones((272, wide, 3)) * [int(colour[i : i + 2], 16) / 255 for i in (1, 3, 5)]
                y, x = (272 - s.shape[0]) // 2, (wide - s.shape[1]) // 2
                part = box[y : y + s.shape[0], x : x + s.shape[1]]
                part[:] = part * (1 - s[..., 3:]) + s[..., :3] * s[..., 3:]
                row.append(box)
        rows.append(np.concatenate(row, 1))
    png(path, np.concatenate(rows, 0))
    print("PICTURE", path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ids", nargs="*")
    for f in ("all", "recipe", "sheet"):
        ap.add_argument(f"--{f}", action="store_true")
    ap.add_argument("--out", default=os.path.join(ROOT, "references", "villagers", "portraits"))
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    known = {i.lower(): i for i in [*WALKERS, *IDS]}
    ids = [known[i.lower()] for i in a.ids]
    if a.all:
        ids = [i for i in known.values() if i in WALKERS or os.path.exists(os.path.join(GLB, f"Villager{i}.glb"))]
        print("NOT EXPORTED YET", *[i for i in known.values() if i not in ids])
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    sc = bpy.context.scene
    load(os.path.join(ROOT, "scripts", "contact_sheet.py"), "contact_sheet").light(sc, strength=1.0, world=0.84)
    sun = sc.objects["Sun"]
    sun.rotation_euler = (math.radians(50), 0, math.radians(-14))  # from the front: no side of a face in shade
    sc.eevee.taa_render_samples = 32
    made, bad = [], False
    for name in ids:
        for o in list(bpy.data.objects):
            if o != sun:
                bpy.data.objects.remove(o, do_unlink=True)
        big, note = render(name, model(name, a.recipe))
        done = smaller(outline(big, LINE * FINE), FINE)
        rim = max(done[0, :, 3].max(), done[-1, :, 3].max(), done[:, 0, 3].max(), done[:, -1, 3].max())
        note["cut_by_the_edge"] = bool(rim > 0.02)
        bad |= note["cut_by_the_edge"]
        path = os.path.join(out, f"{name}.png")
        png(path, done)
        made.append(done)
        print("PORTRAIT", json.dumps({**note, "file": path}))
    if a.sheet and made:
        sheet(os.path.join(out, "_sheet.png"), made)
    if bad:
        sys.exit(1)


try:
    main()
except Exception:
    traceback.print_exc()
    sys.exit(1)
