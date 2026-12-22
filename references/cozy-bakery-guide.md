# Cozy Bakery — Roblox 3D Asset Style Guide

> Foundation document. The game is now **Build a Plushie Factory**; where this guide and the
> permanent art direction differ ([STYLE.md](STYLE.md), `bakery.plushie_factory`), the
> newer direction wins.

**Purpose:** Art-direction report and executable modeling brief for a 3D-modeling LLM or procedural asset-generation pipeline.

**Primary scope:** Furniture, bakery equipment, serving/display furniture, tabletop props, and baked goods. Characters, interface, buildings, and landscaping are outside the modeling scope except where they provide context for scale or scene contrast.

**Reference basis:** Seven user-provided Roblox gameplay screenshots, indexed R1–R7 in the order supplied.

**Design intent:** Build a new, cohesive low-poly bakery asset family using the general visual language demonstrated in the references, rather than copying any existing game's individual meshes, textures, distinctive asset designs, branding, or UI.

---

## 1. Executive summary

The aesthetic is **cozy, stylized low-poly with selective hand-painted surface detail**. It is neither austere primitive-only low-poly nor photorealistic miniature food. It sits between a wooden toy playset and an illustrated storybook bakery.

Two connected but intentionally different asset languages are visible:

- **Furniture is architectural and orderly:** thick simple frames, large readable panels, repeated structural rhythms, shallow bevels, restrained color blocks, and occasional soft upholstery. It looks manufactured, sturdy, and tactile.
- **Baked goods are organic and indulgent:** broad rounded volumes, compressed dough silhouettes, visible crust/filling boundaries, golden-toasted colors, darker creases, and conspicuous edible decorations. They receive more visual information per unit of surface area than furniture.

The entire collection should feel made for the same world. The shared qualities are simplified proportions, clear silhouettes, selective geometry, colorful but controlled materials, limited small detail, and readability at ordinary gameplay distance. They do **not** require identical shading or polygon density across all categories.

The crucial design decision is to spend geometry and texture budget where it communicates what the object is. A table needs a convincing top, frame, and legs; a pastry needs a convincing dough shape, baked gradients, and an unmistakable topping or internal structure.

### Priority order for generation

1. Recognizable silhouette and correct object function.
2. Plausible toy-like proportions and a stable ground or shelf contact.
3. Distinct material regions and color hierarchy.
4. Broad edge softness and volume-specific shading.
5. Flavor, theme, or function-defining details.
6. Small decoration only if still readable and affordable.

Do not substitute complexity for character. A visually successful model should already make sense untextured, and a textured model should gain depth without losing the clean graphic silhouette.

---

## 2. Reference audit: what is visibly supported

The following observations are based on the supplied gameplay images, not direct inspection of game files.

| Reference | Main relevant subjects | Visible observations | Generalizable design inference |
|---|---|---|---|
| R1, close courtyard | Chairs, bench, dining table, fabric, mug, planter | Pale frame surfaces, substantial squared supports, softened cushions, large check patterns, thin cloth drape, simple tapered pot | Pair crisp structural solids with softer accessories; employ bold repeating patterns instead of tiny stitch geometry. |
| R2, courtyard group | Dining set, counter, pastry display, planters | Repetition across furniture family, clear gaps between supports, plate-like tabletops, compact display case, contrasting upholstered and rigid surfaces | Use consistent construction grammar and shared material roles across different furniture types. Furniture should remain quiet enough for food to stand out. |
| R3, display close-up | Open-filled pies, display shelves and framing | Broad recessed orange-brown filling, raised segmented crust, pronounced dark seams, broad curved color variation, one pie missing a wedge | Use edible topography and warm color variation; geometry establishes food identity, larger-scale shading establishes toast and depth. A cut state needs interior thickness. |
| R4, kitchen equipment | Oven, mixer, workstation | Boxy chassis, large dark openings, recognizable controls, very simple table structure, saturated mixer body, gray bowl | Appliances can be built around a few clear functional modules. Keep cavities and moving parts real where they affect use. |
| R5, larger appliance view | Tall oven, multi-level interior, workstation | Strong dark frame around empty volume, simple horizontal shelf planes, geometric backing details, minimal controls | Equipment progression can use larger capacity, a new functional feature, or stronger profile rather than arbitrary ornament or dense mechanisms. |
| R6, cinnamon buns | Five buns on a tray | Rounded, compressed dough masses; curved raised folds, strong baked-orange surfaces, deep brown separation, sparse white topping pieces | A shaped dough recipe should be recognizable through 3D form; show broad toast highlights and dark separation at folds, then add a few contrasting topping accents. |
| R7, macarons | Pale sandwich cookies on a tray | Two domed shells around a conspicuous yellow filling band, small rough bands near shell edges, very clear horizontal layering | Layer thickness and color separation carry identity; reserve small relief or texture for the ruffled edge. The luminous finish is affected by an in-game reward presentation. |

### Limits of the reference evidence

Screenshots establish apparent colors, shapes, relative thicknesses, visual detail, and scene behavior. They do **not** reveal actual mesh topology, polygon counts, original material maps, texture resolution, rigging, collision settings, shader values, exact world dimensions, or the method used to create the assets.

The pies and buns appear to carry richer surface shading than the furniture. That result could be achieved through painted textures, vertex colors, baked lighting, geometry, runtime lighting, or combinations of these. A particular implementation cannot be inferred with certainty.

The macaron screenshot is visibly affected by a glowing reward state. Do not sample its overexposed highlights as the base color of normal food or bake the glow into the normal model.

All numeric ranges, palette swatches, and construction recipes below are **recommended starting values for a new collection**, not measured values extracted from the reference game.

---

## 3. Universal shape language

### 3.1 Build from large, simple solids

Prefer the simplest volume that communicates the object:

| Form | Typical applications |
|---|---|
| Beveled cuboid | Cabinet, table apron, leg, oven body, shelf, tray |
| Rounded rectangular solid | Seat pad, appliance cover, cushion, soft baked slab |
| Tapered cylinder or frustum | Mug, flowerpot, bowl, cupcake, stool |
| Profile-lathed circular solid | Pie shell, tart, bun base, cookie, macaron |
| Low-resolution swept tube/ribbon | Handle, bread twist, icing ribbon, bent frame |
| Closed thick slab | Countertop, cutting board, serving plate, door |
| A small series of purpose-shaped lobes | Dough portions, petal clusters, cream swirl |

