# Furniture system (pilot batch)

The user's furniture brief of 2026-12-21, the construction kit made for it, the
five pilot recipes and what was learned. How colours change inside Roblox is in
31-furniture-recolor.md. "Required" marks what the user confirmed; "ours" marks
a recommendation or a value chosen by Claude.

## bakery.furniture_brief | The user's furniture brief: a two-colour, reusable cottage furniture library
kind: research
topic: Plush and companion furniture
depth: 4
parent: bakery.furniture
scope: cozy_bakery
path: knowledge/sources/furniture-brief/brief.md
sources: repo:knowledge/sources/furniture-brief/brief.md ; user:furniture brief in chat, 2026-12-21
based_on: bakery.furniture, bakery.wood, bakery.fabric, bakery.decisions
tags: furniture library, dining chair, square dining table, armchair, short shelf, woven basket, bench, sofa, counter, primarycolor, accentcolor, recolour, requirements, acceptance criteria, pilot batch
leads: Does the user want the other fifteen pieces made now that the collection is approved? ;; Which grid step does the game's building system use?

Everything here is required by the user. Purpose: a general-purpose, customizable library, not themed only on plushies or bakeries, in the same world as the approved pastries and plushies. Look: warm, sturdy, handcrafted, cartoonish but not childish, simplified but not primitive; intentional outlines and slightly exaggerated proportions. Hearts, ribbons and scallops are used selectively, never on every piece.
Colour: at most two channels. PrimaryColor is wood, wicker or main structure; AccentColor is upholstery, fabric, panels and accents. Everything of one channel recolours together (all upholstery of an armchair; lining, gingham and bow of a basket). Fixed cream or white is allowed inside textile patterns, neutral glass where needed. No further hues, no hue baked into the shading, and no decoration added just to use the second channel. Grain, folds, highlights and pattern contrast must survive, proved in Roblox Studio and not only in Blender.
Geometry: chunky legs, defined tops, small bevels, believable construction, clear negative space; plump cushions, rounded arms, slight compression, distinct padded volumes; no global smoothing. 300 to 1,500 triangles is a starting target, not a limit.
Paint: hand-painted like the approved pastries, with broad tone, restrained contact shade, gentle edge lights, simple grain, soft fabric, readable patterns and woven wicker. Ruled out: flat uniform surfaces, photo scans, heavy noise, strong baked occlusion, painted directional light, plastic shine, needless stitching, over-saturated gradients.
Roblox: matching seat and table heights, floor pivots, wall alignment, modular sizes, simple collision, clear surfaces, attachment points, consistent names, reuse of textures. Roster of twenty: chair, bench, armchair, two-seat sofa, counter stool; square, round, rectangular, coffee and side table; short, tall and wall shelf, cabinet, basket; checkout counter, preparation table, pastry case, display rack, kitchen cabinet. The first five to make are chair, square table, armchair, short shelf and basket; the rest wait for the user's approval of those (the collection was approved with an armchair correction on 2026-12-21; the user has not ordered the rest yet). Each is shown from five sides, grey and textured, as an icon, in several wood and accent colours, and together in a furnished scene.

## art.lowpoly.furnish | Furniture construction kit (lowpoly/furnish.py)
kind: artifact
topic: Our toolkit
depth: 2
parent: art.lowpoly.prop
scope: cozy_bakery
path: lowpoly/furnish.py ; games/cozy_bakery/palette_furniture.png ; games/cozy_bakery/palette_furniture_rough.png
sources: repo:lowpoly/furnish.py
based_on: art.lowpoly.prop, bakery.furniture_brief, rbx.pbr.tintmask, disc.furniture-recolor
tags: furniture kit, beam, board, turned leg, cutout, cushion, upholstery, wicker, gingham, ticking stripes, trim sheet, tint mask, roughness map, weighted normals, channels
leads: Does the shared furniture sheet stay sharp enough at 512 pixels, or does the grain need 1024?

