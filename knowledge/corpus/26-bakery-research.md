# Cozy bakery research: what the package's leads turned up (2026-12-21)

Tests and reading done for the 32 leads that came with the cozy bakery
package. Test fixtures were throwaway: background Blender files and a Studio
playtest that was stopped without saving. No new uploads.

## disc.bakery-params | Pastry generators hold up across their parameters
kind: discovery
topic: Discoveries
depth: 2
parent: disc.bakery-test
scope: cozy_bakery
path: references/bakery-params-test.png
sources: observed: nine recipes and nine variants built in background Blender 5.3 and measured on the evaluated mesh, 2026-12-21
based_on: art.bakery.goods, art.bakery, bl.bmesh
from_lead: L01: How can a radial section generate stable pastry shells and scallops?
answers: L02: How can a cinnamon roll be swept as coherent puffy dough? ;; L03: How can a crescent croissant be made distinctive without looking like stacked cones? ;; L05: How can muffin wrappers and cake frosting be procedural without excessive geometry?
tags: tart, cinnamon roll, croissant, scallop, spiral, sweep, triangle count, parameters, cut slice, deterministic
leads: Should shelf copies of the croissant use 8 sides (368 triangles) instead of 12 (552)?

Every shape stayed closed (0 open edges) with one UV set inside 0-1. Tart rim lobes 8, 10 and 14 cost 1,602, 1,778 and 2,130 triangles; 14 is over the 1,800 ceiling and looks fussier. Cinnamon roll turns 2.4, 3.1 and 3.8 cost 810, 1,034 and 1,258: fewer turns give wide soft cinnamon seams, more give thin ones, and about 3 reads best. Croissant sides 8, 12 and 16 cost 368, 552 and 736 and look the same from above, because its steps come from the changing radius along a bent path, not from its sides. The same seed rebuilt an identical mesh for all nine recipes. A plain shell cut with arc=315 and arc=45 gave a closed remainder and a closed wedge whose volumes add up to the whole (0.462 + 0.047 = 0.509), but the wedge gets its own centre as origin, so a cut state has to keep the whole tart's pivot itself. A painted cut tart was not built. The three croissant shading variants the package asked for were skipped: the user had already settled the colouring.

## disc.macaron-foot | The macaron's ruffled foot is mostly paint
kind: discovery
topic: Discoveries
depth: 3
parent: disc.bakery-params
scope: cozy_bakery
path: references/bakery-dough-test.png
sources: observed: macaron with and without its foot ruffle, rendered at 600 px and 96 px in Blender 5.3 EEVEE, 2026-12-21
based_on: art.bakery.goods
from_lead: L04: How can a macaron retain tiny foot detail with low cost?
tags: macaron, foot, ruffle, geometry versus paint, thumbnail

Straightening the ruffle changes nothing in cost (920 triangles either way, since it only moves existing points) and almost nothing in the outline (97-98% overlap). At 96 px the two cannot be told apart; close up the painted light and dark marks carry most of the ruffle. So paint the foot first and add a small in-out shift only because it is free; never add rings for it.

## disc.bakery-dough | Flat, broad and speckled dough side by side
kind: discovery
topic: Discoveries
depth: 2
parent: disc.bakery-test
scope: cozy_bakery
path: references/bakery-dough-test.png
sources: observed: one tart with three crust paints and at 32, 64 and 112 px, rendered in Blender 5.3 EEVEE, 2026-12-21 ; user: pastry stylization and final polish briefs, 2026-12-21
based_on: art.lowpoly.tiles, art.lowpoly.food, ref.bakery.polish
from_lead: L08: Which low-frequency gradients make dough look baked instead of plastic?
answers: L06: What creates credible edible-looking fruit at game scale?
tags: dough, toast, gradient, plastic, speckle, noise, crust, fruit, thumbnail
leads: Do players also prefer the broad toasted gradient, or only the user?

Same mesh, three paints. One flat colour makes the crust look like moulded plastic or clay. Broad gradients (light gold on raised parts, caramel in the valleys, a few soft patches) look baked. Fine speckle turns into scratchy streaks on the rim, looks like wood grain, and is what the user rejected on the second tart. The user's briefs already chose the broad version, so the question is closed. Fruit: at 112 px and 64 px the strawberries read from their red skin, pale cut face and seeds; at 32 px only the red wedges, the green leaf and the blue dots are left, so colour contrast matters more than seeds at icon size.

