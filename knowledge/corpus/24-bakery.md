# Cozy bakery art direction and the first bakery test (2026-12-21)

The user's in-depth style guide for furniture and baked goods
(references/cozy-bakery-guide.md), what the toolkit took from it, and the
first test models built to it.

## ref.bakery | Cozy bakery style guide (user-provided)
topic: Style references
depth: 1
parent: ref
scope: cozy_bakery
sources: user: Cozy Bakery - Roblox 3D Asset Style Guide, 2026-12-21 ; repo:references/cozy-bakery-guide.md
tags: bakery, furniture, baked goods, art direction, style guide, rubric
leads: How should a single-texture palette pipeline represent tiling textile patterns such as gingham on cushions?

An art-direction report and modeling brief for a cozy, stylised low-poly bakery: furniture and equipment that are orderly (thick parts, small bevels, real negative space, quiet colour) and baked goods that are organic and richer (plump dough, crust and filling boundaries, golden-to-toasted colour, darker creases, a few large garnishes). It sets proportions as ratios of the avatar height, triangle bands per asset category, a palette by material role, a baked-colour stack, a deliverable contract (pivots, attachments, collision proxy, views), and a 100-point rubric with hard failures. It states that its numbers are proposed starting values, not measurements from the screenshots it was written from. A later package refines it (bakery.priority): where they differ, the package and the user's newer briefs win.

## ref.bakery.shading | Flat and smooth shading in one prop
topic: Style references
depth: 2
parent: ref.bakery
sources: repo:references/cozy-bakery-guide.md
tags: normals, smooth shading, flat shading, sharp edges, low poly
answers: How do Blender add-ons for procedural low-poly assets structure their building blocks?

The guide rejects flat shading everywhere: sharp seams keep split normals, curved food and upholstery are smooth, and broad furniture planes stay flat. The toolkit had forced flat shading on every face; it now stores a per-face smooth flag (p.smooth()), runs Blender's sharp-from-angle pass so rims and creases inside smooth pieces stay crisp, then reapplies the flags, because that pass marks every face smooth. Its building blocks follow the guide's form table: bevelled boxes, frustums, lathed profiles (p.lathe), vertex warps for crimps and folds, and seeded variation.

## ref.bakery.function | Function built into bakery assets
topic: Style references
depth: 2
parent: ref.bakery
sources: repo:references/cozy-bakery-guide.md
tags: attachments, pivots, seats, tabletop, shelf slots, collision
leads: Should the Studio repair step add a Seat instance at a chair's SeatAnchor attachment?

The guide treats function as part of the model: seat anchors, a tabletop placement plane, shelf and tray slots measured from the pivot, hinge pivots for oven doors, food pivots on the bottom centre, trays separate from food, and simple collision proxies. The toolkit records named attachment points with p.attach, exports them in the sidecar as offsets from the MeshPart centre in Roblox axes, and place_prop.luau creates them as Attachments on the prop's main part.

## art.bakery | Cozy bakery game and recipes
kind: artifact
topic: Our toolkit
depth: 2
parent: art.recipes
scope: cozy_bakery
path: recipes/berry_tart.py ; recipes/bakery_chair.py ; recipes/bakery_table.py ; references/cozy-bakery-guide.md ; references/bakery-test-scene.png
sources: repo:games/cozy_bakery/game.json ; repo:recipes/berry_tart.py
based_on: ref.bakery, ref.bakery.shading, ref.bakery.function, ref.bakery.detail, ref.bakery.cartoon, ref.traits
tags: bakery, tart, chair, table, recipes, category budgets, avatar height, gingham, cottage
leads: Do smooth normals and named attachments survive the Roblox importer and place_prop.luau?