One Kit per asset wraps a Prop and keeps two channels apart: pieces coloured `primary` go to the mesh Primary, `accent` to Accent. beam() is a bevelled timber along any path with its own width and height at every station, so straight rails, raked posts, seats with rounded corners and arched crests are one function; board() is the straight case, turned() a lathe leg whose shade is given ring by ring, cutout() a sawn board with a bevelled outline and holes whose cut is painted dark, stuffed() and cushion() padded volumes that lay a pattern flat on top and straight down over the edge. shade() paints by position with an optional relief term: rounded edges lighter, creases darker, from the form's own curve and never from one side.
All assets share one 1024 RGBA sheet drawn in numpy: three planks, a rail that darkens at both housed ends, a glued-up panel for faces broader than 1.3 studs, end grain, shade strips for wood and cloth, rope, gingham, ticking stripes, a gingham band, wicker and beadboard. A 512 roughness map sits on the same UVs. No tile carries a hue; cream is stored with alpha 0. The preview material computes texel x (1 - alpha + alpha x tint) on sRGB numbers, as Studio does. After building, face-weighted normals keep big faces flat while a single bevel segment shades round. done() records the grid footprint, wall side, collision boxes and decoration surfaces, and a piece that leaves its footprint or has unpainted faces fails its check.

## art.furniture.pilot | Pilot furniture recipes: dining chair, square table, armchair, short shelf, woven basket
kind: artifact
topic: Our toolkit
depth: 3
parent: art.lowpoly.furnish
scope: cozy_bakery
path: recipes/furn_dining_chair.py ; recipes/furn_square_table.py ; recipes/furn_armchair.py ; recipes/furn_short_shelf.py ; recipes/furn_woven_basket.py ; games/cozy_bakery/room_furniture.json ; references/furniture-pilot-views.jpg ; references/furniture-pilot-grey.jpg ; references/furniture-pilot-colors.jpg ; references/furniture-pilot-inventory.jpg ; references/furniture-pilot-room.jpg ; references/furniture-pilot-room-close.jpg
sources: repo:recipes/furn_dining_chair.py ; repo:recipes/furn_square_table.py ; repo:recipes/furn_armchair.py ; repo:recipes/furn_short_shelf.py ; repo:recipes/furn_woven_basket.py
based_on: art.lowpoly.furnish, bakery.furniture_brief, art.bakery, disc.furniture-studio
tags: dining chair, square dining table, armchair, short shelf, bookshelf, woven basket, footprint, slots, seat anchor, approved, recipes
leads: Is a shelf slot 1.73 studs wide enough for the plushies still to come?

The collection is approved by the user in the art direction addendum, with one correction, the armchair (disc.armchair-refit; the refit is not reviewed yet). Not uploaded; their collision boxes, not their meshes, were tested in Studio (disc.furniture-collision). Sizes are width x depth x height in studs, then footprint.
Dining chair, 1,482 triangles, 2.27 x 2.41 x 4.17, 3 x 2.5: raked posts, bowed crest, vase splat with the only heart of the set, turned front legs, gingham cushion. Primary frame, Accent cushion.
Square table, 1,496, 4 x 4 x 2.7, 4 x 4: four real planks between breadboard ends, turned legs, arched aprons. Primary only, on purpose.
Armchair, 1,722, 3.97 x 2.93 x 3.92, 4 x 3: rolled back with a fitted padded inside, bolster arms, striped seat pressed in between them, wooden plinth on bun feet. Primary plinth and feet, Accent all upholstery. Over the 1,500 starting target because the round arms and back need it.
Short shelf, 708, 4 x 2 x 3.96, 4 x 2: two open levels 1.42 and 1.22 high, side boards with sawn feet, a low gallery, flat rear on the wall side. Primary timber, Accent beadboard back.
Woven basket, 1,474, 2.86 x 2.81 x 2.27, 3 x 3: four coils that also shape the outline, plaited foot, rope handles, lining with bow. Primary wicker, Accent lining, pad and bow.
Seat tops are 1.7 studs (0.34 H) and the table top 2.7 (0.54 H), as in the approved cottage chair and table. Attachments: SeatAnchor; TableTop and Setting1 to 4; SlotLower, SlotUpper and SlotTop with Left, Center and Right, and WallBack; SlotCenter.

