# House style: references and the rules taken from them

The user picked these packs as the look to aim for. They are references only:
nothing here is downloaded, copied or traced. Each section says what the pack
does well and the rule this toolkit takes from it. Read this before writing a
new recipe, a UI screen or an effect.

![Current recipes in the house style](house-style-preview.png)

*The repository's own recipes (round tree twice, pine, sword, crate, barrel,
rock, round tree with outline) with the gradient palette on, rendered in
Blender. Not from any reference pack.*

## Models

| Reference | What it shows |
|---|---|
| [Creative Trio, Stylized Low Poly Trees Pack 01](https://creativetrio.art/2021/04/08/stylized-low-poly-trees-pack-01/) | Trees as a few big soft shapes: blob, cone, mushroom and palm canopies on short tapered trunks. Bright, varied hues (greens, oranges, purples, blues) with a gradient that lightens toward the top. |
| [NewLua Studios, Free Stylized Food](https://newlua-studios.itch.io/free-stylized-food) | 20 foods on plates and bowls, low poly with a gradient palette. Every dish sits on the same white plate shape, so a whole set reads as one family. |
| [BloxBits, Arsenal cartoon weapons](https://bloxbits.itch.io/cartoon-weapon-pack) | 100 weapons and storage props, all coloured by one small palette texture. Skins (Gold, Neon, Camo...) are other palette textures, so a reskin is a texture swap. Held weapons have their grip at the origin; lids and doors pivot on their hinges; every mesh under 20k triangles. |
| [BlueBox, Nature Pack](https://blueb0x.itch.io/blueboxs-nature-pack) | Faceted trees, bushes, rocks and terrain in saturated pinks, purples and greens, one 1024 px gradient texture, and every model in 8 colours, which multiplies 130 shapes into 1,048 models. |
| [HARMASHYN, Sky Realms](https://harmashyn.itch.io/sky-realms) | Floating islands: grass tops, rock undersides, flat landings where bridges attach, one shared 2048 px texture. Big terrain pieces run 1,420 to 9,860 triangles. |
| [Left It Running, Fantasy RPG Loot](https://leftitrunning.itch.io/fantasy-rpg-loot) | 159 items built in code by Claude from bevelled blocks: one mesh, one material and one 128 x 64 palette per item, 46 to 1,500 triangles, toy proportions, grip or base origins, and an inventory icon rendered from each model with the same camera and light. Every file was re-imported and checked by script before release. |
| [Pixleygon, Pixley's Box LITE](https://pixley.itch.io/pixleys-box-lite) | Simulator-genre props: oak and pine trees, terrain pieces, gem and coin stacks, a chest, a leaderboard, a fountain, a circular region pad. Chunky, rounded, high-contrast. |
| [BloxBits, Adventure RPG starter kit](https://bloxbits.itch.io/cartoon-rpg-starter-kit) | 282 assets on one small atlas: tools in seven material tiers (wood to diamond), chests closed, open and full, a market, a mine. Each asset comes plain and with a black outline built into the mesh. Pivots on the ground in the middle, signs on their wall bracket, rails that join end to end. Glass and glowing parts are separate parts so they can be Neon or transparent. |

### Rules for props

1. **Big shapes, few of them.** A tree is a trunk and two to four canopy
   blobs, not many leaves. Silhouettes should read from 100 studs away.
   Exaggerate: wide blades, oversized guards, fat trunks (toy proportions).
2. **One palette, gradient on.** Every game uses one palette image. Turn the
   gradient on (`"style": {"gradient": 0.18}` in game.json, 0.15 to 0.3 suits
   these references): each face shades lighter toward the top of its piece,
   which reads as sunlight without baking light. Use the `_light` shade for
   pieces that sit on top (upper canopy blobs) and `_dark` for the lowest.
3. **Bright, saturated hues per game.** The references avoid muddy colours.
   A game's palette.json should pick a few strong hues and their light and
   dark shades; keep neutrals (wood, stone) warm.
4. **Variants are palettes, recipes and seeds, not new meshes.** A recolour is
   a recipe parameter (`color="leaf"` vs `"pink"`) or, for a whole game, a
   second palette with the same colour names in the same order: the swatch
   layout stays put, so a texture swap reskins every prop (the Arsenal
   skins). Material tiers (wood, stone, iron, gold, diamond) are the same
   recipe with a different `metal` colour.
5. **States are separate models from one recipe.** Chests closed, open and
   full; portals lit and off: one recipe with a `state` parameter.
6. **Pivots where the game needs them.** Ground props: bottom centre (the
   default). Held items: `p.pivot(...)` at the grip. Wall items: at the
   bracket. Doors and lids are separate parts pivoted on their hinge.
   place_prop.luau applies the pivot from the sidecar.
7. **Outlines are optional and cost double.** `"outline": 0.08` in a game's
   style adds the black cartoon outline as an inverted hull in the mesh
   (no Highlight instances, no scripts). It doubles the triangle count, so
   only use it when the game's whole look has outlines.
8. **Glass, glow and water are their own parts.** So Studio can make them
   Neon or transparent; the rest stays one SmoothPlastic mesh.
9. **Budgets.** Small props stay in the 46 to 200 triangle range the loot
   pack hits; trees and furniture a few hundred. Terrain and hero pieces
   (islands, a fountain, a market stall) need a game budget class above
   2,500 (the island references reach 9,860); add it to game.json rather
   than cutting detail that the silhouette needs.
10. **Icons come from the model.** When a game needs inventory icons, render
    them from the prop with one fixed camera, light and framing, so the icon
    matches the world item.

## Build a Plushie Factory: the permanent art direction

The game is called **Build a Plushie Factory** (its files keep the id `cozy_bakery`). This
section goes before the older bakery rules below wherever they differ. Source: the user's
addendum, `knowledge/sources/plushie-factory/`; graph: `bakery.plushie_factory`. Animal
Crossing: New Horizons is its main outside reference, for principles only: never rebuild
its furniture, characters or patterns, and never claim to know its textures, triangle
counts or shaders, because no source describes them.

1. **Familiar first.** Start from the real object. Name the two to four parts that make it
   itself, keep those a little larger than life, drop hardware nobody sees at game distance.
2. **Simplify, don't abstract.** Neither plain giant boxes nor every screw. Ask of each
   picture whether it says too much, and whether it says too little.
3. **Detail follows the role.** Plushies, then machines and furniture in use, then small
   decorations, then repeated goods, then walls and floors. Large pieces drop parts, small
   ones keep a convincing structure, so that both look like one set.
4. **Each material has its own edge.** Wood: straight, narrow bevel, soft grain along the
   plank. Cloth: plump and pressed where it touches. Wicker: broad segments. Painted wood:
   opaque and crisp, not shiny. Ceramic smooth, metal firm. **Fuller must stay true to the
   material** (the user's permanent rule, 2026-12-22): fabric is one continuous, flowing
   volume with folds that run on, never spheres or pillows set side by side. More cartoon
   never costs recognising the material.
5. **Personality within one world.** Each piece gets its own outline; shared scale, paint
   and edge rules hold the set together, not a repeated heart or bow.
6. **The player decorates.** Versatile pieces, two free colours, finished backs and sides,
   several furniture families over time. The model does not decide the room's theme.
7. **Quiet rooms.** Walls and floors are warm and low in contrast; collectibles stand out.
8. **Correct, don't restart.** Fix the named fault on an approved model and compare it with
   the approved render. Never smooth or redesign the whole set.
9. **Studio is the proof.** A render shows the look, not collision, scale or placement.
10. **Buildings are art too.** Real roofs, windows, trim and planting at the furniture's level:
    [building-standards.md](building-standards.md) (approved with the toy shop on 2026-12-22; each further building needs its own approval).
    Boxes made of Parts are temporary and marked so.
11. **One interface, one typeface.** Cream, cocoa, sage, strawberry and honey; the user's artwork
    with live text; Fredoka everywhere: [ui-standards.md](ui-standards.md).
12. **Finished from every side** (the user's permanent asset standards, 2026-12-22). Every visible
    surface, indoors and out, has a deliberate material: no flat single-tone wall, ceiling or
    soffit. Parts meet cleanly: mitred, covered or let in, never crossing, floating or gaping. A
    detailed outside gets an equally finished inside. Fabric accessories are made like fabric (a
    bow is loops, knot, tails and a band). Textures stay neutral, so player colours still work.
    Look from every angle a player can have, not only the promotional one.
13. **Architecture is always visible** (the user's permanent rule, 2026-12-23). Walls, ceilings,
    roofs, windows and trim stay visible at every camera angle, zoom and player position. No
    roof hiding, wall cutaway, transparency override or occlusion script, in this and every
    future building, unless the user asks for it. A camera in the way comes closer or moves.
    So every inside, ceiling and roof is modelled to be seen, and every building brings the
    unseen camera walls that stop the camera: [building-standards.md](building-standards.md).
14. **Every piece can be painted, in the same way** (the user's permanent rule, 2026-12-24). Two groups
    at most, wood finish and painted or upholstered accent, one mesh each on neutral sheets, so grain,
    weave and shading survive every colour. Colours are a fixed list of ids, previewed on the piece,
    free, saved and seen by visitors: [furniture-paint.md](furniture-paint.md).

## Cozy bakery: furniture and baked goods

The user's in-depth guide, [cozy-bakery-guide.md](cozy-bakery-guide.md), is
the foundation for game `cozy_bakery`. Where it differs from the general rules at the top,
it wins for that game; the permanent art direction just above wins over it. What it adds:

- **Two asset languages.** Furniture is orderly and quiet: thick parts, small
  bevels (3–10% of a part's thinnest side), real gaps, 1–3 colour families,
  little gradient (`p.shade(0.3)`). Food is organic and richer: plump lathed
  or swept volumes, crust/filling boundaries, the full gradient and a darker
  crease where parts meet.
- **Not everything is faceted.** Rigid parts flat-shaded; dough, cushions and
  bowls `p.smooth()`, with edges sharper than `sharp_angle` kept crisp. Round
  things get 10–16 sides (24–40 for hero food), not the 5–8 of the general
  rule.
- **Proportions from the avatar.** Sizes are ratios of the avatar height H
  (`avatar_height` in game.json, 5 studs): seat top 0.34 H, table surface
  0.54 H, counter 0.50–0.65 H. Check seated knee clearance under aprons.
- **Food identity = silhouette + structure + filling/topping + baked colour.**
  A tart needs a crust, a cavity and a filling just below the crest; a
  macaron two shells and a filling band. Shape first; it must read untextured.
- **Function is part of the asset.** Attachments for seats, tabletops and
  shelf slots (`p.attach`), hinge pivots for doors, food pivot on its bottom
  centre, trays separate from food.
- **Low-poly is not low-detail** (the user's redesign brief, 2026-12-21).
  The target is a charming, tactile, miniature toy bakery, not a minimalist
  asset pack:
  - Furniture: parts 20–35% heavier than the guide's minimums, a silhouette
    you could name in shadow (turned legs, arched backs, heart cut-outs,
    scalloped aprons, ball finials), plump tufted cushions, broad patterned
    textiles (gingham, stripes) and clear colour separation between wood,
    paint and cloth. Geometry stays simple; the pattern carries the warmth.
  - Food: richer geometry and paint. Thick shaped crusts (fluted walls,
    rolled lips), pale-golden-toasted colour that follows the form, darker
    edible creases where filling meets crust, glossy fillings that read as
    set custard or jam, and fruit you can name (a strawberry's cut face,
    blueberry crowns, raspberry drupelets, a veined mint leaf).
  - How: the palette's painted tiles (`ramps` and `patterns` in
    palette.json, drawn into the same image) with `p.ramp`, `p.pattern`,
    `p.prism` and the lathe's `squareness` and `arc`.
- **Pastries are cartoon collectibles, not realistic food** (stylization
  brief, 2026-12-21): puffy, soft, rounded crusts with exaggerated crimps
  (broad rounded bumps, pinched valleys, fewer and bigger); broad painted
  golden-brown gradients and soft toasted patches instead of fine speckle
  (keep flecks sparse and faint); fillings with gentle sculpted curves (a
  meniscus at the crust, a soft dome) and smooth illustrative shading from one
  painted key light; fruit plump, colourful and a little oversized but still
  recognisable (cut faces, crowns, drupelets, seeds); soft highlights, warm
  crease shadows, controlled saturation. No faces, no outlines, no detail or
  triangles that don't help the read.
- **Every baked good shares one look** (final polish brief, 2026-12-21).
  Build them with `lowpoly/food.py` instead of new paint code: `food.begin(p,
  category)`, one key light (`food.lit`), and the shared garnishes
  (`strawberry`, `strawberry_half`, `blueberry`, `raspberry`, `bead`, `chip`).
  - Dough uses `crust_bake`, or its own ramp in the same golden-to-caramel
    range (`cinnamon`, `croissant`). Creases, seams and the valleys between
    scallops get the darker caramel end; crowns stay golden.
  - No flecks (`speckle` 0). Interest comes from broad gradients, two or three
    soft toasted patches and gentle swirls in fillings (`swirl_custard`,
    `swirl_jam`).
  - Highlights are soft and wide, never small white glints. Shadows are warm
    brown or the filling's own darker colour, never grey.
  - Repeated toppings vary by about ±8–14% in size and a few degrees of tilt,
    from the seed.
- **Dough paint**: broad gradients (middle), not one flat colour (left, reads as
  plastic) and not speckle (right, reads as wood grain):

  ![Flat, broad and speckled crust, and thumbnails](bakery-dough-test.png)
- **Budgets by category**, starting from the guide's bands, in
  `category_budgets` (chair 900, table 1,200, bun 1,800...). They are
  ceilings, not targets. The tart is raised to 1,800, above the guide's band,
  because the brief asks for richer food geometry.
- **Review** in front, side, top and three-quarter views plus a 112 px
  thumbnail, then score with the guide's rubric (section 10): 85/100 and no
  hard failure.

Baked goods (2026-12-21; renders made in Blender, not Studio):

![Cake slice, cinnamon roll, macaron, muffin, two tarts, croissant and cookie](bakery-goods.png)

![Each baked good from the front, side, top and three-quarter, plus a thumbnail](bakery-goods-views.png)

In Roblox Studio (soft lighting, SmoothPlastic, which adds small glints; the game now uses Plastic, which doesn't):

![The six baked goods in Roblox Studio](bakery-goods-studio.jpg)

Furniture and earlier tart renders (before the final polish):

![Bakery set: two cottage chairs, gingham table, a fruit tart and a blueberry tart](bakery-test-scene.png)

The chair and table look is approved by the user (2026-12-21): new bakery
furniture must match it. The tarts in this picture are the older, rejected version.

![The chair and table in Roblox Studio](bakery-furniture-studio.jpg)

Put chairs 3.8 studs from the table's centre so seated legs clear it.

![Front, side, top, three-quarter and thumbnail views](bakery-test-views.png)

![Fruit tart and blueberry-jam tart, two seeds of one recipe](bakery-test-tarts.png)

![Both tarts in front, side, top, three-quarter and thumbnail views](bakery-test-tart-views.png)

| Asset | Recipe | Triangles (ceiling) | What makes it read |
|---|---|---:|---|
| Fruit tart | `berry_tart` | 1,778 (1,800) | puffy bellied shell, fat rolled lip with 10 big rounded crimps, golden gradient with toasted crowns and soft patches, sculpted custard, plump strawberry halves, blueberries, raspberries, mint |
| Blueberry tart | `berry_tart(filling="jam", fruit="blueberry")` | 1,728 (1,800) | same shell, sculpted jam, two rings of plump crowned blueberries |
| Strawberry cake slice | `cake_slice` | 1,426 (1,800) | biscuit, cream and mousse layers with pinched creases, glaze running down in soft drips, crust wall, three whole strawberries on cream |
| Cinnamon roll | `cinnamon_roll` | 1,034 (1,800) | one strip coiled three times and domed, cinnamon in the grooves, golden crown, tucked tail |
| Macaron | `macaron` | 920 (1,000) | two pastel domes, ruffled feet, thick cream band |
| Croissant | `croissant` | 552 (1,000) | seven stepped rolls, pale buttery seams, caramel crowns, curled tips |
| Blueberry muffin | `blueberry_muffin` | 882 (1,300) | mushroom top over a pleated case, soft toasted blushes, nine sunken blueberries |
| Chocolate chip cookie | `chocolate_chip_cookie` | 602 (650) | thick uneven round, toasted rim, nine oversized chips |
| Cottage chair | `bakery_chair` | 900 (900) | turned legs, arched back with heart cut-out, finials, scalloped apron, tufted sage gingham cushion, rose bows |
| Cottage table | `bakery_table` | 1,192 (1,200) | plank top, cream turned legs and scalloped apron, rose gingham cloth on the diagonal |

The first pass (thin ladder-back chair, plain table, smooth berry tart) is
kept as `bakery-test-v1-*.png`, and the speckled, sharper-fluted tarts before
the stylization pass as `bakery-test-v2-tarts.png`. The tart row of
`bakery-test-views.png` still shows that second pass; `bakery-goods-views.png`
is current for the tarts.

Open gaps: per-region roughness (one SmoothPlastic MeshPart), cut states
with closed interiors for the tarts (the cake slice has one), cloth that drapes rather than
hangs as flat panels, and a Studio check that smooth normals, the 512 px
painted palette and attachments survive import and upload.

### Plush toys and their furniture (prototypes, 2026-12-21)

**The teddy (`plush_walk_bear`) is the canonical walking plush**: the reference for
look, anatomy, rig and animation (user's brief of 2026-12-21; graph notes
`bakery.plush_canon` and `disc.plush-canon`). Match its construction and finish, never
its silhouette: each new animal gets its own head, ears, muzzle, tail, body shape and
gait accent. A recoloured bear is rejected. The rabbit and fox follow it. **All three are
approved and locked (2026-12-21)**: change them only on the user's word.

![The canonical bear: front, three-quarter, side, rear](plush-bear-views.jpg)

![Without its scarf: the neck has to work on its own](plush-bear-no-scarf.jpg)

![Its walk, front and side](plush-bear-walk-cycle.jpg)

![Rest, walk, wave, cheer and joint extremes from front, three-quarter and side](plush-bear-poses.jpg)

Moving: [walk from four sides](plush-bear-walk.gif), [walk across a floor](plush-bear-stroll.gif),
[wave and cheer](plush-bear-gestures.gif).

| Locked for the collection | Teddy's value |
|---|---|
| One skin, 17-bone shared rig, 4 weights a vertex | 2,390 triangles (ceiling 2,500) |
| Head / torso / visible leg, share of standing height | 0.43 / 0.36 / 0.17 |
| Head width; eye and muzzle width as shares of it | 0.59; 0.09 and 0.42 |
| Walk: short, low steps | stride 0.108 H a step, foot lift 0.017 H, 34 frames |
| Bob, body lean, body turn, arm swing | 1.4% of H, 5, 5 and 12 degrees |
| Head in the walk | turns at most 3.3 degrees in all |
| Clips | Walk, Idle; Wave and Cheer separate, starting and ending on Idle's first pose |

**Rabbit and fox** (rules `bakery.plush_species`, values `disc.plush-species`): same
construction, own animal. Refined on the user's species brief and approved.

![Rabbit: front, three-quarter, side, rear](plush-rabbit-views.jpg)

![Fox: front, three-quarter, side, rear](plush-fox-views.jpg)

![Bear, rabbit and fox from six sides and as thumbnails](plush-walkers.jpg)

![The same without colour](plush-walkers-grey.jpg)

![Outlines alone: each has to be named from its shape](plush-walkers-outline.jpg)

Poses: [rabbit](plush-rabbit-poses.jpg), [fox](plush-fox-poses.jpg). Moving: rabbit
[walk](plush-rabbit-walk.gif), [across a floor](plush-rabbit-stroll.gif), [cheer](plush-rabbit-cheer.gif);
fox [walk](plush-fox-walk.gif), [across a floor](plush-fox-stroll.gif), [wave](plush-fox-wave.gif).

| | Rabbit | Fox |
|---|---|---|
| Head | egg, narrow crown, full low cheeks | soft wedge, no hard cheek points; the muzzle runs into the ivory cheeks |
| Ears | thick, round tips, one folded, rose lining | tall soft triangles, round dark tips |
| Tail | cotton ball | full, round, curved, ivory end |
| Body | slimmer chest and arms, large padded hind paws | slim |
| Paws | same cloth | dark, dyed softly into the limb; never an edge that reads as glove or boot |
| Accessory | lavender bow with two ends | blue neckerchief |
| Secondary motion | ears nod gently, 0.15 s late, the folded one later | tail sweeps slowly, 0.3 s behind the hips; ears still |

Shared rules don't mean identical bodies: proportions may differ by species. A marking
that changes colour along a limb uses a `fade` tile (`disc.plush-dye`), not a panel edge.

- **One continuous skin** (`lowpoly/sewn.py`): shoulders flow into the torso, thighs into
  the hips, the foot out of the leg, the neck into both ends, yet arms, legs and torso stay
  separate stuffed volumes: blend only where they meet. Closed edge loops ring every joint.
- **Shallow muzzle** that rises softly from the cheeks; judge it from the side and
  three-quarter view. Cream, small brown nose, simple mouth, small dark button eyes.
- **Cream panels are flush cloth** with smooth outlines (`Net.round_off`), never raised.
- **No eyebrows, stitches, seam lines, paw marks or belly mark**, and nothing in their place.
  Matte broad shading: no fur, texture noise or gloss.
- The walk is a toddle (`toddle` in `lowpoly/rig.py`): weight over the standing foot, soft
  knees, quiet head, ears, tail and accessory a little late. No march, kick or bounce.
  Waving and raised arms are clips of their own (`GESTURES`), never part of the walk.
- One original accessory, clear of the body in every clip (`scarf_hits` 0).
- Before showing a toy: `--poses`, `--around`, `--stroll`, the back, and the toy without its accessory.

Rejected on the way, don't bring back: spheres pushed together and limbs stuck into a
torso; a muzzle like a ball on the face; raised belly; shoe-shaped feet; voxel remesh or
heavy subdivision to hide joints; a wide blend at the neck (bumps the shoulder); easing
the ear base (mushroom ear); long high steps; one bear recoloured as another animal.

### Static shelf plushies

The second category (`plush_decor_*`; rules `bakery.plush_static`, technique
`disc.plush-velvet`). **Narwhal, penguin and sleeping cat: fifth version approved by the
user on 2026-12-24 and locked** (baselines in style.json); uploaded and in the game. They set the
style for axolotl, frog, seal, duck, piglet and hedgehog, each shown grey and painted first.

**Sculpted padded volumes, neither sterile primitives nor melted blobs**
(`bakery.plush_balance`): every part keeps its own outline and is blended only where it
meets the next; outlines rounded where they would look angular (28 columns round a body,
12 round a limb, domed tips). **Cloth painted like matte velvet** (`bakery.plush_soft`,
`lowpoly/velvet.py`): broad tone, shadows that lean cool or rosy, soft contact shade,
light blush, curved markings with a soft edge. No fur, stitches, pores, rainbow
gradients, tufts or gloss.

**Judge shape and paint apart** (`disc.shape-vs-paint`, holds for every asset): a
geometry-only render beside every textured one, same view, same light. Angular, lumpy or
merged is a shape fault; flat, frayed or speckled is a paint fault.

![Geometry only and textured, front and three-quarter](plush-decor-shape-paint.jpg)

![Fourth version (geometry baseline) and fifth (current)](plush-decor-compare.jpg)

![Front, three-quarter, side, back, top and thumbnail](plush-decor-views.jpg)

![The same without colour](plush-decor-grey.jpg)

![On shelf, cushion, table and in the basket, next to the walkers](plush-decor-room.jpg)

**Axolotl, frog, seal, duck, piglet and hedgehog: approved by the user on 2026-12-24 and locked**
(baselines in style.json; `art.plush.decor-six`, `disc.plush-six`). Uploaded and in the game.
Garden Frog, Picnic Duck, Shortcake Piglet and Flower Hedgehog are prints on the same models
(`art.plush.decor-colors`), approved by the user on 2026-12-24.

![Approved models left, the four printed designs right](plush-decor-four-designs.jpg)

The sheep (`plush_decor_sheep`, `art.plush.decor-sheep`) is approved and locked since 2026-12-24.
Its wool is one skin with rows of soft pads, never separate balls.

![Sheep beside the approved cat, penguin and narwhal](plush-decor-sheep-shape-paint.jpg)

Ribbon Lamb, Strawberry Sheep and Lavender Sheep are prints on the same model, approved 2026-12-24.

![The sheep and its three printed designs](plush-decor-three-sheep.jpg)

![Approved three and the new six, grey and painted](plush-decor-six-shape-paint.jpg)

![The new six from every side](plush-decor-six-views.jpg)

| | Animated (`plush_walk_*`) | Static (`plush_decor_*`) |
|---|---|---|
| Body | upright biped: big head, chubby torso, four padded limbs | one dominant padded body; small distinct limbs, ears and tail grown out of it |
| Built with | `lowpoly/sewn.py` + `rig.py` | `lowpoly/pod.py` + `velvet.py` |
| Colour | `plush` palette sheet | one painted 512 picture per toy, tones from `palette_decor.json` |
| Rig, clips, behaviour | 17 bones, Walk, Idle, Wave, Cheer | none |
| Triangles | up to 2,500 | about 1,500 to 2,000 (ceiling 2,200) |
| Shared | matte cloth, button eyes, flush colour regions; no eyebrows, stitching, fur or raised face patches | the same |

Each static animal gets its own body plan, not a sphere with other attachments:
resting teardrop, upright pear, curled loaf so far. One skin, one material, pivot at the
bottom centre, a flat contact patch.

Notes on the whole plush set:

The user's plush brief for `cozy_bakery`. The older plush-corner furniture (`bakery_*`)
was never reviewed; new furniture follows the furniture brief (section below).

![The whole set in one room with the pastries, chair and table](plush-room.jpg)

- **Two kinds.** Walking plushies (`plush_walk_*`) stand upright on two legs with
  swinging arms (the user's choice): one skinned mesh on the shared skeleton in
  `lowpoly/rig.py`. Shelf plushies (`plush_decor_*`) are ordinary static props that
  rest on a flat patch and fit a 1.95 x 1.75 x 1.6 stud opening.
- **One look, from `lowpoly/plush.py`.** Closed stuffed volumes (walking toys: one skin), one to
  three broad colours, small button eyes, a soft muzzle, matte cloth. No fur, gloss,
  big eyes, fingers or claws. Light is painted from straight above, because toys
  turn; joints are a soft darker tone, without drawn seams.
- **Species come from the outline**: ears, muzzle, tail, horn. Check with
  `scripts/contact_sheet.py --grey`; a face told only by colour (the penguin) is
  the weak case.
- **The teddy also works with Roblox's own rig and walk** (Avatar Setup, tested in
  Studio): ![Teddy walking in Studio](plush-teddy-studio-walk.jpg)
- **Blender walks are solved from the feet.** Move a toy at its clip's own `speed`, and
  change speed and playback rate together, or its feet slide.
- **Furniture** uses the approved chair and table's language (honey wood, ivory
  feet and scallops, hearts, broad gingham and stripes), painted from the plush
  palette sheet. Test slots with the real toys and pastries on them.

| Asset | Recipe | Triangles (ceiling) |
|---|---|---:|
| Teddy, rabbit, fox | `plush_walk_bear`, `plush_walk_rabbit`, `plush_walk_fox` | 2,390, 2,480, 2,496 (2,500) |
| Narwhal, penguin, sleeping cat | `plush_decor_narwhal`, `plush_decor_penguin`, `plush_decor_cat` | 1,956, 1,740, 1,692 (2,200) |
| Display shelf | `bakery_plush_shelf` | 1,240 (1,800) |
| Armchair | `bakery_armchair` | 1,198 (1,200) |
| Round tea table | `bakery_tea_table` | 1,086 (1,200) |
| Toy basket | `bakery_toy_basket` | 1,176 (1,200) |

The next two pictures still show the first versions of all six toys.

![Six plushies from the front, three-quarter, side, back and top, plus a thumbnail](plush-views.jpg)

![Eight frames of each walk, from the front and side](plush-walk-cycle.jpg)

![Shelf, armchair, tea table and basket from the same views](plush-furniture-views.jpg)

### General-purpose furniture (`furn_*`)

The user's furniture brief (`bakery.furniture_brief`). **The five pilot pieces are approved
as a collection; the armchair was corrected afterwards and that version waits for review.
The other fifteen pieces are not ordered yet.**

Required by the user:

- At most two colours: PrimaryColor (wood, wicker) and AccentColor (cloth, panels). One
  mesh per colour, shading in neutral grey, cream as the only fixed colour.
- Sturdy and handcrafted: chunky legs, small bevels, plump cushions that fit: they fill
  their gap and press on the frame. No pillow stuck onto a back, no seat floating on a base.
- Hearts, bows and scallops only here and there; no accent added for its own sake.
- Grain, folds and patterns must survive any tint, light or dark.
- Look, collision, footprint and decoration surfaces are four separate things, tested in
  Studio (`bakery.furniture_layers`, `disc.furniture-collision`).

Our recommendations, open to change: turned or arched timber where a joiner would do it;
at most one knot plank per surface; grain along the board; one gingham check of about 0.2
studs on every piece; footprints on a half-stud grid with whole-stud widths, so that a chair
centres on a table; seat tops at 1.7 and table tops at 2.7 studs, as on the approved chair
and table; collision arms and backs down to the floor, because anything up to 1.9 studs
high is a stair for an avatar. Values and failures: `disc.furniture-build`.

![Armchair before and after](furniture-armchair-before-after.jpg)

![Five views, textured](furniture-pilot-views.jpg)

![The same, geometry only](furniture-pilot-grey.jpg)

![Six wood and accent pairs](furniture-pilot-colors.jpg)

![Inventory icons](furniture-pilot-inventory.jpg)

![With the pastries and plushies](furniture-pilot-room.jpg)

## UI

| Reference | What it shows |
|---|---|
| [RBLX Essentials, notifications](https://rblx-essentials.itch.io/roblox-notification-system-gui) | Toasts (title only, title + subtitle, image + title + subtitle), each with its own timer bar; server banners; chat highlights for rare events; recurring tips. Rounded cards, bold white text with a dark stroke, saturated fills (teal, purple, blue). |
| [MozertGFX, UI effects](https://mozert.itch.io/roblox-ui-effects) | Button polish as drop-in children: moving shine, static shine, sparkles, ringing, glow, bubble gloss. Sizes in Scale, not Offset. |
| [Zxgly, Cartoony UI pack](https://zxgly.itch.io/free-cartoony-roblox-ui-pack) | 13 simulator menus (inventory, store, daily rewards, spin wheel, season pass, rebirth, worlds, gifting) built from Frames, not images; buttons docked left and right of the screen; one config table drives a menu manager; panels pop open as one piece; open, close and hover sounds; gamepad support (B closes); typed strict Luau. |

### Rules for UI

For Build a Plushie Factory [ui-standards.md](ui-standards.md) goes first: its HUD uses the user's
artwork instead of plain Frames, without text strokes. The rules below fill the gaps.

1. **Native objects, not images.** Frames with UICorner, UIStroke and
   UIGradient. Images only for icons. Cheaper, sharper on every screen,
   restylable from code.
2. **The cartoony look:** big corner radius, a thick dark UIStroke on panels
   and on text (TextStrokeTransparency or a UIStroke on the label), a bold
   rounded font (Enum.Font.FredokaOne or Builder Sans Bold), a vertical
   UIGradient on fills (light top, dark bottom, the same idea as the prop
   palette), a darker "lip" frame under buttons so they look pressable.
3. **Scale everything.** Sizes and positions in Scale with a UIAspectRatio
   constraint; test on phone, tablet and console in the Device Emulator.
4. **One manager, one config.** Menus open and close through one module
   (only one menu open at a time, B or Escape closes it, selection jumps to
   the close button on gamepad). Adding a menu is one config entry.
5. **Motion:** panels pop open as one piece (a UIScale tween from 0.8 to 1
   with Back easing, about 0.2 s) and close faster than they open; buttons
   squash on press and grow slightly on hover; repeated clicks never stack
   tweens (cancel the running tween first).
6. **Polish layer:** a shine is a UIGradient whose Offset tweens across the
   button; glow is a blurred image or a second stroke whose transparency
   pulses; sparkles are small rotating images spawned and faded. Each is a
   drop-in child so any button can take it.
7. **Feedback channels by reach:** a toast for one player ("Saved!"), with a
   timer bar; a banner when everyone must act; a chat line for rare events
   others should see. Every one is driven by a game event, not by polling.
8. **Sound on open, close and hover**, quiet and short.

## Effects

| Reference | What it shows |
|---|---|
| [Ruptura Elements, Vortex FX](https://luskas-walker.itch.io/ruptura-elements-vortex-fx) (paid; reference from the page's GIFs only) | Six elemental vortices (wind, fire, lightning, poison, ice, sand) drawn with Beams spiralling up a funnel, bright cores with soft coloured glow, rings at the base and rim, falling snow or blowing grains as particles. One call plays an effect at a position with a scale and duration, grows it in and fades it out, and returns a function that stops it. A lite mode uses fewer beams on phones. Client only: the server fires a remote and each client plays it. |

### Rules for effects

1. **Visual only, on the client.** The server decides what happened and fires
   one remote; each client plays the effect. Effects never deal damage.
2. **One-line API:** `local stop = FX.play(id, position, seconds, scale, lite)`.
   Every effect grows in, holds and fades out, and `stop()` ends it early and
   cleans up every instance it made.
3. **Beams for shape, particles for detail.** Spirals, funnels and arcs are
   Beams between Attachments animated by moving the attachments or the
   texture; snow, sparks and grains are ParticleEmitters with short lives.
   LightEmission 1 and a bright core colour with a softer outer colour give
   the glow look without bloom tricks.
4. **Colour carries the element:** one hue family per element (white-teal
   wind, orange fire, violet-white lightning, green poison, pale blue ice,
   tan sand), always with a near-white core.
5. **Budget for phones.** A lite flag halves beams and particle rates;
   reuse instances from a pool rather than creating them per play.
6. **Rings ground the effect:** a flat ring at the base where it touches the
   floor, so the player sees where it is.

## How this connects to the toolkit

- `lowpoly/palette.py` and `lowpoly/prop.py` implement the gradient, the
  outline and pivots; `recipes/round_tree.py` and `recipes/sword.py` are
  written to these rules.
- The lowpoly-props skill points here before any new recipe; the
  roblox-game-dev skill points here in its polish phase for UI and effects.
- Every reference is a note in `knowledge/corpus/23-references.md`, with
  leads still open on what to test next.
