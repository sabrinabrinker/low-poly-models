# This repository's own toolkit (artifacts)

Catalog of everything built in this repository. Each note has `kind: artifact`,
`path:` (repo files it covers), `based_on:` (research notes it applies) and
leads that came from screening it. `knowledge/catalog.py scan` lists files with
no note here; `kg.py screen` matches the leads against the graph.

## art | The low-poly-models toolkit
kind: artifact
topic: Our toolkit
depth: 0
parent: -
path: SPEC.md
sources: repo:SPEC.md ; repo:README.md
tags: toolkit, plugin, catalog, claude code, roblox, blender
based_on: llm, gd.pipeline
leads: How can a Claude Code plugin be developed without reinstalling after every edit?

The repository is one Claude Code plugin (lowpoly-props, local marketplace lowpoly-local) with three skills: lowpoly-props for palette-coloured static props built in Blender, roblox-game-dev for building whole games phase by phase, and roblox-verify for proving changes in Studio. Around them sit a Blender Python library, recipes, Studio Luau scripts, a game scaffold, Studio push and audit tools, three hooks, and this knowledge graph. SPEC.md records the requirements interview of 2026-12-20: LLM-first, static props only in v1, one palette texture per game, building blocks plus seeded recipes, automatic upload, insert and repair with the user approving each upload, triangle budgets by size class (small under 4 studs 200 triangles, medium 4 to 16 studs 800, large 2,500), master copies in ServerStorage.LowPolyProps. Since 2026-12-21 the cozy_bakery game also has walking plush toys, one skinned mesh on one shared skeleton, at the user's request (art.lowpoly.rig); every other prop is still static.

## art.lowpoly.prop | Prop building blocks (lowpoly/prop.py)
kind: artifact
topic: Our toolkit
depth: 1
parent: art
path: lowpoly/prop.py ; lowpoly/__init__.py
sources: repo:lowpoly/prop.py
tags: blender, bmesh, building blocks, low-poly, flat shading, palette uv
based_on: bl.bmesh, bl.flatshade, bl.uv.collapse, bl.facelayer, gd.seeds, ref.traits, ref.adventure, ref.arsenal
leads: How do Blender add-ons for procedural low-poly assets structure their building blocks?

A Prop collects boxes, cylinders or frustums, cones and icospheres into one bmesh in studs (1 Blender unit = 1 stud, Z up, front faces -Y), tagging every face with a palette colour in a face layer. Pieces can be jittered (deterministic per seed, stable vertex order), bevelled with one segment, repainted by normal direction (`paint(up=0.7)` colours upward faces), moved, rotated and scaled. `finish()` builds one flat-shaded object, collapses each face's UVs onto its swatch centre in the game's palette image, applies transforms, puts the origin at the bottom centre and runs the checks. The package entry point offers `reload()`, `recipe(name, seed, **params)` and `recipes()`. Since 2026-12-21 it follows the game's style: with a gradient each face's UVs take its height within its piece (a per-face piece layer records which piece), an outline adds an inverted hull of pushed-out, flipped faces kept off the ground, and pivot(at) records a grip, hinge or bracket for Studio. For the cozy bakery guide it gained lathe(profile) for round solids from an (r, z) profile, warp(fn) to bend vertices (crimps, bulges), bevel segments for soft parts, per-piece smooth() with Blender's sharp-from-angle pass keeping creases crisp, per-piece shade(k) for how much gradient a piece takes, attach(name, at) for named attachment points, and p.category to pick a category budget. finish() removes an orphan mesh of the same name first so the new mesh keeps the prop's name. For the low-poly-not-low-detail brief it added prism(outline, holes), lathe squareness and arc with cut_pattern, ramp(name, fn) and pattern(name, cell, angle) for the palette's painted tiles, and a bevel that skips flat edges. For the baked goods it added loft(rings), a solid skinned over any closed cross-sections; the last lathe or loft keeps a grid (position around, position along, ring number per vertex), so ramp_grid(name, fn) paints along the form and band(first, last) picks some of its rings. The package also exports food (see art.lowpoly.food). For the plush toys a recipe can name a second palette sheet (SHEET), bind(weights) gives the last piece bone weights (at most four per vertex, normalised, written as vertex groups by finish()), and keep_origin keeps the modelled ground point as the origin instead of the bounding-box centre. A recipe can set p.painter; finish() then lets it unwrap and paint the finished mesh (art.lowpoly.velvet) before the checks.

## art.lowpoly.checks | Pre-upload checks (lowpoly/checks.py)
kind: artifact
topic: Our toolkit
depth: 1
parent: art
path: lowpoly/checks.py
sources: repo:lowpoly/checks.py
tags: checks, triangle budget, manifold, validation gate, pre-upload, floating pieces, uv
based_on: gd.gates, gd.floating, asset.specs, llm.budget
leads: Does Roblox report a mesh's triangle count after import so pipeline checks can be compared with it?

