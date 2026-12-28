# Handoff: from asset pipeline to building the game

Written 2026-12-22. The game is **Build a Plushie Factory** (technical id
`cozy_bakery`, aliases `plushie_factory`, `bpf`). Until now the work was the
model pipeline and its rules. Since then the game itself is being built from the
**user's own master plan v2**, in its own project next to this repo:
`../build-a-plushie-factory` (state in its `GAME.md`). The plan is in the graph as
`bakery.factory_plan`; follow it and don't write a competing one.

## Where things are

| What | Where |
| --- | --- |
| Repo | `/Users/sabrina.brinker/Claude Code/Blender and Roblox MCPs/low-poly-models`, branch `main`, no remote |
| Knowledge graph, readable notes | `knowledge/corpus/*.md` (source of truth, 457 notes) |
| Knowledge graph, built | `knowledge/graph.json` (3,836 edges); 3D viewer `knowledge/viewer/index.html` |
| How to develop a Roblox game | `knowledge/MODEL.md`, and the skills `roblox-game-dev` and `roblox-verify` |
| Art direction | graph note `bakery.plushie_factory` first, then `references/STYLE.md` |
| Interface | `references/ui-standards.md`, graph notes `bakery.ui_standards` and `bakery.ui_typography` |
| Asset IDs, palettes, budgets | `games/cozy_bakery/game.json` |
| Luau for furniture | `studio/` (`FurniturePhysics`, `FurnitureColors`, `NoLadderClimb`, `place_prop`) |
| Test place | Roblox Studio, "build experiments", placeId 108770717925033 |

Query the graph instead of reading it whole:

```bash
/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 knowledge/kg.py query "<question>"
```

```bash
python3 knowledge/brief.py "<asset>" --game plushie_factory
```

## State of the repo

- Everything up to this handoff is committed on `main` (2026-12-22). There is no
  remote, so this folder is still the only copy. Exports and palette images are left
  out by `.gitignore`; recipes and scripts rebuild them.
- The latest commit covers: bakery goods, plush toys and their rig, furniture, the Plushie
  Factory art direction, the Luau modules, and graph notes 24 to 33.
- Plugin `lowpoly-props` 0.21.0 is installed from this repo.
- Graph checks, the 16 brief tests and the catalog passed on 2026-12-22.
- There is **no game project yet**: no `GAME.md`, no Rojo project, no gameplay code.

## Assets ready to use

| Group | Look | In Roblox |
| --- | --- | --- |
| Six baked goods | done | uploaded, in the test place |
| Cottage chair and table | approved | uploaded, in the test place |
| Walking teddy | approved, locked | uploaded, rigged by Studio, in the test place |
| Walking rabbit and fox | approved, locked | not uploaded |
| Narwhal, penguin, cat (static) | version 5, awaiting review | not uploaded |
| Dining chair, square table, short shelf, basket | approved | uploaded and tested, in the test place |
| Armchair | refit awaiting review | uploaded and tested, in the test place |

The test place is saved as version 12 and not published. It holds:

- `ServerStorage.LowPolyProps.cozy_bakery`: master copies of the foods and furniture;
- `ReplicatedStorage`: `FurniturePhysics`, `FurnitureColors`;
- `StarterPlayer.StarterCharacterScripts`: `NoLadderClimb`.

## What the game code can rely on

- `FurniturePhysics`: `build`, `decor`, `placeOn`, `isFree`, `snap`, `find`,
  `problems`. Run placement checks on the server; clients only preview.
- `FurnitureColors.bind(model)` follows the attributes `PrimaryColor` and
  `AccentColor`. Bind on the server so every player sees the colour.
- Furniture faces -Z, with its pivot on the floor in the middle of its footprint.
  Footprints are in half studs (our choice, not confirmed by the user).
- Seats are not created: add a `Seat` at the `SeatAnchor` attachment.
- Decorations don't follow furniture that is moved later. Store them as
  furniture, surface and offset if they should.
- Details: `disc.furniture-real-meshes`, `art.furniture-physics`,
  `art.furniture-colors`, `disc.ladder-climb`.

## Outstanding

Waiting on the user:

1. Studio access to API services for the game (File > Experience Settings > Security), so saving
   and rejoining can be tested. The toy shop itself is approved in Studio and locked (model
   135106435096734, `disc.toy-shop-in-studio`). Which building comes next is the user's choice.
2. Which model is sold as the Classic Bear, and what to do with the recipe animals nobody
   has made (`bakery.factory_recipes`).
3. Review of the refitted armchair (`references/furniture-pilot-studio.jpg`).
4. Review of the narwhal, penguin and cat (`references/plush-decor-views.jpg`).
5. The main HUD was approved, then rearranged at the user's request with a toolbar (2026-12-22). Its seven pictures
   are uploaded (`game.json`, `roblox.ui`) and the place is saved. Left: item pictures for the toolbar, and which screen comes next. Rules: `references/ui-standards.md`.
   Buildings are paused.
6. The axolotl, frog, seal, duck, piglet and hedgehog are approved, locked and exported
   (2026-12-24, `art.plush.decor-six`). Garden Frog, Picnic Duck,
   Shortcake Piglet and Flower Hedgehog are painted on them and approved too (`references/plush-decor-four-designs.jpg`).
   A sheep (`recipes/plush_decor_sheep.py`, `references/plush-decor-sheep-shape-paint.jpg`) is approved, locked and exported too.
   All seven models and thirteen pictures are uploaded and in the game (the plain white sheep's picture is not used). The game's Ribbon Lamb, Strawberry Sheep and Lavender Sheep
   are painted on it and approved (`references/plush-decor-three-sheep.jpg`).

Asset work not started; pick it up only when the game needs it:

- the other 15 pieces of the furniture library;
- factory machines (rules in `bakery.machinery`).

Known gaps:

- The default lighting makes colours paler than in Blender. Set the shop's
  lighting before judging or changing textures (`disc.studio-paler`).
- The muffin (1.32 studs) doesn't fit the shelf's upper gap (1.22).
- Avatars can step onto seats and walk across the basket.
- Not tested: phones, other avatar sizes, a full shop, a published server.

## Standing rules from the user

- Uploads are permanent: ask before each one. Saving or publishing the place, and
  each commit, needs its own request.
- One Blender at a time, only through `scripts/blender_queue.sh`; parallel renders
  crashed this 8 GB laptop. Never close the user's own Blender window.
- Approved assets stay as they are: targeted fixes only. The references are for
  style; make original designs and copy no Animal Crossing assets or systems.
- Catalog every discovery, script, skill and protocol in the graph and screen it
  for leads. A Stop hook checks this.
- Ask before installing tools. No subagents unless the user asks.
- Never move files to get around Studio's upload folders, and never upload again
  to get past moderation.
- Keep personal details out of notes, commits and outside requests.
