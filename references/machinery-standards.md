# Machinery standards for Build a Plushie Factory

**Status: requirements confirmed by the user on 2026-12-24 and permanent. The retro mint-green
look of the sewing machine is approved in general. The hands-on interaction (basket, mat, stitch
check, compact bar) was ordered the same day and is a prototype: it replaces the first version for
good only after the user has seen the whole sequence and said yes. Quality prices are provisional.
The models of bench and machine were uploaded at the user's request on 2026-12-24.**
They hold for the sewing workbench, the sewing machine, their upgrades and every later machine. The
same rules stand in the game's `docs/master-plan-v2.md`, section 03A. The art direction in
[STYLE.md](STYLE.md) and the six asset rules stay above this file. Graph:
`bakery.machinery_interaction`, `bakery.machinery_models`, `bakery.stitch_check`.

## Hands-on crafting (user, 2026-12-24, second message; wins over the older list below)

"I want physical crafting to be one of the most satisfying parts of Build a Plushie Factory."

**Sewing workbench**

- Replace the six small circular ingredient display spots with a substantial open crafting basket and a larger fabric preparation surface.
- When players tap or drag ingredients from their inventory, the actual ingredient models should visibly fall onto or into the appropriate workspace.
- Give ingredients satisfying, material-specific entry animations, such as cotton clumps falling into the basket and fabric unrolling onto the mat.
- Allow players to remove ingredients before committing the recipe.
- When players press Prepare, restore their normal camera and animate the materials transforming into the existing raw sewing kit.
- Preserve the current recipe system and upgrade-based ingredient capacity.

**Sewing machine**

- Retain the approved general retro mint-green appearance.
- Make the sewing area larger and more visually suitable for physical interactions.
- Allow players to drag or tap their raw sewing kit onto the actual machine.
- Let them choose a compatible plushie design.
- Prototype an original, short sewing-themed skill check using stitch points and needle timing.
- The skill check should produce Rough, Good, or Perfect quality.
- After the skill check, restore the normal camera and controls immediately while the production timer and sewing animation continue independently.
- Keep the rotating handwheel, moving needle, thread spool, and visible fabric animations.
- Display completed plushie batches physically on the existing output shelves.

**Interface**

- Reduce the size of the crafting interface substantially. The machine dominates the interaction screen, with a compact bottom ingredient inventory, recipe information, and necessary controls.
- Support both touch and mouse interactions without requiring precise dragging.
- Retain Fredoka and the approved visual UI style.

**Gameplay and technical limits**

- Do not change the existing recipe counts, batch sizes, mutation system, or ingredient rotation rules.
- Prototype quality as a separate system with modest sale-price differences. No final economic balancing until the user approves it.
- Automated production workers can bypass the minigame.
- Failed skill checks never destroy a player's ingredients.
- All production and inventory transactions stay server-authoritative.
- Ensure camera restoration, animation synchronization, mobile accessibility, and performance.
- Demonstrate the complete sequence in Studio before permanently replacing the existing interactions.

## The first requirements (user, 2026-12-24)

Still valid except where the section above says otherwise: pads became basket and mat, Craft became
Prepare, and the camera comes back after the stitch check instead of right at Start Sewing.

Both the sewing workbench and sewing machine should use physical ingredient and product models
rather than making the crafting process entirely UI-based.

**Camera and interaction system**

- When a player interacts with either machine, smoothly transition their camera to a dedicated close-up interaction position.
- Keep the machine and its work surface clearly visible while the selection UI is open.
- Allow players to cancel the interaction and return to their normal camera.
- As soon as the player presses Craft or Start Sewing, close the interaction UI and smoothly restore their normal Roblox camera and movement controls.
- Never force the player to watch the entire production animation.
- Production should continue independently while players walk away, decorate, serve customers, or use other machines.

**Sewing workbench**

- Create designated attachment points for up to six distinct ingredients, accommodating future machine upgrades.
- When an ingredient is selected, spawn its actual 3D model on the work surface with a short, satisfying pop-in animation.
- When an ingredient is deselected, remove its physical model with a corresponding animation.
- Pressing Craft should trigger a short animation combining the ingredients into a physical raw recipe bundle.
- The finished raw recipe should remain on the workbench until collected.

