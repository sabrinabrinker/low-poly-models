"""Pre-upload checks. Everything here is cheap and returns a compact dict, so
Claude can read the result in a few tokens and fix problems before uploading."""

import bmesh
import bpy

from . import config

ROBLOX_MAX_TRIS = 20_000


def check(obj, game=None):
    game = game or obj.get("lp_game", "default")
    cfg = config.load_game(game)
    problems = []

    if obj.type != "MESH":
        return {"ok": False, "name": obj.name, "problems": [f"{obj.name} is a {obj.type}, not a mesh"]}

    depsgraph = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(depsgraph)
    mesh = ev.to_mesh()
    try:
        mesh.calc_loop_triangles()
        tris = len(mesh.loop_triangles)
        world = [obj.matrix_world @ v.co for v in mesh.vertices]
        bm = bmesh.new()
        bm.from_mesh(mesh)
        non_manifold = sum(1 for e in bm.edges if not e.is_manifold)
        loose = sum(1 for v in bm.verts if not v.link_faces)
        layer = bm.faces.layers.int.get("lp_color")
        unpainted = 0 if layer else len(bm.faces)
        bm.free()
    finally:
        ev.to_mesh_clear()

    if world:
        mins = [min(v[i] for v in world) for i in range(3)]
        maxs = [max(v[i] for v in world) for i in range(3)]
        size = [round(maxs[i] - mins[i], 2) for i in range(3)]
    else:
        size, mins = [0, 0, 0], [0, 0, 0]
        problems.append("mesh is empty")

    cls, budget = config.size_class(cfg, max(size))
    if tris > ROBLOX_MAX_TRIS:
        problems.append(f"{tris} tris is over Roblox's {ROBLOX_MAX_TRIS} limit")
    elif tris > budget:
        problems.append(f"{tris} tris is over the {cls} budget of {budget}")
    if non_manifold:
        problems.append(f"{non_manifold} non-manifold edges")
    if loose:
        problems.append(f"{loose} loose verts")
    if unpainted:
        problems.append(f"{unpainted} faces have no palette color")
    if any(abs(s - 1) > 1e-4 for s in obj.scale) or any(abs(r) > 1e-4 for r in obj.rotation_euler):
        problems.append("object rotation/scale not applied")
    if abs(mins[2]) > 0.01:
        problems.append(f"bottom is at z={mins[2]:.2f}, not 0")
    if not obj.data.materials or not obj.data.materials[0].name.startswith("LP_Palette"):
        problems.append("missing the palette material")

    return {
        "ok": not problems,
        "name": obj.name,
        "tris": tris,
        "budget": budget,
        "size_class": cls,
        "size_studs": size,  # x (width), y (depth), z (height)
        "problems": problems,
    }