Combine a few distinct forms. Avoid making an asset from unrelated primitive piles or creating decorative geometry on every available face.

### 3.2 Primary, secondary, and tertiary landmarks

Each object should have three detail scales:

- **Primary:** Overall volume and outside silhouette. Must read at thumbnail size.
- **Secondary:** Functional divisions or recipe-specific forms, such as a chair's back support, a door frame, or a macaron's filling.
- **Tertiary:** Limited details, such as a control dial, a few chocolate chips, a fabric border, or a rough pastry edge.

Allocate approximately 70% of visual attention to primary form, 25% to secondary elements, and 5% to tertiary accents. This is a design heuristic, not a surface-area formula.

### 3.3 Use selective exaggeration

Choose a small number of real-world features to amplify:

- Supports are thicker and less spindly than realistic furniture.
- Tops and shelves have enough visible edge thickness to look like assembled objects.
- Cushions are slightly more puffy than physically necessary.
- Knobs and handles are large enough to see at playing distance.
- Dough forms are fuller, filling bands thicker, and baked ridges deeper than on many actual foods.
- Food decorations are fewer, larger, and better separated.

Avoid exaggerating every dimension simultaneously. A chair should not become an unrecognizable block; a pie should not become a tall cake; a bun should not become a featureless sphere.

### 3.4 Edge treatment is material-specific

Rigid furniture should preserve readable planar faces. A small bevel gives a deliberate edge highlight and removes the razor-sharp impression of raw cubes.

Soft items should have a larger radius or more curved profile. Their broad highlights communicate softness. Food should have an organic silhouette with localized changes in curvature; it should not look like a perfectly machined cylinder.

Suggested starting bevel width relative to the **shortest thickness of the affected part**:

| Surface type | Starting bevel / radius | Typical treatment |
|---|---:|---|
| Wood posts, frame rails, appliance housings | 3–10% | 1–2 bevel segments; preserve broad planar face |
| Countertops and cabinet doors | 5–14% | One or two modest edge loops |
| Tray, shelf and glass rims | 2–6% | Narrow, crisp but readable |
| Upholstery and cushions | 15–35% | Rounded profile with 2–4 segments as needed |
| Dough and soft filling | Profile-dependent | Sculpted or lathed broad curves, not a uniform box bevel |

Do not apply a global bevel to an entire complex mesh. Scale edge width per physical component; a chair leg, a thin slat, and a tabletop have different edge needs. Avoid bevels that collapse thin geometry.

### 3.5 Low-poly does not mean flat-shade everything

Use three complementary modes:

- Hard or split normals on genuinely sharp structural seams.
- Smooth normals across intended curves, food volumes, and upholstered edges.
- Weighted normals or equivalent custom normal treatment for furniture where broad planar faces must stay visually flat.

Avoid a triangulated crystal aesthetic, visible random faceting across bread, or balloon-like smoothing of the whole furniture frame. Controlled faceting is acceptable at a silhouette if not distracting.

### 3.6 Symmetry and asymmetry

Rigid objects should generally remain aligned, mirrored, and regular. Manufactured repetitive details benefit from even spacing.

Food can be slightly irregular. Introduce small intentional variations in height, width, fold position, topping distribution, and baked coloration; do not distort the overall recipe identity. A procedural seed must yield repeatable results. Keep base contact stable even when adding irregularity.

---

## 4. Furniture and equipment art direction

### 4.1 Construction grammar

Furniture should look assembled from thick, purpose-built parts instead of one arbitrary solid.

Use a clear load-bearing hierarchy:

- **Support:** Legs, side panels, plinth, or pedestal.
- **Structure:** Frame rails, crosspieces where important, or cabinet shell.
- **Use surface:** Seat, tabletop, countertop, shelf.
- **Auxiliary feature:** Back, door, fabric, cushion, handle, or drawer.
- **Decoration:** One accent motif, modest trim, or patterned textile.

Where there are spaces between components, use genuine negative space. A chair back's openings or an oven's interior should not be a black rectangle printed on a solid wall when the camera can see the sides, back, or open door.

For stationary furniture, keep the object visually balanced. Do not leave independent legs, floating trim, or hovering upholstery. Slightly overlapping static opaque meshes are acceptable if invisible in view and they do not cause z-fighting; moving objects need clean separation and clearance.

### 4.2 Original furniture family and proportions

Use a single avatar-scale convention for the collection. Define H = height of a standing reference character on the ground. The ratios below are a *new-design starting point*, not an attempt to match any particular game. Measure against your actual avatar, seating animation, and grid before freezing dimensions.

| Asset / measure | Proposed range relative to H |
|---|---|
| Seat top above ground | 0.28–0.39 H |
| Single-chair seat width | 0.35–0.48 H |
| Seat depth | 0.32–0.43 H |
| Chair overall height | 0.62–0.82 H |
| Small table working surface height | 0.48–0.60 H |
| Service counter top height | 0.50–0.65 H |
| Bench overall width for two seats | 0.85–1.15 H |
| Display case overall counter height | 0.75–1.00 H |
| Typical chair leg width | 8–14% of seat width |
| Typical tabletop edge thickness | 4–8% of tabletop width, or adjusted for span |
| Cushion thickness | 8–14% of seat width |
| Table feet inset | Approximately 5–12% of top width/depth from perimeter |

Use these ratios to produce compatible prototypes, then evaluate them with a real in-world avatar and local camera. For instance, a tabletop must clear the knees of a seated character. A bench needs explicit seating positions; it is not just a stretched chair mesh.

### 4.3 Chairs and benches

**Observed category cues:** Strong frame silhouette, vertically structured backrest, thick pale-painted parts, vivid tactile padding; recognizable back and seat from several angles.

**Original construction approach:**

1. Define a seat platform with softened edges and a clear underside.
2. Design a stable leg/post or pedestal arrangement.
3. Construct a backrest using a distinct motif, e.g., a rounded inset panel, a ladder of broad cross rails, a simple arch with three openings, or spaced narrow rails.
4. Add a rounded seat pad that follows but does not engulf the platform.
5. Optionally add a contrasting welt, small tie, or fabric edge if visible at gameplay size.
6. Repeat the structural and cushion material roles in the corresponding bench, but adapt support distribution to the larger span.