The cozy_bakery game holds the guide's palette roles plus painted tiles (a baked-crust tile, custard, jam, blueberry and strawberry ramps, rose and sage gingham, honey planks, a strawberry cross-section, raspberry drupelets, a mint leaf), avatar_height 5 studs and budgets per category. After the user's second brief the recipes are cottage designs: berry_tart is a puffy, softly bellied shortcrust shell under a fat rolled lip with 10 big rounded crimps, painted with a broad golden gradient, caramel shading in the valleys between crimps and soft patches (no flecks), filled with sculpted custard or jam (a meniscus at the crust and a soft dome, lit by one painted key light) and topped with plump, slightly oversized strawberry halves, crowned blueberries, raspberries and a mint leaf (about 1,730-1,780 triangles); bakery_chair has turned front legs, an arched back splat with a heart cut out, ball finials, a scalloped apron, a tufted sage gingham cushion and rose bows (900); bakery_table has cream turned legs and scalloped apron, a thick honey plank top and a rose gingham cloth laid on the diagonal and clipped at the edge (about 1,190). Seat and tabletop attachments are kept.

## disc.bakery-test | First bakery test against the guide's rubric
kind: discovery
topic: Discoveries
depth: 1
parent: disc
scope: cozy_bakery
sources: observed: berry_tart, bakery_chair and bakery_table built in Blender 5.3 through the Blender MCP and rendered in EEVEE in front, side, top, three-quarter and 112 px views beside a 5-stud avatar block, 2026-12-21
tags: bakery, rubric, test render, crimp, smooth shading, orphan mesh
leads: Do painted flecks and gingham alias or blur away on Roblox's mipmapped 512 px textures at gameplay distance?

All three passed the checks and read clearly at 112 px. Estimated rubric scores: tart 86, chair 88, table 87 (threshold 85), with no hard failures seen in Blender. Findings: a crimp that moves alternate vertices reads as a sawtooth; four vertices per scallop with a cosine wave reads as a soft scalloped edge. Blender's set_sharp_from_angle marks every face smooth, so per-face flat flags have to be applied after it. Orphan meshes left by deleting objects pushed new meshes to "<name>.001", which would name the glTF primitive wrongly; finish() now removes a zero-user mesh of the same name first. The crust stayed one warm tone: per-piece gradient alone is too subtle for the guide's toasted marks. In the second pass, 1-pixel flecks on a ramp strip turned into chevron streaks on the tart wall, because each face samples a long thin diagonal of the strip (u climbs fast, v barely moves); a 2D baked tile with round flecks, mapped so v runs around the tart about as fast as u climbs, fixed it. A diagonal tablecloth square sticks out past the table edge in front view, so its corners are clipped to an octagon and hang as separate drops.

## ref.bakery.detail | Low-poly is not low-detail
topic: Style references
depth: 2
parent: ref.bakery
scope: cozy_bakery
sources: user: redesign brief for the bakery test models, 2026-12-21
tags: art direction, cottage, cozy, toy-like, patterns, hand-painted, readability
leads: How much painted texture detail survives Roblox's texture compression and mipmapping at gameplay distance?

The user judged the first bakery models too generic, thin, minimalist and flat, and set the target as a charming, tactile, miniature toy-like bakery world. Furniture parts get 20-35% more thickness and visual weight, more distinctive silhouettes, thicker rounded cushions, broad patterned textiles and stronger separation between materials, while staying simple geometry. Baked goods get substantially more organic shape definition and hand-painted surface detail: golden-toasted gradients, pronounced edible creases, thick shaped crusts, believable filling consistency and recognisable fruit. Recognisability, warmth, character and gameplay readability come first; designs stay original.

## art.lowpoly.tiles | Painted palette tiles, prisms and pillows
answers: How should a single-texture palette pipeline represent tiling textile patterns such as gingham on cushions?
kind: artifact
topic: Our toolkit
depth: 2
parent: art.lowpoly.palette
path: lowpoly/palette.py ; lowpoly/prop.py ; games/cozy_bakery/palette.json
sources: repo:lowpoly/palette.py ; repo:lowpoly/prop.py
based_on: ref.bakery.detail, art.lowpoly.palette, art.lowpoly.prop, perf.palette, bl.uv.gradient
tags: texture atlas, ramps, patterns, gingham, planks, procedural texture, prism, lathe, uv mapping
leads: Should painted tiles move to their own texture so props without them keep the 256 px palette?

