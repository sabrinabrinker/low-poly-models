"""Does every painted face of a GLB land on paint, and is the uploaded color sheet the one it needs?

A sheet's unused area is magenta. A model made after a tile was added shows magenta in Roblox
until the newer sheet is uploaded (the market's fox, 2026-12-23). Run it before every upload:

    python3 scripts/sheet_check.py --sheet plush exports/glb/cozy_bakery/PlushWalkFox_1.glb [...]
    ... --without rust_to_cocoa     as if the sheet were older and lacked that tile
Exit 1 when a face is unpainted or the uploaded sheet differs. No Blender needed.
"""
import argparse
import json
import os
import struct
import sys
import tempfile
import zlib

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from importlib import util  # noqa: E402

UNUSED = b"\xff\x00\xff"


def library():
    """palette.py and config.py without the package, which needs Blender."""
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lowpoly")
    pack = util.module_from_spec(util.spec_from_loader("lowpoly", loader=None, is_package=True))
    pack.__path__ = [here]
    sys.modules["lowpoly"] = pack
    from importlib import import_module
    return import_module("lowpoly.palette")


def pixels(path):
    data, at, raw = open(path, "rb").read(), 8, b""
    while at < len(data):
        n = struct.unpack(">I", data[at:at + 4])[0]
        if data[at + 4:at + 8] == b"IHDR":
            size = struct.unpack(">I", data[at + 8:at + 12])[0]
        if data[at + 4:at + 8] == b"IDAT":
            raw += data[at + 8:at + 8 + n]
        at += n + 12
    return size, zlib.decompress(raw)  # write_png uses no row filters


def faces(path):
    """(mesh name, [three uv pairs]) of every triangle."""
    data = open(path, "rb").read()
    n = struct.unpack("<I", data[12:16])[0]
    j, body = json.loads(data[20:20 + n]), data[28 + n:]

    def read(i):
        a = j["accessors"][i]
        v = j["bufferViews"][a["bufferView"]]
        at = v.get("byteOffset", 0) + a.get("byteOffset", 0)
        k = {"SCALAR": 1, "VEC2": 2}[a["type"]]
        code = {5123: "H", 5125: "I", 5126: "f"}[a["componentType"]]
        size = struct.calcsize(code)
        step = v.get("byteStride", k * size)
        return [struct.unpack_from("<" + code * k, body, at + q * step) for q in range(a["count"])]

    for m in j["meshes"]:
        for p in m["primitives"]:
            uv, index = read(p["attributes"]["TEXCOORD_0"]), read(p["indices"])
            yield m["name"], [[uv[index[q + c][0]] for c in range(3)] for q in range(0, len(index), 3)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("glb", nargs="+")
    ap.add_argument("--game", default="cozy_bakery")
    ap.add_argument("--sheet", required=True)
    ap.add_argument("--without", help="leave this pattern out, as on an older sheet")
    a = ap.parse_args()
    lib = library()
    spec = lib.config.load_game(a.game)["sheets"][a.sheet]
    sheet = lib.Palette(a.game, a.sheet) if "palette" in spec else None  # the furniture sheet has its own maker
    if not sheet:
        image = os.path.join(lib.config.load_game(a.game)["_dir"], f"palette_{a.sheet}.png")
    if a.without and sheet:
        sheet.patterns = {k: v for k, v in sheet.patterns.items() if k != a.without}
        sheet.tiles = [t for t in sheet.tiles if t[1] != a.without]
    if sheet:
        sheet.image_path = os.path.join(tempfile.mkdtemp(), "sheet.png")
        image = sheet.write_png()
    size, raw = pixels(image)
    row = 1 + 3 * size
    bad = False
    for path in a.glb:
        worst, total, bare = {}, 0, 0
        for name, tris in faces(path):
            for t in tris:
                total += 1
                points = [*t, (sum(q[0] for q in t) / 3, sum(q[1] for q in t) / 3)]
                hit = 0
                for u, v in points:
                    x, y = (min(size - 1, max(0, int(q * size))) for q in (u, v))
                    hit += raw[y * row + 1 + 3 * x:y * row + 4 + 3 * x] == UNUSED
                if hit:
                    bare += 1
                    worst[name] = worst.get(name, 0) + 1
        bad |= bare > 0
        print(f"{os.path.basename(path)}: {bare} of {total} faces on unused magenta", worst or "")
    if not sheet:
        return 1 if bad else 0
    up = sheet.cfg.get("roblox", {}).get("sheets", {}).get(a.sheet, {}).get("palette_hash")
    same = up == sheet.content_hash()
    print(f"sheet {a.sheet}: this {sheet.content_hash()}, uploaded {up}:", "the same" if same else "DIFFERENT, upload it first")
    return 1 if bad or not same else 0


if __name__ == "__main__":
    sys.exit(main())
