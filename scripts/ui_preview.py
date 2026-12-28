#!/usr/bin/env python3
"""Pack the interface kit into one script for Studio, to look at it in the game before any upload.

    /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 scripts/ui_preview.py OUT.luau

Run OUT.luau in Edit (execute_luau). It makes ServerStorage.KitPreview, a ModuleScript with the
pictures in its attributes, which is never saved with the place; requiring it gives every picture as
an EditableImage. The game's tools/ui_preview.luau then shows the screens with them, in Edit: in a
playtest an EditableImage needs a security setting of the experience. It is a stand-in for looking
only: smaller than the originals, 20 colours each, the plain middle of a stretching picture stored
as two columns. Every piece is checked on arrival; the script returns the numbers of those that
came through damaged.
"""
import argparse
import base64
import json
from pathlib import Path

import numpy as np
import zstandard

from ui_art import REPO, read_png

# the size on the screen decides: shares of the original, small things smaller
SHARE = {"badge-check": 0.25, "dot": 0.25, "dot-done": 0.25, "button-close": 0.36, "button-back": 0.36, "meter": 0.72,
         "meter-needle": 0.4, "pill-wide": 0.9}
USUAL = 0.45
MIDDLE = 2  # columns kept of a middle that only stretches
COLOURS = 20  # of each picture


PIECE = 600  # characters sent and checked together

MODULE = """-- STAND-IN, not part of the game: the interface pictures before their upload (scripts/ui_preview.py).
-- Only for tools/ui_preview.luau in Edit; never saved with the place.
local AssetService = game:GetService("AssetService")
local EncodingService = game:GetService("EncodingService")

-- name, width, height, stored columns, columns at the left and right that do not stretch
local LIST = {
@LIST
}

local pieces = {}
for index = 1, script:GetAttribute("Pieces") do
	pieces[index] = script:GetAttribute("P" .. index)
end
local packed = EncodingService:Base64Decode(buffer.fromstring(table.concat(pieces)))
local raw = EncodingService:DecompressBuffer(packed, Enum.CompressionAlgorithm.Zstd)
local looks, at = {}, 0
for _, entry in LIST do
	local name, wide, high, columns, left, right = table.unpack(entry)
	local pixels = buffer.create(wide * high * 4)
	local middle = columns - left - right
	for y = 0, high - 1 do
		for x = 0, wide - 1 do
			local column = if x < left
				then x
				elseif x >= wide - right then columns - wide + x
				else left + (x - left) % middle
			local colour = buffer.readu8(raw, at + @COLOURS * 4 + y * columns + column)
			buffer.writeu32(pixels, (y * wide + x) * 4, buffer.readu32(raw, at + colour * 4))
		end
	end
	at += @COLOURS * 4 + high * columns
	local size = Vector2.new(wide, high)
	local image = AssetService:CreateEditableImage({ Size = size })
	image:WritePixelsBuffer(Vector2.zero, size, pixels)
	looks[name] = { content = Content.fromObject(image), size = size }
end
return looks
""".replace("@COLOURS", str(COLOURS))

SENDER = """local function fnv(s)
	local h = 2166136261
	for i = 1, #s do
		h = bit32.bxor(h, string.byte(s, i))
		h = (h * 403 + bit32.lshift(h, 24)) % 4294967296
	end
	return h
end
local PIECES = {
@PIECES
}
local home = game:GetService("ServerStorage")
local module = home:FindFirstChild("@NAME") or Instance.new("ModuleScript")
module.Name = "@NAME"
module.Archivable = false
module.Source = [==[
@MODULE]==]
local bad = {}
for index, piece in PIECES do
	if fnv(piece[2]) == piece[1] then
		module:SetAttribute("P" .. index, piece[2])
	else
		table.insert(bad, index)
	end
end
module:SetAttribute("Pieces", #PIECES)
module.Parent = home
return "damaged: " .. table.concat(bad, " ")
"""


def fnv(text: str) -> int:
    h = 2166136261
    for b in text.encode():
        h = ((h ^ b) * 16777619) % 2 ** 32
    return h


def shrink(img: np.ndarray, w: int, h: int) -> np.ndarray:
    """Area average, colours weighted by how solid they are."""
    def axis(v, n):
        size = v.shape[0]
        edges = np.linspace(0, size, n + 1)
        total = np.concatenate([np.zeros((1,) + v.shape[1:]), np.cumsum(v, 0)])
        at = np.array([total[int(e)] + (e - int(e)) * (v[min(int(e), size - 1)]) for e in edges])
        return np.diff(at, axis=0) / np.diff(edges)[:, None, None]
    pre = np.dstack([img[..., :3] * img[..., 3:], img[..., 3:]])
    out = axis(axis(pre, h).transpose(1, 0, 2), w).transpose(1, 0, 2)
    return np.dstack([out[..., :3] / np.maximum(out[..., 3:], 1e-4), out[..., 3:]])


