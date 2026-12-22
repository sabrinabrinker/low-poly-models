# Furniture collision, footprints and surfaces

The collision audit in Roblox Studio on 2026-12-21, what it found, the module
made from it, the tests, and the armchair refit. The rules they serve are in
32-plushie-factory.md. In the first tests the pilot furniture stood as its
visible collision boxes; on 2026-12-22 the tests were repeated with the
uploaded meshes (disc.furniture-real-meshes).

## rbx.collision-filter | What decides whether a part blocks, touches or is found
topic: Creating assets for Roblox
depth: 2
parent: asset.collision
sources: https://create.roblox.com/docs/workspace/collisions.md ; https://create.roblox.com/docs/reference/engine/classes/BasePart.md
tags: CanCollide, CanTouch, CanQuery, collision group, StudioSelectable, raycast, touched, selection, collision summaries
leads: Should player characters stop colliding with one another inside a small shop?

CanCollide decides physical blocking, CanTouch whether Touched fires, CanQuery whether rays and overlap checks see a part; CanQuery only counts while CanCollide is off. Touched fires from physical movement, not when a script sets a CFrame, so it can't tell whether placed furniture overlaps: ask with a spatial query or by arithmetic. Turn CanTouch off wherever nothing listens. Collision groups live on the Workspace and should be registered in one script; characters collide with each other unless a group says otherwise. Studio's own click selection ignores CanQuery and instead skips groups that don't collide with StudioSelectable, so an unqueryable mesh can still be picked while editing. The documented fidelity order from cheap to dear is Box, Hull, Default, PreciseConvexDecomposition; a hull wraps everything, hollows included.

## disc.furniture-collision | Why the furniture collisions felt wonky, and the tests after the cure
kind: discovery
topic: Discoveries
depth: 3
parent: disc.furniture-studio
scope: cozy_bakery
path: references/furniture-collision-studio.jpg ; studio/FurniturePhysics.luau
sources: experiment: overlap probes, one R15 avatar, the rigged teddy, rays and placement calls in build experiments, Studio Edit and play mode, 2026-12-21 ; user:report of wonky furniture collisions, 2026-12-21
based_on: bakery.furniture_layers, rbx.collision-filter, asset.collision, perf.collision, disc.furniture-studio, art.furniture-physics, art.furniture.pilot, disc.ladder-climb
tags: collision audit, hull, verified test, table, chair, armchair, shelf, basket, walking, pathfinding, npc, rotation, placement, grid, snapping, picking, raycast, seat, step height, footprint
leads: Should players be kept from walking up onto chair seats and baskets, which are lower than their step height? ;; Do pathfinding and picking still hold in a full shop with forty pieces and a phone camera?

Cause, measured: the imported cottage table and both chairs each had one Hull. All 196 sample points in the table's lower 2.4 studs were solid, the free space under the top included; the air above the chair seats was solid too, and its slope carried a walking avatar over the chair's back, 4.55 studs up. After the cure 16 of the 196 points are solid, namely the legs, and the space over the seats is free.
Cure: invisible boxes per recipe (table 5, dining chair 2, armchair 4, shelf 6, basket 5) and meshes that no longer collide. The approved chair and table were corrected in the open place, their masters too. The six foods and the teddies were left alone.
Avatar walking straight at each piece from four sides, three offsets each: both tables and the shelf stop it 36 times of 36, armchair and chair backs 9 of 9, armchair sides 6 of 6. From the front it steps onto a seat. A basket is always and a chair is mostly walked across from the side, because an R15 avatar steps onto anything up to 1.9 studs; a wall of 2.1 stops it every time. A base sticking out 0.02 beyond the arm was enough of a stair to get over the armchair, so arms now reach the floor flush with it.
Paths: an avatar (radius 1.5) and the teddy (radius 1.1, height 2.7) each walked six computed routes past table, chairs, shelf, basket and armchair, aisle 4 studs: no route failed, none got stuck, none stepped up or entered a box. No path is offered onto the table.
Turning: all five pieces in 24 angles kept their boxes within 0.00001 studs and their feet on the floor. The footprint test agreed with the engine in 400 of 400 random poses. Sitting: three seats hold the avatar still, facing forwards, and it gets up onto the seat.
Decorating: 10 toys and foods stood on shelf, table, armchair and basket with no gap and no collision. Refused rightly: too tall for the upper shelf, over the edge, already occupied, a table on a table. The four shelf toys were picked by 16 of 20 rays from in front, the rest from most angles.
Grid: on half-stud snapping, a 2.5 wide chair can't centre on a 4 wide table (off by 0.25), a 3 wide one can. So the dining chair's footprint became 3 x 2.5. Half a stud is our choice; the user has not named a step.
The pilot's own meshes followed on 2026-12-22 (disc.furniture-real-meshes). Not tested: other avatar sizes, phones, a full shop, picking through a building tool. Decorations don't follow furniture that is moved later; the game has to place them again.

