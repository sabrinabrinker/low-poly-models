#!/usr/bin/env python3
"""The plush sheet in other colours: one picture that dyes bear, rabbit and fox at once.

    /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 scripts/plush_colors.py

A walking plush takes all its colours from one 512 px sheet (palette_plush.json). A sheet with the
same layout and other ramps gives the very same model another fur, scarf and lining, with all its
light and shade, as MeshPart.TextureID. The models stay untouched. Each sheet changes the ramps of
all three animals, so few pictures make many toys. Eyes, nose and pads keep their colours.
Reads games/cozy_bakery/palette_plush.json, writes games/cozy_bakery/plush/<name>.png.
"""
import importlib
import json
import sys
import types
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
package = types.ModuleType("lowpoly")  # only its palette: the package itself needs a running Blender
package.__path__ = [str(REPO / "lowpoly")]
sys.modules["lowpoly"] = package
palette = importlib.import_module("lowpoly.palette")

COCOA = ["#3E2A22", "#553A2E", "#6E4E3E", "#8A6855", "#A98873"]
SLATE = ["#59647E", "#707C98", "#8995B0", "#A7B1C7", "#C6CDDC"]
# ramp of the sheet -> its new colours, dark to light. Bear: cinnamon, scarf sage. Rabbit: oat,
# bow lilac, ears rose. Fox: rust, scarf periwinkle. Everybody's light parts: cream.
SHEETS = {
    "cherry": {
        "cinnamon": ["#A44F49", "#C46A62", "#E08A80", "#EDA9A0", "#F8CFC8"],
        "sage": ["#4F7446", "#688F5B", "#84AA74", "#A5C495", "#CADDBD"],
        "oat": ["#A04743", "#C0605A", "#DD8076", "#EBA197", "#F7CAC2"],
        "lilac": ["#4F7446", "#688F5B", "#84AA74", "#A5C495", "#CADDBD"],
        "rose": ["#C9A184", "#DDBB9F", "#EFD5BD", "#F7E5D4", "#FFF4EA"],
        "rust": ["#B3ADAD", "#D2CCC9", "#ECE6E0", "#F7F3ED", "#FFFDF9"],
        "to": SLATE,
    },
    "strawberry": {
        "cinnamon": ["#BE7688", "#D9939F", "#F0B4C3", "#F6CBD4", "#FCE3E7"],
        "sage": ["#A23E4B", "#BF5662", "#D6737C", "#E5979C", "#F3C2C3"],
        "oat": ["#C27F92", "#DB9AAA", "#F0B4C3", "#F6CBD4", "#FCE3E7"],
        "lilac": ["#CDB08A", "#E3CCA8", "#F2E2C6", "#FAF0DE", "#FFFBF2"],
        "rose": ["#B4586C", "#CC7083", "#DE8B9B", "#EBABB6", "#F6CFD5"],
    },
    "picnic": {
        "cinnamon": ["#B98F63", "#D2AC7F", "#E6C79D", "#F0D9B8", "#F9ECD8"],
        "sage": ["#9C3A36", "#B94F48", "#D2675E", "#E28D84", "#F1BCB4"],
        "oat": ["#6B4B3A", "#8A6550", "#A9816A", "#C5A38D", "#E0C8B6"],
        "lilac": ["#64856F", "#7F9F88", "#9CB8A2", "#B9CEBE", "#D7E4D5"],
    },
    "vanilla": {
        "cinnamon": ["#C4A878", "#DDC598", "#F1DFBA", "#F8ECD2", "#FEF8EA"],
        "sage": ["#C2913F", "#D9AC57", "#EABF72", "#F3D498", "#FBE9C6"],
        "oat": ["#CDB596", "#E4D1B6", "#F6EAD6", "#FBF4E6", "#FFFCF5"],
        "lilac": ["#B56E78", "#CF8B93", "#E2A8AC", "#EFC2C2", "#F9DBD8"],
        "cream": ["#D9CBB6", "#EDE2D0", "#FBF5EA", "#FFFBF4", "#FFFFFF"],
    },
    "honey": {
        "cinnamon": ["#C29545", "#DDB665", "#F0CF82", "#F6DEA3", "#FCEECB"],
        "sage": ["#8F5B3A", "#AD7549", "#C68E60", "#DAAA7E", "#ECC9A3"],
        "oat": ["#CFC2B0", "#E6DBCB", "#F8F1E5", "#FDF9F1", "#FFFEFB"],
        "lilac": ["#6E81AD", "#8A9DC6", "#A7B8DB", "#C4D1E9", "#E0E9F6"],
        "cream": ["#A9794D", "#C39564", "#DAB184", "#E8C9A3", "#F5E1C8"],
    },
}

if __name__ == "__main__":
    folder = REPO / "games" / "cozy_bakery" / "plush"
    folder.mkdir(exist_ok=True)
    for name, ramps in SHEETS.items():
        sheet = palette.Palette("cozy_bakery", "plush")
        sheet.ramps = json.loads(json.dumps(sheet.ramps))
        sheet.patterns = json.loads(json.dumps(sheet.patterns))
        for ramp, colors in ramps.items():
            if ramp != "to":
                sheet.ramps[ramp]["colors"] = colors
        if "rust" in ramps:  # the fox's paws and ear tips fade from its fur into a second colour
            sheet.patterns["rust_to_cocoa"]["colors"] = ramps["rust"] + ramps.get("to", COCOA)
        sheet.image_path = str(folder / f"{name}.png")
        print(sheet.write_png())