Avoid copying the precise contours, slat arrangement, and textile combination of the reference chairs together. A new collection could distinguish itself through a scallop-free arch, honey-colored frame, muted sage pinstripes, or another coherent original combination.

The silhouette should distinguish a chair from a bench and stool from the rear, not just from above. Keep back legs integrated with the back or clearly supported by the seat. No impossible floating rails.

### 4.4 Dining tables and counters

The physical surface should be conspicuous, not paper-thin. Keep the underside readable; add an apron or structural base where it communicates furniture construction. Four-leg, trestle, or pedestal construction can be chosen to fit the original furniture set.

For a themed fabric runner or small tablecloth:

- Build it as a shallow surface-following cloth with modest thickness or a clean visible edge.
- Keep the top flat enough to place props and simplify draping to a few broad folds at the edge.
- Use texture UVs that align check or stripe scale in world units across compatible textile pieces.
- Assign a distinct fabric material from painted wood.
- Make the cloth removable as a separate variant component if the workflow benefits.

Do not put a cloth over the collision surface in a way that creates unexpected steps or blocks placement. Props sit on a defined tabletop attachment plane, not on painted height illusions.

Counter fronts should have one big mass, one clearly readable base/trim, and optionally a few large panel divisions. Do not model every board seam unless visible from ordinary camera distance.

### 4.5 Workstations / preparation tables

A compact prep table is intentionally sparse: top, substantial base or legs, lower shelf as an optional organizing element. Use two related wood values for top and structural frame, or a warm wood surface and a muted painted base.

For food placement, keep the top's practical surface unobstructed. Add a named prep attachment at the correct height over the work surface. The shelf is a real planar surface if items can be displayed there. Extra utensils should be separate props rather than permanently fused decorative clutter.

### 4.6 Display cabinets

A bakery display must prioritize viewing the food. The cabinet should have:

- A sturdy bottom plinth or counter body;
- A supporting outline or frame;
- One or more broad viewing openings;
- Horizontally organized shelf surfaces;
- Optional simple transparent panels;
- Clearly separated individual food slots.

Generate an original cabinet profile: sloped-front, gently rounded corner, or rectangular café case with distinct trim proportions. Do not copy a specific reference case's exact frame geometry.

Keep framing visually thin relative to the viewing area but thick enough to communicate structure. Thin glass can be a simple inward-offset panel inside the frame. Avoid layered transparent surfaces, overlapping duplicate faces, or glass so dark the products are hidden. Test angle-dependent visibility and transparency sorting with shelves, food, and other panels. Opaque support pieces should not share the glass material unnecessarily.

Make a performance-friendly alternate version without front glazing if the game's style or rendering behavior makes transparent glass unsuitable. Food placement anchors are part of the asset specification; model each shelf relative to the base pivot rather than guessing positions at runtime.

### 4.7 Ovens and kitchen appliances

**Category logic:** A clear chunky housing plus one or two obvious functional landmarks. Contrast between the housing and working cavity makes appliances identifiable. Avoid unnecessary machine complexity.

For an original oven:

1. Enclose the outer chassis with a low-bevel shell.
2. Form a recessed, dark interior with actual cavity depth.
3. Build a simplified door with frame, viewing panel, and handle.
4. Add a compact control area with a small number of readable controls (whichever arrangement suits the new design).
5. Add a base/skirt and one or two interior shelves if visible or used.
6. Keep the door and its handle rigidly grouped under a hinge pivot.
7. Check open/closed positions and ensure food can be placed without clipping.

For an original stand mixer:

- Use a low, stable base.
- Model a single generous housing/neck and recognizable horizontal head.
- Use a tapered rounded bowl with real rim and inner volume if players can see into it.
- Use one simplified attachment/whisk shape or compact readable mixer tool.
- Use a restrained set of controls; they may be represented by a material inset rather than individually modeled switches.
- Separate any animated arm or whisk from the static body.

A mixer may offer playful colored enamel-like material while the oven can use warmer neutral body panels. Keep appliance silhouettes distinct and avoid treating modern kitchen hardware as highly realistic polished chrome. Increase tier or capacity by altering recognizable functional modules and color families, not by attaching random gears, screens, neon rings, or spikes.

### 4.8 Tabletop accessory language

Mugs, bowls, planters, trays, and plates should use the same design logic as furniture but at smaller scale:

- A mug: a broad cylinder or taper with rounded base, real visible rim, simplified handle, optional liquid surface slightly below the rim.
- Bowl: shallow or deep lathed profile, visible thickness, simple inner geometry.
- Pot: chunky taper, thick rim, dark soil disk just below rim, stylized plant cluster if included.
- Plate/tray: low planar body or shallow rim; distinct base and functional support surface.

Make accessories more economical than hero props. Do not turn every cup handle into an expensive perfectly smooth torus. Curved objects still need enough segments to avoid looking unintentionally hexagonal at the intended distance.

---

## 5. Baked-goods art direction

### 5.1 The food recognition equation

Every recipe should be created from these complementary information layers:

**Food identity = characteristic silhouette + bread/pastry structure + filling or topping signal + baked color treatment.**

A brown sphere is not a bun merely because its name says so. A bun needs a characteristic dough shape; a macaron needs two shells and a visible filling; a pie needs a crust, cavity, and filling.

Foods should look slightly oversized, plump, and satisfying in hand. They need to read at shelf distance and in a small inventory render. Do not prioritize photoreal crumb pore geometry over the major structure.

### 5.2 Shape before texture

Use rounded base geometry with a flattened underside. Dough may be puffed, slightly wider or taller in selected locations, and not rotationally perfect. Prefer large, coherent curves to noisy displacement.

Typical new-design proportions normalized to D, the maximum diameter/width (not measurements from source models):

