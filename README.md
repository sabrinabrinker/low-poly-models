# Low-Poly Props for Roblox

A Claude Code plugin for making low-poly props in Blender and putting them
into Roblox Studio. Claude builds each prop procedurally from a small Python
library, checks it, exports a GLB, uploads it, and repairs it in the open
place. See [SPEC.md](SPEC.md) for the design decisions.

## How it works

1. **Build:** `lowpoly` (Python, runs inside Blender) turns short calls like
   `p.cone(r=3, h=4, color="leaf")` into one flat-shaded mesh. Saved recipes
   in `recipes/` make variations from a seed: `lp.recipe("pine_tree", seed=3)`.
2. **Color:** every face is UV-mapped onto a swatch in one small palette
   image per game (`games/<game>/palette.json` → `palette.png`). One texture
   upload per game, one draw call per prop.
3. **Check:** triangle budget for the prop's size class, closed geometry,
   every face painted, transforms applied, origin at bottom center.
4. **Export:** `exports/glb/<game>/<Name>.glb` (no images) plus a `.json`
   sidecar with the expected size.
5. **Studio:** upload through Open Cloud (with your approval), insert, then
   `studio/place_prop.luau` applies the palette texture, anchors, sets cheap
   collision, fixes scale, files the master in
   `ServerStorage › LowPolyProps › <game>` and places one copy in view.

## Install the plugin

```bash
claude plugin marketplace add "/Users/sabrina.brinker/Claude Code/Blender and Roblox MCPs/low-poly-models"
```

```bash
claude plugin install lowpoly-props@lowpoly-local
```

Then ask Claude for a prop, e.g. "make three variations of a snowy pine tree
for my game". Claude needs the Blender MCP (add-on running) and, for upload,
the Roblox Studio MCP with `asset:read`/`asset:write` allowed and this repo's
`exports` and `games` folders added under Studio's Assistant Settings ›
MCP Permissions › Local file access.

## Layout

| Path | What it is |
| --- | --- |
| `lowpoly/` | The Blender library: `Prop`, `recipe`, `check`, `export`, palettes, game config |
| `recipes/` | Saved prop recipes (`pine_tree`, `rock`, `crate`, `barrel`, `round_tree`, `sword`) |
| `references/` | `STYLE.md`: the reference packs the user chose for models, UI and effects, and the rules taken from them |
| `games/<game>/` | `game.json` (budgets, Roblox asset IDs) and `palette.json` per game |
| `exports/glb/` | Exported GLBs and sidecars |
| `studio/place_prop.luau` | Post-insert repair and placement script |
| `skills/lowpoly-props/` | The skill that tells Claude the workflow |
| `skills/roblox-game-dev/` | The game-development skill: phases, the build-and-verify loop, approvals, a `GAME.md` brief template |
| `skills/roblox-game-dev/template/` | The game scaffold: Rojo project, strict Luau config, shared runtime modules (`Loader`, `Cleanup`, `Tags`, `PlayerScope`, `RateLimit`, `Remotes`) and a Lune test harness |
| `skills/roblox-game-dev/scripts/` | `new_game.py` (scaffold a game), `push.py` (send changed scripts to Studio, with drift protection), `check.sh` (format, lint, strict types) |
| `skills/roblox-verify/` | The verification skill: scripted playtests, and read-only Studio scripts (`snapshot`, `audit`, `logs`, `probe`) |
| `skills/roblox-verify/scripts/baseline.py` | Records audits and probes per build and flags regressions |
| `hooks/` | Automations: check every Luau edit, ask before permanent Roblox actions, brief each session from `GAME.md`, keep the knowledge graph's catalog complete |
| `knowledge/` | The research knowledge graph (`kg.py`), its viewer, `catalog.py` (artifact coverage) and `MODEL.md`, the development model the game skill follows |
| `scripts/build_prop.py` | Build or export recipes without opening Blender |

## Automations

The plugin's hooks run without being asked:

| Hook | When | Does |
| --- | --- | --- |
| `luau_after_edit.py` | After Claude edits a `.luau` file (or a `.lua` file in a Rojo project) | Formats with StyLua, lints with selene and type-checks with luau-lsp. Problems go back to Claude straight away |
| `roblox_guard.py` | Before any Roblox Studio MCP call | Asks you before anything that can't be undone: non-GET Open Cloud calls, image uploads, place saves, and Luau that writes data stores, publishes, creates assets, teleports players or prompts purchases |
| `game_brief.py` | When a session starts in a game folder | Tells Claude the game, the next open milestone in `GAME.md`, and the latest audit, and to log discoveries in `.roblox/discoveries.md` |
| `catalog_check.py` | When Claude is about to stop in this repository | Runs `knowledge/catalog.py scan`; if a file has no knowledge-graph note, changed since the last stamp, or a note points at a missing file, it stops Claude once to catalog it and screen its leads (`MODEL.md` 5.6) |

## Start a game

```bash
/usr/bin/python3 skills/roblox-game-dev/scripts/new_game.py ~/Games/my-game --name "My Game" --git
```

## Without Claude

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --python scripts/build_prop.py -- --all --export
```

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --python scripts/build_prop.py -- rock --seed 4 --param moss=True --export
```

New game with its own palette: in Blender, `lp.new_game("my_game")`, then
edit `games/my_game/palette.json`.
