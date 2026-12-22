"""Export one prop as a GLB for Roblox, plus a small JSON sidecar with the
values the Studio repair step checks against (size, triangle count)."""

import json
import os

import bpy

from . import checks as _check
from . import config


def export(obj_or_name, force=False):
    obj = bpy.data.objects[obj_or_name] if isinstance(obj_or_name, str) else obj_or_name
    game = obj.get("lp_game", "default")
    report = _check.check(obj, game)
    if not report["ok"] and not force:
        return {"exported": False, **report}

    out_dir = os.path.join(config.EXPORTS_DIR, game)
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, f"{obj.name}.glb")

    view_layer = bpy.context.view_layer
    prev_sel = [o for o in view_layer.objects if o.select_get()]
    prev_active = view_layer.objects.active
    if bpy.context.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    for o in prev_sel:
        o.select_set(False)
    obj.select_set(True)
    view_layer.objects.active = obj
    try:
        bpy.ops.export_scene.gltf(
            filepath=path,
            export_format="GLB",
            use_selection=True,
            export_apply=True,
            export_yup=True,
            export_texcoords=True,
            export_normals=True,
            export_materials="EXPORT",
            # No images: the palette is uploaded once per game and assigned in
            # Studio, so uploads never create duplicate image assets.
            export_image_format="NONE",
            export_cameras=False,
            export_lights=False,
            export_animations=False,
            export_extras=False,
        )
    finally:
        obj.select_set(False)
        for o in prev_sel:
            o.select_set(True)
        view_layer.objects.active = prev_active

    sidecar = {
        "name": obj.name,
        "game": game,
        "sheet": obj.get("lp_sheet"),
        # A picture of its own (lowpoly/velvet.py), used instead of the palette sheet.
        "texture": obj.get("lp_texture"),
        "glb": path,
        "tris": report["tris"],
        "size_class": report["size_class"],
        # Blender (x, y, z) studs -> Roblox (X, Y up, Z)
        "expected_size_studs": {"x": report["size_studs"][0], "y": report["size_studs"][2], "z": report["size_studs"][1]},
        # Pivot as an offset from the MeshPart's bounding-box center, Roblox axes
        # (Blender x, z, -y). None: Studio's default center pivot.
        "pivot_offset_studs": _roblox_offset(obj.get("lp_pivot")),
        "outline_studs": obj.get("lp_outline", 0),
        # Named attachment points, offsets from the bounding-box center, Roblox axes.
        "attachments": {k: _roblox_offset(v) for k, v in (obj.get("lp_attachments") or {}).items()},
        "category": obj.get("lp_category"),
        "recipe": obj.get("lp_recipe"),
        "seed": obj.get("lp_seed"),
    }
    with open(path[:-4] + ".json", "w", encoding="utf-8") as f:
        json.dump(sidecar, f, indent=2)
    return {"exported": True, "path": path, **report}


def _roblox_offset(p):
    if p is None:
        return None
    x, y, z = (float(c) for c in p)
    # The importer turns the model half round: Blender's front (-Y) comes in at
    # Roblox's -Z, so both level axes change sign against plain glTF (measured
    # on the cottage chair, 2026-12-21).
    return {"x": round(-x, 3) + 0.0, "y": round(z, 3), "z": round(y, 3)}