A palette.json can list up to 16 ramps (16 px strips) and 10 patterns (the last two sit under the swatch grid and need 32 colours or fewer); the palette image then grows to 512 px with the swatch grid in the top-left quarter, ramps (colour stops with flecks and brush streaks) in the top-right and 128 px pattern tiles (gingham, stripes, planks, dots, a 2D baked tile, a strawberry cross-section, seeded strawberry skin, a softly swirled filling, a veined leaf) in the bottom half, all painted procedurally in pure Python. Prop.ramp(name, fn, across) sets each face corner's place on a ramp from a function of position and normal, so colour flows across a piece; Prop.pattern(name, cell, angle) box-projects a tile at a fixed cell size so gingham matches between a cushion and a tablecloth. prism(outline, holes) extrudes flat outlines with holes (triangulated caps); lathe gained squareness (rounded-square rings for cushions) and arc with cut_pattern (a halved berry with a painted cut face). Bevel now skips flat edges inside triangulated caps. The Blender preview samples the image linearly, as Roblox does. The bake tile also takes patches (broad soft toasted blotches from 2D value noise) and fleck and dust strengths, so a crust can be painted broadly with only sparse, faint flecks; the strawberry tile's radial streaks are adjustable too.

## ref.bakery.cartoon | Pastries as cartoon collectibles
topic: Style references
depth: 3
parent: ref.bakery.detail
scope: cozy_bakery
sources: user: pastry stylization brief, 2026-12-21
tags: cartoon, stylization, pastry, crimp, painted gradient, fruit, collectible, toy
leads: How do stylised mobile and Roblox food packs paint illustrative shading into a texture without outlines or faces?

The user kept the tart designs but asked for stronger cartoon stylization: a puffier, softer, rounder crust with exaggerated crimped edges; 50-70% less realistic microtexture and speckling, replaced by broad hand-painted golden-brown gradients and soft toasted patches; fillings with subtle sculpted curvature and smooth illustrative shading; plump, colourful, slightly oversized fruit that stays recognisable; soft highlights, warm crease shadows and controlled saturation. The aim is charming, tactile, collectible miniature pastries, not realistic food or glossy plastic, with no faces, outlines, excess detail or extra polygons.

## disc.cartoon-crimp | Rounded crimps from four vertices, and painted key light
kind: discovery
topic: Discoveries
depth: 2
parent: disc.bakery-test
scope: cozy_bakery
sources: observed: berry_tart stylization pass in Blender 5.3, 2026-12-21
tags: crimp, lathe, warp, stylization, shading, texture mapping
leads: Does a painted key light in the texture fight Roblox's own lighting when a prop is turned to face away from it?

With four vertices per crimp, a plain cosine lift makes pointed star-like peaks; f = 1 - ((1 - cos) / 2)^2 puts the shoulders at 75% of the crown, which reads as broad rounded bumps with pinched valleys at the same triangle count. Ten bigger crimps read more cartoon than twelve small ones and freed triangles for two extra lip rings. Fleck shape depends on how fast the across mapping cycles around the tart relative to the toast gradient: 4 cycles stretched flecks sideways, 7 stretched them upright, 5 with 24 cells per tile keeps them round. Shading fillings and fruit from one painted key light (a fixed direction dotted with the vertex normal) gives an illustrative look; it is baked into the texture, so it stays put when the prop rotates.

## ref.bakery.polish | Final polish and one look for all baked goods
topic: Style references
depth: 4
parent: ref.bakery.cartoon
scope: cozy_bakery
sources: user: final polish brief with six reference pictures, 2026-12-21
tags: polish, caramel, crease shading, swirl, highlights, consistency, baked goods
leads: How do stylised food artists keep one light and colour logic across a large set of hand-painted props?

