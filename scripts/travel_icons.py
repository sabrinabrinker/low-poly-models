"""The icons of the Home and Market buttons: the approved toy shop and an approved market stand.

    scripts/blender_queue.sh --python scripts/travel_icons.py -- [--out folder] [--only home,market]

Writes travel-home.png and travel-market.png, 256 pixels, see-through, with the cocoa outline of the
user's own HUD icons. They are shown about 26 high, so the models are drawn from the front, a little
narrower than they are (SQUEEZE), and with what is too small to see left out. No words on them.
"""
import argparse
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for q in (ROOT, os.path.join(ROOT, "scripts"), os.path.join(ROOT, "architecture")):
    sys.path.insert(0, q)
import bpy  # noqa: E402
import market  # noqa: E402
import numpy as np  # noqa: E402
import toy_shop  # noqa: E402
from contact_sheet import light  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

from lowpoly import architecture as arch  # noqa: E402

SIZE, BIG = 256, 512  # of the icon, and of the render it is made from
OUTLINE, INK = 8, (0x63, 0x4A, 0x3B)  # pixels of the icon; cocoa
SQUEEZE = {"home": 0.74, "market": 0.86}
EYE = {"home": (-15, 14), "market": (0, 8)}  # degrees to the side and up


def home():
    glass = []
    made = toy_shop.build("coral", glass, set(toy_shop.BUILDING) - {"OpenSign"} | {"DoorLeaf"})
    leaf = made["DoorLeaf"][0]
    for _, _, M in toy_shop.door_poses(0):
        o = leaf.copy()
        o.matrix_world = M
        bpy.context.scene.collection.objects.link(o)
    leaf.hide_render = True
    for x, y, z, sx, sy, sz, yaw in glass:  # lit windows: a dark room would be a hole at this size
        bpy.ops.mesh.primitive_cube_add(size=1)
        o = bpy.context.object
        o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Diagonal((sx, sy, sz, 1))
        o.data.materials.append(glow("Pane", (1.0, 0.86, 0.50)))


def stand():
    market.build("cotton")
    for i, ((good, tint), (x, y, z, turn, k)) in enumerate(zip(market.SAMPLE["cotton"], market.DISPLAY["cotton"])):
        b = arch.Build(f"Good_{i}", {**market.TINT, "Cloth": market.TINT[tint or "Rose"]}, seed=3)
        market.good(b, good)
        obj, _ = b.finish()
        obj.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Scale(k, 4)


def glow(name, rgb):
    m = bpy.data.materials.get(name)
    if not m:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        q = m.node_tree.nodes["Principled BSDF"].inputs
        q["Base Color"].default_value, q["Roughness"].default_value = (*rgb, 1), 1
        q["Emission Color"].default_value, q["Emission Strength"].default_value = (*rgb, 1), 0.35
    return m


def shoot(name, path):
    """The whole model without perspective, as large as the picture allows."""
    scene = bpy.context.scene
    side, up = (math.radians(v) for v in EYE[name])
    away = Vector((math.sin(side) * math.cos(up), -math.cos(side) * math.cos(up), math.sin(up)))
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    cam.rotation_euler = (-away).to_track_quat("-Z", "Y").to_euler()
    turn = cam.rotation_euler.to_matrix()
    squeeze = Matrix.Diagonal((SQUEEZE[name], 1, 1, 1))
    seen = []
    for o in [o for o in scene.objects if o.type == "MESH" and not o.hide_render]:
        o.matrix_world = squeeze @ o.matrix_world
        seen += [turn.transposed() @ (o.matrix_world @ v.co) for v in o.data.vertices]
    lo, hi = (Vector([f(p[k] for p in seen) for k in range(3)]) for f in (min, max))
    cam.data.type, cam.data.clip_end = "ORTHO", 400
    cam.data.ortho_scale = max(hi.x - lo.x, hi.y - lo.y) * SIZE / (SIZE - 2 * OUTLINE - 4)
    cam.location = turn @ Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, hi.z + 40))
    scene.collection.objects.link(cam)
    scene.camera = cam
    r = scene.render
    r.resolution_x = r.resolution_y = BIG
    r.film_transparent = True
    r.image_settings.file_format, r.image_settings.color_mode = "PNG", "RGBA"
    r.filepath = path
    bpy.ops.render.render(write_still=True)


def pixels(path):
    image = bpy.data.images.load(path)
    image.colorspace_settings.name = "Non-Color"
    out = np.array(image.pixels[:], dtype=np.float32).reshape(image.size[1], image.size[0], 4)
    bpy.data.images.remove(image)
    return out


def outline(path):
    """Half the size, a little richer in colour, and a cocoa line all round."""
    p = pixels(path)
    a = p[..., 3:]
    small = lambda q: (q[0::2, 0::2] + q[1::2, 0::2] + q[0::2, 1::2] + q[1::2, 1::2]) / 4
    a2 = small(a)
    rgb = small(p[..., :3] * a) / np.maximum(a2, 1e-4)
    grey = rgb.mean(-1, keepdims=True)
    rgb = np.clip(grey + (rgb - grey) * 1.25, 0, 1)
    round_, r = np.zeros_like(a2), OUTLINE
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            near = min(1.0, r + 0.5 - math.hypot(dx, dy))
            if near > 0:
                round_ = np.maximum(round_, np.roll(a2, (dy, dx), (0, 1)) * near)
    ink = np.array(INK, dtype=np.float32) / 255
    all_ = a2 + round_ * (1 - a2)
    mixed = (rgb * a2 + ink * round_ * (1 - a2)) / np.maximum(all_, 1e-4)
    out = np.concatenate([np.where(all_ > 0, mixed, ink), all_], -1)
    edge = max(out[0, :, 3].max(), out[-1, :, 3].max(), out[:, 0, 3].max(), out[:, -1, 3].max())
    image = bpy.data.images.new("Icon", SIZE, SIZE, alpha=True)
    image.colorspace_settings.name = "Non-Color"
    image.alpha_mode = "STRAIGHT"
    image.pixels = out.astype(np.float32).ravel()
    image.filepath_raw, image.file_format = path, "PNG"
    image.save()
    print("ICON", path, "touches the edge" if edge > 0.01 else "fits")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(ROOT, "games", "cozy_bakery", "ui"))
    ap.add_argument("--only", default="home,market")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
    for name in a.only.split(","):
        for o in list(bpy.data.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        light(bpy.context.scene, 2.1, 0.68)
        {"home": home, "market": stand}[name]()
        path = os.path.join(os.path.abspath(a.out), f"travel-{name}.png")
        shoot(name, path)
        outline(path)


main()
