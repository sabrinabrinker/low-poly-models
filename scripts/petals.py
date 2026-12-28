"""Pictures of the plants with their petal colours painted in, for MeshPart.TextureID.

    scripts/blender_queue.sh --python scripts/petals.py    -> games/cozy_bakery/nature/PetalsA.png ... PetalsD.png

nature.png keeps the share of tint in its alpha, which only a SurfaceAppearance reads, and that one
gives leaves a wet shine and makes Studio save texture bundles of its own. A plain texture does
neither, but cannot be tinted: so each set below is one picture, A with everybody's usual colour.
Every plant lies in the same place in all of them.
"""
import os
import sys

import bpy
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from lowpoly import nature  # noqa: E402

SETS = {"A": {}, "B": {"Tulip": "#F2A56B", "Rose": "#FFF3E2", "Hyacinth": "#B7A6E6"}, "C": {"Tulip": "#F4CF73"}, "D": {"Tulip": "#E9707A"}}
TILE = {"daisy": "Daisy", "tulip": "Tulip", "pansy": "Pansy", "pansy_face": "Pansy", "rose": "Rose", "rose_in": "Rose", "bud": "Rose", "hyacinth": "Hyacinth", "lavender": "Lavender"}

src = bpy.data.images.load(os.path.join(nature.FOLDER, "nature.png"))
src.colorspace_settings.name, src.alpha_mode = "Non-Color", "CHANNEL_PACKED"
px = np.array(src.pixels[:], dtype=np.float64).reshape(src.size[1], src.size[0], 4)[::-1]  # first row on top, as nature.RECT
share = px[..., 3:4]
left = share[..., 0] > 0
for letter, own in SETS.items():
    tint = np.ones(px.shape[:2] + (3,))
    for tile, flower in TILE.items():
        x, y, w, h = nature.RECT[tile]
        tint[y:y + h, x:x + w] = nature.rgb(own.get(flower, nature.PETALS[flower]))
        left[y:y + h, x:x + w] = False
    path = os.path.join(nature.FOLDER, f"Petals{letter}.png")
    nature._png(path, px[..., :3] * (1 - share + share * tint))  # on sRGB numbers, as Roblox tints
    print("PETALS", letter, os.path.getsize(path) // 1024, "kB")
t = [n for n in nature.TILES if left[nature.RECT[n][1]:nature.RECT[n][1] + 128, nature.RECT[n][0]:nature.RECT[n][0] + 64].any()]
print("PETALS tinted tiles nobody owns:", t)
