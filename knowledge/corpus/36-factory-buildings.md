# Buildings and street of Build a Plushie Factory

The user asked for this on 2026-12-22: the part-built shops are only a greybox, and real shops
must be charming stylised buildings at the level of the approved furniture. One shop and a
small piece of street come first, for approval.

## bakery.architecture | Building and street standards
topic: Plushie Factory art direction
depth: 4
parent: bakery.plushie_factory
scope: cozy_bakery
sources: user:message and two reference pictures, 2026-12-22 ; repo:references/building-standards.md
based_on: bakery.plushie_factory, bakery.environment, bakery.detail_by_role, bakery.material_grammar, bakery.scale_anchor, bakery.factory_building
tags: building, architecture, shop exterior, storefront, facade, roof, shingles, window, awning, trim, door, landscaping, path, paving, street, plaza, lighting, composition, greybox, placeholder, vertical slice
leads: Which share of a phone's frame time do eight shops with real shingles cost?

USER: final shops are recognisable, charming, stylised buildings, not roofless boxes of Parts; greybox pieces are marked as temporary; the approved furniture and plushies are the benchmark; one polished shop with a small surrounding comes before any other; passing gameplay tests is not visual approval.
STATUS: the user approved the toy shop's overall look on 2026-12-22 and asked for the revisions in bakery.factory_customization first. No second building before the comparison and the Studio tests are seen.
In short: pitched roof with real shingles as tall as the walls, entrance gable, one deep display window, open doorway 11 wide without a step, stone foot and corner posts, overlapping boards, cloth awnings with real stripes, two or three landmarks from the shop's trade, kerbed planting, rounded slabs. Everything above the walls is its own group; no group is ever hidden for a camera (user, 2026-12-23). The full table is in references/building-standards.md.

## bakery.factory_customization | Shop colours, floors, signs and the growing patio
topic: Plushie Factory game design
depth: 5
parent: bakery.architecture
scope: cozy_bakery
sources: user:message, 2026-12-22 ; repo:docs/master-plan-v2.md section 09A in the game's folder
based_on: bakery.architecture, bakery.factory_building, bakery.factory_plan
tags: customization, recolour, region, roof, walls, curtains, awning, wood trim, floor, parquet, patio, expansion, column, sign, shop name, text filter, camera, sidewalk, threshold
leads: Do eight colour regions and two floors need presets, so that a new player gets a matching shop in one tap? ;; Should the patio also hold customers who sit down?

USER: roof, exterior walls, interior walls, wood trim, curtains and awnings are coloured independently; interior and patio floors each have their own patterns, materials and colours; texture detail survives and no default colour is baked in. Furniture keeps its two channels.
USER: the sign board is symmetrical, fixed to the building and separate from its text; text is runtime text, centred, readable from the gameplay camera, and typed names pass Roblox's filter.
USER: shop and outside are one place: no teleport, invisible barrier, needless threshold or separate interior. Nothing of the building is hidden, faded or cut away for a camera; the camera comes closer instead (user, 2026-12-23, replaces roof and walls that made way for the camera).
USER: every shop starts with a small patio that is part of the furnishing area; further columns are bought with earned cash, on layouts of our own. Growing keeps all furniture, extends the buildable area, updates the floor, keeps routes and collision valid. Sidewalks and neighbours stay separate; no permanent planting where the patio will grow.
USER: no income bonus and no decoration score comes from any of it.
USER: before approval, show in Studio: colour combinations, both floors, walking through, furniture outdoors, two more columns with everything kept, collision and customers' routes, readable signs, saving and restoring. No further shop building before that.
CHOICE: columns 6 x 12, two at the start, six at most, added in turn right and left of the door; $60, $120, $200, $300; names up to 22 characters.

## art.lowpoly.architecture | Building kit (lowpoly/architecture.py)
kind: artifact
topic: Toolkit
depth: 3
parent: art.lowpoly.furnish
scope: cozy_bakery
sources: repo:lowpoly/architecture.py
path: lowpoly/architecture.py
based_on: art.lowpoly.furnish, bakery.architecture
tags: building, kit, shingles, siding, awning, window, foliage, paving, channels, tint
leads: Can shingles and paving become repeated small meshes instead of one big one, and is that cheaper in Studio?

Build is the furniture Kit with any number of colour channels on the furniture's own sheet, so a building needs no new texture. It adds siding, sheet_wall, shingles, ridge, awning, window, curtain, foliage, flower, tuft and floors that end straight at a rectangle (planks, parquet, checker, bricks, paving). Sheets such as shingles and floors have no back and must lie on something solid.

## art.architecture.toy-shop | Toy shop with its street (architecture/toy_shop.py)
kind: artifact
topic: Toolkit
depth: 4
parent: art.lowpoly.architecture
scope: cozy_bakery
sources: experiment: Blender 5.3 renders and collision test in Studio, 2026-12-22
path: architecture/toy_shop.py ; references/building-standards.md ; references/toy-shop-front.jpg ; references/toy-shop-corner.jpg ; references/toy-shop-close.jpg ; references/toy-shop-street.jpg ; references/toy-shop-inside.jpg ; references/toy-shop-back.jpg ; references/toy-shop-grey.jpg ; references/toy-shop-slate.jpg ; references/toy-shop-moss.jpg ; references/toy-shop-compare.jpg ; references/toy-shop-studio.jpg ; references/toy-shop-studio-compare.jpg ; references/toy-shop-doors.jpg ; references/toy-shop-curtains.jpg ; references/toy-shop-ceiling.jpg
based_on: art.lowpoly.architecture, bakery.architecture, bakery.factory_customization, bakery.factory_building, art.furniture.pilot
tags: toy shop, building, facade, button window, cotton reel, chimney, colour variants, collision, customers
leads: Does the back wall need a feature once shops stand where players walk behind them?