## disc.bakery-materials | Plastic removes the glints that SmoothPlastic adds to painted food
kind: discovery
topic: Discoveries
depth: 2
parent: disc.studio-bakery
path: references/bakery-materials-studio.jpg
sources: observed: croissant, cinnamon roll and macaron in five materials in a Studio playtest, default lighting, 2026-12-21 ; https://create.roblox.com/docs/reference/engine/classes/SurfaceAppearance.md
based_on: rbx.pbr, art.place-prop, disc.studio-bakery
from_lead: Would Plastic or a MaterialVariant with higher roughness suit baked goods better than SmoothPlastic's gloss?
answers: L09: Which material settings preserve cartoon food in actual Roblox lighting?
tags: material, gloss, roughness, plastic look, smoothplastic, highlight, matte, food
leads: Do Plastic and SmoothPlastic still differ on a phone at low graphics quality?

With the palette as TextureID, only SmoothPlastic puts small white glints on rounded food. Plastic, Sand, Fabric and Pavement all look matte and nearly identical at 4 to 8 studs, and mixing four materials on 120 copies did not add draw calls. Plastic is the simplest matte choice, so cozy_bakery's game.json now asks place_prop.luau for it. SurfaceAppearance has no single roughness number, only maps, so finer control (a glossier jam, say) would need an uploaded roughness map. Tested on one Mac under one lighting setup; phones and evening light were not.

## disc.bakery-reuse | 120 pastries cost the same draw calls as 12
kind: discovery
topic: Discoveries
depth: 2
parent: disc.studio-bakery
path: references/bakery-goods-studio.jpg
sources: observed: cloned props in a Studio playtest with a fixed camera, read from Stats on the client, 2026-12-21 ; https://create.roblox.com/docs/reference/engine/classes/Stats.md ; https://create.roblox.com/docs/en-us/performance-optimization/improve.md
based_on: perf.instancing, perf.variants, perf.rendering, lead.memory-apis
from_lead: L21: How much should recipe instances reuse identical IDs and materials?
tags: draw calls, instancing, repeated food, shelf, display, benchmark, transparency, glass, highlight, triangles, stats
leads: Can audit or probe record SceneDrawcallCount from a fixed camera as a baseline between builds?

Six recipes sharing one palette: 12, 48 and 120 copies all took 8 draw calls (2 for the empty view, 1 per recipe), while triangles rose from 10,832 to 108,320. Memory for meshes and textures did not move and frame time stayed at the 60 Hz cap (16.7 ms) on this Mac. 120 copies of one macaron took 1 extra draw call; giving each copy its own Color, one of four materials, no shadow or half transparency still took 1. Twenty Highlights added 20 draw calls and ten ParticleEmitters about 11, so reward effects cost more than the food. One glass pane added 2 draw calls and five more overlapping panes added none, but the graphics card still has to draw every layer. So upload each recipe once, clone it and recolour freely; on crowded shelves triangles are the cost to watch. Not covered: shadows (none were drawn in this view), other players, and phones.

## disc.bakery-slots | Tray slots and an oven door work from pivots alone
kind: discovery
topic: Discoveries
depth: 3
parent: ref.bakery.function
sources: observed: six real props on a test tray and a block oven door in a Studio playtest server, 2026-12-21 ; https://create.roblox.com/docs/reference/engine/classes/PVInstance.md
based_on: disc.primarypart-pivot, art.place-prop
from_lead: L31: How should standardized scale and physical interactions be scripted for shelf and tray assets?
answers: L16: How should functional appliances be split and animated?
tags: slot, tray, shelf, attachment, pivotto, hinge, oven door, display, placement, server
leads: Should props carry a footprint radius so a script can refuse slots that are too small?

