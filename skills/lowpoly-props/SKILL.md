---
name: lowpoly-props
description: Make low-poly props (trees, rocks, crates, furniture, food, plush toys that stand still or walk, any small object) for a Roblox game in Blender and insert them into the open Roblox Studio place. Use whenever the user asks for a low-poly model, prop or asset for Roblox, or to add a prop recipe or game palette. Builds procedurally with the lowpoly Python library through the Blender MCP; never uses paid mesh generators.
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
Run one background Blender at a time (`nice -n 15 blender -b ...`), counting
subagents too: parallel renders crashed this 8 GB Mac on 2026-12-21.

## 2. Get the brief, then build

Before designing anything for a game, ask the knowledge graph what is already
known (takes under a second, no Blender needed):

```bash
python3 REPO/knowledge/brief.py "cinnamon roll" --game cozy_bakery
```

It prints the style rules, starting sizes, the existing recipe and its measured
triangles, Roblox and Blender facts, rejected looks with their fixes, test
results, open questions and the quality gate, each with an id. Platform facts
beat preferences on limits; the user's current request beats every stored
preference; items under STILL OPEN are not facts. Pass the real game name: a
style belongs to one game, and another game gets platform facts only.
For anything the brief doesn't cover: `kg.py query "..." --game <game> --full`.

Plan in one line what will change and why, block out the big shapes first, and
change one thing at a time on a look the user already likes.

**The look comes from `REPO/references/STYLE.md`** (the user's chosen reference
packs and the rules taken from them): big chunky shapes with toy proportions,
one gradient palette per game, recolours and material tiers as recipe
parameters, pivots where the game needs them. Read it before writing a new
recipe or a new game palette. **Build a Plushie Factory** is the game with the files under
`cozy_bakery`; its permanent art direction in STYLE.md goes before the older bakery rules,
and `brief.py` prints it first for every asset. For bakery games (furniture and baked goods)
also follow `REPO/references/cozy-bakery-guide.md` and the bakery section of
STYLE.md (low-poly is not low-detail: chunky toy furniture, patterned
textiles, richly painted food) and build into the
`cozy_bakery` game. Its recipes are `berry_tart`, `cake_slice`, `cinnamon_roll`,
`macaron`, `croissant`, `blueberry_muffin`, `chocolate_chip_cookie`,
`bakery_chair` and `bakery_table`. Every new baked good must use the shared look
in `lowpoly/food.py` (`from lowpoly import food`; `food.begin(p, category)`,
`food.lit`, the shared fruit, beads and chips), so the whole set matches.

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

**Recolourable furniture** (`furn_*`): build with `lowpoly/furnish.py` (`Kit`), one mesh per
colour channel, `Primary` and `Accent`, never `Prop` directly. Draw, check and export with

```bash
REPO/scripts/blender_queue.sh --python REPO/scripts/furniture.py -- --what views,grey,colors,inventory,export --out PREFIX
```

It exits 1 on a mesh, paint, footprint or round-trip fault. `k.done(footprint, boxes,
surfaces=...)` describes collision as a few boxes with real hollows, and where decorations
go; the export writes both as `physics`. In Studio, put `studio/FurniturePhysics.luau` in
ReplicatedStorage, copy that block into `CONFIG.physics`, and install
`studio/NoLadderClimb.client.luau` (players climb thin boards otherwise). Then walk, sit,
turn and decorate in a playtest as in `disc.furniture-collision`; a render proves none of it. In Studio, fill `CONFIG.tint` in
`place_prop.luau` with the uploaded sheet and roughness map, and put
`studio/FurnitureColors.luau` in the game. Setting an asset ID on a SurfaceAppearance map
makes Studio upload a texture pack by itself, so ask the user first, and place one piece
before the others: they copy its SurfaceAppearance. Asset IDs of the shared sheets are in
game.json under `roblox.sheets.furniture`. Results and test traps: `disc.furniture-real-meshes`. Rules:
`bakery.furniture_brief`; method: `disc.furniture-recolor`, `disc.furniture-build`.

Start every headless Blender through `REPO/scripts/blender_queue.sh`: one at a time, also
across agents. Show a geometry-only render beside every textured one (`disc.shape-vs-paint`).