## art.furniture.script | Furniture pictures, checks and two-mesh export (scripts/furniture.py)
kind: artifact
topic: Our toolkit
depth: 3
parent: art.lowpoly.furnish
path: scripts/furniture.py
sources: repo:scripts/furniture.py
based_on: art.lowpoly.furnish, art.contact-sheet, art.blender-queue, disc.shape-vs-paint
tags: contact sheet, grey render, recolour preview, inventory icon, glb export, sidecar, round trip, validation, collision boxes
leads: Can one Luau script build seat, collision boxes and attachments from the furniture sidecar?

One Blender run builds the assets once and draws any of: five views textured, the same in plain grey, every asset in six wood and accent pairs, 128 pixel icons, close-ups. export writes one GLB per asset, a root at the pivot with the meshes Primary and Accent below it, and a sidecar with triangles, size and centre of each mesh from the pivot, default tints, attachments and the physics block (footprint, height, wall side, collision boxes, surfaces) in Roblox axes, which FurniturePhysics reads (art.furniture-physics). It then imports the file again and compares mesh names, triangles, sizes, UV sets and parent, and exits 1 on any difference. Each asset is also tested for floating pieces, open edges, pieces turned inside out, faces without paint and leaving its footprint.

## disc.furniture-build | What made the pilot furniture soft, sturdy and recolourable, and what failed
kind: discovery
topic: Discoveries
depth: 3
parent: disc.furniture-studio
scope: cozy_bakery
path: references/furniture-pilot-views.jpg ; references/furniture-pilot-grey.jpg ; references/furniture-pilot-colors.jpg
sources: experiment: five render rounds of the pilot, grey and textured, six colour pairs and a furnished room, Blender 5.3, 2026-12-21 ; repo:lowpoly/furnish.py
based_on: art.lowpoly.furnish, art.furniture.pilot, bakery.furniture_brief, bakery.furniture, disc.furniture-recolor, disc.shape-vs-paint
tags: furniture, construction, grain, knots, bevel, weighted normals, bolster arm, rope handle, tint, walnut, ivory, cream, building grid, half stud, footprint, collision, rejected approaches, pending review
answers: L13: How should repeating fabric patterns remain consistent across furniture sizes?
leads: Should very light accents switch the fixed cream of a pattern to a second tone? ;; Do the painted grain and gingham survive Roblox's compression on the real pilot meshes?

Confirmed requirements are in bakery.furniture_brief; the values below are ours and may change.
Shape faults, seen in grey and fixed in the mesh: box-like chair arms (now a rounded outer side and eight cross-sections that close at the front), a back outline with too few points, rope handles that kinked because the section's reference direction switched in the bend (one fixed direction cured it; more segments alone would not), a hexagonal splat, a flat chair rear (now domed to a middle point).
Paint faults, fixed in the sheet or the UVs: an eye-shaped knot on almost every short part (now one plank has a knot, used only for faces at least 0.7 studs wide), blank shelf sides (bmesh's bevel replaces faces, so references kept from before it are dead and the new faces had no paint; the bevel is now built by hand and unpainted faces fail the check), one plank stretched over a two-stud face (three glued boards instead), stripes that bent at the cushion's corners when laid out radially (flat on top, straight down the sides).
What worked: planks and grooves as geometry on the table top but painted beads on the shelf back; bevels mapped to a lighter line with alpha 0.87, so edges still show on walnut; shade strips for legs and cloth, so contact shade sits at joints; one check about 0.2 studs on chair, basket lining and pad.
Limits seen: with an ivory accent the cream pattern all but disappears; neutral shade looks slightly grey on birch and ivory, because no warm hue may be baked in. A mesh's bound_box is stale right after faces are deleted; the round trip caught wrong part sizes in the sidecar.
Grid, our recommendation until the user names the game's step: footprints in half studs with the pivot at the middle of the footprint on the floor, front towards -Y in Blender and -Z in Roblox (disc.import-half-turn), wall pieces with the rear exactly on the footprint's edge. Collision is a list of two to six boxes, tested in Studio with walking, sitting, turning and decorating (disc.furniture-collision). The uploaded meshes behave the same (disc.furniture-real-meshes). Not tested: phones.