The user asked for a subtle last pass that keeps geometry, proportions and direction: warmer caramelised shading between crust scallops, less high-frequency noise, gentle broad swirls in fillings, slight variation in fruit size and orientation, soft illustrative highlights and warm ambient shading, with no redesign, no needless polygons and no photorealistic texture. The look must stay consistent across all future baked goods. Six reference pictures (cake slice, cinnamon roll, macaron, croissant, blueberry muffin, chocolate chip cookie) set what each new item should read as; they guided shape and colour only and are not stored in the repository.

## art.lowpoly.food | Shared baked-goods look (lowpoly/food.py)
kind: artifact
topic: Our toolkit
depth: 2
parent: art.lowpoly.prop
scope: cozy_bakery
path: lowpoly/food.py
sources: repo:lowpoly/food.py
based_on: ref.bakery.polish, ref.bakery.cartoon, art.lowpoly.prop, art.lowpoly.tiles, disc.cartoon-crimp
tags: food, baked goods, garnish, strawberry, blueberry, chocolate chip, key light, consistency
leads: Which other bakery garnishes (whipped cream swirl, sprinkles, icing drizzle, almond flakes) should the shared library cover next?

The rule that keeps baked goods consistent, as code. begin(p, category) sets the budget and a softer sharp angle so small round toppings with few sides still look round; lit(normal, low, span, power) turns one fixed key light into a place on a ramp; mirror and around give across values that wrap without a seam; tilt and facing turn toppings. It also draws the shared toppings: blueberry, raspberry, strawberry_half, a whole seeded strawberry with a calyx (about 150 triangles), a glazed bead and a chocolate chip (46 triangles). Sizes and angles vary a little from the seed.

## art.bakery.goods | Six baked-good recipes
kind: artifact
topic: Our toolkit
depth: 3
parent: art.bakery
scope: cozy_bakery
path: recipes/cake_slice.py ; recipes/cinnamon_roll.py ; recipes/macaron.py ; recipes/croissant.py ; recipes/blueberry_muffin.py ; recipes/chocolate_chip_cookie.py ; references/bakery-goods.png ; references/bakery-goods-views.png
sources: repo:recipes/cake_slice.py ; repo:recipes/cinnamon_roll.py ; repo:recipes/croissant.py
based_on: ref.bakery.polish, ref.bakery, art.lowpoly.food, art.lowpoly.prop, art.lowpoly.tiles
tags: cake slice, cinnamon roll, macaron, croissant, muffin, cookie, recipes, loft
leads: Should each baked good get a cheaper display-case version for shelves that show dozens at once?

Original designs that read as the item at 112 px: cake_slice (1,426 triangles) is one loft of wedge outlines with pinched creases between biscuit, cream and mousse, a glaze whose lower edge drips, a crust wall and three whole strawberries; cinnamon_roll (1,034) lofts an 8-point strip along a spiral that drops as it goes out; macaron (920) is two lathes with a ruffled foot round a cream band; croissant (552) is a loft on a bent axis whose radius steps down at each roll; blueberry_muffin (882) is a mushroom lathe over a pleated case; chocolate_chip_cookie (602, limit 650) scatters chips on a sunflower spiral. All take a seed and passed the checks for seeds 1, 2, 3, 5, 11 and 42.

## disc.palette-bleed | Unused magenta bled into thin palette strips
answers: L28: How can UV island padding and color atlas design avoid visible seams?
kind: discovery
topic: Discoveries
depth: 2
parent: disc.bakery-test
sources: observed: blueberry_muffin rendered at 240 px in Blender 5.3, 2026-12-21
based_on: perf.mipmaps, art.lowpoly.tiles
tags: mipmaps, texture bleed, palette, gutter, ramp
leads: At what camera distance do 16 px palette strips start to blend on a real Roblox client?

After ramp strips shrank from 32 to 16 px, purple lines showed in the muffin's paper case in small renders only: its strip was the last one, beside the magenta that marks unused space, and shrunken copies of the image mix neighbouring pixels. Fixes: 6 px gutters above and below each strip, unused space beside a tile repeats the tile's edge for 24 px, and ramps are ordered so neighbours have similar colours. Check small renders as well as close-ups.

