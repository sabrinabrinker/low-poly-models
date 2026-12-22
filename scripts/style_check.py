"""Compare a game's props with their accepted look, without lights or cameras.

    blender -b --python scripts/style_check.py -- --game cozy_bakery            # compare
    blender -b --python scripts/style_check.py -- --game cozy_bakery --accept   # save as the new baseline

For every recipe it builds seed 1 and records what lighting can't change:
front, side and top silhouettes (64 x 64), the area share of each palette
colour, triangles and size. `compare` reports silhouette overlap (1 = same),
colour shift (0 = same, 1 = nothing in common) and which props moved enough
for a person to look at. It says "look", never "good": the user decides
(--accept only after they approve a render). Baseline: games/<game>/style.json.
"""

import argparse
import json
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import bpy  # noqa: E402

import lowpoly as lp  # noqa: E402

N = 64
VIEWS = {"front": (0, 2), "side": (1, 2), "top": (0, 1)}
LOOK_SHAPE, LOOK_COLOR = 0.97, 0.06


def silhouette(tris, axes):
    """Fill the projected triangles on a grid that spans the prop's largest side."""
    p = tris[:, :, axes]
    lo, hi = p.min((0, 1)), p.max((0, 1))
    p = (p - (lo + hi) / 2) / max(hi - lo) * (N - 2) + N / 2
    grid = np.zeros((N, N), bool)
    ys, xs = np.mgrid[0:N, 0:N] + 0.5
    for a, b, c in p:
        d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(d) < 1e-9:
            continue
        u = ((xs - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (ys - a[1])) / d
        v = ((b[0] - a[0]) * (ys - a[1]) - (xs - a[0]) * (b[1] - a[1])) / d
        grid |= (u >= 0) & (v >= 0) & (u + v <= 1)
    return grid


def signature(obj):
    mesh = obj.data
    mesh.calc_loop_triangles()
    co = np.array([v.co for v in mesh.vertices])
    tv = np.array([t.vertices for t in mesh.loop_triangles])
    tl = np.array([t.loops for t in mesh.loop_triangles])
    area = np.array([t.area for t in mesh.loop_triangles])
    img = mesh.materials[0].node_tree.nodes
    img = next(n.image for n in img if n.type == "TEX_IMAGE")
    w, h = img.size
    px = np.array(img.pixels[:]).reshape(h, w, 4)[:, :, :3]
    uv = np.array([l.uv for l in mesh.uv_layers[0].data])[tl]
    colors = {}
    for bary in ((1 / 3, 1 / 3, 1 / 3), (0.6, 0.2, 0.2), (0.2, 0.6, 0.2), (0.2, 0.2, 0.6)):
        q = np.einsum("tcu,c->tu", uv, np.array(bary))
        rgb = px[np.clip((q[:, 1] * h).astype(int), 0, h - 1), np.clip((q[:, 0] * w).astype(int), 0, w - 1)]
        for key, a in zip((rgb * 5.999).astype(int), area):  # six steps per channel
            k = "".join(map(str, key))
            colors[k] = colors.get(k, 0.0) + a / 4
    total = sum(colors.values())
    return {
        "tris": len(tv),
        "size": [round(float(x), 3) for x in co.max(0) - co.min(0)],
        "views": {k: np.packbits(silhouette(co[tv], ax)).tobytes().hex() for k, ax in VIEWS.items()},
        "colors": {k: round(v / total, 4) for k, v in sorted(colors.items()) if v / total >= 0.002},
    }


def bits(hexed):
    return np.unpackbits(np.frombuffer(bytes.fromhex(hexed), np.uint8)).astype(bool)


def compare(old, new):
    shape = {}
    for k in VIEWS:
        a, b = bits(old["views"][k]), bits(new["views"][k])
        shape[k] = round(float((a & b).sum() / max(1, (a | b).sum())), 3)
    keys = set(old["colors"]) | set(new["colors"])
    color = round(sum(abs(old["colors"].get(k, 0) - new["colors"].get(k, 0)) for k in keys) / 2, 3)
    look = min(shape.values()) < LOOK_SHAPE or color > LOOK_COLOR
    return {"silhouette_overlap": shape, "color_shift": color, "tris": [old["tris"], new["tris"]], "verdict": "look" if look else "same"}


def main():
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--game", required=True)
    ap.add_argument("--recipe", action="append", help="only these (default: the game's exported recipes)")
    ap.add_argument("--accept", action="store_true", help="save as the baseline; only after the user approves the look")
    a = ap.parse_args(argv)
    names = a.recipe
    if not names:
        folder = os.path.join(ROOT, "exports", "glb", a.game)
        cars = [json.load(open(os.path.join(folder, f))) for f in sorted(os.listdir(folder)) if f.endswith(".json")]
        names = sorted({c["recipe"] for c in cars if c.get("recipe")})
    path = os.path.join(ROOT, "games", a.game, "style.json")
    base = json.load(open(path)) if os.path.exists(path) else {}
    out = {}
    for name in names:
        report = lp.recipe(name, seed=1, game=a.game, obj_name="StyleCheck")
        sig = signature(bpy.data.objects["StyleCheck"])
        if a.accept:
            base[name] = sig
        out[name] = {"ok": report["ok"], **(compare(base[name], sig) if name in base else {"verdict": "no baseline"})}
        if report["problems"]:
            out[name]["problems"] = report["problems"]
    if a.accept:
        with open(path, "w") as f:
            json.dump(base, f, indent=0, sort_keys=True)
            f.write("\n")
    print("STYLE", json.dumps(out))


if __name__ == "__main__":
    main()