Groups: WallFront, WallBack, WallPlusX, WallMinusX, Roof, Sign (29,002 triangles together), Garden 8,162, four room floors, four patio floors, Lawn, PatioSide and the PavementSign, one mesh per colour channel, 103 meshes in one GLB. Look approved by the user on 2026-12-22 (first version: references/toy-shop-*.jpg). Revised the same day: mirrored empty sign board, curtains, eight colour regions, floors as groups, patio strip kept free of planting. The first version's sign was lopsided because its outline was sampled off centre and crowned only on top. Uploaded once as model 135106435096734 (game.json, roblox.props) and placed in the game the same day: disc.toy-shop-in-studio. The user approved it as it looks in Studio on 2026-12-22: locked, targeted fixes only, reference for later buildings. Revision asked for by the user later that day: fuller curtains, clean ceiling, folding doors with an Open/Closed plaque, display window lined up indoors. Building 32,501 triangles, 109 meshes in the GLB, new groups DoorLeaf, DoorPull and OpenSign. Uploaded as 91423287773249 (now in game.json; 136933563042505 was a first try with the old window, unused). The user then asked for two corrections: a valance of one cloth and gable windows one can look through (disc.valance-one-cloth, disc.gable-window-blind); 33,869 triangles. After the finishing pass (bows, panelled gables, plank ceiling, roof joints; 36,927 triangles, model 84395058013109) the user gave the final approval on 2026-12-22 and had the place saved as version 9: locked, targeted fixes only.

## art.building.script | Building pictures and clearance check (scripts/building.py)
kind: artifact
topic: Toolkit
depth: 5
parent: art.architecture.toy-shop
sources: repo:scripts/building.py
path: scripts/building.py
based_on: art.furniture.script, art.architecture.toy-shop
tags: building, render, check, doorway, route, clearance, grey
leads: Should the check also measure which part of the facade each material covers?

Builds a file from architecture/, checks paint, triangles, the doorway, the empty room, the patio's ground and the customers' routes, and renders it with approved plushies and furniture in and around it. --check without a picture, --look for a colour set, --grey for the shape alone, --patio N --inside S --outside S for the furnishing, --export for one GLB with a sidecar (place and size of every mesh, collision, panes, sign face), read back to compare.

## disc.join-race | A player who joins while the server starts got no shop
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: experiment: playtest in the saved place without data store access, Studio 0.751, 2026-12-22
based_on: disc.factory-ledger, art.template
tags: race, PlayerAdded, loader, start order, data store, probe, no shop, signal
leads: Should the Loader have a third phase that runs after every start?

The data store probe takes longer in a place saved to Roblox, so the player is already there when services start. The profile then loaded and was announced before the shop service listened, and the player stood without a shop and without an error. Cure: connect PlayerAdded and handle present players in a task.defer, after every start has run. The local file never showed it, because its probe failed at once.

## disc.factory-placement-routes | One rule for where furniture may stand and how customers walk
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: experiment: playtests on a local place with stand-in walls, Studio 0.751, 2026-12-22 ; repo:src/shared/Rules/Plot.luau in the game's folder
based_on: bakery.factory_customization, disc.factory-first-sale
tags: placement, routing, grid, npc, customer, pathfinding, MoveTo, stuck, furniture, doorway, patio
leads: Does the half-stud grid stay fast enough when eight shops each hold 150 pieces?

One module answers both questions, on client and server, without PathfindingService: a piece is refused if any service point could no longer be reached, so whatever may be placed can be walked. Customers look for a new way when the layout changes. Measured: a table moved 10 times during one sale of 4 plushies, 4 more moves refused, 0 of 409 position samples inside furniture, no customer helped along, no errors.
Trap: Humanoid:MoveTo stops short of its target. Waiting for a distance under 0.4 studs never came true at corners, and 8 customers' steps ran into the time limit; 0.75 cured it.

## disc.toy-shop-in-studio | The toy shop with its real meshes in Studio
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: experiment: playtests in the saved place, Studio 0.751, 2026-12-22 ; repo:.roblox/discoveries.md in the game's folder
based_on: art.architecture.toy-shop, bakery.factory_customization, disc.factory-placement-routes
tags: toy shop, building, sign, TextScaled, TextWrapped, lighting, EnvironmentDiffuseScale, seams, draw calls, import, screen_capture, colours, patio
leads: How does the shop run on a real phone? ;; Do colours, floors, patio and furniture come back after rejoining once data store access is on?

Worked with the uploaded meshes: 103 of 103 in place, eight colours, both floors, a name on the sign, patio from two to four columns with every piece where it was, furniture moved outdoors, walls and windows solid, street to shop and back without a step (0.02 studs), roof and near walls hidden while inside, the menu on an emulated iPhone 13, a first sale from 30 cash. Four customers were served while a table was put in 10 places: nobody stuck or inside furniture, 4 bad places refused. 56 draw calls and 31,000 triangles on the Mac.

Fixed on the way: TextScaled with TextWrapped off drew the name at 8 pixels, with it on it broke names in two lines, so the size is computed with GetTextSize. EnvironmentDiffuseScale 0.6 turned cream walls grey-green; 0.2 and warmer ambient light match the renders. Gaps between lawn, kerbs and threshold showed dark ground; coloured parts below close them. Right after a camera jump screen_capture can miss a sign's text; capture twice.

Not tested: saving and rejoining (data store access is off in Studio), two players, a gamepad, a real phone.

## disc.studio-open-file | Opening a place file from outside can bring up another place
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: experiment: Studio 0.751 with two windows, 2026-12-22
based_on: disc.studio-place-cycle
tags: studio, open, rbxl, second window, close_place, studio_id, save prompt

