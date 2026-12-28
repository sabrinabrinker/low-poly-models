# Machinery of Build a Plushie Factory

The user's rules for factory machines of 2026-12-24 and what was built from them. The full text
is references/machinery-standards.md and section 03A of the game's master plan.

## bakery.machinery_interaction | Machinery interaction: hands-on crafting
topic: Plushie Factory art direction
depth: 5
parent: bakery.machinery
scope: cozy_bakery
sources: user:message, machinery requirements and hands-on redesign, 2026-12-24 ; repo:references/machinery-standards.md
based_on: bakery.machinery, bakery.plushie_factory, bakery.asset_quality
tags: machine, sewing machine, sewing workbench, crafting, interaction, close-up camera, basket, mat, drag, tap, ingredient, kit, bundle, output shelf, worker, visitor
leads: Which later machine can reuse basket, mat and bar without a new kind of close-up?

USER, permanent: physical crafting is one of the most satisfying parts of the game. Machines use real ingredient and product models; the camera glides to a close-up only while choosing; camera and controls come back the moment production starts; nobody has to watch production; finished goods stand at the machine until collected; Huge plushies fit without clipping.
USER, workbench: a substantial open basket and a large mat instead of six small discs. Tapped or dragged ingredients fall there as their own models, each material in its own way; they can be taken out until Prepare; then the materials become the raw kit while the player's own camera is back.
USER, sewing machine: the retro mint-green look is approved in general. A larger sewing area; the kit is dragged or tapped onto the machine; choose a design; short stitch check; then handwheel, needle, spool and cloth work on by themselves and the batch appears on the shelves.
USER, interface: the machine dominates the screen; one compact bar at the bottom with ingredients, recipe and controls; touch and mouse, never a precise drag; Fredoka and the approved style.
USER, technical: the server decides everything; visitors see the same; workers use the same representations and skip the check; cancelling, respawning or leaving loses neither controls nor goods; animations never drive production.
STATUS 2026-12-24: prototype shown in a playtest, waits for the user's yes before it replaces the earlier interaction for good.

## bakery.stitch_check | Stitch check: Rough, Good, Perfect
topic: Plushie Factory game design
depth: 6
parent: bakery.machinery_interaction
scope: cozy_bakery
sources: user:message, hands-on redesign, 2026-12-24 ; repo:references/machinery-standards.md
based_on: bakery.machinery_interaction
tags: skill check, minigame, stitch, needle, timing, quality, rough, good, perfect, sale price, balance, server authority
leads: Do three presses stay pleasant after fifty batches, or should a machine upgrade shorten the check? ;; Is a needle that sweeps in 2.3 seconds fair for small children and for a slow phone, and not dull for others?

USER: an original, short, sewing-themed check with stitch points and needle timing gives Rough, Good or Perfect. Quality is a system of its own with modest price differences; it changes no recipe, batch size, mutation or rotation. A failed check never destroys ingredients. Workers bypass it. Balance is final only after the user's approval.
PROTOTYPE: three points, one press each; the cloth slides under the needle as the marker sweeps in 2.3, 2.2 and 2.1 seconds (1.3 to 1.1 was too fast for the user). USER, 2026-12-24: green is Perfect, yellow is Good; slower; no delay after a press. Grade by the marker's last drawn place and move the needle in the same frame, before the server answers: 10.7 ms from press to needle in one desktop playtest. Perfect needs all three within 12 % of the middle, a miss beyond 34 % makes the batch Rough. Prices 0.9, 1 and 1.15; workers sew Good.
The client sends only the seconds of the presses. The server judges them with the same pure rule, compares them with the time that has passed and uses a check once. A changed client can still claim Perfect, so keep the reward modest.

## bakery.machinery_models | Workbench and sewing machine models
topic: Plushie Factory art direction
depth: 6
parent: bakery.machinery_interaction
scope: cozy_bakery
sources: repo:references/machinery-standards.md
based_on: bakery.machinery_interaction, bakery.material_grammar
tags: sewing machine model, workbench model, needle, handwheel, spool, presser foot, basket lining, cutting mat, triangle budget, moving part, attachment
leads: Which details of the machine disappear first at a phone's viewing distance?