**Plush toys** (bakery games) use the shared look in `lowpoly/plush.py` and the
game's second palette sheet (`SHEET = "plush"` in the recipe). Shelf plushies
(`plush_decor_*`) are static props without a rig: one padded skin built with `lowpoly/pod.py`
(`Pod` body, `grow` and `pad` for ears, wings, feet and tails, `Face`) and painted with
`lowpoly/velvet.py` (`Look`: cloth, stripe, glow, blush), which gives each toy its own
picture in `games/<game>/paint/`; the sidecar names it under `texture`. One body plan per
animal, never a biped; ceiling 2,200 triangles. Rules: `bakery.plush_static`,
`bakery.plush_balance`, `bakery.plush_soft`; values and failures: `disc.plush-velvet`. Check them on furniture with
`scripts/room_scene.py -- games/cozy_bakery/room_decor.json`. Walking plushies (`plush_walk_*`)
are one skinned mesh on the one skeleton in `lowpoly/rig.py`; build, rig, test
and export them with

```bash
blender -b --python REPO/scripts/build_plush.py -- plush_walk_bear --game cozy_bakery --export
```

**Rig in Studio first** (the user's preference; worked on the teddy): export with
`--plain REPO/exports/static/<game>/<Name>.glb`, upload and place it, then run
`auto_setup_avatar` with `setup_type "Development"`, `align_front_angle true`.
It returns an R15 character that plays Roblox's stock walk and idle. Say before
the upload that it also saves about 31 mesh and texture assets of its own on the
account. Set the walk's speed from the toy's real speed (graph note
`disc.plush-avatar-setup`). The Blender rig is the fallback.

Ears, tail and accessories don't move on the R15 rig, so the refined toddle uses the
Blender rig (`toddle()` with a `GAITS` entry per species). To show a walk, render `--stroll <folder>`
(its own run) and join the frames with `swift scripts/gif.swift <folder> out.gif 600`.

A new species is a recipe plus a `GAITS` entry and the joints that differ. Make its body
one continuous skin with `sewn.biped` (`lowpoly/sewn.py`). `plush_walk_bear` is the approved
reference for look, anatomy, rig and walk (`bakery.plush_canon`; plush section of STYLE.md):
keep its construction, give the animal its own silhouette, never a recoloured bear.
`plush_walk_rabbit` and `plush_walk_fox` show how: own skull and face panel, `sewn.blade` +
`sewn.leaf` ears, `sewn.brush` tail, `build=`, foot length, secondary-motion
entries in `GAITS`. Read the user's species rules first (`bakery.plush_species`): nameable from
the grey outline alone, bodies need not match. Markings that change along a limb use
`plush.felt(..., across=fn)` on a `fade` tile, so they never read as gloves or boots. No
eyebrows, stitches, seam lines or belly mark. Render `--poses out.png` (rest, walk, gestures,
joint extremes) and `--around <folder> --clip Walk|Wave|Cheer` (four sides) before showing it. Get
the user's yes on its neutral model before animating it. Compare a set with
`scripts/contact_sheet.py` (six views, `--grey` for shape alone) and
`scripts/room_scene.py` (the set in one room, lists items that cut into each other).

Pieces: `box(size, at, rot, color)`, `cylinder(r, h, sides, at, rot, color, r_top=)`,
`cone(r, h, sides, ...)`, `sphere(r, detail=0|1|2, at, scale, color)`,
`lathe([(r, z), ...], sides, ...)` (round food, bowls, cups; r=0 closes an end).
Also `smooth()` for curved pieces (rigid ones stay flat), `shade(k)` for how
much gradient a piece takes, `bevel(width, segments=2)` for soft parts,
`warp(fn)` to bend vertices (crimps, bulges), `prism(outline, holes=)` for flat
cut-outs (arched backs, hearts, scalloped aprons, leaves, bows), lathe
`squareness=` (cushions) and `arc=` with `cut_pattern=` (a halved berry),
`loft(rings)` for solids a lathe can't spin (croissant, coil, cake wedge),
`ramp_grid(name, fn(s, t, co, n))` to paint along a lathe or loft (`band(first,
last)` picks some of its rings), `ramp(name, fn)` and `pattern(name, cell=)` to paint a piece from the
palette's painted tiles (crusts, gingham, planks), `attach(name, at)` for seat,
tabletop and shelf points, and `p.category = "chair"` to use the game's
`category_budgets`.
Each acts on "the last piece" for: `jitter(amount, seed)`, `bevel(width)`,
`paint(color, up=0.7 | down=0.3 | where=fn)`, `move`, `rotate`, `scale`
(pass `piece="all"` for the whole prop). Low-poly rules (bakery games follow their guide instead: 10–40 sides, smooth curves): 5–8 sides,
`detail` 0–1, jitter instead of more geometry, overlap pieces rather than
joining them.

Style comes from the game's `"style"` in game.json: `gradient` (0 flat, 0.15–0.3
light top to dark bottom per piece; `gradient_span: "prop"` shades the whole
prop as one), `outline` (studs; a built-in black cartoon outline that doubles
triangles) and `outline_color`. Held or wall props call `p.pivot((x, y, z))`
at the grip or bracket; the export sidecar carries it as `pivot_offset_studs`.

