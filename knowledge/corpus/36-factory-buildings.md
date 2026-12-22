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
In short: pitched roof with real shingles as tall as the walls, entrance gable, one deep display window, open doorway 11 wide without a step, stone foot and corner posts, overlapping boards, cloth awnings with real stripes, two or three landmarks from the shop's trade, kerbed planting, rounded slabs. Everything above the walls is its own group and hidden for whoever is inside. The full table is in references/building-standards.md.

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
USER: shop and outside are one place: no teleport, invisible barrier, needless threshold or separate interior. Roof and walls never block the camera of someone furnishing or working.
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
path: architecture/toy_shop.py ; references/building-standards.md ; references/toy-shop-front.jpg ; references/toy-shop-corner.jpg ; references/toy-shop-close.jpg ; references/toy-shop-street.jpg ; references/toy-shop-inside.jpg ; references/toy-shop-back.jpg ; references/toy-shop-grey.jpg ; references/toy-shop-slate.jpg ; references/toy-shop-moss.jpg ; references/toy-shop-compare.jpg ; references/toy-shop-studio.jpg ; references/toy-shop-studio-compare.jpg
based_on: art.lowpoly.architecture, bakery.architecture, bakery.factory_customization, bakery.factory_building, art.furniture.pilot
tags: toy shop, building, facade, button window, cotton reel, chimney, colour variants, collision, customers
leads: Does the back wall need a feature once shops stand where players walk behind them?

Groups: WallFront, WallBack, WallPlusX, WallMinusX, Roof, Sign (29,002 triangles together), Garden 8,162, four room floors, four patio floors, Lawn, PatioSide and the PavementSign, one mesh per colour channel, 103 meshes in one GLB. Look approved by the user on 2026-12-22 (first version: references/toy-shop-*.jpg). Revised the same day: mirrored empty sign board, curtains, eight colour regions, floors as groups, patio strip kept free of planting. The first version's sign was lopsided because its outline was sampled off centre and crowned only on top. Uploaded once as model 135106435096734 (game.json, roblox.props) and placed in the game the same day: disc.toy-shop-in-studio. The user approved it as it looks in Studio on 2026-12-22: locked, targeted fixes only, reference for later buildings.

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