## disc.coil-loft | A coiled loft needs a plug, and a ray test finds the holes
kind: discovery
topic: Discoveries
depth: 2
parent: disc.bakery-test
sources: observed: cinnamon_roll built in Blender 5.3, 2026-12-21
based_on: art.lowpoly.checks
tags: loft, spiral, cinnamon roll, holes, ray cast, checks
leads: Should lowpoly/checks.py cast rays from above to warn about see-through gaps in food?

A strip coiled from the middle passes every mesh check (it is closed and manifold) yet leaves an open well at its heart and thin gaps where the first turn is still narrow, so the ground shows from above. A low dark cylinder under the first turns closes it for 30 triangles. Casting a grid of rays straight down counted the remaining gaps (5, then 0) more reliably than looking at renders.

## disc.studio-bakery | Six baked goods tested in Studio
answers: L19: How do we guarantee Blender-to-Studio scale and pivot parity? ;; L20: How do materials survive Blender-to-Roblox conversion?
kind: discovery
topic: Discoveries
depth: 1
parent: disc
path: references/bakery-goods-studio.jpg
sources: observed: six GLBs and the palette uploaded through Open Cloud, inserted with insert_asset and viewed in the build experiments place, 2026-12-21
based_on: art.bakery.goods, asset.importer, disc.palette-bleed
from_lead: Do smooth normals and named attachments survive the Roblox importer and place_prop.luau?
tags: studio, importer, scale, normals, yaw, texture, gloss, bakery
leads: Would Plastic or a MaterialVariant with higher roughness suit baked goods better than SmoothPlastic's gloss? ;; Do the six baked goods stay readable on a phone at low graphics quality?

GLBs came in at 1 unit = 1 stud with no rescaling, as one MeshPart inside a nested Model with a PackageLink, turned to face the camera by insert_asset and untextured. After repair, smooth shading and hard seams match Blender, and at yaw 0 Blender's front (-Y) faces Roblox's -Z. The 512 px palette shows seeds, gradients and pleats cleanly close up and at about 20 studs, with no purple bleed. SmoothPlastic adds small sharp highlights, so food looks glossier than in Blender. All seven uploads were approved within a minute. Attachment survival through the importer was not tested, as these props have none, and neither were PBR maps: only the colour palette was.

## disc.primarypart-pivot | PrimaryPart makes a model ignore WorldPivot
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: observed: six props sank by half their height in Studio, 2026-12-21 ; repo:studio/place_prop.luau
based_on: disc.studio-bakery
tags: pivot, PrimaryPart, PivotOffset, WorldPivot, PivotTo, place_prop
leads: Should roblox-verify's place audit flag props whose pivot is not at their bottom?

Once Model.PrimaryPart is set, PivotTo uses that part's own pivot, its centre by default, and WorldPivot no longer matters. Props placed at ground height sat half underground. Setting the part's PivotOffset to the bottom centre fixed it: a test prop landed at 0.000 studs. place_prop.luau had this bug until its first real Studio run.

## disc.token-size | Too many MCP scopes break every Open Cloud call
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: observed: open_cloud_invoke refused with 110 scopes allowed and working with 2, 2026-12-21
based_on: rbx.mcp.permissions, rbx.permscope
tags: open cloud, x-api-key, token, scopes, permissions, least privilege
leads: How many scopes fit under the 4480-character limit?

With the Balanced default (110 scopes) every open_cloud_invoke call failed with "Header x-api-key has a value too long. Maximum length is 4480 characters". Giving the experience its own list of only asset:read and asset:write fixed it. The user must agree to the change; it is made under Start Page, MCP, Permissions, Experiences. Permission boxes there are three-state: clicking a partly filled box ticks everything, so check before saving. Reading experience settings has no box of its own there, so a custom list drops universe:read.