`open -a RobloxStudio file.rbxl` started a second Studio that showed the cloud place instead of the file. close_place and then open_place with the file's path in that window worked. With unsaved changes close_place can report after 60 seconds that the place is still open and then close it anyway, so list the Studios again before the next step.

## disc.folding-shop-doors | Folding doors that cannot push or trap anyone
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: experiment: playtests in the cloud place, Studio 0.751, 2026-12-22 ; repo:src/shared/Rules/Doors.luau in the game's folder
based_on: art.architecture.toy-shop, disc.toy-shop-in-studio, disc.factory-placement-routes
tags: door, folding, hinge, animation, collision, open, closed, customer, npc, owner, visitor, prompt, state machine, pose
leads: Do the doors stay in step for two players on a slow connection? ;; Should Open or Closed be saved between visits?

REVISED (user, 2026-12-24): players passing by must not move the doors, and nothing about them collides; everybody walks through at any time. The block and all collision states described here are gone, only the owner and customers leaving a closed shop move the panels, and the owner's press moves them on that screen before the server answers (15 ms instead of a round trip; 0.45 s to open, 0.6 s to close).
Until then: three layers kept apart: the server decides where the doors belong (attribute DoorsOpen), each client moves the panels by itself, and one thin block closes the doorway. Panels never collide while they move. The block turns solid only after the doors are shut with nobody near; folded panels get their boxes back only at rest. Closing the shop stops new customers at once, those outside turn back, and the doors wait for the last customer inside.
Tested with one player: open and close from both sides, owner walks in and out of a shut shop, a visitor outside is stopped, a visitor inside walks out without being pushed (0.00 studs sideways), a customer holding a plushie paid and left before the doors shut, sewing went on while closed, requests from afar or with a wrong value refused. Not tested: two real players at once, a gamepad, a phone.
Pose: hinge line of panel i lies on the door plane, panels turn left and right in turn by the same angle, so one number moves a whole side. Corners of the last panels cross the middle by up to 0.05 studs at small angles, unseen.

## disc.roof-through-ceiling | Roof parts that came through the ceiling, and windows out of line
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: experiment: mesh check in Blender 5.3 and captures in Studio 0.751, 2026-12-22 ; repo:scripts/building.py
based_on: art.architecture.toy-shop, art.building.script
tags: ceiling, clipping, chimney, gable, shingles, interior, z-fighting, doubled surfaces, window, alignment, cornice, curtain
leads: Should the building check also compare the heights of rods, sills and rails in a room?

The gray block indoors was the stone foot of the chimney, 2.3 studs through the roof; the red strip and points were the entrance gable's shingles and timber. Cure: cut them inside the roof's thickness (Build.cut_below), nothing removed that shows outside. scripts/building.py now fails on anything below the ceiling, on doubled surfaces and on hits in the doors' swing. It did not see that the display window's sill, rod and skirting sat lower than the other windows': the user did, from one picture. Look along every wall for lines that should run through.
Capture trap: right after an import some meshes have not loaded, so a ceiling can look missing or red. Preload the parts, wait two seconds, then capture. White hairlines under the ceiling: see disc.gable-window-blind.

## disc.valance-one-cloth | A valance is one gathered cloth, not a row of pillows
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: user:message, 2026-12-22 ; experiment: Blender 5.3 renders of both versions, 2026-12-22 ; repo:lowpoly/architecture.py
based_on: bakery.material_grammar, art.lowpoly.architecture, art.architecture.toy-shop
tags: curtain, valance, fabric, cloth, drapery, gathered, folds, scallop, sphere, pillow, rejected look, continuous mesh, stylization
leads: Should tablecloths, bed covers and market awnings use the same gathered skin?

Rejected by the user: a fuller valance built as one bulging pillow per scallop. It read as a row of spheres, because every scallop closed on itself. Cure: Build.valance, one closed skin lofted along the rod. Eleven or so points run round the cloth (up the back, over the rod, down the front, round the hem) and every station along the rod shares them, so light and creases run on without a break. Folds of about 1.3 studs, each a little different in width, stand out 0.08 studs at the gather and 0.36 at the hem; the hem hangs a fifth lower on the crests. Folds half as deep with paler creases looked like a plain band: shade in the crease (0.42 against 0.95 on the crest) matters as much as depth. Fullness and side panels stayed.

## disc.gable-window-blind | The upper windows were painted panes, and white hairlines are sun on edges
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: experiment: captures and recolour test in Studio 0.751, 2026-12-22 ; repo:architecture/toy_shop.py ; repo:scripts/building.py
based_on: art.architecture.toy-shop, disc.roof-through-ceiling, bakery.architecture
tags: window, gable, attic, glass, opening, normals, blocked, hairline, white line, specular, bevel, overlay, GlobalShadows, ceiling
leads: Would sun shadows, or a rougher sheet for indoor timber, remove the last light edges on door posts?

Upper windows: normals were right and there was no opening. Wall and lining were closed, an opaque yellow pane stood on each side, and outside it stood 0.2 studs in front of the bars and hid them. Now both faces have a hole, with one frame, one set of bars and one glass pane; the game fades that pane with the roof. scripts/building.py looks through every pane both ways and fails if anything is in the way.
White lines near the ceiling had two causes, told apart by tests in Studio.
1. On edges (cornice, door beam, curtain heading): the sun's own reflection on narrow edges that look up. GlobalShadows is off, so the sun shines through the roof. They stayed white with the timber tinted and without environment reflections, and vanished with Lighting.Brightness at 0. Cure in the model: cornice and door beam end inside the timber above them; the old and new model from the same camera show the difference.
2. Thin crossing lines with ruler ticks that lie over everything: Studio's own guides in the Edit view. They stay with the light off and with nothing selected, and are absent from a playtest at the same camera. Not geometry.
So for any stray line: light off first, then the same camera in a playtest.
Since 2026-12-23 the ceiling and upper windows show from inside as well: the script that hid the roof is gone.
Also found: the sidecar's sizes counted loose vertices of other colours, so some meshes looked too big in the check; fixed in the export.