Slots were Attachments on the tray; each prop went in with PivotTo(slot.WorldCFrame * turn). Over 120 placements (five tray positions including one tilted 20 degrees, four turns, six props) the worst offset was 0.00001 studs and nothing overlapped at 2.4-stud spacing, since the widest prop is 2.02 studs. This works because every prop's pivot is at its bottom centre. An oven door part with its PivotOffset on the bottom edge swung from 0 to 90 degrees around a hinge CFrame without drifting or cutting into the body, given a 0.01-stud gap. So a display or oven should export the body and each moving part as separate meshes, with slots and hinges as named attachments. The server should decide what sits in each slot. Real display, tray and oven models do not exist yet, and players watching a door swing over the network was not tested.

## disc.floating-rail | The new floating-piece check caught a loose chair rail
kind: discovery
topic: Discoveries
depth: 2
parent: disc.bakery-test
sources: observed: checks.floating_parts run on all 15 recipes in Blender 5.3, 2026-12-21 ; https://docs.blender.org/api/5.0/bpy.types.Depsgraph.html
based_on: art.lowpoly.checks, gd.floating, gd.overlap
from_lead: L18: How do we automate evaluated geometry quality checks in Blender?
answers: L07: How can garnish be placed stably and reproducibly?
tags: floating pieces, garnish contact, bvh, checks, chair, zero-area triangles, n-gons, evaluated mesh

checks.py now splits the evaluated mesh into its closed pieces and tests each against the others for overlap or a gap under 0.01 studs. All garnishes on the seven food recipes touch or sink into their food. The cottage chair failed: its front rail stopped 0.024 studs short of both legs, too small to see in renders; the rail now reaches into the legs at the same 900 triangles. The same pass found one UV set within 0-1 on all nine bakery recipes and no open edges. The cake slice has 14 zero-area triangles where points lie on a straight edge of a flat cap: harmless, reported, not failed. Flat caps are many-sided faces in Blender; the GLB export turns them into triangles.

## art.style-check | Look regression check (scripts/style_check.py)
kind: artifact
topic: Our toolkit
depth: 2
parent: art.lowpoly.checks
path: scripts/style_check.py ; games/cozy_bakery/style.json
sources: repo:scripts/style_check.py ; observed: seven variants compared with the baseline, 2026-12-21
based_on: gd.style, blmcp.visual, llm.eval, art.lowpoly.food
answers: L27: Can controlled style evaluation be automated without confusing lighting with geometry?
tags: visual regression, silhouette, baseline, style drift, colour share, approval
leads: Which silhouette and colour thresholds best match what the user calls a visible change?

`blender -b --python scripts/style_check.py -- --game cozy_bakery` rebuilds each recipe at seed 1 and compares it with games/<game>/style.json: front, side and top silhouettes (64 x 64, filled from the triangles) and the share of each palette colour. It uses no render, so lights and cameras cannot affect it. An unchanged recipe scores overlap 1.0 and colour shift 0; two fewer tart lobes, another filling, fewer croissant sides or fewer roll turns were all flagged, while a flattened macaron ruffle was not. It answers "same" or "look", never "good": a person still judges a render, and `--accept` is only for looks the user approved. The stored food entries follow the user's final polish brief; the chair and table entries hold the look the user approved on 2026-12-21, and the walking bear's entry the canonical teddy (bakery.plush_canon). The shelf toys and plush furniture have no baseline, because nobody approved them.

## bakery.decisions | Bakery look: decision log and what separates good from rejected
topic: Bakery style
depth: 3
parent: bakery.style
scope: cozy_bakery
path: references/bakery-test-v1-scene.png ; references/bakery-test-v2-tarts.png ; references/bakery-test-tarts.png ; references/bakery-goods-views.png ; references/bakery-test-scene.png
sources: user: three briefs and the furniture approval, 2026-12-21 ; repo:references/STYLE.md ; repo:knowledge/sources/cozy-bakery/supplement.md
based_on: ref.bakery.detail, ref.bakery.cartoon, ref.bakery.polish, disc.bakery-dough, disc.cartoon-crimp, disc.bakery-params, disc.bakery-materials, disc.furniture-studio, disc.floating-rail
from_lead: L30: What are the durable visual cues separating whimsical from photorealistic or excessively flat food?
answers: L23: How should an LLM maintain approved visual style across repeated generation?
tags: rejected, approved, decision log, counterexample, style drift, iteration history, flat, speckled, thin