| Food | Suggested height relative to D | Required visual landmarks |
|---|---:|---|
| Whole open tart/pie | 0.18–0.30 D | Low body, raised crust, inset filling |
| Shaped or rolled bun | 0.45–0.65 D | Plump raised dough, one dominant fold/roll motif |
| Macaron | 0.40–0.60 D | Two rounded shells, central contrasting filling, shell edge relief |
| Cookie | 0.12–0.22 D | Broad round or irregular disk, toppings |
| Muffin | 0.75–1.05 D | Tapered base, overhanging domed top |
| Cake slice | Variable | Wedge profile, sponge/filling strata, frosting |
| Croissant | 0.40–0.60 D | Crescent silhouette, tapering ends, layered central roll |

Keep individual pastry widths appropriate to plates, trays, and character hands. Oversize is a visual choice, not a license for inconsistent scene scale.

### 5.3 The baked-color stack

Use coherent zones of color:

1. **Dough base:** warm tan, gold, amber, or a complementary flavor-specific shell color.
2. **Exposed raised region:** broad golden highlight, often brighter at a raised ridge.
3. **Toasted region:** warmer deeper brown/orange, especially around selected baked edges.
4. **Crease/occlusion:** darker brown accent where folds meet, shell overlaps, crust recesses, or dough contacts the lower body.
5. **Filling:** clearly differentiated from dough by hue, value, surface smoothness, or all three.
6. **Topping:** high-contrast accents that identify the recipe and provide controlled visual interest.

Treat these colors as stylized texture information, not a replacement for physical lighting. Paint the dough's warmth and recess definition; let the engine supply directional light and cast shadows. Avoid baking strong directional highlights into every face, which can contradict scene lighting when models turn.

The reference food shows stronger warmth and contrast than the surrounding furniture. Preserve that hierarchy while calibrating new palettes: baked surfaces should look caramelized, not uniformly saturated neon orange, burnt black, or like molded plastic.

### 5.4 Food micro-detail strategy

| Detail | Prefer geometry when | Prefer color/texture when |
|---|---|---|
| Crust scallop or fold | Changes silhouette or makes recipe readable | Seam between otherwise simple lobes |
| Filling swirl | Raised spiral changes the profile | Subtle circulation/stir marks on flat filling |
| Chocolate chip, nut, fruit piece | Large garnish visibly protrudes | Chip is tiny, mostly embedded, or distant |
| Icing | Thick ribbon or obvious dripping outline | Thin glaze tint or minor streaking |
| Crumb pores | Only if a few meaningful visible silhouette cuts | Almost always; use restrained painted value variation |
| Macaron foot | Main rough band has visible relief | Fine ruffles and small pits |
| Flaky pastry layers | Two or three dominant visible ridges | Fine layering and baked speckle |
| Toast/crease shading | Geometry defines the bigger crease | Concentrate broad dark values into it |

A single baked asset can combine geometry and paint. Most fine particles should become aggregated mesh details or atlas marks, not dozens of separately placed runtime objects.

### 5.5 Original tart / pie recipe

This recipe generalizes the open-filled baked-goods category seen in the reference without reproducing any particular pie asset.

- Start with a shallow circular dough body with a stable bottom and subtle outer taper.
- Build a thickened rim and a shallow depressed center as connected radial geometry.
- Use a restrained crimp/scallop across the outer rim or choose another original edge treatment. A lightly scalloped edge is preferable to a ring of visibly disconnected blobs.
- Form a distinct filling disk just below the crust crest; it should not look like a hole in the pastry.
- Add broad color variation to both crust and filling. Make the rim golden and use selective warm toasted darker marks; make the filling a flavor-specific rich hue.
- Choose distinctive flavor cues: a few raised berry shapes, a custard sheen, small fruit wedges, or deliberately simple surface decoration.
- Keep repetitive pieces orderly enough to represent prepared baking, with mild variation across the rim.

For a cut/pie-slice state, the filling and crust must have real thickness and closed interior cut surfaces. The base and cut faces should read from side and top views; do not just delete a wedge and expose an empty mesh. Keep whole-pie and cut-pie pivots and outer footprint consistent, and provide a separate wedge asset if needed.

### 5.6 Original shaped cinnamon bun recipe

Shaped buns in the references are rounded, warm, and strongly separated into raised, curved dough sections. For a new asset, choose a distinctive shaping design, such as a tight spiral roll or modest braided knot, not the precise loop arrangement seen in the screenshot.

- Build one substantial puffed base and a clearly visible rolled or folded dough form.
- Sweep a broad curved strip with a rounded section rather than stacking unrelated spheres.
- Keep the seam depth visible. Separate adjacent raised volumes with curved recesses and a darker cinnamon color treatment.
- Use a focused warm toasted palette with broader bright gold on exposed raised dough and deeper amber in creases.
- Add one edible accent family: restrained icing drizzle, coarse sugar, or tiny nut pieces. Use a deterministic seed and place pieces on the surface, avoiding floating decorations.
- Flatten the underside slightly and preserve a squat, stable shape.
- Use variations in curvature and topping placement for repeated trays while retaining the same silhouette grammar.

The entire bun should still be recognizable if the texture and topping are disabled. The richer shading comes afterward.

### 5.7 Original macaron recipe

- Use two simple slightly domed, flattened shells with generous volume.
- Create one centered filling ring/disc, visibly distinct but contained between the shells.
- Add a subtle ruffled foot band at each shell's inner edge, using limited radial relief or a small texture detail.
- Choose an original color pairing such as dusty strawberry shells and vanilla cream, soft pistachio shells with cocoa filling, or pale lavender shells and lemon filling.
- Keep the shells matte, the filling marginally smoother, and the shell-dome highlights broad.
- Avoid adding unconstrained emissive materials to standard macarons.

If the asset has a quality or rarity state, use a separate material swap and/or effect layer. Ordinary food must remain readable without bloom or particles. Golden or magical variants are a game direction choice, not a requirement of this art style.

### 5.8 Extending beyond the observed goods

Use the same language to generate new baked goods not shown in the references:

| Recipe | Primary silhouette | Secondary geometry | Color / garnish signal |
|---|---|---|---|
| Chocolate chip cookie | Slightly irregular thick flattened disk | Raised chips embedded in top | Golden edge, small cocoa chips |
| Blueberry muffin | Tapered base and soft overhanging dome | A few larger top lobes or berries | Warm golden crown, deep berry navy |
| Butter croissant | Crescent with tapering tips | Two to four broad roll ridges | Warm golden gradient, darker seams |
| Strawberry cake slice | Stable wedge | 2–3 cake/filling strata, frosting cap | Pale sponge, pink filling, one strawberry |
| Lemon loaf slice | Rounded rectangular section | Thin glaze cap, distinct cut face | Light buttery yellow plus off-white glaze |
| Chocolate donut | Thick ring with rounded profile | Icing layer that follows ring's shape | Cocoa icing, a few stylized sprinkles |
| Berry cream tart | Low round shell | Filling mound, limited fruit grouping | Toasted shell, cream and berry accents |