## bakery.asset_quality | Permanent asset quality standards
topic: Plushie Factory art direction
depth: 4
parent: bakery.plushie_factory
scope: cozy_bakery
sources: user:message, 2026-12-22 ; repo:references/STYLE.md
based_on: bakery.plushie_factory, bakery.material_grammar, bakery.architecture, bakery.factory_customization
tags: quality, standard, finish, surface, material, junction, interior, exterior, fabric, accessory, recolour, texture, viewing angle, inspection, asset, building, furniture, permanent
leads: Which of these standards do the furniture and plushies already approved still miss from below and behind?

USER, permanent, for every asset:
1. All visible interior and exterior surfaces require intentional material treatment.
2. Architectural junctions must connect cleanly.
3. Detailed exterior assets must receive a comparable level of interior finishing.
4. Fabric accessories must follow recognizable fabric construction.
5. Textures must remain compatible with player-controlled recoloring.
6. Assets must be inspected from all relevant gameplay viewing angles, not just their promotional render.
How we check 2 and 6: building.py renders peak, ridge, valley, eaves, soffit, gable and ceiling close up with backs hidden as in Roblox, and fails when a line of sight goes through a surface's back and on (disc.roof-junctions).

## disc.roof-junctions | Roof edges: mitred boards, sunk caps, one valley, and a test for holes
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: user:message, 2026-12-22 ; experiment: Blender 5.3 renders and hole test, 2026-12-22 ; repo:architecture/toy_shop.py ; repo:lowpoly/architecture.py ; repo:scripts/building.py
based_on: art.architecture.toy-shop, art.lowpoly.architecture, bakery.asset_quality, disc.roof-through-ceiling
tags: roof, ridge, cap, fascia, barge board, gable, peak, mitre, valley, shingles, soffit, hole, backface, gap, junction, overlap, eaves
leads: Can the hole test also run on furniture and plushies, from a seated player's height?

Faults the user saw: barge boards crossed at the peak, ridge caps floated. Causes: the boards' section was turned with the wrong sign, so they lay almost flat (a third of the meant height, a red strip of roof below them) and two square ends crossed; the caps were half tubes that ended 0.07 studs above the shingles, and at the gable stood in the air.
Cures: `rake` makes one board over the peak with an upright section at every station, so it is mitred by construction. `Build.ridge` gives caps sides that follow the slope and sink 0.1 into it; the last cap rests on the boards. `Build.carve` cuts the shingles of both roofs at the valley. Trim boards cover the wall boards' ends, soffits have boards. The fascia runs up to the beam over the door, and the main roof's lowest shingles run in under the porch's eave.
Hole test: Roblox does not draw backs, so a line of sight that meets a back and then goes on over 3 studs, or into the sky, is a hole. 56 viewpoints round the roof, 6 in the room, and about 200 close by, all round and below the three peaks and the porch's eaves; about four seconds. Caps raised by 0.3 studs give 17 sightings each; the slits between approved shingles at most 6, so 8 is the limit.
The first version looked only from afar and passed a roof that failed in Studio: seen from below, sky showed under the end caps, because their hollow underside faced up (outwards from a centre fails for a hollow shape; give that face its direction). The close viewpoints reported it 40 to 140 times per spot. They do not find parts that cut into each other: the finial's foot through the disc was seen only in a Studio close-up.

## disc.ceiling-own-colour | Plank ceiling, panelled gables and cloth bows without new textures
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: user:message, 2026-12-22 ; experiment: Blender 5.3 renders, 2026-12-22 ; repo:architecture/toy_shop.py ; repo:lowpoly/architecture.py
based_on: bakery.asset_quality, bakery.factory_customization, disc.furniture-recolor, disc.valance-one-cloth
tags: ceiling, planks, boards, grain, beadboard, panelling, gable, bow, tieback, ribbon, colour region, channel, tint, wood tile
leads: Would ready-made colour sets help a player who does not want to choose nine colours one by one?

Tested in a Studio playtest, 2026-12-22: each of the nine regions set through the server request changed only its own meshes; the panel steps through one region at a time, so a ninth needs no room. At that time a script hid the roof from a player inside; it was removed on 2026-12-23.
Ceiling: the underside had the wood trim's channel, so ceiling and trim could not differ. Now a channel and a ninth colour region, Ceiling; profiles without it get the default when they load. The plank tile's dark streaks were too loud overhead. The turned-wood tile works better: its u is lightness, so each board takes one tone (0.62 to 0.78), and a quarter of its v gives one or two soft grain lines.
Gable: beadboard tile with the wall's own step (3.16 studs for six boards) and phase, so boards stand above boards; v stays between 0.24 and 0.74, away from the tile's shaded ends.
Bow: loops are lofted puffs with a crease that fades outwards and a dark inside at the outer fold. The crease's shade shows more than its depth. 370 triangles with band, eight in the shop.

## bakery.market_proposal | Four discovery-gated ingredient stands (approved)
topic: Plushie Factory game design
depth: 6
parent: bakery.factory_market
scope: cozy_bakery
sources: user:Phase B message, 2026-12-22 ; user:approval of the four stands, 2026-12-22
based_on: bakery.factory_market, bakery.factory_plan, bakery.asset_quality, bakery.ui_typography
tags: market, stand, stall, cotton corner, rainbow threads, specialty stitch, dreamy goods, unlock, discovery, threshold, rotation, staple, stuffing, fabric, sachet, ribbon, recipe matrix, availability, attendant
leads: What should the level 2 machine upgrade cost, so it is affordable before the third threshold? ;; Which of the thirteen designs without a modelled animal should be swapped for variations of existing ones?

