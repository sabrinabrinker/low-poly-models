---
name: lowpoly-props
description: Make low-poly static props (trees, rocks, crates, furniture, any small object) for a Roblox game in Blender and insert them into the open Roblox Studio place. Use whenever the user asks for a low-poly model, prop or asset for Roblox, or to add a prop recipe or game palette. Builds procedurally with the lowpoly Python library through the Blender MCP; never uses paid mesh generators.
---

# Low-poly props for Roblox

Pipeline: **build in Blender → check → export GLB → upload → insert → repair**.
The repo root is two folders above this skill's base directory (call it
`REPO`). Design decisions are in `REPO/SPEC.md`.
If that base directory is inside `~/.claude/plugins/cache/`, it is a read-only
installed copy: use the source repository instead (the "Read from" path in
`claude plugin list`; on this Mac `/Users/sabrina.brinker/Claude Code/Blender and Roblox MCPs/low-poly-models`),
so exports land in the folders Studio allows for upload and recipe edits persist.

Keep token use low: call library functions and read their small reports;
don't dump the scene, write raw bpy, or screenshot after every step.

## 1. Load the library in Blender

With the Blender MCP's `execute_blender_code` (the live Blender window):

```python
import sys; REPO = "<REPO>"
sys.path.insert(0, REPO) if REPO not in sys.path else None
import lowpoly as lp; lp = lp.reload()  # picks up library edits
result = {"recipes": lp.recipes(), "colors": lp.palette_colors("default")}
```

If Blender isn't connected, the headless route works for recipes:
`blender -b --python REPO/scripts/build_prop.py -- <recipe> --seed N --param k=v --export`.

## 2. Build

**The look comes from `REPO/references/STYLE.md`** (the user's chosen reference
packs and the rules taken from them): big chunky shapes with toy proportions,
one gradient palette per game, recolours and material tiers as recipe
parameters, pivots where the game needs them. Read it before writing a new
recipe or a new game palette.

**A saved recipe** (cheapest; seeds give variations):

```python
result = lp.recipe("pine_tree", seed=3, height=12, snow=True)
```

**Something new** with building blocks. Units are studs (a Roblox character
is about 5 studs tall); Z is up; the front faces -Y. `at` is the base center
for box/cylinder/cone and the center for sphere. Colors are names from the
game's palette.

```python
p = lp.Prop("Mailbox", game="default")
p.cylinder(r=0.15, h=3, sides=6, color="wood_dark")          # post
p.box(size=(1, 1.6, 0.9), at=(0, 0, 3), color="blue")         # box
p.cylinder(r=0.5, h=1.6, sides=8, at=(0, 0.8, 3.9), rot=(90, 0, 0), color="blue")  # round top
p.box(size=(0.1, 0.1, 0.6), at=(0.55, 0.3, 3.6), color="red") # flag
result = p.finish()
```

Pieces: `box(size, at, rot, color)`, `cylinder(r, h, sides, at, rot, color, r_top=)`,
`cone(r, h, sides, ...)`, `sphere(r, detail=0|1|2, at, scale, color)`.
Each acts on "the last piece" for: `jitter(amount, seed)`, `bevel(width)`,
`paint(color, up=0.7 | down=0.3 | where=fn)`, `move`, `rotate`, `scale`
(pass `piece="all"` for the whole prop). Low-poly rules: 5–8 sides,
`detail` 0–1, jitter instead of more geometry, overlap pieces rather than
joining them.

Style comes from the game's `"style"` in game.json: `gradient` (0 flat, 0.15–0.3
light top to dark bottom per piece; `gradient_span: "prop"` shades the whole
prop as one), `outline` (studs; a built-in black cartoon outline that doubles
triangles) and `outline_color`. Held or wall props call `p.pivot((x, y, z))`
at the grip or bracket; the export sidecar carries it as `pivot_offset_studs`.