Do not default to the same rounded sphere for all foods. Distinguish recipes through profile, cross-section, and edible material layering.

### 5.9 Food as repeatable gameplay objects

A shelf or tray may display many copies. Use a reusable per-recipe mesh and shared materials. Variation can come from a small set of seeds, slight orientation changes, and compatible palette variants. Avoid each instance having a completely unique dense texture and a large number of separate topping parts.

Design a tray as an independent object with named slot positions or a simple configurable grid. Food meshes should not include a permanently attached tray. Keep food bases at ground/placement Y=0 relative to their pivot, and center the footprint so items can be placed reliably. Verify batch spacing, shelf clearances, and hero held-up presentation.

---

## 6. Palette and material system

### 6.1 Color hierarchy

The screenshots use both pastel and saturated accents in a predominantly simple environment. In the furniture, light frames and warm wood surfaces contrast with darker structure or vivid textile color. Kitchen equipment introduces saturated hues with an immediately recognizable body. The baked goods supply the strongest warm tonal contrast.

For a new bakery collection, avoid mechanically copying the reference colors. Instead establish material roles. Below is an illustrative alternative palette in sRGB hex; these are **proposed colors**, not sampled reference pixels.

| Role | Color example | Use |
|---|---|---|
| Soft ivory | #F2E8D6 | Painted frames, dishware, light cabinetry |
| Light honey wood | #C99C68 | Table surfaces, shelving |
| Roasted walnut | #73503E | Base frames, trim |
| Muted sage | #79A38A | Appliances, textile alternate |
| Dusty rose | #C77D89 | Upholstery, décor |
| Cream textile | #FFF0D8 | Light pattern cell |
| Rose textile mid | #E2A6A6 | Intermediate weave cell |
| Plum berry | #8D526F | Strong accent / textile dark |
| Glass tint suggestion | #C5D9E2 | Subtle cool visual accent, low opacity if used |
| Charcoal warm | #3A342F | Tray, working cavity, handles |
| Pastry pale | #F3CB89 | Exposed light dough |
| Dough base | #D99A54 | Typical baked body |
| Toast amber | #A85C2F | Crust/ridges |
| Toast deep | #704022 | Selective seams, not entire surfaces |
| Berry filling | #A44E72 | Fruit identity |
| Vanilla cream | #F5DFB0 | Cream and frosting |

Use the palette by role rather than assigning all colors to every object. Most furniture should have 1–3 main color families; most pastry assets should use 2–4 purposeful color regions and limited garnish. The tonal change across a pastry's dough can use several related shades without adding unrelated hues.

### 6.2 Pattern grammar

Broad gingham, stripes, or simple folk-inspired textile marks can communicate coziness. Keep patterns large enough to remain visible on a seat cushion repurposed as a bench pad.

For a check/gingham-style material, an original tile can be generated from crossing horizontal and vertical translucent-looking color bands, yielding pale, intermediate, and darker crossing cells. Build the pattern into the texture rather than modeling individual squares. Keep the squares consistent in world size across the chair cushion and any matching bench cushion. Do not stretch squares along the bench's width.

Start with 5–8 cells across a typical seat width and tune against camera distance; this is not a measured reference count. Use different colorways, stripes, or small original textile motifs to give the new collection distinct character.

Soft fabric should suggest material through broad surface curves, a restrained seam or welt if applicable, and a matte appearance. Avoid fine realistic woven noise that shimmers in motion or makes the asset look dirty.

### 6.3 Surface material profiles

Values below assume a conventional metallic–roughness workflow; if the target pipeline uses simpler materials or different shader controls, approximate the visual intent rather than treating the numbers as universal.

| Material | Visual character | Suggested roughness | Metallic |
|---|---|---:|---:|
| Painted wood | Soft matte, subtle edge highlights | 0.68–0.88 | 0 |
| Light wood surface | Warm matte, very restrained grain | 0.62–0.82 | 0 |
| Textile | Matte with broad soft shading | 0.78–0.95 | 0 |
| Baked dough | Rough-soft, not powdery gray | 0.58–0.82 | 0 |
| Custard/jam/glaze | Smoother than crust, spacious highlights | 0.30–0.55 | 0 |
| Buttercream / frosting | Satin to matte-soft | 0.50–0.75 | 0 |
| Appliance enamel | Smooth but not mirror chrome | 0.32–0.55 | 0 |
| Ceramic | Broad clean highlight | 0.28–0.48 | 0 |
| Dark tray / hardware | Restrained response | 0.48–0.75 | 0–0.3 depending on actual material |
| Clear glazing | Thin, unobtrusive, neutral/cool | Pipeline-dependent | 0 for dielectric glass |

These are starting ranges, not evidence of settings used in the screenshots. Actual baking, scene exposure, material support, and display-device contrast matter more than numeric agreement.

Default to color and readable material boundaries. Only add extra maps when they improve the result at the expected distance. High-frequency photorealistic wood grain, normal noise, metallic dirt, mirror reflections, or aggressive edge wear would disrupt the toy-like appearance.

### 6.4 Painted shading method for food

A suggested procedural or hand-painted recipe for albedo:

- Define continuous coordinate masks: relative height, curvature, distance to outer edge, pastry fold progress, and contact/recess regions.
- Combine broad color gradients to distinguish dough, toast, and filling.
- Place localized accent masks around the tops and edges of folds or crust segments; keep them coherent with geometry.
- Add mild low-frequency noise for artisanal irregularity. Noise should modulate a gradient, not replace the gradient.
- Add restrained seam darkening at real structural junctions; avoid thick pure-black outline strokes.
- Use a small number of high-contrast accents for chocolate, fruit, nuts, or sugar.
- Avoid baked specular hotspots imitating a fixed key light.