def even(img: np.ndarray) -> np.ndarray:
    """Without a drift in tone from left to right: a middle of two columns would show it as a step."""
    h, w = img.shape[:2]
    x = np.arange(w)
    inside = slice(w // 10, w - w // 10)
    img = img.copy()
    for c in range(3):
        tone = np.median(img[h * 2 // 5:h * 3 // 5, :, c], axis=0)
        slope = np.polyfit(x[inside], tone[inside], 1)[0]
        img[..., c] = np.clip(img[..., c] - slope * (x - w / 2)[None], 0, 1)
    return img


def palette(img: np.ndarray, count: int) -> tuple[np.ndarray, np.ndarray]:
    """The picture in a few colours (k-means): the generator's grain goes, rims and highlights stay."""
    px = np.dstack([img[..., :3] * img[..., 3:], img[..., 3:] * 1.2]).reshape(-1, 4)
    order = np.argsort(px.sum(1), kind="stable")
    centre = px[order[np.linspace(0, len(order) - 1, count).astype(int)]].copy()
    # start with colours far apart, or the large plain middle takes them all
    for i in range(1, count):
        far = ((px[:, None] - centre[None, :i]) ** 2).sum(2).min(1)
        centre[i] = px[far.argmax()]
    for _ in range(12):
        index = ((px[:, None] - centre[None]) ** 2).sum(2).argmin(1)
        for i in range(count):
            if (index == i).any():
                centre[i] = px[index == i].mean(0)
    rank = np.argsort(centre.sum(1))
    where = np.empty(count, int)
    where[rank] = np.arange(count)
    centre, index = centre[rank], where[index]
    alpha = centre[:, 3:] / 1.2
    rgba = np.hstack([centre[:, :3] / np.maximum(alpha, 1e-3), alpha])
    empty = alpha[:, 0] < 0.05
    if empty.any():  # the rim's colour, or its edge would blend with black
        faint = np.flatnonzero(~empty)[alpha[~empty, 0].argmin()]
        rgba[empty] = [*rgba[faint, :3], 0]
    return (np.clip(np.rint(rgba * 255), 0, 255).astype(np.uint8),
            index.reshape(img.shape[:2]).astype(np.uint8))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out")
    ap.add_argument("--game", default="cozy_bakery")
    ap.add_argument("--only", default="", help="one picture, to replace it: goes to a module of its own")
    args = ap.parse_args()
    folder = REPO / "games" / args.game / "ui" / "kit"
    kit = json.loads((folder / "kit.json").read_text())
    entries, planes = [], []
    for name, info in sorted(kit.items()):
        if args.only not in ("", name):
            continue
        img = read_png(folder / f"{name}.png")
        h, w = img.shape[:2]
        share = SHARE.get(name, USUAL)
        sw, sh = round(w * share), round(h * share)
        small = shrink(img, sw, sh)
        cut = info.get("slice")
        left = round(cut[0] * share) if cut else (round(w * share * 0.09) if name == "meter" else 0)
        right = round((w - cut[2]) * share) if cut else (left if name == "meter" else 0)
        if left:
            if name != "meter":
                small = even(small)
            middle = small[:, left:sw - right]
            wide = 24 if name == "meter" else MIDDLE  # its cloth repeats instead
            keep = middle[:, :wide] if name == "meter" else np.repeat(middle.mean(1, keepdims=True), wide, 1)
            small = np.concatenate([small[:, :left], keep, small[:, sw - right:]], 1)
        colours, index = palette(small, COLOURS)
        entries.append([name, sw, sh, small.shape[1], left, right])
        planes.append(colours.tobytes() + index.tobytes())
    raw = b"".join(planes)
    packed = zstandard.ZstdCompressor(level=22).compress(raw)
    text = base64.b64encode(packed).decode()
    rows = "\n".join('\t{ "%s", %d, %d, %d, %d, %d },' % tuple(e) for e in entries)
    pieces = [text[i:i + PIECE] for i in range(0, len(text), PIECE)]
    lines = "\n".join(f'\t{{ {fnv(p)}, "{p}" }},' for p in pieces)
    script = SENDER.replace("@MODULE", MODULE.replace("@LIST", rows)).replace("@PIECES", lines)
    Path(args.out).write_text(script.replace("@NAME", f"KitPreview {args.only}".strip()))
    print(len(entries), "pictures", len(raw), "raw", len(packed), "packed", len(text), "characters", len(pieces), "pieces")


if __name__ == "__main__":
    main()