## disc.furniture-real-meshes | The five pilot pieces in Roblox with their real meshes
kind: discovery
topic: Discoveries
depth: 4
parent: disc.furniture-collision
scope: cozy_bakery
path: references/furniture-pilot-studio.jpg ; studio/place_prop.luau
sources: experiment: five uploaded GLBs and two uploaded sheets, rays against precise-collision copies, one R15 avatar, build experiments, Studio Edit and play mode, 2026-12-22
based_on: disc.furniture-collision, disc.import-half-turn, disc.furniture-recolor, art.place-prop, art.furniture-physics, art.furniture-colors, art.furniture.pilot, disc.armchair-refit
answers: AL1: Do the four pilot pieces and the refitted armchair behave the same with their real imported meshes as their collision boxes did alone? ;; Does a two-mesh furniture GLB with a root arrive turned the same way? ;; Do the mesh names Primary and Accent survive the upload of a two-mesh GLB? ;; Do the painted grain and gingham survive Roblox's compression on the real pilot meshes?
tags: upload, import, two meshes, yaw, insert_asset, colour sheet, roughness, tint, lighting, walking, seat, pathfinding, decoration, muffin, clearance, test harness, MoveTo
leads: Should the shelf's upper gap grow to 1.35 studs so that the muffin fits both boards?