Workbench 6 by 3 studs, 6982 triangles; sewing machine with shelves and tray 11.5 by 3 studs, 6494 triangles. Needle, lever, wheel, spool and cloth are separate pieces round their own origin.
The needle stands at the front of the head, 0.16 studs forward: foot and head hid it before. Everything on the work surface is judged from the close-up camera, not from the side view.
Uploaded at the user's request on 2026-12-24: one model, 39 meshes, asset 129600949446203, moderation Approved; it stands on both plots. Painted with the shared furniture sheet through a SurfaceAppearance, so a recipe's colour goes into its Color, never into the part's. The plain parts remain only as a stand-in where the meshes are missing. The hands-on interaction itself still waits for the user's yes.

## art.machinery.models | Machines, places and camera views (architecture/machinery.py)
kind: artifact
topic: Toolkit
depth: 7
parent: bakery.machinery_models
scope: cozy_bakery
sources: repo:architecture/machinery.py
path: architecture/machinery.py ; architecture/furnish_shapes.py ; scripts/machinery.py ; references/machinery-standards.md
based_on: bakery.machinery_models
tags: workbench, sewing machine, basket, mat, cloth, seam, stitch point, render, check, export, sidecar
leads: Can the drawers, trays and shelves serve the furniture library too?

One file holds shapes, sizes, places, layouts for one to six ingredients and the camera views. scripts/machinery.py draws every state (empty, two, six, bundle, loaded, stitch, working, done, huge), checks floating pieces, budgets, Huge plushies and the way of moving parts, and exports GLB plus sidecar.
--only NAME exports one piece to Machinery-NAME.glb and updates its entry in Machinery.json (2026-12-26, used for the repaired bundle, asset 99448057209225). Machinery.glb then still holds the old piece: export all again before a full import.

## art.machinery.parts | The same model as plain Roblox parts (scripts/machinery_parts.py)
kind: artifact
topic: Toolkit
depth: 7
parent: bakery.machinery_models
scope: cozy_bakery
sources: repo:scripts/machinery_parts.py
path: scripts/machinery_parts.py
based_on: art.machinery.models
tags: greybox, stand-in, recorder, part, prototype, before upload, temporary
leads: Would the recorder work for whole buildings, so that a street can be walked before an upload?

Runs the drawing code on a recorder that notes blocks, cylinders and balls in place of a mesh. Interactions can be tried in the true sizes and colours without any upload; outlines are coarser than the mesh, so the look is judged from the renders.

## disc.machinery-close-up | What a close-up interaction in Roblox needs
kind: discovery
topic: Discoveries
depth: 6
parent: bakery.machinery_interaction
sources: repo:references/machinery-standards.md
based_on: art.machinery.parts
tags: close-up, camera, CameraType, PlayerModule, controls, TopbarInset, ViewportFrame, playtest, respawn, double tap, video capture
leads: Does the older PlayerModule go away with the new input system, and what replaces GetControls then?

Studio 0.751, 2026-12-24. An InputContext with Sink does not stop the older PlayerModule; GetControls():Disable() does, for keyboard, gamepad and touch. Give the camera back exactly as it was, except when the machine would be more than 60 degrees out of view: then turn it, or the player misses what they just made.
Animations that follow a press must wait for the camera's way back (about 0.4 seconds). A message box belongs after the close-up, not over it. Loading by tap needs a short pause before the same tap may unload.
GuiService.TopbarInset names the free strip beside Roblox's buttons: a title there saves 58 pixels of the scene.
A script can show visitors' views with one client by setting the station's attributes on another plot. Video capture ends after 30 seconds. The Server Viewport pane halves the play view; the Output pane makes it low like a phone.

## disc.plush-colour-sheets | One plush, many designs: swap its colour sheet
kind: discovery
topic: Discoveries
depth: 8
parent: bakery.plush_canon
scope: cozy_bakery
sources: repo:scripts/plush_colors.py ; experiment: six sheets on bear, rabbit and fox, Blender render and one desktop playtest, Studio 0.751, 2026-12-24
based_on: bakery.plush_canon, disc.plush-species
tags: plush, colour variant, TextureID, sheet, customer, product, bone transform, viewport portrait
leads: Can patterns such as spots or gingham be painted into the same sheet without a new mesh? ;; What do four walking customers cost on a real phone?