**Sewing machine**

- When a raw recipe is loaded, physically display its bundle and appropriate material representations in the machine's input or work area.
- Once the player selects a compatible plushie and starts sewing, unlock their camera and begin the machine's working animations.
- Animate the needle, thread spool, handwheel, and fabric throughout production.
- Display a small world-space progress indicator during production.
- When production finishes, physically spawn the correct batch of plushies in the output area.
- Keep the finished plushies visible until they are collected by the owner or an authorized worker.
- Ensure the output area can accommodate different plushie sizes, including Huge mutations, without clipping.

**Multiplayer and technical requirements**

- Other players visiting a factory should see its loaded materials, active machines, and finished products.
- Worker-operated machines should use the same physical representations and production animations.
- Selection previews may remain local until crafting begins, but committed production and completed outputs should be synchronized across players.
- Canceling an interaction, leaving the area, respawning, or disconnecting must not cause the player to lose their camera controls or duplicate or lose ingredients.
- Visual animations must never control the actual inventory or production logic.
- Use efficient attachment points, reusable models, and distance-based animation optimization.

## How it is built (2026-12-24)

| | Workbench | Sewing machine |
|---|---|---|
| Footprint, studs | 6.0 by 3.0, table at 3.0 | 11.5 by 3.0, table at 3.0 |
| Working area | oval basket 2.6 by 1.9, mat 2.84 by 2.0 | bed 3.4 by 1.9, cloth 2.1 wide with three stitch points 0.52 apart |
| Goods | basket for loose things, mat for cloth, each laid out for one to six | tray right (bundle and six small places), shelves left (four places 2.7 by 2.7 by 2.24) |
| Triangles | 6982 of 7000 | 6494 of 6500, moving parts and goods 70 to 584 each |

- **One source:** `architecture/machinery.py` holds sizes, places, camera views, basket and mat layouts, the seam and the stitch points. `scripts/machinery.py` draws, checks (`--check`: floating pieces, budgets, Huge plushies, the way of every moving part) and exports (39 meshes, 612 kB). `scripts/machinery_parts.py` turns the same drawing into plain Roblox parts for trying it before any upload.
- **Uploaded 2026-12-24** as one model with 39 meshes, asset 129600949446203 (`Machinery` in `games/cozy_bakery/game.json`), sha256 of the file starting ac35010dd639. Painted with the shared furniture sheet; every channel keeps its tint, so thread, cloth and bundle take a recipe's colour. A change of the model needs a new upload. In the game `tools/machinery_config.py` writes the config from both files.
- **The needle comes out of the front of the head** (0.16 studs forward), so foot and head never hide it. The close-up for the check looks at 24 degrees; at 30 the head covers the needle.
- **Basket for what is loose, mat for what is cloth.** Cotton drops in four clumps, pellets and beads patter in one by one, ribbon and sachets plump down, a roll lands and unrolls and its print appears with the cloth.
- **The bundle is made after the camera is back** (0.35 s wait, 0.8 s folding, hops of 0.55 s): during the camera's own way nobody sees it.
- **The check:** the cloth slides under the needle and back, a marker on a bar shows the same movement; one press a point, three points. All within 0.12 of the middle is Perfect, a miss beyond 0.34 makes the batch Rough. The user's word on 2026-12-24: green is Perfect, yellow is Good (never the other way round), a slow needle (2.3, 2.2 and 2.1 seconds a sweep) and no delay after a press. The press is graded by the needle's last drawn place, and the needle is down in the next frame. It lasts about 7 to 8 seconds; camera and controls come back half a second after the last press.
- **The bar takes 17 to 26 % of the height** and leaves the whole work surface free, tested down to 766 by 283 pixels. The title stands in the strip of Roblox's own buttons.
- **A second tap within 0.6 s of loading does nothing,** or a double tap would take the kit out again.
- Pictures: `docs/machinery` in the game's repository; video of the sequence: `exports/previews/machinery/sequence.mp4`.

**Limits.** The server cannot see a hand: a changed client can send three perfect moments. It can gain at most the Perfect price, no goods, and no batch faster than the check takes. Measured on desktop Studio only: 16.7 ms a frame while sewing, 10 draw calls and about 2,000 triangles more than idle.