Furniture generally needs less painted variation. Use subtle low-frequency variation on broad wood surfaces only if it helps separate material from plastic; keep painted wood and appliance color blocks largely clean.

---

## 7. Geometry and texture budgets

The visual target is low-poly, mobile-friendly stylization, not the lowest possible triangle count. These are **internal target bands for first-pass modeling**, not actual game statistics or engine limits. Count triangles after export/triangulation, including all opaque visible components and toppings. Test frame time and memory in a representative scene; draw calls, material splits, collisions, transparency, and instance count are also important.

| Asset type | Target triangles per standard asset | Notes |
|---|---:|---|
| Chair / stool | 350–900 | Structural shapes, modest edge loops, separate seat pad if useful |
| Bench / small table | 400–1,200 | Shared material/color systems |
| Workstation / service counter | 250–850 | Large planar masses, economical lower shelf/trim |
| Display case | 650–1,800 | Include shelf/frame geometry and functional glass |
| Small oven | 600–1,600 | Closed shell, working cavity, door and controls |
| Mixer | 700–1,800 | Smooth-enough bowl/profile; few control pieces |
| Cup / pot / plate / tray | 120–600 | Tune radial detail to screen size |
| Cookie / simple bun | 180–650 | Can use a compact atlas; aggregate topping mesh |
| Macaron / layered pastry | 350–1,000 | Controlled shell and foot relief |
| Pie / tart | 500–1,300 | Coherent circular profile, rim and filling |
| Complex shaped bun / croissant | 700–1,800 | Broad swept folds; avoid excessive subdivision |

Treat bands as guidelines rather than minimums. If a model achieves the desired silhouette with 120 triangles, do not inflate it to 350 merely to meet a band. Reserve more triangles for food shown close-up and appliances with genuine articulated parts; use less geometry for repeated background furniture or distant shelf goods.

### 7.1 Segment guidance

- Simple small cylinders: start with 10–16 radial segments.
- Larger bowls, pastry disks, thick rings, and profile-lathed hero objects: start with 16–24 segments, increasing only if required by close inspection.
- Sweep cross-sections: start with 6–10 sides; choose path segments based on curvature and screen size.
- Box bevels: 1–2 segments on rigid parts, additional only for visibly soft shapes.
- Broad cushions and domes: use enough rings to define the profile, then remove redundant loops.
- Repeated small garnish: prioritize shape, contrast and grouping; do not use high-resolution spheres for sugar particles.

These counts are initial construction choices. Geometry should be allocated to silhouette changes, material boundaries, meaningful cut faces, and animated separations. Keep large coplanar planes economical.

### 7.2 UVs, atlases, and texture allocation

Suggested first-pass sizes:

- Flat furniture: shared color palette or one family atlas at 256–512 px if texturing is necessary.
- Small props: shared atlas (e.g., 512 px) or flat material/color assignment.
- Pastries with painted shading: 256–512 px per atlas or asset allocation, with larger shared atlas (e.g., 1024 px) only for a varied collection when the extra detail benefits repeated assets.
- Large patterned textile: a reusable tileable map, typically 128–256 px for a simple repeating design, tuned for visibility/mips.

Use texture resolution appropriate to the final visible footprint. Atlas several recipes or variants when it reduces material changes without sacrificing color fidelity. Keep consistent texel-density goals within each family. Allow adequate padding/dilation for texture filtering and mips. Avoid overlaying UV islands with different baked shading, even if their base geometry appears symmetric.

For patterns, align UVs purposefully. For food, unwrap along natural creases and the underside, which hides seams. Preserve recognizable surface features at cut faces. Where two distinct materials share a mesh, atlas or otherwise organize their surfaces without requiring unnecessary submeshes.

### 7.3 Topology sanity

- No zero-area faces, duplicate coplanar faces, accidental internal surfaces that intersect transparencies, non-finite coordinates, or flipped exterior normals.
- Eliminate isolated vertices and unnecessarily dense flat regions.
- Keep opaque closed solids watertight where practical, especially on exposed cut faces and pastry volumes; intentionally thin panels may be handled differently if the target material and renderer allow it.
- Plan seams where color regions change and where normal splits communicate material or construction.
- Do not triangulate curves blindly without checking shading; validate exported triangles and normals rather than trusting only the editing viewport.
- Retain modular source geometry before destructive combining, particularly for material variants, hinges, and articulated features.

---

## 8. Runtime asset architecture and interoperability

This is a platform-neutral art-production recommendation for Roblox-bound assets, not a statement of current importer functionality. Validate the chosen interchange format, material support, unit conversion, normals, pivots, and actual collision behavior in the team's import pipeline before batch generation.

### 8.1 Deliverable contract per asset

Provide:

1. Editable source mesh/model with sensible primitive/component names.
2. Runtime mesh or grouped mesh export in the team's established interchange format.
3. UVs and referenced textures/material definitions where applicable.
4. Bounds, scale convention, origin, front-direction declaration, and triangle count.
5. Attachment locations for tabletop placement, shelf slots, food trays, and seating where relevant.
6. A low-complexity collision proxy or collision design specification separate from appearance.
7. Optional meshes or articulated subgroups for open/closed states and variants.
8. A neutral-preview image or render if supported: three-quarter view, front, side, top, and wireframe for review.

Avoid export claims that were not tested. If the generation tool cannot provide a required artifact, it should state the missing capability and provide an implementation-ready specification instead.

### 8.2 Scene units and pivots

Define canonical world axes and unit convention before generating geometry. For an example target contract, use Roblox-space Y-up with the asset front facing -Z. If an authoring tool uses Z-up or a different front orientation, convert consistently at export and verify the result.

- Furniture: base pivot centered on the ground footprint; rotate around this origin for placement.
- Food: pivot on the bottom contact plane centered on the footprint.
- Wall-mounted or hanging assets: pivot at intended mount point.
- Oven doors: pivot along their actual hinge axis; handle/glass move rigidly with them.
- Mixer head/whisk: pivot at the physical articulation point if animation is planned.

Keep one single scene unit conversion and no unexplained nonuniform scales. Apply transforms in the source before delivery when safe, and verify normals afterward. Use attachment positions relative to the asset's pivot; do not place them only by manual visual guessing.

### 8.3 Materials and collision