All colours of a walking plush lie in one 512 pixel sheet, so another sheet with the same layout as MeshPart.TextureID dyes fur, scarf and lining and keeps the painted shading. Six sheets on three animals cover twelve designs and eight customers without a new mesh.
The approved Blender clips can drive the bones without an uploaded animation: each client writes the clip's bone-local rotations to Bone.Transform. Products for sale need no bones.
A pattern named by a design (spots, picnic check) is not there yet: such a plush is only told apart by its colour.

## art.plush.colors | Colour sheets for the walking plushies (scripts/plush_colors.py)
kind: artifact
topic: Toolkit
depth: 8
parent: bakery.plush_canon
scope: cozy_bakery
sources: repo:scripts/plush_colors.py
path: scripts/plush_colors.py
based_on: disc.plush-colour-sheets, art.plush.walkers
tags: plush, palette, sheet, dye, cherry, strawberry, picnic, vanilla, honey
leads: Which further sheets do the designs without a model need once their animals are approved?

Writes five more colour sheets in the layout of the approved plush sheet (cherry, strawberry, picnic, vanilla, honey). Runs with Blender's Python without starting Blender. Each sheet dyes bear, rabbit and fox at once; eyes, noses and pads stay.

## art.plush.decor-colors | Other paintings for the still plushies (scripts/plush_decor_colors.py)
kind: artifact
topic: Toolkit
depth: 4
parent: art.plush.decor
scope: cozy_bakery
sources: repo:scripts/plush_decor_colors.py
path: scripts/plush_decor_colors.py ; references/plush-decor-four-designs.jpg
based_on: art.plush.decor, disc.plush-colour-sheets, art.lowpoly.velvet
tags: plush, still toy, paint, colour variant, midnight cat, tuxedo penguin, uv, same mesh
answers: Which cloths and painted marks suit Garden Frog, Picnic Duck, Shortcake Piglet and Flower Hedgehog on the approved meshes?
leads: Which further designs could a painted print make from the nine still models?

Paints a recipe again with other cloths and proves that corners and texture places equal the exported GLB, so one uploaded mesh serves several designs. Made: midnight cat (ink fur, dusk blue bands, light closed eyes) and tuxedo penguin (ink coat). Closed eyes need a light line on dark fur. The approved pictures come out byte for byte the same.
APPROVED by the user on 2026-12-24, uploaded and in the game: four designs on the approved meshes, each telling its kit's cloth. Garden Frog: leaf green, printed flowers instead of spots, lilac floral tummy. Picnic Duck: cream with a painted red gingham neckerchief. Shortcake Piglet: pink with a wavy layer of cream and strawberries on back and crown. Flower Hedgehog: leaf green coat with flowers on its scales. The motifs are Look.gingham, Look.flower and Look.berry in lowpoly/velvet.py; the recipes take them as parameters (flowers, kerchief, icing) whose default leaves the approved picture as it is.
Learned: a print needs no vertices, only a point on the skin and flat coordinates round it. A weave must follow the cloth: round the neck use the angle, with a whole number of checks per turn, and add the way outwards where the cloth lies flat, or the checks smear into streaks. A design that is only told from the back looks like its base toy in a menu, so put one mark in the front view. Cloths used only in painted pictures stand under "painted" in palette_decor.json and take no room on the 16-ramp sheet. --only paints some designs for quick rounds.

## disc.one-sided-gaps | See-through spots: walls behind loose layers, two sides for thin ends
kind: discovery
topic: Discoveries
depth: 6
parent: bakery.machinery_interaction
sources: repo:architecture/furnish_shapes.py ; experiment: bundle seen from six sides in Studio, 2026-12-26
based_on: art.machinery.models
tags: backface culling, DoubleSided, bundle, folded cloth, ribbon, gaps, six sides
leads: Which other small goods have open side ends that only show when a player carries them?

A piece modelled for one view shows holes once it is carried: strips of cloth layers without a wall behind them, and ribbon ends with one face. Close the side with a darker wall and draw thin ends from both sides. A strip in front of a wall needs the same points along its length as the wall, or a later bend of the mesh pushes the wall through the strip. Check held goods from six sides with six tinted copies in one picture.