`finish()` returns `{"ok", "tris", "budget", "size_class", "size_studs", "problems"}`.
Fix every problem and rebuild until `ok` is true (it also catches pieces that float free, extra UV sets and UVs outside 0-1). Budgets are per size class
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

If the game has a `games/<game>/style.json` baseline and you changed a recipe,
the palette or `lowpoly/`, check what moved (no lights or cameras involved):

```bash
blender -b --python REPO/scripts/style_check.py -- --game cozy_bakery
```

"look" means show the user that prop; it never means good or bad. Run it with
`--accept` only after the user approves the new look.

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
`get_permissions` that `asset:read`/`asset:write` are allowed. `REPO/exports`
and `REPO/games` must be shared in Studio (Start Page › MCP › Permissions ›
Local File Access). `upload_directories` can read `[]` even when they are, so
go by whether the upload is refused ("not a file or inside a directory
shared"); then ask the user to add the folder. Don't copy files elsewhere.

If every Open Cloud call fails with "Header x-api-key has a value too long",
the experience allows too many scopes for its token (seen with 110). Ask the
user to give that experience its own shorter list on the same page;
`asset:read` and `asset:write` are enough for this skill.

Ask the user before each upload, naming what will be uploaded. Never
re-upload to get past a pending moderation state.

Creator: from `execute_luau`, `game.CreatorType`/`game.CreatorId` (use
`groupId` for group-owned places, otherwise the `userId`).

**Palette (once per sheet; extra sheets are under `roblox.sheets`):** if `games/<game>/game.json` has no
`roblox.palette_image_asset_id`, or its `roblox.palette_hash` differs from
`lp.Palette("<game>").content_hash()`, upload `games/<game>/palette.png` with
`assetType "Image"`, poll the operation, then save both values (record each prop's asset ID under `roblox.props` too):

```python
cfg = lp.config.load_game("default")
cfg["roblox"].update(palette_image_asset_id="<id>", palette_hash=lp.Palette("default").content_hash())
lp.config.save_game(cfg)
```

**Painted props** (sidecar `texture` is set): upload that picture as an Image instead of
using a palette sheet, and give its id to `place_prop.luau` as `paletteTextureId`.

**Prop:** upload the GLB with `assetType "Model"` via `open_cloud_invoke`
(`POST /assets/v1/assets`, file field `fileContent`), poll
`GET /assets/v1/operations/<id>` until `done`, and check
`moderationResult.moderationState`.

## 6. Insert and repair

1. `insert_asset(assetId, assetType "Model", assetName "<name>", parentPath "game.Workspace", datamodel_type "Edit")`.
2. Read `REPO/studio/place_prop.luau`, fill in its `CONFIG` table from the
   insert result (`insertedInstances[1].fullPath`), the sidecar JSON and
   game.json (`paletteTextureId = "rbxassetid://<palette id>"`, and
   `material` from `style.material` if set), and run it
   with `execute_luau` (`datamodel_type "Edit"`). It applies the palette
   texture, anchors, sets cheap collision, fixes scale, sets the pivot
   (`pivotOffset` from the sidecar's `pivot_offset_studs`), files the master in
   `ServerStorage.LowPolyProps.<game>` and places one copy in front of the
   camera.
3. Check its report, then take one `screen_capture` aimed at `placedAt`.
   If the prop comes in turned, set `yawCorrection` (and note the value in
   `SPEC.md` so later props reuse it).

Uploads come in as packages; the script unlinks them, so the repair can't be
undone by a package update. The uploaded asset itself stays unrepaired: to use
a prop elsewhere, copy the master or run the script again. Measured on six
props and five two-mesh pieces of furniture: scale is exact, normals stay smooth, and
with `yawCorrection` 0 the Blender front (-Y) faces Roblox's -Z. To place several props, set
`placeCopy = false` and lay copies out yourself, or they land on one spot. Clone
them in a later `execute_luau` call: a clone made in the same step as the repair
loses its `CollisionFidelity`.

## 7. Report

Say what was built (recipe, seed, triangles, size), the asset IDs created,
where the prop is in the place, and anything left unfixed.