For static props, use a few shared material families and combine compatible opaque geometry where the pipeline benefits from fewer materials/parts. Use functional subcomponents only where separate colorability, transparency, animation, or interaction is required.

Collision should approximate the actual interaction:

- Broad table/counter: simple approved solids for top/legs or a simplified footprint proxy.
- Chair: stable seating interaction target, collision matched to locomotion requirements, not per-slat collision.
- Appliances/display: bounded volumes for main chassis; test open-door clearance and shelves if interactive.
- Food: simple bounding proxy or nonblocking placement prop depending on gameplay; do not use detailed chip/icing collision.
- Decorative textile and garnish: no additional complex collision by default.

Art and collision must be evaluated together; a beautiful display cabinet is not ready if a player cannot access the interaction target or shelves.

### 8.4 Family consistency and variant system

Use a reusable base model for a furniture family and vary:

- Palette;
- Cushion or cloth pattern;
- A replaceable frame/back treatment;
- Trim color and a limited motif;
- Functional modules and capacity where appropriate.

For food, separate recipe identity from flavor/quality variants:

- **Recipe geometry:** shell, crust, roll, cake, bun, or cookie structure.
- **Flavor materials:** dough tint, filling, topping colors.
- **Optional flavor detail:** visible fruit, chocolate, icing, nut garnish.
- **Quality state:** restrained material shifts, if needed.
- **Reward VFX:** separate from ordinary baked-goods mesh.

Do not duplicate every unchanged texture or mesh for a basic recolor. Shared material roles and variant metadata help keep the assets coherent and economical.

---

## 9. Modeling-LLM operating procedure

### 9.1 Global prompt block

Use this as the common art-direction instruction for every independently designed asset. It is written to describe a repeatable visual style, not to recreate assets from any specific game.

```text
Generate an ORIGINAL game-ready 3D asset for a cozy, stylized low-poly
bakery world. The style is a tactile miniature wooden-toy and storybook
café aesthetic with colorful, matte materials and selective organic
detail.

Use a clear, instantly recognizable silhouette, a compact hierarchy of
simple purpose-shaped volumes, intentionally chunky proportions, and
material-specific edge softness. Keep manufactured furniture orderly,
with thick readable structural parts and actual negative spaces where
function requires them. Keep upholstery softly rounded, patterns broad,
and surface decoration restrained.

For bakery foods, prioritize characteristic dough shape, puffy volumes,
true crust/filling boundaries, edible layers, warm golden/toasted color
transitions, coherent dark creases, and a few legible garnish elements.
Make the food appetizing and tactile but not photorealistic or glossy
plastic. Allocate extra geometry to the organic silhouette, not tiny
surface noise. Use low-frequency painted shading wherever suitable.

Use the bakery project's shared size convention, palette roles, facing
direction, base pivot and topology/texture budget. Preserve editable
functional components, such as oven doors and placement surfaces, when
required. Do not copy a reference game's exact asset geometry, textures,
UI, or distinctive design combinations. Choose an original silhouette
motif and palette combination within this broader art direction.

Prioritize correct silhouette and construction before paint, texture,
or garnish. Validate the asset from front, side, rear, top, and
three-quarter views and at representative gameplay and thumbnail sizes.
Report actual delivered triangle count, dimensions, material regions,
pivots, attachments, and any unresolved limitations.
```

### 9.2 Parameter schema for per-asset generation

Supply a structured request rather than asking the model to infer everything from one adjective. This example is a *proposed new design*, not a recovered mesh specification.

```yaml
asset:
  id: furn_chair_sage_ladder
  category: furniture
  purpose: seating
  original_design: broad three-rail ladder back, honey wood frame,
                   sage stripe cushion
  family: orchard_cafe
  scale_reference: H = standing reference avatar height
  bounds_target_H: [0.40, 0.75, 0.43]  # width, height, depth
  seat_height_H: 0.34
  coordinate_contract: Y-up, front -Z
  pivot: center of bottom footprint
  geometry:
    primary: stable frame, platform, four supports
    secondary: three broad horizontal rails, rounded cushion
    tertiary: restrained piping detail if visible
    edge_treatment: small rigid bevel, larger cushion radius
    normals: flat broad planes, smooth curved regions
    triangle_target: 350-900
  material_roles:
    structure: light_honey_wood
    cushion: sage_and_cream_stripe
    trim: soft_ivory
  pattern: repeat in world-size cells; no stretched UVs
  functional_components:
    - seat_anchor
  collision: simple seating-compatible proxy
  required_views: front, side, back, top, three-quarter
  variation_seed: 1234
  deliver: mesh, editable source, materials, bounds, QC report
```

Food requests should replace furniture construction fields with recipe-specific geometry, texture masks, and presentation requirements:

```yaml
asset:
  id: food_lemon_macaron
  category: baked_good
  recipe: macaron
  original_design: lavender domed shells with lemon-cream filling
  normalized_dimensions: {diameter: 1.0, height: 0.49}
  world_diameter: set by plate_and_tray_standard
  pivot: center of bottom contact plane
  geometry:
    primary: two plump domed shells
    secondary: central filling band plus subtle shell feet
    tertiary: restrained rough-foot relief
    triangle_target: 350-1000
  material_roles:
    shell: pastel_lavender
    filling: lemon_cream
    foot: slightly_deeper_lavender
  shading: matte shell, smoother filling, broad gentle tonal variation
  pattern: none
  variation_seed: 872
  quality_state: standard
  effects: none
  deliver: mesh, editable source, UVs, materials, bounds, QC report
```

### 9.3 Phased generation workflow

**Phase A — Analyze and block out.** Define asset function, footprint, front side, proportional landmarks, and at least one original motif. Assemble primary solids and inspect orthographic silhouettes. Reject malformed proportion before adding accessories.

**Phase B — Refine structural forms.** Add secondary geometry, material boundaries, openings, folds, layers, and meaningful edge treatment. Establish deliberate normal policy. Add or separate required moving components.

**Phase C — Surface design.** Assign shared material roles and UVs. Add large graphics, low-frequency gradients, baked dough accents, or texture details. Inspect the asset under both neutral light and approximate scene lighting.

**Phase D — Economy pass.** Remove hidden/redundant geometry, reduce overly smooth primitive segments, simplify collision, and consolidate compatible textures. Preserve clean silhouette. Record actual metrics.