STATUS: the look of all four stands is approved by the user (2026-12-22) and they are to be built into the game. This replaces the single Materials Store and its catalog. The look is locked: targeted fixes only.
USER: Cotton Corner is open from the start, Rainbow Threads after 3 different designs, Specialty Stitch after 8, Dreamy Goods after 16; names, thresholds and catalog are starting values for progression testing. Unlocks are personal and lasting; duplicates, batches and mutations never count; the server checks access and purchases.
USER: coloured fabric rather than coloured stuffing, since fabric sets the theme. Stuffing kinds are ingredients, not grades; sachets are ingredients, not a statistic. No new currency, minigame, luck item or worker role.
USER: every stand has its own silhouette, materials and way of showing its goods, from shared modular parts; never four recoloured boxes. A locked stand is seen from outside with a sign such as "Discover 8 Plushies to Unlock."
USER: display anchors show the present shared rotation, and nothing is for sale that is not on one (bakery.market_display); fixed decoration may stay. The approved animals serve as attendants if that stays cheap. All signs in Fredoka.
USER (2026-12-23): limited rotating stock is intended, for the anticipation of waiting for an ingredient. Later progress may need materials from several rotations; bought ingredients keep for ever. Never make progress impossible: tell temporary scarcity from an unlock nobody can reach. Give recipes several authored outputs before adding market stock. The first three discoveries open Rainbow Threads and its colours alone carry a player to eight.
Values (matrix and rotation rules approved by the user, 2026-12-23): 24 materials, 26 recipes, 40 designs; the audit and the generator are in the game project (docs/market, tools/market_catalog.py).

## bakery.market_garden | The market garden: environment direction
topic: Plushie Factory game design
depth: 7
parent: bakery.market_proposal
scope: cozy_bakery
sources: user:approval of the four stands, 2026-12-22 ; repo:references/building-standards.md
based_on: bakery.market_proposal, bakery.architecture, bakery.plushie_factory
tags: environment, garden, market, path, hedge, vegetation, planting, gate, room, plaza, landscape, outdoors
leads: Does the user approve the garden in Studio with the real meshes? ;; Where does the Furniture Store go in the garden?

USER: no straight row of stalls on a bare paved area. A cosy, connected market garden with organic paths, vegetation and distinct sections that unlock. No extra game systems, no redesign of approved assets.
CHOICE: curved slab paths from the sidewalk to a pond, and from there through four gates into four hedge rooms with one stand each. Every room is planted in its stand's colours. A closed room is seen over its hedge, with a rope and a sign in the gate, per player.
CHOICE: nothing tall stands between a gate and the way to it, so gate names stay readable; trees stand behind the rooms.
OPEN (user, 2026-12-23): the nature is a first version, refined later, not approved yet. Seen in Studio: pointed leaves look spiky beside the soft stands, all trees share one shape, the lawn is empty to the horizon, path edges are bare. Proposed: rounder foliage, two or three tree shapes, planting along paths, gentle hills and tree groups; stands, paths and gates stay.

## art.market.concept | The four market stands, approved visual references (architecture/market.py)
kind: artifact
topic: Toolkit
depth: 4
parent: art.lowpoly.architecture
scope: cozy_bakery
sources: experiment: Blender 5.3 renders, 2026-12-22 ; user:approval of the four stands, 2026-12-22
path: architecture/market.py ; architecture/sugar.py ; scripts/market.py ; references/market-stands.jpg ; references/market-stands-concept.jpg ; references/market-closeups.jpg ; references/market-counters.jpg
based_on: art.lowpoly.architecture, art.architecture.toy-shop, bakery.market_proposal
tags: market, stall, stand, counter, shelf, cloth roll, bolt, folded cloth, basket, wicker, spool, yarn, sack, pellets, foam beads, pincushion, sachet, pedestal, canopy, name board, rope, locked, attendant, display anchor, approved, reference
leads: How few triangles can a stand have when goods are shared meshes placed many times?

APPROVED look (user, 2026-12-22): references/market-stands.jpg, refined as asked in the same message; market-stands-concept.jpg is the version the approval was given on. Keep silhouettes, decorations and merchandise.
Refined: woven wicker baskets with rim and handles; a fabric roll is a card core with wound ends and a loose end; weighted stuffing is a sack of pellets with a scale-weight tag; foam beads have a bin; the pincushion sits in a turned ring; shelves rest on brackets; Dreamy's canopy is one softly swelling gathered cloth with a folded valance; sachets carry charms and stand on cushioned pedestals; rainbow and purple are softer.
In the file: GOODS (a display model for every material look, tinted by the channel Cloth), DISPLAY (one place for each ingredient on sale: 2, 4, 2, 2, see bakery.market_display), ATTEND (animal, place, step), SOLID (collision boxes), SIGN (place of the live name). Stands have 21,800 to 28,700 triangles since the detail pass of 2026-12-23 (20,400 to 24,500 before; most of the rise is sixteen real ribbon rolls). `scripts/market.py --check` compares meshes with collision boxes and walks a grid; `--export` writes MarketGarden.glb and its sidecar, `--layout` only the places of the pieces, `--below` draws the view up under a roof, `--view` close-ups by name (counter, rack, tomato, inside, back, vault, high_left, high_right, high_back ...), `--inspect` lists parts in the air and checks the display places.
Detail pass (user, 2026-12-23): ribbon tails leave the outer turn of their roll as one strip with thickness; the tomato has six lobes, felt leaves, pins stuck in its shoulder and a piped collar on the lid; the fox stands 0.35 higher to be seen over the foam beads. Rainbow's counter holds four displays, two on each side of the rabbit; its pellet sacks gave way to a basket of short rolls.
Dreamy's canopy, seen in Studio from above (2026-12-23): five post tops came through the cloth and the straight-sided honey cord cut in and out of it. Posts now end inside their drapes, drapes end in the slope of the canopy, and the cord follows every strip's swell.
Undersides (2026-12-23): Cotton's and Rainbow's gables are boarded (gable()), Specialty has a boarded ceiling (soffit()), Rainbow's vault shows its stripes and two hoops, Dreamy's ring is open, so the canopy's two colours show.
Cotton's stall is Stuffing Central since 2026-12-25: three open stuffing sacks on a cradle (architecture/stuffing_crest.py, approved by the user) instead of the cotton bolls, now 21,742 triangles; `scripts/stuffing.py -- --export` exports this stall alone, asset 76159622341435.
What a render pointed out: a boarded wall needs two faces, one a side; plain white goods vanish on a cream wall until ribbons tie them; checks made of raised strips look like loose string, the painted gingham tile with piped corners does not; trays that fold out need the front posts set back.