`finish()` returns `{"ok", "tris", "budget", "size_class", "size_studs", "problems"}`.
Fix every problem and rebuild until `ok` is true. Budgets are per size class
in `games/<game>/game.json`.

**When a new prop turns out well, save it as a recipe**: write
`REPO/recipes/<snake_name>.py` with `def build(lp, p, seed, **params)` that
adds the pieces (see `recipes/pine_tree.py`), exposing sizes and colors as
parameters and using `random.Random(seed)` for variation. If you are working
in this repository, catalog it too: an artifact note in `knowledge/corpus/`
(`kind: artifact`, `path`, `based_on`, one lead), then `kg.py screen` and
`catalog.py stamp` (`knowledge/MODEL.md` 5.6; a Stop hook reminds you).

## 3. Preview (once per prop)

Show the user one image: the Blender MCP's viewport screenshot, framed on the
prop (`jump_to_view3d_object_by_name`). Adjust if they ask.

## 4. Export

```python
result = lp.export("Mailbox")   # REPO/exports/glb/<game>/Mailbox.glb + .json sidecar
```

It refuses to export a prop that fails its checks. The GLB has no images on
purpose: the palette is uploaded once per game (step 5).

## 5. Upload (needs the user's go-ahead every time)

Uploads are **permanent assets** on the user's account; only the Creator
Dashboard can remove them. Before the first upload of a session, load the
Roblox skills `rbx-import-asset` and `rbx-permissions`, and check with
`get_permissions` that `asset:read`/`asset:write` are allowed and that
`REPO/exports` and `REPO/games` are under `upload_directories`. If a folder is
missing, ask the user to add it in Studio (Assistant Settings › MCP
Permissions › Local file access); don't copy files elsewhere.

Ask the user before each upload, naming what will be uploaded. Never
re-upload to get past a pending moderation state.

Creator: from `execute_luau`, `game.CreatorType`/`game.CreatorId` (use
`groupId` for group-owned places, otherwise the `userId`).

**Palette (once per game):** if `games/<game>/game.json` has no
`roblox.palette_image_asset_id`, or its `roblox.palette_hash` differs from
`lp.Palette("<game>").content_hash()`, upload `games/<game>/palette.png` with
`assetType "Image"`, poll the operation, then save both values:

```python
cfg = lp.config.load_game("default")
cfg["roblox"].update(palette_image_asset_id="<id>", palette_hash=lp.Palette("default").content_hash())
lp.config.save_game(cfg)
```

**Prop:** upload the GLB with `assetType "Model"` via `open_cloud_invoke`
(`POST /assets/v1/assets`, file field `fileContent`), poll
`GET /assets/v1/operations/<id>` until `done`, and check
`moderationResult.moderationState`.

## 6. Insert and repair

1. `insert_asset(assetId, assetType "Model", assetName "<name>", parentPath "game.Workspace", datamodel_type "Edit")`.
2. Read `REPO/studio/place_prop.luau`, fill in its `CONFIG` table from the
   insert result (`insertedInstances[1].fullPath`), the sidecar JSON and
   game.json (`paletteTextureId = "rbxassetid://<palette id>"`), and run it
   with `execute_luau` (`datamodel_type "Edit"`). It applies the palette
   texture, anchors, sets cheap collision, fixes scale, sets the pivot
   (`pivotOffset` from the sidecar's `pivot_offset_studs`), files the master in
   `ServerStorage.LowPolyProps.<game>` and places one copy in front of the
   camera.
3. Check its report, then take one `screen_capture` aimed at `placedAt`.
   If the prop comes in turned, set `yawCorrection` (and note the value in
   `SPEC.md` so later props reuse it).

If the import comes in as a package, repairs only live in this copy; tell the
user (see `rbx-import-asset` step 6).

## 7. Report

Say what was built (recipe, seed, triangles, size), the asset IDs created,
where the prop is in the place, and anything left unfixed.