Import: every piece came in at exact size, its meshes named Primary and Accent, front towards -Z once the insert's own turn was cleared. insert_asset had turned all five by the same 48 degrees to face the camera; place_prop used to clear that for single-mesh props only and now clears it for all parts together. Each piece needs its own asset; the colour and roughness sheets are shared.
Look: grain, plank lines, gingham, stripes and cream survive the upload, and six wood and accent pairs keep the cream fixed. A server script changed the armchair to teal and walnut in play and the client showed it. Colours look paler than in Blender because of the place's lighting (disc.studio-paler).
Movement with real meshes matches the boxes alone: table and shelf stopped the avatar 24 times of 24, armchair back and sides 9 of 9, chair back 3 of 3. It still steps onto both seats from the front, mostly across the chair from the side and always across the basket. 12 of 12 computed walks around the furnished group arrived without a step up; paths for the teddy's size were computed, 6 of 6, not walked. Both seats hold the avatar still, facing the front.
Fit: the boxes follow the visible mesh within about 0.1 studs on flat faces; only rounded corners (armchair up to 0.9, basket up to 0.8) leave a box slightly proud. Twelve foods stood on the pieces with at most 0.02 studs of gap (the table's planks lie 0.02 below its rim) and 0.04 of sinking into the chair cushion. At real food sizes the muffin (1.32 high) is refused on the shelf's upper board (1.22) and fits the lower one, and foods deeper than 1.5 need the table's quarters, not its edge settings.
Test traps: a script's Humanoid:Move is overwritten by the player's own controls, so bind it after them with BindToRenderStep, and always run an empty lane as control. MoveTo stops about a stud short: a check for 0.8 reports a false jam. Setting precise collision on a fresh clone takes effect only when set again later; before that rays meet a full box.
Not tested: phones, other avatar sizes, a full shop, warmer lighting, a published server. Whether Studio made a texture pack asset of its own can't be read from a script and the log says nothing.

## disc.studio-paler | Furniture looks paler and cooler in Roblox than in Blender: it is the lighting
kind: discovery
topic: Discoveries
depth: 5
parent: disc.furniture-real-meshes
scope: cozy_bakery
path: references/furniture-pilot-studio.jpg
sources: experiment: pixel measurements of a Studio capture with plain colour blocks beside the furniture, build experiments, 2026-12-22
based_on: disc.furniture-real-meshes, disc.furniture-recolor
tags: pale, cool, washed out, colour shift, lighting, sky, ambient, honey, rose, compare render, reference block
leads: Which Lighting settings show honey wood and rose cloth in Roblox as warm as in the Blender pictures?

The furniture's honey wood and rose cloth look paler and bluer in Roblox Studio than in the Blender renders. Texture and tint are not the cause: a plain untextured Plastic block in the same honey (217, 167, 108) appears as (215, 191, 141) under the same light, and the honey table as (201, 178, 143). The test place has the default blue sky with Ambient and OutdoorAmbient at 70 grey, Brightness 3, both environment scales at 1 and 14:30 on the clock. So don't warm up the textures or tints to make up for it; set the shop's lighting first, then judge colours. Always stand a plain block of the intended colour beside the asset before blaming the asset.

## disc.ladder-climb | Avatars climb a thin tabletop like a ladder
kind: discovery
topic: Discoveries
depth: 4
parent: disc.furniture-collision
path: studio/NoLadderClimb.client.luau
sources: experiment: avatar walked against exact table and shelf boxes with the Climbing state on and off, build experiments, 2026-12-21 ; https://create.roblox.com/docs/en-us/characters/character-controller-library/abilities.md ; https://create.roblox.com/docs/reference/engine/enums/HumanoidStateType.md
based_on: rbx.collision-filter, art.furniture-physics, disc.furniture-studio
tags: climbing, humanoid state, ladder, tabletop, shelf, SetStateEnabled, step height, collision
leads: Does the Character Controller Library's climb ability take table edges for ladders too?

A Humanoid takes a thin board with free space below for a rung. With exact boxes, an avatar that only walked forwards went into the Climbing state, came up over the table from every side and over the shelf from the front, without a jump. This also explains the older finding that Default collision let avatars climb the table's edge, which had been answered with a Hull, and the Hull then filled the hollows. The right cure is to switch the state off: SetStateEnabled(Climbing, false), in a LocalScript for players, because a player's own client owns the humanoid, and on the server for NPCs. With it off the same boxes stop everyone. A game with ladders should switch it on only while someone is at one. Not tried here: in a game that uses the Character Controller Library, Climbing is a box to untick under Avatar Settings, Movement, Abilities.

## disc.import-half-turn | The importer turns a model half round against plain glTF axes
kind: discovery
topic: Discoveries
depth: 3
parent: disc.furniture-studio
path: lowpoly/exporter.py ; scripts/furniture.py
sources: experiment: rays against a precise-collision clone of the uploaded cottage chair, build experiments, 2026-12-21 ; repo:skills/lowpoly-props/SKILL.md
based_on: art.place-prop, disc.furniture-studio, asset.importer
tags: axes, front, facing, yaw, glb, import, sidecar, attachments, pivot, bug
leads: Does a two-mesh furniture GLB with a root arrive turned the same way?

Plain glTF axes would put Blender's front (-Y) at Roblox's +Z. The uploaded cottage chair has its back at +Z and its front at -Z, half a turn away, which agrees with what six earlier props showed. The sidecar's attachments and collision had been written with the plain rule, so a chair's back box would have stood in front of the sitter. Symmetric props hid it. Both exporters now turn the two level axes, x and z, and 13 older sidecars were corrected. Check direction on something with a clear front, never on a table.

## disc.armchair-refit | Armchair: a fitted back and seat instead of loose cushions
kind: discovery
topic: Discoveries
depth: 4
parent: disc.furniture-build
scope: cozy_bakery
path: recipes/furn_armchair.py ; references/furniture-armchair-before-after.jpg
sources: experiment: grey and textured views, six colour pairs and the furnished room, Blender 5.3, 2026-12-21 ; user:art direction addendum, 2026-12-21
based_on: art.furniture.pilot, art.lowpoly.furnish, bakery.material_grammar, bakery.plushie_factory, disc.shape-vs-paint
tags: armchair, tight back, padded back, seat cushion, upholstery, compression, before after, pending review
leads: Do the coming sofa and bench take the same fitted back without looking like stretched armchairs?

Before: a small square pillow lay against the back and a thick striped seat sat on top of the base. Now the back is one skin: the outer roll turns in through a soft valley into a padded inner panel that repeats the outer curve, with the valley shaded a little darker. The seat is 0.40 thick, slightly wider than the gap so the arms and back press on it, a little higher in the middle, with a border almost flush with the front. Seat height 1.7, outer size, wood, colours and stripes are as before; 1,722 triangles instead of 1,628, ceiling 1,800. The renders of the other four pieces are unchanged to the pixel or within 0.00001. On 2026-12-22 it was uploaded and looks the same in Studio (disc.furniture-real-meshes); the user has not reviewed it.

## art.furniture-physics | Collision, footprint and surfaces in Studio (studio/FurniturePhysics.luau)
kind: artifact
topic: Our toolkit
depth: 2
parent: art.place-prop
path: studio/FurniturePhysics.luau ; scripts/furniture.py ; lowpoly/furnish.py
sources: repo:studio/FurniturePhysics.luau
based_on: rbx.collision-filter, art.furniture.script, art.lowpoly.furnish, disc.import-half-turn
answers: Can one Luau script build seat, collision boxes and attachments from the furniture sidecar?
tags: put on shelf, plush on shelf, script, slot, module, build, decor, placeOn, isFree, snap, find, problems, placement bounds, collision proxy, surface, clearance, building system
leads: Should decorations be remembered as furniture, surface and offset, so that they move with it and can be saved?

build(model, spec) takes the sidecar's physics block and gives a model its three invisible layers; the meshes stop colliding. decor(model) does it for a small toy: never blocks, still picked by its own mesh. To put a plush, a pastry or another decoration on a shelf, table or seat from a script, call placeOn: it checks edge, height and neighbours, then moves the item onto the named surface. isFree and snap serve a building grid, find turns a picked part into its model, problems lists what is wrong. Everything hangs on the pivot, so PivotTo moves it all; after ScaleTo, build again. Recipes give collision boxes and surfaces to done(); the export writes them in Roblox axes. place_prop.luau calls build when CONFIG.physics is filled. The seat itself is still added by the game. Rays meet the boxes, not the mesh, so a click passes between a table's legs. Checks belong on the server, a client only previews.

## art.no-ladder-climb | Players stop climbing furniture (studio/NoLadderClimb.client.luau)
kind: artifact
topic: Our toolkit
depth: 3
parent: art.furniture-physics
path: studio/NoLadderClimb.client.luau
sources: repo:studio/NoLadderClimb.client.luau
based_on: disc.ladder-climb
tags: climbing, localscript, StarterCharacterScripts, humanoid

A LocalScript of two lines for StarterPlayer.StarterCharacterScripts: it switches the Climbing state of the player's own Humanoid off. Install it together with exact furniture boxes; without it, players climb tabletops and shelves. Checked in a playtest: the state read false after spawning, and table and shelf then stopped the avatar from every side. NPCs need the same call on the server.