Since 2026-12-26 scripts/market.py also builds the fifth stand (`--what sugar`, `--export --only sugar`, architecture/sugar.py, see bakery.sugar_stitch); the approved four and their export are unchanged.

## art.market.garden | Market garden kit and plan (architecture/garden.py)
kind: artifact
topic: Toolkit
depth: 5
parent: art.market.concept
scope: cozy_bakery
sources: experiment: Blender 5.3 renders and collision check, 2026-12-23
path: architecture/garden.py ; exports/glb/cozy_bakery/MarketGarden.glb ; exports/glb/cozy_bakery/MarketGarden.json ; references/market-garden.jpg ; references/market-garden-studio.jpg
based_on: art.market.concept, bakery.market_garden, art.lowpoly.architecture
tags: garden, path, slab, hedge, pond, gate, flower bed, bush, tree, topiary, lavender, lamp, bench, layout, export, instancing
leads: How many draw calls does the garden cost on a phone with repeated meshes?

Fifteen pieces placed 259 times by layout(): paths, pond, bed, hedge, bush, meadow, cotton plant, topiary, lavender, star lamp, gate, lock, tree, lamp, bench. Paths are slabs cut by a distance field round curved lines. Every group is exported round its own origin, so repeated pieces share meshes: 174 meshes with 142,654 triangles make a garden of about 321,000.

## disc.gated-garden-walls | A garden room closed by hedges needs walls of 14 studs
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: experiment: Studio 0.751 playtest with path finding, 2026-12-23
based_on: bakery.market_garden, art.market.garden
tags: gate, lock, hedge, collision, jump, pathfinding, per player, unlock, barrier, playtest
leads: Do players mind the invisible wall over a low hedge before a room opens?

Hedges with 8 stud walls let the path finder in with AgentCanJump: a jump lifts 7.2 studs, so from a 2 stud bush the feet reach 9.2. With 14 studs all three closed rooms gave NoPath, jumping included. The walls belong to the closed gate's model, and each client switches off its own when the player has opened the stand, so an open room has only its low hedge. A client's local CanCollide counts in its own path finding, which makes PathfindingService a quick test of per-player gates. The server still checks unlock, stock, distance and money on every purchase.
In the same playtest, with stand-in boxes: three designs bought for, sewn and partly sold in two minutes, Rainbow Threads opened by itself, the panel dealt new stock while open; goods out of stock, a 13th unit, buying from afar and a bad amount were refused.

## disc.market-in-studio | What the real market models showed in Studio that renders did not
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: experiment: Studio 0.751, real meshes in Edit and in a playtest, 2026-12-23
based_on: art.market.concept, art.market.garden, bakery.asset_quality
tags: market, lawn, glare, plaster, point light, shade, underside, ceiling, soffit, lathe, cap, bones, skinned mesh, attendant, draw calls, plush sheet, magenta
leads: How many frames a second does the garden give on a low-end phone? ;; Should every building script draw a view from below by default?

Shine: a SmoothPlastic lawn turned white towards the low sun; Plaster stays matt, with a lighter colour (9CC26E for 87A860). Shade: the sun stands behind the stands, so whites went grey; one PointLight each, range 15, brightness 0.4, no shadows, brings the approved colours back.
Undersides: four roofs were flat single tones from below, against the user's standard. Dreamy's was a fault: a lathe whose profile starts away from the axis gets flat caps, so the honey ring was a disc 14 studs wide that hid the canopy and its lamp. Give a ring its own closed cross-section with raw().
Floor: gaps between planks showed the lawn as green lines; one dark part lies underneath now.
Bones: a skinned GLB uploaded through Open Cloud kept all 17 bones, and turning Bone.Transform on the client is enough. The fox showed pink patches: its fading tile was added to the plush sheet after that sheet was uploaded. Compare palette_hash with the sheet before using a model that is newer than the upload.
Cost on a desktop: 955 mesh parts from 133 meshes, 136 draw calls and 213,000 triangles on arrival, 241 and 416,000 from above. No phone was measured.

## bakery.market_display | Everything for sale stands on a display place (permanent standard)
topic: Plushie Factory game design
depth: 7
parent: bakery.market_proposal
scope: cozy_bakery
sources: user:market stand detail pass, 2026-12-23 ; user:market stock system message, 2026-12-23 ; repo:architecture/market.py
based_on: bakery.market_proposal, art.market.concept, disc.stock-from-clock
tags: merchandise, display, slot, attachment, counter, ingredient, rotation, stock, scarcity, countdown, name card, market, stand, standard
leads: Do players come back for an ingredient they saw leave the counter? ;; Should a stand hint at what the next stock brings?