Cheap checks that return a compact dict so Claude can read the result in a few tokens before any permanent upload: triangle count against the size-class budget, non-manifold and loose geometry, every face painted with a palette colour, transforms applied, origin at bottom centre, and size in studs. A failing report stops the pipeline before export. This is the first rung of the asset verification ladder; the Studio repair step is the second. A prop with a category that the game's category_budgets lists uses that budget instead of its size class. It also fails on pieces that float free of the rest, on anything but one UV set, and on UVs outside 0-1, and it reports zero-area triangles without failing them. A prop with its own painted picture (art.lowpoly.velvet) passes on its LP_Paint material instead of palette swatches.

## art.lowpoly.palette | Palette images (lowpoly/palette.py)
kind: artifact
topic: Our toolkit
depth: 1
parent: art
path: lowpoly/palette.py
sources: repo:lowpoly/palette.py
tags: palette, swatches, png, texture atlas, content hash
based_on: perf.palette, bl.palette-design, perf.mipmaps, asset.texres, ref.traits, bl.uv.gradient
leads: How does Roblox compress uploaded images, and can compression shift small palette swatch colours?

A Palette is a set of named sRGB colours laid out as square swatches in one small PNG per game (games/<game>/palette.json to palette.png). It gives each colour's swatch-centre UV (Blender convention, v up), writes the PNG without any bpy dependency, and hashes its content so a changed palette is noticed before re-upload. Every prop of a game maps onto the same image: one texture upload per game and good batching. With a game style gradient each swatch shades from lighter at the top to darker at the bottom, with 4 px flat rows at each end so mipmaps and compression stay inside the swatch; uv(idx, t) picks a height in the swatch and the content hash includes the gradient. Palettes with painted ramps and patterns grow to 512 px (see art.lowpoly.tiles); swatch UVs scale into the top-left quarter. Unused space beside a tile repeats that tile's edge, and the content hash carries a layout number so a palette whose tiles moved is uploaded again. A game can hold more than one image: Palette(game, sheet) reads the file named under "sheets" in game.json and writes palette_<sheet>.png, so a new set of colours never changes an image that is already uploaded. New tiles: weave (basket work) and hearts.

## art.lowpoly.config | Per-game config and size classes (lowpoly/config.py)
kind: artifact
topic: Our toolkit
depth: 1
parent: art
path: lowpoly/config.py ; games/default/game.json ; games/default/palette.json
sources: repo:lowpoly/config.py
tags: config, game.json, budgets, size class, asset ids
based_on: gd.meta, perf.memory
leads: What triangle and texture budgets do shipped Roblox games use per prop?