Rejected by the user, version 1 (P-V1): thin chair and table legs, smooth primitive tart, ball berries, plain colour. Reads as generic and flat. Remedy: 20-35% heavier parts, a distinctive back and apron, patterned cloth, thick crust, recognisable fruit.
Rejected, version 2 (P-V2; the user asked for softer crimps and 50-70% less speckle, the reading of the picture is Claude's): good volume, but a sharp angular rim and many small dark speckles. Reads as realistic and scratchy. Remedy: ten fat rounded lobes, broad gradients, no flecks.
Kept, version 3 (P-V3): puffy lobes, soft patches, plump fruit, smooth fillings. Then polished without redesign.
Reference, version 4 (P-V4): eight baked goods as one family. New food must match these. The user directed them and moved on to Studio but never said "final approval" in words.
Approved furniture: the heavier cottage chair and table that replaced version 1, approved by the user in words on 2026-12-21 (recipes bakery_chair and bakery_table, seed 1; seen in references/bakery-test-scene.png, whose speckled tarts are the rejected version 2). New furniture must match them. The approval covers the look, not a bench. The armchair, tea table, shelf and basket made later for the plush toys are not approved (disc.plush-decisions). Studio appearance and avatar fit were checked afterwards (disc.furniture-studio).
Ruled out by the user for all baked goods: faces, outlines, photoreal texture, glossy plastic, needless polygons, and redesigning a pastry when only a polish was asked for.
Rejected by Claude in tests: alternate-vertex and plain cosine crimps (sawtooth, then pointed stars; four vertices with a flattened wave worked); 14 small rim lobes (fussy, 2,130 triangles against a 1,800 ceiling; 10 big ones chosen); one flat crust colour (moulded plastic); one-pixel flecks on a ramp strip (streaks); extra rings for the macaron's foot (paint carries it); a coiled roll without a plug (see-through middle); SmoothPlastic (white glints; Plastic chosen); a square diagonal tablecloth (corners stick out; clipped).
How to keep the look: read the brief for the asset, build with the shared food helpers, change one thing at a time, run the style check, show a render, and accept a new baseline only after a yes. What lasts across versions: mass before detail, few large colour areas, warm darker creases, fruit you can name, nothing finer than a seed.

## disc.mcp-inventory | What the connected Blender and Roblox tools can do, checked
kind: discovery
topic: Discoveries
depth: 2
parent: rbx.mcp.tools
sources: observed: tool lists and calls in this session, 2026-12-21 ; https://modelcontextprotocol.io/specification/2026-07-28/server/tools
based_on: blmcp.tools, rbx.mcp.permissions, rbx.mcp.opencloud
from_lead: L24: What reusable tooling is actually available through the user's MCP servers?
tags: mcp, inventory, capability discovery, tools/list, execute_luau, execute_blender_code, playtest, approval, dry run
leads: Can a session-start script list MCP tools and warn when one this toolkit relies on is missing?

MCP servers must answer a tools/list request, so read the live list each session instead of trusting this note. Confirmed by use: Blender 5.3 runs Python in the open window or in the background; Studio runs Luau in Edit, Client and Server, starts and stops playtests, takes screenshots from a chosen camera, saves a place without publishing, and uploads through Open Cloud with asset:read and asset:write. Safe order: read-only look, throwaway fixture (a background Blender file, or a playtest, whose changes disappear on stop), then the real thing. Needs the user's yes each time: any upload, saving or publishing the place, changing permissions. Not possible with these tools: judging a real phone, or giving a glTF material a roughness map without an upload. A second Client script must set the camera again, because a playtest hands it back to the player: one benchmark run silently measured the wrong view until the numbers were seen not to change.

## bakery.manifest | Where each asset's record lives
topic: Bakery style
depth: 4
parent: bakery.qc
scope: cozy_bakery
sources: repo:exports/glb/cozy_bakery/CinnamonRoll_1.json ; repo:games/cozy_bakery/game.json ; repo:knowledge/sources/cozy-bakery/supplement.md
based_on: gd.meta, art.lowpoly.exporter, art.place-prop
from_lead: L25: How should a game-ready asset manifest link art, scripting and deployment?
tags: manifest, sidecar, asset id, recipe, seed, attachments, provenance, metadata
leads: Should the sidecar store approval, Studio check and benchmark status so nobody has to infer them?

The package's proposed manifest already exists here, split by who owns each fact, so no second file is needed. The recipe file and seed make the shape; the export sidecar (exports/glb/<game>/<Name>.json) records triangles, size in studs, pivot, attachments, category, recipe and seed; game.json holds Roblox asset ids, the palette id and its hash, budgets and material; the Studio master carries the asset id, recipe and seed as attributes; style.json holds the look baseline. A real verified record: CinnamonRoll_1, recipe cinnamon_roll seed 1, 1,034 triangles, uploaded as 138791236674710 and measured in Studio at 1.71 x 0.84 x 1.58 studs. Missing from any file: approval state, Studio check and phone benchmark. Those are in bakery.decisions and disc.studio-bakery for now.

## ref.paint-light | How hand-painted game artists place light and detail
topic: Style references
depth: 5
parent: ref.bakery.polish
sources: https://80.lv/articles/advice-for-stylized-3d-art-production ; https://80.lv/articles/making-a-stylized-hand-painted-flower-shop ; https://sketchfab.com/blogs/community/viking-shield-creating-stylized-textures-using-baked-maps/ ; https://80.lv/articles/delicious-latte-cookies-recreated-in-3d-with-a-watercolor-style
from_lead: How do stylised food artists keep one light and colour logic across a large set of hand-painted props?
tags: hand-painted, painted light, top-down light, value first, warm highlights, baked maps, practitioner
leads: Should painted light come from straight above, so props can turn without looking wrong?

Four artists' write-ups, read in full. They work in the same order: flat colours, then shadow and contact darkening, then one chosen light, then small accents last. A prop painter lights everything from the top down, because game cameras look down and one direction keeps a set consistent, and pairs warm highlights with cool shadows or the reverse. A flower-shop scene painted its shading into the texture and then turned real shadows off or down so the two did not fight. A shield texture was built in grey first, using maps baked from a detailed model at low strength, and coloured afterwards. The food piece used procedural colour and an offline renderer, so it says nothing about Roblox cost. These are individual working habits, not measurements. For the bakery this supports one shared painted light and broad values, and suggests a more vertical light than the current front-left one for props that get turned around.

## art.ingest | Package importer (knowledge/ingest_seed.py)
kind: artifact
topic: Our toolkit
depth: 2
parent: art.kg
path: knowledge/ingest_seed.py
sources: repo:knowledge/ingest_seed.py ; repo:knowledge/sources/cozy-bakery/crosswalk.json
based_on: llm.kg, art.kg, lead.provenance
tags: ingestion, crosswalk, provenance, claims, relations, idempotent, validation, dangling references
leads: Can the importer re-check official claims against their pages and flag the ones that changed?

Turns an outside package (seed.jsonl, supplement.md) into notes and typed relations. crosswalk.json, written by hand, says which entity becomes a new note, which merges into an existing one, and which claims later work refined, superseded or contradicted. It stops without writing if a record is malformed, an id repeats, a reference dangles, an official fact lacks a web source, or the narrative and the records disagree. Output depends only on the inputs, so a second run changes nothing. A claim kind says who stands behind it; since 2026-12-22 there are also deferred (not yet) and removed (an older idea a newer plan drops, worded as a prohibition), so an obsolete rule can be found but not mistaken for a current one. First package: 175 records, 49 entities (14 merged into existing notes), 62 claims, 32 leads.

## art.asset-brief | Asset brief (knowledge/brief.py)
kind: artifact
topic: Our toolkit
depth: 2
parent: art.kg
path: knowledge/brief.py
sources: repo:knowledge/brief.py
based_on: art.kg, art.ingest, llm.recipes, llm.cheap
tags: brief, retrieval, asset planning, style rules, official facts, rejected examples, quality gate
leads: Does reading the brief first cut the number of rebuilds an asset needs?

`python3 knowledge/brief.py "cinnamon roll" --game cozy_bakery` prints what to know before building: for furniture first the user's later furniture brief in full, then the matched recipe or family, style rules, build numbers and the existing recipe with its measured size and triangles, Roblox and Blender facts kept apart from preferences, rejected looks with remedies, the "Rejected" lines of the decision log that fits the request (bakery.decisions for food and furniture, disc.plush-decisions for plush, both for plush furniture), test results, open questions and the quality gate, each with its claim, source or note id. It follows typed relations instead of text similarity, so related rules arrive together. The style applies only when the game matches; other games get platform facts alone. `--test` checks the cases in knowledge/eval/briefs.json.

A request about a screen, menu or HUD also gets the user's interface direction (bakery.ui_standards, bakery.ui_typography) since 2026-12-22. A request about plants, ground, paths or outdoor props (crate, bench, mailbox, signpost and so on) gets the environment direction, with bakery.village_life and bakery.village_paths, since 2026-12-23.

## disc.furniture-studio | Cottage chair and table in Studio: look, seat and collision
kind: discovery
topic: Discoveries
depth: 2
parent: disc.studio-bakery
scope: cozy_bakery
path: references/bakery-furniture-studio.jpg
sources: observed: BakeryChair_1 (88637845735374) and BakeryTable_1 (111565279012958) uploaded, repaired and playtested with one R15 avatar in build experiments, 2026-12-21 ; https://create.roblox.com/docs/reference/engine/classes/Seat.md
based_on: art.bakery, asset.collision, ref.bakery.function, art.place-prop
from_lead: L11: How do normal policy and bevel settings affect furniture?
answers: L14: How should a tablecloth be constructed for gameplay furniture? ;; Should the Studio repair step add a Seat instance at a chair's SeatAnchor attachment?
tags: chair, table, seat, avatar fit, collision, hull, tablecloth, bevel, spacing, climbing
leads: Do small and tall avatar body types still fit the cottage chair?

Both imported at the authored size (2.30 x 4.20 x 2.01 and 4.07 x 2.74 x 4.07 studs), as one mesh each, with Plastic and the shared palette. Edges stay crisp and cushions soft: smooth normals with hard edges above 50 degrees survive the import, and one bevel segment (44 triangles a box, against 12 plain and 108 with two) is enough. The cloth is a thin closed solid in the same mesh; both gingham patterns stay clear at 10 studs, and food placed on TableTop sat exactly on it.
Seat: an invisible, non-colliding Seat (1.6 x 0.2 x 1.4) with its top at SeatAnchor seats the avatar centred, facing the table, thighs 0.1 studs into the cushion; standing up and walking off works. Feet hang about 1 stud above the floor in the default sitting pose. Add the Seat in the game, not in the repair script, because decoration chairs don't need one.
Spacing: with the chair centre 3.2 studs from the table centre a shin passed through the table; at 3.8 the legs were clear.
Collision (superseded by disc.furniture-collision): with Default the avatar climbed over the table by its edge, so Hull was chosen. Hull fills the space under the table and above the seat, which later proved to be the cause of the wonky collisions; exact boxes with climbing switched off replaced it. Ten tables and ten chairs added 2 draw calls. One avatar on one Mac; no phone.

## disc.collision-clone | A clone made right after setting CollisionFidelity falls back to Default
kind: discovery
topic: Discoveries
depth: 2
parent: art.place-prop
path: studio/place_prop.luau
sources: observed: freshly inserted chair and table meshes cloned in the same step and 1 s later in Studio Edit, 2026-12-21
based_on: asset.collision, disc.studio-bakery
tags: collisionfidelity, clone, default, hull, box, studio, timing, repair script, bug
leads: Should the place audit flag props whose collision differs from their master?

On a freshly inserted mesh, setting CollisionFidelity to Hull reads back as Hull at once, but a clone made in the same step is Default and stays Default; a clone made 0.1 s later is right. Material and texture do copy. A mesh that already had that collision once in the session did not show the problem, so it is easy to miss. This is why the bakery copies in the Workspace had Default collision while their masters had Box. place_prop.luau now clones again until the copy matches and warns if it never does; other scripts should wait, then compare.