USER: every ingredient that can be bought now has its own physical display, and the purchase panel never offers more. Exactly two places at Cotton Corner (Plain Stuffing and White Cotton Fabric, always), four at Rainbow Threads (four different colours out of seven), two at Specialty Stitch (one stuffing: weighted or foam beads; one specialty fabric or trim), two at Dreamy Goods (one scent, one premium fabric). Weighted Stuffing left Rainbow Threads.
USER: goods sit naturally: no clipping, floating or overlap, clearly apart, and never in front of the attendant. They change with the shared rotation and always match the ingredient's ID. Active goods look different from fixed decoration. Purchases and personal quantities stay with the server. A countdown shows the next refresh.
SUPERSEDED (user, 2026-12-23): two places at every stand with a longer list in the panel. That conflict was named first and the user settled it with the numbers above.
CHOICE: the mark of active goods is one round display stand: cream drum, honey rims, pink felt top and a card with the ingredient's name in live Fredoka. Decoration never stands on one, and decoration never shows a kind of goods the stand does not sell.
CHOICE: model side: DISPLAY and showpiece() in architecture/market.py; every good stands on its base at height 0 within radius 0.74; at Rainbow Threads the attendant stands in the middle between two pairs. Game side: attachments Display1 to Display4 on the stand's counter with the attribute MaterialId; Market.stock is the whole stock in the order of the places, and counter, panel and server check all read it; MarketBuilder.display swaps the model (tag MarketGoods) and the card.
SUPERSEDED (user, 2026-12-24): the single model on a place, the panel, the amount as a number and the countdown at the counter: see bakery.market_baskets. The places, the round display stand and the one list stay. A test compares the number of places in the model with the stock.

## bakery.market_baskets | Physical stock: one model in the basket is one unit (user's rule)
topic: Plushie Factory game design
depth: 8
parent: bakery.market_display
scope: cozy_bakery
sources: user:message, 2026-12-24 ; repo:src/client/Market/Basket.luau in the game's folder ; repo:docs/market/baskets in the game's folder
based_on: bakery.market_display, disc.stock-from-clock, art.market.concept
tags: basket, crate, tray, stock, unit, sold out, sign, rarity, purchase, animation, restock, personal, client side, pooling, proximity card, no menu, market
leads: Can furniture be sold the same way, or are its pieces too large to show every unit? ;; Do players count the units, or do they only see full and nearly empty?

USER: no number of what is left anywhere. Each display place holds a themed basket, crate or tray; each model in it is exactly one unit, arranged neatly without clipping, floating or overlap. A purchase takes one model out and into the inventory, the container gets emptier, an empty one shows a small Sold Out sign, new stock appears in it with an animation. The card at the stand shows only name, rarity and the button with the price. Personal amounts and the shared rotation stay; each player sees their own. No further shop menus.
CHOICE: straw basket for piles (cotton, sachets), slatted crate for rolls, low tray for ribbon, pellets and beads. 12 places in each, the whole personal share: three rows of four on steps, two layers of six, or a ring of seven, one in the middle and four on top. A test computes that units never touch, stay inside and that neighbouring containers stay apart; the last one put in is the first one sold.
CHOICE: what has no limit (Cotton Corner) shows 12, empties with every purchase and is filled up 1.2 seconds after the last. The time until new stock is only on the Sold Out sign.
CHOICE, may be changed: rarity follows the stand (Common, Uncommon, Rare, Epic) and has no effect.
Build: only the player's own device makes the models, from amounts the server already sends; they collide with nothing, cast no shadow, are kept for use again and exist only within 60 studs. Most triangles in one container about 15,000 (fleece), four crates of plain rolls about 17,000: desktop Studio, no phone yet.
Crates, trays and the sign are plain parts and wait for the user's approval of their look; basket and goods are the approved market models.

## disc.baskets-in-studio | Several prompts on one counter, and trials with other numbers
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: experiment: playtests, Studio 0.751, 2026-12-24 ; repo:.roblox/discoveries.md in the game's folder
based_on: bakery.market_baskets, disc.stock-from-clock
tags: ProximityPrompt, nearest, camera, exclusivity, BillboardGui, AlwaysOnTop, click, playtest, config, hash, animation, error loop, Edit
leads: Does the nearest basket also feel right with a thumbstick and a camera behind the player?

Of several ProximityPrompts in reach Roblox shows the one nearest to the middle of the view, not to the player, so the card named the neighbour's goods. Enable only the prompt nearest to the character, with 0.3 studs of margin against flicker.
A prompt with Style Custom and an own BillboardGui in PlayerGui answers the key and a click or tap on its button. Captures leave the billboard out while AlwaysOnTop is on.
To test locked or slow things without a cheat in the game: change the config script in Edit, start the playtest, put the script back in Edit while it runs and compare its hash. Used for open stands, 90-second rotations, start money, and a plush on the shelf with impatient customers.
An animation runner that removes a run only after its step has worked keeps a failing one for ever: trial displays destroyed too early in Edit wrote one error every frame until their list was emptied.

## bakery.closeup_inspection | Close-up inspection of every asset (permanent requirement)
topic: Plushie Factory game design
depth: 5
parent: bakery.asset_quality
scope: cozy_bakery
sources: user:market stand detail pass, 2026-12-23
based_on: bakery.asset_quality, disc.market-in-studio
tags: quality, inspection, close-up, checklist, floating, intersecting, texture, material, angles, screenshot, Studio, standard
leads: Can the search for parts in the air run on every furniture and prop recipe too?