Each game lives in games/<game>/ with game.json (triangle budgets per size class, the palette's uploaded asset ID, other Roblox IDs) and palette.json. Missing games fall back to games/default. `new_game` copies another game's palette and the default budgets; `size_class` maps a prop's largest dimension in studs to small, medium or large and its triangle budget.

## art.lowpoly.exporter | GLB export with sidecar (lowpoly/exporter.py)
kind: artifact
topic: Our toolkit
depth: 1
parent: art
path: lowpoly/exporter.py
sources: repo:lowpoly/exporter.py
tags: export, glb, gltf, sidecar, json
based_on: asset.export, asset.gltf-hierarchy, bl.flatshade.export, rbx.mcp.minimise-uploads, ref.arsenal
leads: Which glTF export options does the Roblox importer honour or ignore?

Exports one prop as a GLB to exports/glb/<game>/<Name>.glb with no images (the palette is applied after insert, so uploads never create extra image assets), plus a JSON sidecar holding what the Studio repair step checks against: expected size in studs, triangle count, recipe, seed and size class. The sidecar also carries pivot_offset_studs (the authored pivot as an offset from the MeshPart's bounding-box centre, in Roblox axes) and outline_studs. It also carries the prop's category and its named attachments as offsets from the bounding-box centre in Roblox axes. The sidecar names the palette sheet a prop is painted from, so the Studio repair step can be given the right image; a prop with its own painted picture names that file under `texture` instead.

## art.recipes | Saved prop recipes (recipes/)
kind: artifact
topic: Our toolkit
depth: 1
parent: art
path: recipes/pine_tree.py ; recipes/rock.py ; recipes/crate.py ; recipes/barrel.py
sources: repo:recipes/
tags: recipes, seeded variation, pine tree, rock, crate, barrel
based_on: llm.recipes, gd.seeds, perf.variety, perf.variants
leads: How many seeded variants of a prop does a scene need before repetition stops being noticed?

Four seeded, parameterised recipes, each a short `build(seed, **params)` that calls the building blocks: pine_tree (hexagonal trunk with stacked, slightly jittered cones), rock (squashed, jittered icosphere), crate (bevelled box with a darker frame on every edge) and barrel (bulging 8-sided body with two metal hoops). A prop that turns out well becomes a recipe, so the library grows without bloating Claude's context: recipes are called by name, not re-read.

## art.build-prop | Headless recipe builds (scripts/build_prop.py)
kind: artifact
topic: Our toolkit
depth: 1
parent: art
path: scripts/build_prop.py
sources: repo:scripts/build_prop.py
tags: headless blender, batch, ci, background mode
based_on: blmcp.cli, blmcp.batch
leads: Can Blender run headless in GitHub Actions to check recipes on every commit?

Builds and optionally exports recipes in background Blender, without the window or the MCP: `blender -b --python scripts/build_prop.py -- pine_tree --seed 3 --param height=12 --export`, or `--all --export` for every recipe. Prints one JSON check report per prop and exits 1 if any prop fails its checks, so it can gate batch builds. With --all it skips recipes whose colours the chosen game's palette lacks.

## art.place-prop | Post-insert repair in Studio (studio/place_prop.luau)
kind: artifact
topic: Our toolkit
depth: 1
parent: art
path: studio/place_prop.luau
sources: repo:studio/place_prop.luau
tags: studio, repair, insert_asset, texture, collision, serverstorage library
based_on: asset.importer, asset.collision, perf.collision, rbx.library, asset.lod, ref.arsenal
leads: Can AssetService or EditableMesh APIs do the post-insert repair without inserting a full model?

Run with execute_luau (Edit) after insert_asset, with CONFIG filled from the sidecar, the insert result and game.json. It removes the PackageLink and the extra nested Model that uploads come with. Every MeshPart gets the shared palette TextureID, white Color, the game's material (style.material in game.json, SmoothPlastic by default), no SurfaceAppearance, single-sided rendering, anchoring and cheap collision (Box for small props and furniture with physics, Hull otherwise). The turn that insert_asset adds is cleared from all parts together, the model is optionally yaw-corrected, scaled to the expected height, filed as the master copy in ServerStorage.LowPolyProps.<Game> (replacing one of the same name), and one copy is placed on the ground in front of the camera. Returns a small report. For recolourable furniture, CONFIG.tint gives parts named Primary or Accent a TintMask SurfaceAppearance with the colour map, roughness map and tint, and the model its PrimaryColor and AccentColor attributes (disc.furniture-recolor); a SurfaceAppearance with the same maps already in the library is copied instead of made anew, so that Studio makes one texture pack at most. Used on the five uploaded pilot pieces (disc.furniture-real-meshes). For furniture, CONFIG.physics (the sidecar's physics block) makes it call FurniturePhysics, so the meshes stop colliding and boxes, footprint and surfaces are built (art.furniture-physics). Furniture attachments are measured from the pivot, all others from the box centre. It sets the pivot (bottom centre, or the sidecar's pivotOffset) on the PrimaryPart's PivotOffset, and places the copy so its bottom, not its pivot, rests on the ground. It creates the sidecar's attachments (SeatAnchor, TableTop and the like) as Attachments on the model's largest part and lists them in the report. The placed copy is compared with the master, because a clone made too early loses its collision setting (disc.collision-clone).

## art.skill.lowpoly | lowpoly-props skill
kind: artifact
topic: Our toolkit
depth: 1
parent: art
path: skills/lowpoly-props/SKILL.md
sources: repo:skills/lowpoly-props/SKILL.md
tags: skill, workflow, blender mcp, studio mcp, upload approval
based_on: rbx.mcp.opencloud, rbx.mcp.permissions, rbx.mcp.moderation, blmcp.tools, bl.ai-vs-code, ref.traits
leads: How do Claude Code skills decide when to load, and how can a skill description be tuned to trigger reliably?

The workflow Claude follows for a prop: load the library in Blender through the Blender MCP, build from a recipe or building blocks, read the check report, export, ask the user before each permanent upload, upload through Open Cloud, insert, run place_prop.luau, and save good props as recipes. It never uses paid mesh generators, and it points Claude at the source repository when it runs from the read-only plugin cache. It sends Claude to references/STYLE.md before any new recipe or palette and documents the game style (gradient, outline) and p.pivot. New recipes made in this repository get an artifact note too. It lists the bakery building blocks (lathe, smooth, shade, warp, attach, category) and sends bakery work to the cozy bakery guide and game. It also lists prism, ramp and pattern, and points bakery work at STYLE.md's low-poly-is-not-low-detail rules. It lists loft, ramp_grid and band, and requires lowpoly/food.py for every new baked good. Before building it now asks brief.py what the graph knows about the asset, and after changing a look it runs the style check. It also covers plush toys: the shared look, the second palette sheet, the walking-plush build script, and the contact sheet and room scene for reviewing a set. It says to run one background Blender at a time (disc.one-blender).

## art.skill.gamedev | roblox-game-dev skill
kind: artifact
topic: Our toolkit
depth: 1
parent: art
path: skills/roblox-game-dev/SKILL.md
sources: repo:skills/roblox-game-dev/SKILL.md
tags: skill, phases, exit gates, verification ladder, approvals, protocol
based_on: llm, llm.budget, rbx.agentcontext, gd.greybox, rbx.bp, ref.ui, ref.fx
leads: How do other coding-agent frameworks define phase gates and retry caps for long projects?

The protocol for building a whole game: orient (GAME.md, list_roblox_studios, best-practices.json, Roblox skills, the knowledge graph), work in phases 0 to 8 with machine-checkable exit gates, and run every task through one loop: reuse first, act through the right tool, verify cheapest first (static checks, offline tests, then the roblox-verify ladder), retry at most three times, commit only if allowed. It fixes the architecture rules (one Server and one Client entry Script, everything else ModuleScripts with start(), strict Luau, tags instead of scripts in models, Server Authority for movement that matters, Input Action System, streaming on) and the actions that need the user's yes. Its polish phase points to references/STYLE.md for UI and effects. Its report step asks for discoveries in .roblox/discoveries.md.

## art.brief | GAME.md brief template
kind: artifact
topic: Our toolkit
depth: 2
parent: art.skill.gamedev
path: skills/roblox-game-dev/brief-template.md
sources: repo:skills/roblox-game-dev/brief-template.md
tags: game brief, design document, milestones, budgets, checkable outcomes
based_on: rbx.agentcontext, gd.greybox
leads: What do full game design documents contain that a one-page agent brief leaves out?

The one-page brief every game starts from: pitch, core loop, players and platforms, architecture, milestones and budgets. Milestones sit in a table with a Status column (`[ ]` or `[x]`) and a "done when" outcome that a script can check, such as "scripted playtest: character walks to X, presses E, attribute Y becomes Z". The session-start hook reads the first open row.

## art.check-sh | Static checks (scripts/check.sh)
kind: artifact
topic: Our toolkit
depth: 2
parent: art.skill.gamedev
path: skills/roblox-game-dev/scripts/check.sh
sources: repo:skills/roblox-game-dev/scripts/check.sh
tags: stylua, selene, luau-lsp, rojo sourcemap, static analysis
based_on: rbx.types, rbx.types.agents, rbx.rojo
leads: Can selene lint for deprecated Roblox APIs from the best-practices list?

`check.sh <project> [src]` runs `stylua --check`, selene (writing selene.toml with std roblox if missing), then `rojo sourcemap` and `luau-lsp analyze` with the Roblox definitions, so strict types know the data model. It prints only problems and a one-line summary and exits non-zero on any failure. Tested on deliberate type errors, format diffs and unused variables.

## art.new-game | Game scaffolder (scripts/new_game.py)
kind: artifact
topic: Our toolkit
depth: 2
parent: art.skill.gamedev
path: skills/roblox-game-dev/scripts/new_game.py ; skills/roblox-game-dev/template/default.project.json
sources: repo:skills/roblox-game-dev/scripts/new_game.py
tags: scaffold, template, rojo project, emitLegacyScripts, git
based_on: rbx.rojo, rbx.rojo.modes, rbx.locations, rbx.scriptsync
leads: How should Wally packages be added to the scaffold without breaking type checking?

`new_game.py <folder> --name "X" [--git]` copies the template into an empty folder (it refuses a non-empty one), renames gitignore.txt, substitutes the name, writes GAME.md and prints JSON with the files and next steps. The Rojo project maps src/shared to ReplicatedStorage.Shared, src/client to ReplicatedStorage.Client and src/server to ServerScriptService.Server, with `emitLegacyScripts: false` so .server.luau and .client.luau files become Scripts with RunContext, and strict .luaurc, selene.toml and stylua.toml. Tested end to end: clean checks, 4 of 4 Lune tests, `rojo build`, git init.

## art.push | Incremental Studio push with drift protection (scripts/push.py)
kind: artifact
topic: Our toolkit
depth: 2
parent: art.skill.gamedev
path: skills/roblox-game-dev/scripts/push.py
sources: repo:skills/roblox-game-dev/scripts/push.py
tags: push, sync, execute_luau, drift, fnv hash, rojo sourcemap
based_on: rbx.mcp.harness, rbx.scriptsync, rbx.sync-vs-rojo-assets, disc.source-roundtrip
leads: Does Studio expose when or by whom a script was last edited, so drift can be attributed?

Sends a Rojo project's scripts into the open place without the Rojo plugin. The instance tree comes from `rojo sourcemap`; scripts whose file hash differs from the last confirmed push (plus their ancestor scripts) go into a Luau payload at .roblox/push.luau, which Claude runs with execute_luau and whose JSON result `push.py --confirm` records. Before overwriting, the payload hashes the Source in Studio with the same 32-bit FNV-1a as Python; a mismatch means someone edited it in Studio, so it is reported as drift and left alone unless --force. Deleted files are removed only if Studio still holds exactly what was pushed. Verified live: full push, incremental push, and a hand edit in Studio kept.

## art.template | Game template runtime modules
kind: artifact
topic: Our toolkit
depth: 2
parent: art.skill.gamedev
path: skills/roblox-game-dev/template/src/server/init.server.luau ; skills/roblox-game-dev/template/src/client/init.client.luau ; skills/roblox-game-dev/template/src/server/Systems/Welcome.luau ; skills/roblox-game-dev/template/src/client/Systems/Hello.luau
sources: repo:skills/roblox-game-dev/template/
tags: template, entry scripts, systems, runcontext, example systems
based_on: rbx.locations, rbx.clientserver, rbx.tags
leads: How do popular Roblox frameworks such as Knit structure services and controllers, and what did the community move to after them?

Two entry Scripts (Server in ServerScriptService, Client in ReplicatedStorage with RunContext Client) each call `Loader.startAll(script.Systems)`. Example systems show the pattern: the server's Welcome listens to a rate-limited, validated "Hello" remote and greets players through PlayerScope; the client's Hello fires it. Verified in a live playtest: the valid message arrived, a second call inside the rate window and an over-long message were dropped.

## art.template.loader | Loader module
kind: artifact
topic: Our toolkit
depth: 3
parent: art.template
path: skills/roblox-game-dev/template/src/shared/Loader.luau
sources: repo:skills/roblox-game-dev/template/src/shared/Loader.luau
tags: loader, init, start, priority, systems, pcall
based_on: rbx.luau, rbx.types, disc.luau-sort-types
leads: Should a system loader detect circular requires and slow init functions?

`startAll(container)` requires every ModuleScript, sorts by `priority` (lower first) then name, runs every `init()` in order, then each `start()` in its own thread, all under pcall so one failing system warns and the others still run. Returns systems by name. Verified live: order A.init, B.init, A.start, B.start, with a module that errors on load skipped.

## art.template.cleanup | Cleanup module
kind: artifact
topic: Our toolkit
depth: 3
parent: art.template
path: skills/roblox-game-dev/template/src/shared/Cleanup.luau
sources: repo:skills/roblox-game-dev/template/src/shared/Cleanup.luau
tags: cleanup, maid, janitor, trove, connections, memory leaks
based_on: perf.scripts, perf.memory
leads: How do Maid, Janitor and Trove differ, and which edge cases do they handle that a minimal cleanup misses?

An undo bag: `add` functions, threads, connections and instances; `clean` undoes them newest first (functions under pcall, threads cancelled, connections disconnected, instances destroyed) and leaves the bag reusable. Verified live.

## art.template.tags | Tags module
kind: artifact
topic: Our toolkit
depth: 3
parent: art.template
path: skills/roblox-game-dev/template/src/shared/Tags.luau
sources: repo:skills/roblox-game-dev/template/src/shared/Tags.luau
tags: collectionservice, tags, observe, streaming, behaviour
based_on: rbx.tags, streaming
leads: Does instance streaming fire CollectionService instance-removed signals when tagged instances stream out?

`observe(tag, setup)` runs setup for instances already tagged and tagged later, and runs the undo function setup returns when the tag is removed or the instance leaves the data model. It reserves a slot while setup yields, so an instance removed mid-setup is undone straight away, and the returned stop function undoes everything. Verified live: existing and added instances seen, removal undone, nothing seen after stop.

## art.template.playerscope | PlayerScope module
kind: artifact
topic: Our toolkit
depth: 3
parent: art.template
path: skills/roblox-game-dev/template/src/shared/PlayerScope.luau
sources: repo:skills/roblox-game-dev/template/src/shared/PlayerScope.luau
tags: players, playerremoving, per-player state, cleanup
based_on: perf.scripts, perf.memory
leads: Are Player instances destroyed when players leave, and what does that change for per-player cleanup?

`observe(setup(player, scope))` gives each player a Cleanup scope, created on join (and for players already in the game) and cleaned on PlayerRemoving, so connections and player-keyed state never leak. Returns a stop function.

## art.template.ratelimit | RateLimit module
kind: artifact
topic: Our toolkit
depth: 3
parent: art.template
path: skills/roblox-game-dev/template/src/shared/RateLimit.luau ; skills/roblox-game-dev/template/tests/RateLimit.spec.luau
sources: repo:skills/roblox-game-dev/template/src/shared/RateLimit.luau
tags: rate limit, token bucket, remotes, security, pure luau
based_on: rbx.serverauth, perf.network
leads: What remote request rates does Roblox itself throttle, and what limits do exploit-hardened games use?

A token bucket per key: `new(rate, burst?, clock?)`, `allow(key, cost?)`, `forget(key)`. Pure Luau with an injectable clock, so it runs in Studio and in Lune tests; the spec covers burst, refill and per-key isolation.

## art.template.remotes | Remotes module
kind: artifact
topic: Our toolkit
depth: 3
parent: art.template
path: skills/roblox-game-dev/template/src/shared/Remotes.luau
sources: repo:skills/roblox-game-dev/template/src/shared/Remotes.luau
tags: remoteevent, remotefunction, unreliable, validation, networking
based_on: rbx.clientserver, perf.network, rbx.serverauth
leads: How do buffer-based networking libraries reduce remote bandwidth on Roblox?

Named remotes in ReplicatedStorage.Remotes: `event`, `unreliable` and `func` create them on the server and wait for them on the client (30 s timeout). Server-only `listen(name, {rate, burst, validate}, handler)` drops calls over the per-player rate and calls whose validator fails or errors, and forgets players when they leave.

## art.template.tests | Lune test harness
kind: artifact
topic: Our toolkit
depth: 3
parent: art.template
path: skills/roblox-game-dev/template/tests/run.luau
sources: repo:skills/roblox-game-dev/template/tests/run.luau
tags: lune, unit tests, offline tests, spec, harness
based_on: rbx.luau, llm.budget
leads: How do Jest-Lua or TestEZ tests run outside Studio, and could they replace the harness?

`lune run tests/run.luau [filter]` loads every `*.spec.luau` (shaped `return function(test, expect)`), with toBe, toEqual, toBeNear and toThrow, prints one line per failure and exits 1 on any. Pure-logic modules are tested offline in milliseconds, before any playtest.

## art.skill.verify | roblox-verify skill
kind: artifact
topic: Our toolkit
depth: 1
parent: art
path: skills/roblox-verify/SKILL.md
sources: repo:skills/roblox-verify/SKILL.md
tags: verification, playtest, ladder, console gate, probes, protocol
based_on: llm.playtest, rbx.playtestqa, rbx.mcpsubagent, gd.gates
leads: How do automated game-testing agents choose what to test after a change?

The verification protocol: code is in Studio (snapshot), clean start (logs on both sides), behaviour scripted from the milestone's "done when" with probes as assertions, the same at 50 to 150 ms simulated latency, stop the playtest, audit and baseline, then one screen capture only if the look matters. Claims are reported with the rung they reached.

## art.verify.audit | Place audit (studio/audit.luau)
kind: artifact
topic: Our toolkit
depth: 2
parent: art.skill.verify
path: skills/roblox-verify/studio/audit.luau
sources: repo:skills/roblox-verify/studio/audit.luau
tags: audit, instancing, collision, scripts in workspace, best practices, lint
based_on: perf.instancing, perf.collision, perf.humanoid, streaming, rbx.bp, rbx.joints
leads: Which Studio APIs let a script read memory by category or draw calls?

Read-only; returns stats (instances, parts, MeshParts, unique mesh and texture pairs and the instancing ratio, unanchored static parts, Precise collision, small parts casting shadows, shadowed lights, textures, ReplicatedStorage size, scripts and lines), workspace settings, and rule breaks with up to five examples each: scripts in Workspace, legacy wait/spawn/delay, ContextActionService, Motor6D C0/C1 writes, TouchEnabled checks, server tweens, non-strict files, streaming off. Verified on a deliberately bad fixture: every planted problem was reported.

## art.verify.logs | Console gate (studio/logs.luau)
kind: artifact
topic: Our toolkit
depth: 2
parent: art.skill.verify
path: skills/roblox-verify/studio/logs.luau
sources: repo:skills/roblox-verify/studio/logs.luau
tags: logservice, console errors, playtest gate
based_on: rbx.playtestqa, disc.loghistory-sides
leads: How long is LogService history kept, and does it include messages logged before a script asks?

Run in Server and then Client during a playtest: errors and warnings from that side's LogService history with Studio and plugin noise filtered out, plus the last lines. A milestone's "zero console errors" passes when both sides return no errors.

## art.verify.probe | Playtest probe (studio/probe.luau)
kind: artifact
topic: Our toolkit
depth: 2
parent: art.skill.verify
path: skills/roblox-verify/studio/probe.luau
sources: repo:skills/roblox-verify/studio/probe.luau
tags: probe, attributes, assertions, server stats, playtest
based_on: llm.playtest, rbx.playtestqa, perf.memory
leads: Can a script set Studio's network simulation, such as incoming replication lag, for latency tests?

Run in Server during a playtest: each player's position, health and attributes, the instances carrying the tags listed in WATCH_TAGS with their attributes, and server numbers (memory, physics FPS, heartbeat time, instance counts). Used as the assertion step of scripted playtests. Verified live.

## art.verify.snapshot | Place snapshot (studio/snapshot.luau)
kind: artifact
topic: Our toolkit
depth: 2
parent: art.skill.verify
path: skills/roblox-verify/studio/snapshot.luau
sources: repo:skills/roblox-verify/studio/snapshot.luau
tags: snapshot, data model map, tags, orientation
based_on: rbx.mcp.tools, rbx.mcpsubagent, disc.studio-tag-noise

A cheap map of the place for orientation: each game service's direct children with class and descendant count (DEPTH 2 adds grandchildren of folders and models) and the CollectionService tags used by instances in game services, skipping tags only Studio's own UI uses. Cheaper than walking the tree or a subagent exploration for the first look. Verified live.

## art.baseline | Audit and probe baselines (scripts/baseline.py)
kind: artifact
topic: Our toolkit
depth: 2
parent: art.skill.verify
path: skills/roblox-verify/scripts/baseline.py
sources: repo:skills/roblox-verify/scripts/baseline.py
tags: baseline, regression, performance budget, gate
based_on: gd.gates, perf.memory
leads: How do game studios set performance regression thresholds in automated builds?

`record` saves an audit or probe result under .roblox/audits/<time>-<kind>-<label>.json; `compare` diffs the two newest records of the same kind (or two named ones) and exits 1 on regressions: more unanchored parts, Precise collision or shadowed lights, a falling instancing ratio, growth beyond tolerance in instances, textures and replicated storage, new warn-level rules, or for probes memory, heartbeat and physics rate. Tested with a planted regression.

## art.hook.after-edit | After-edit Luau check hook
kind: artifact
topic: Our toolkit
depth: 1
parent: art
path: hooks/luau_after_edit.py ; hooks/hooks.json
sources: repo:hooks/luau_after_edit.py
tags: hook, posttooluse, stylua, selene, luau-lsp, automation
based_on: rbx.types.agents, rbx.types
leads: Is luau-lsp fast enough per edit on large projects, or does it need a persistent server mode?

A PostToolUse hook on Edit, Write and MultiEdit. For a .luau file (or .lua inside a Rojo project) it formats with StyLua, lints with selene and type-checks with luau-lsp against a fresh sourcemap, and returns problems on stderr with exit 2 so Claude fixes them at once. Skips missing tools; runs on macOS's system Python 3.9. Tested with clean files, type errors, lint warnings and a syntax error.

## art.hook.guard | Roblox permanent-action guard hook
kind: artifact
topic: Our toolkit
depth: 1
parent: art
path: hooks/roblox_guard.py
sources: repo:hooks/roblox_guard.py
tags: hook, pretooluse, permission ask, open cloud, datastore, safety
based_on: rbx.mcp.opencloud, rbx.mcp.moderation, rbx.mcp.permissions
leads: Which other Studio MCP actions are permanent or spend money, such as generation tools or insert_asset?

A PreToolUse hook on every Roblox Studio MCP tool. It answers "ask" (the user must approve) for non-GET Open Cloud calls, upload_image, save_place, and execute_luau code that writes data stores, touches MemoryStore, publishes or saves places, creates assets, teleports players, prompts purchases or sends HTTP out. Comments and long-bracket strings are ignored, so push.py payloads that merely contain such code don't trigger it. Tested with sample events.

## art.hook.brief | GAME.md session brief hook
kind: artifact
topic: Our toolkit
depth: 1
parent: art
path: hooks/game_brief.py
sources: repo:hooks/game_brief.py
tags: hook, sessionstart, additional context, milestones
based_on: rbx.agentcontext, llm.kg

A SessionStart hook: when the session starts in (or just below) a folder with GAME.md, it adds context naming the game, milestones done, the next open milestone and its "done when", the check and test commands, the latest audit record, and a reminder not to work around the other hooks. Silent elsewhere. It also tells Claude to log experiment findings in the game's .roblox/discoveries.md for cataloging.

## art.kg | Knowledge graph engine (knowledge/kg.py)
kind: artifact
topic: Our toolkit
depth: 1
parent: art
path: knowledge/kg.py
sources: repo:knowledge/kg.py
tags: knowledge graph, graphrag zero, tf-idf, lsa, louvain, retrieval
based_on: llm.graphragzero, llm.communities, llm.coverage, llm.eval, llm.kg
leads: How do agent memory systems decide when a stored note is stale and must be re-checked?

GraphRAG Zero style, with no LLM calls: notes in knowledge/corpus are embedded with TF-IDF folded into LSA, linked by cosine kNN, the research tree and e-means consensus edges, grouped with Louvain, and searched locally (MMR over neighbours), globally (one note per community) or routed through topic centroids. Commands: build, query, stats, refine, frontier, screen, check, validate. Notes can be research, artifact or discovery; artifacts link to the research they apply through `based_on` (implements edges). Notes can have a scope (one game's style; `query --game` leaves out other games' notes), and typed relations from imported packages (knowledge/sources/*/relations.json) join the graph as claim edges.

## art.emeans | e-means refinement (knowledge/emeans.py)
kind: artifact
topic: Our toolkit
depth: 1
parent: art
path: knowledge/emeans.py
sources: repo:knowledge/emeans.py
tags: e-means, spherical clustering, seed stability, consensus
based_on: llm.emeans, llm.emeans-kg

Spherical e-means topics with k chosen by seed stability, co-assignment consensus over 20 seeds added as edges before Louvain, and per-topic diagnostics (removal cost, axis length) that flag merge, split and thin topics plus bridge notes. In validation it raised community-level recall from 0.389 to 0.464 and broad-question topic coverage from 3.25 to 4.75.

## art.viewer | 3D knowledge graph viewer
kind: artifact
topic: Our toolkit
depth: 1
parent: art
path: knowledge/viewer/index.html
sources: repo:knowledge/viewer/index.html ; https://claude.ai/artifact/Rf9E4VB2aDzhUNPohCGovY
tags: viewer, 3d, canvas, interactive, artifact
based_on: llm.communities, llm.emeans-kg

A single-file canvas viewer of graph.json: a rotating 3D node cloud that reshapes into web, cluster or depth-ring layouts, colours by community, e-means topic, depth or kind, search, and a panel per note with sources and leads; lower sections report refinement, retrieval checks and research depth. Published as a private claude.ai artifact. It now colours by Kind (research, artifact, discovery), draws implements links in the Research view, and shows each artifact's files and the notes it is built on.

## art.model | The development model (knowledge/MODEL.md)
kind: artifact
topic: Our toolkit
depth: 1
parent: art
path: knowledge/MODEL.md
sources: repo:knowledge/MODEL.md
tags: model, theory, phases, toolchain, protocol
based_on: llm, gd, rbx.dev, rbx.bp
leads: Which rules in the development model have been checked in a shipped game, and which are still theory?

About 4,200 words turning the graph into a theory of LLM-first Roblox development: ten premises, a system table, phases 0 to 8, the inner build-and-verify loop, sub-models for architecture, assets, performance, testing, cost and live ops, open questions, and the FOSS toolchain with install status. Every claim cites note IDs. Section 5.6 now holds the cataloging protocol and Phase 7 the UI and effects rules from the style references.

## art.catalog | Catalog and screening protocol (knowledge/catalog.py)
kind: artifact
topic: Our toolkit
depth: 1
parent: art
path: knowledge/catalog.py
sources: repo:knowledge/catalog.py
tags: catalog, provenance, protocol, screening, leads, automation
based_on: llm.kg, llm.eval
leads: How do research tools record provenance between findings, code and sources?

The rule that every discovery, invention, script, skill and protocol goes into the graph, and is then screened for leads. `catalog.py scan` lists repository files with no artifact note, notes whose files changed since `catalog.py stamp`, and paths that vanished; a Stop hook runs it in this repository. `kg.py screen` matches each open lead against existing notes (likely covered, partly, new) so only new ground is researched; answered leads become research notes with from_lead, or an `answers:` line on the note that already covers them. references/*.md is tracked too, so the style guide stays cataloged.

## art.hook.catalog | Catalog check before stopping (hooks/catalog_check.py)
kind: artifact
topic: Our toolkit
depth: 2
parent: art.catalog
path: hooks/catalog_check.py ; hooks/hooks.json
sources: repo:hooks/catalog_check.py
based_on: lead.provenance, lead.memory-staleness
tags: hook, stop hook, catalog, automation, protocol
leads: Does a Stop hook that blocks once get the catalog updated, or do sessions end with stamps skipped?

A Stop hook that makes the cataloging rule automatic. When Claude is about to stop inside this repository (found by knowledge/catalog.py and .claude-plugin/plugin.json above the working folder), it runs catalog.py scan; if any tracked file has no artifact note, changed since the last stamp, or a note points at a missing file, it blocks the stop with the list and the steps (notes, check, screen, build, stamp). It never blocks twice in a row (stop_hook_active), is silent elsewhere, and lets the stop through if the checker itself fails.