**Phase E — Functional validation.** Check ground contact, pivots, UV seams, food tray fit, seating and tabletop attachments, oven state clearance, and transparent surfaces in scene.

**Phase F — Collection validation.** Compare a chair, work table, oven, display case, two pastry types, and serving tray in the same scene. Confirm shared size, material hierarchy, edge grammar, and camera readability before authorizing mass generation.

### 9.4 Negative constraints

Avoid:

- Uniform primitive-cube styling across every object; the furniture needs purpose-built edges, and food needs organic geometry.
- Ultra-realistic scans, dirt, scratches, pores, and microtexture.
- Triangular crystal-like flat shading on every baked surface.
- High-gloss candy/plastic appearance for all foods and furniture.
- Dense subdivision, complicated topology, and separate tiny topping objects without visible payoff.
- Overscaled furniture bevels that turn wooden pieces into inflated balloons.
- Tiny busy upholstery prints or stretched, misaligned checks.
- Flat printed dark cavities as a substitute for spatially visible openings.
- Unintentionally intersecting transparent panels, z-fighting, and floating garnish.
- Pitch-black diffuse creases and baked directional highlights that fight lighting.
- Overly saturated baked orange on every food, including pale custard and untoasted shells.
- Permanent emissive or glowing normal-quality food.
- Distinctive mesh, texture, signature object combination, logo, character, or exact visual design copied from an existing game.

---

## 10. Acceptance criteria / QA rubric

Use all checks before approving batch output. A style match at a single viewing angle is insufficient.

| Criterion | Weight | Pass requirement |
|---|---:|---|
| Silhouette & recognizability | 25 | Correct asset class/recipe is obvious from size-reduced untextured and standard views. |
| Proportions & construction | 20 | Stable contact, chunky but functional construction, believable connection/placement, correct relative scene scale. |
| Material and color direction | 20 | Clear regions, cooperative palette, appropriate finish, food warmth/contrast without photorealism. |
| Detail hierarchy | 15 | Secondary forms support identity; tertiary elements are sparse and readable. No excessive visual noise. |
| Technical quality | 15 | Within intended budget or justified; valid normals/UVs, pivots, clean intersections, appropriate runtime grouping and collision plan. |
| Originality | 5 | Distinct original design decisions rather than reproducing reference-specific asset combinations. |

Score each category as a fraction of its weight. Suggested approval threshold: **85/100 plus no hard failures**.

Hard failures that require rework regardless of score:

- Object not identifiable by its primary shape.
- Furniture fails avatar fit, placement, or stable visual construction.
- Pastry lacks the characteristic structure defining the recipe.
- Visible mesh holes, severe clipping, flipped normals, UV distortion on major patterns, or a floating object.
- Inconsistent units, ground placement, or missing necessary functional pivots.
- Reference-specific design copied instead of generating an original take.
- Unverified claims of engine-ready export or tested interaction when no such test occurred.

### Gameplay-scale review

Test at multiple presentation scales:

- **Thumbnail:** around 96–128 px framing for category readability; details must not drown the silhouette.
- **Gameplay:** a normal camera showing several assets together, including repeated furniture and multiple pastries.
- **Close presentation:** inspect food held toward the camera and furniture near the avatar for broken shading, faceting, texturing, or missing visible geometry.

Use consistent thumbnail camera and lighting for the collection. At thumbnail size, if a pastry is recognizable only when a label is visible, improve its structure. If a furniture item looks good alone but its frame colors or proportions are inconsistent with siblings, revise it before generating variants.

### Common errors and corrective prompts

| Failure mode | Correction |
|---|---|
| Too blocky / looks like default cubes | Add limited component-specific bevels and shape secondary edges; keep flat faces intact. |
| Too round / inflated furniture | Narrow bevel on structural parts, sharpen planes, leave softness to padding and food. |
| Too realistic and noisy | Remove high-frequency textures, reduce features to major color and form regions. |
| Pastry resembles plastic | Increase roughness, reduce specular intensity if supported, add coherent broad baked gradients and purposeful seam definition. |
| Food looks like a painted disk | Add real profile, recessed or raised structural borders, layer thickness, and characteristic volume. |
| Excessive dark baked seams | Shift from near-black to deep warm hues and soften the transition into base dough. |
| Textiles look stretched | Set repeat scale in physical units, re-unwrap complex edges, verify texture filtering. |
| Multiple identical objects look mechanical | Use slight deterministic food shape/topping variations and limited orientation changes; keep rigid furniture manufactured and consistent. |
| Scene feels visually cluttered | Remove low-priority accents from furniture; preserve strong food focal points. |
| Decorative appliance looks generic | Add one clear functional profile and recognizable usable opening/attachment; remove random detail. |

---

## 11. Recommended initial asset pack

Develop a deliberately small original style-validation set before generating a full catalog.

**Furniture validation group**
- One original chair with matching bench (shared structural language and textile role).
- One small dining table and prep table.
- One service counter and compact pastry display case.
- One compact oven with functional door separation and one mixer with bowl.
- One serving tray, ceramic mug, and simple planter.

**Food validation group**
- One open tart with optional cut state;
- One spiral or braided bun with original topping design;
- Three macaron palettes sharing the shell/filling geometry grammar;
- One cookie and one muffin as extrapolation tests.

Review this set in one bakery scene. If successful, expand through modular furniture motifs, neutral/seasonal palettes, equipment capacity variants, new recipe silhouettes, and flavor-specific decoration.

---

## 12. Final rule for the asset-generation system

Generate objects that look like they belong in **one purposefully art-directed bakery**, not merely objects that happen to be low-poly. Rigid modeled parts should be organized and legible; soft textiles should be controlled and tactile; baked food should have expressive edible structure and richer color. Preserve practical game readability, make an original design choice for every asset family, and only increase detail when it improves identification, interaction, or appeal.

**Evidence and limitations:** This report draws visual observations from the seven supplied screenshots. Numeric proportions, target triangle counts, texture budgets, material values, colors, runtime architecture, and example assets are proposed implementation guidance. They are not measurements or extracted data from the game. No original game meshes were inspected or reproduced, no 3D models were generated, and no Roblox import/performance tests were performed as part of this report.