USER: inspect every asset from the front, back, both sides, overhead and close up at gameplay distance before calling it done. Check structural connections, material and texture assignments, floating or disconnected geometry, wrong intersections, goods on their places, signs and their supports, collision and reach of the interaction. Show close-ups from the real Roblox Studio, not only renders. Better detail comes from thoughtful construction and economical textures, not from more polygons.
CHOICE: three cheap checks come before the pictures: `scripts/market.py --inspect` (parts that touch nothing), `scripts/sheet_check.py` (faces on unused paint, sheet older than the model), `--check` (collision and walking).

## disc.detached-parts | A search for parts that touch nothing finds what pictures hide
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: experiment: Blender 5.3, four market stands, 2026-12-23
path: scripts/market.py
based_on: bakery.closeup_inspection, art.market.concept
tags: floating, disconnected, BVH, overlap, connected component, inspection, quality check, geometry
leads: Would the same search find loose parts in the toy shop?

Split each stand into the pieces it was built from, link pieces whose surfaces overlap or come within a small gap (BVHTree.overlap and nearest points), then walk from the ground: whatever is not reached hangs in the air. Four approved stands had such parts that no picture had shown: name boards in front of their posts, gables short of the cloth, canopy stars, hanging cords, a lamp and a crescent. It cannot judge whether a joint looks right, so the close-ups stay. Nor does it see the opposite fault, a part that comes out through a surface: five post tops stuck out of a canopy and only a view from high up at the sides showed them (scripts/market.py --view high_left,high_right,high_back).
Prints on a round roll need cutting along the roll's faces: a flat patch sinks into them and shows holes.

## art.sheet-check | Paint check of exported models (scripts/sheet_check.py)
kind: artifact
topic: Toolkit
depth: 4
parent: art.lowpoly.architecture
scope: any
sources: experiment: run on the three walking plushies and the market garden, 2026-12-23
path: scripts/sheet_check.py
based_on: art.lowpoly.architecture, bakery.closeup_inspection
tags: palette, sheet, UV, magenta, hash, upload, check, GLB
leads: Should this run in the session hook that guards uploads?

`python3 scripts/sheet_check.py --sheet plush <file.glb> ...` needs no Blender. It counts the faces whose UVs land on unused magenta paint and says whether the sheet is newer than the uploaded one. `--without <tile>` rebuilds an older sheet to find out what an upload held. Run it before every upload.

## disc.stale-sheet-magenta | Magenta on a finished model means the uploaded colour sheet is older
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: experiment: sheet rebuilt without the newer tile, 2026-12-23
based_on: art.sheet-check, disc.market-in-studio
tags: magenta, pink, palette, sheet, texture, UV, fox, hash, upload, plush
leads: Should the export refuse a model whose sheet hash differs from the uploaded one?

The market's fox had bright magenta ears, legs and tail in Studio. Its geometry, UVs, material and recipe were unchanged since approval. The fox's fading tile rust_to_cocoa was added to the plush sheet after that sheet was uploaded: rebuilt without this tile the sheet has exactly the uploaded hash, and 774 of the fox's 2,496 faces fall on unused magenta; with it none do. Bear and rabbit use older tiles only. The cure is the current sheet (124048925131132), never new UVs. Proven in Studio the same day: with the new sheet the fox has no magenta. A picture uploaded minutes earlier may first fail to load with "No asset content representation found", although moderation says Approved; it came by itself, so wait and never upload again.

## disc.stock-from-clock | A shared rotation needs no messages when it comes from the clock
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: experiment: 201 packs tested offline with Lune and one change of stock in Studio, 2026-12-23
based_on: bakery.factory_market, bakery.market_proposal
tags: rotation, stock, seed, shuffle, server time, deterministic, quota, server hop, market
leads: Can the furniture rotation use the same function with its own interval?

The rotation number is the server time divided by 300 seconds. It seeds a shuffled pack that is dealt out before the next shuffle, so all servers and clients show the same goods without a message, and every material comes up equally often. The profile stores the rotation number with the amounts bought, so changing servers refills nothing.
Fair dealing (2026-12-23): a slot with one place shuffles each half of its pack by itself, so nothing comes twice in a row and the longest absence stays near one and a half packs (6 fabrics: 7 refreshes at most). A slot with several places deals neighbouring windows round the pack (4 of 7: a colour misses 2 refreshes at most) and swaps one card when a new pack would open with the last deal, so every refresh changes something. A plain shuffle did neither.

## disc.unlock-audit | Test unlock thresholds against every rotation, not the average
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: experiment: exhaustive audit of the market proposal, 2026-12-22
based_on: bakery.market_proposal, bakery.factory_market
tags: progression, threshold, unlock, rotation, audit, soft lock, staple, recipe, economy
leads: Do real players reach 8 and 16 designs at the pace the audit suggests?

For each gate, count the designs in reach with permanent goods plus one single worst rotation of every open stand, for each machine level. With 4 of 7 colours and 2 of 4 prints shown, the worst case gives 3 of 3, 9 of 8 and, with a level 2 machine, exactly 16 of 16; a level 1 machine gives 11 in one rotation and 19 over several. Permanent goods alone would give 5 and 10, so rotation size matters as much as the recipes.
With 2, 4, 2, 2 places (2026-12-23) one stock is meant to be too little later on, so the question became reachability: grow the set of designs over all rotations until nothing new opens (no fault may remain at any machine level), then simulate players for the wait. Any four colours give 10 designs of the 8 needed; Dreamy Goods waits 1 refresh on average and 2 at most in 2,000 simulated players. Missing features show up the same way: without machine upgrades 19 of 40 designs cannot be made, however long somebody waits. The same script follows the cash of somebody who makes each design once: never below $6, without upgrade prices, which are not set.
