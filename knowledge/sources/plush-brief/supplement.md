# Cozy Bakery — Plushies and Furniture Production Brief

**Project:** Original cartoony low-poly Roblox bakery world  
**Purpose:** Extend the existing bakery visual standard and GraphRAG knowledge graph with plush animal design, biped plush animation, static decorative plush design, and coordinated furniture.  
**User decision:** Walking plushies walk upright on two legs, with swinging arms (teddy-bear style), not on four animal legs.  
**Status:** New production direction, not a completed or tested asset collection.

## 1. Reference analysis and art direction

The three supplied screenshots establish two complementary silhouettes. They are inspiration for general toy construction and softness, not permission to reproduce their exact character designs or assets.

- **Reference A:** Seated bear-like stuffed toy. Large rounded head, small bead-like eyes, a distinct muzzle, rounded ears and inner panels, four readable rounded limbs, large feet, soft broad lighting. The outline is visibly low-poly but normals create gentle surface continuity.
- **Reference B:** Rounded cyan sea-animal plush. Head/body are essentially one large inflated mass, tiny eyes, a pale belly marking, simplified flippers and a single unmistakable species landmark. A decorative plush can be identified even with highly reduced limbs.
- **Reference C:** Compact teddy-like character with a broad head, tiny face, softer body and short rounded paws. Contrast regions are economical. Generalized takeaway: use strong head/body proportions, restrained face design, and simple plush geometry; do not copy that character's specific facial arrangement, accessory, or color/marking combination.

### Shared plush visual language

The plush collection should read as **soft, squeezable, sleepy little stuffed animals** within the same original cartoon game world as the approved pastry direction.

| Dimension | Desired result |
|---|---|
| Silhouette | Large readable head or body mass, softly exaggerated species traits, intentional rounded outlines |
| Proportions | Short compact body, oversized soft head (animated family), chubby paws, rounded ears |
| Facial expression | Tiny dark button-like eyes, simple soft muzzle or beak, restrained mouth and expression |
| Color | Warm natural/candy-pastel body palette, 1–3 main color regions with small dark facial accents |
| Surface | Matte fleece/velvet-like appearance through broad lighting and restrained tonal shifts, not individual hairs |
| Geometry | Rounded low-poly forms with clean silhouettes, smooth normals on soft surfaces, no rigid robotic facets or extreme high-frequency geometry |
| Personality | Each species gets 1–3 distinct identifying cues: ear shape, muzzle, tail, markings, or flipper shape |
| Cohesion | Shared material roles, face scale, softness, proportions and thumbnail framing, but each species must be recognizable without color alone |

The current baked-goods direction uses plush rounded forms and warm illustrative shading; reuse that restraint and tactile quality, not the pastry-specific toasted palette. Plushies are cloth, not edible or plastic. Reject glossy vinyl, realistic fur scans, huge anime eyes, sharp predator features, creepy realism, human hands, individual digits, exposed hinges, and excessively busy embroidery. Small seams and stitched markings can be appealing, but are optional and should be limited.

## 2. Category A — Walking plushies

**Suggested internal identifier:** `plush_walk_*`. These are animated anthropomorphic animals, walking upright on two short legs with recognizable swinging arms. Every model has exactly four clearly defined primary limbs (two arms, two legs); decorative ears/tail remain optional appendages.

A walking plushie should look like a stuffed toy brought to life, not a realistic animal converted to a humanoid.

### 2.1 Shape and modular anatomy

Let H be the plush's standing height, excluding unusually tall ears/horns where practical. Use these **proposed first-pass ratios**, not platform requirements or reference measurements:

| Landmark | Starting range |
|---|---|
| Head height | 0.40–0.48 H |
| Head width | 0.48–0.62 H |
| Torso height | 0.30–0.40 H |
| Torso width | 0.62–0.82 × head width |
| Visible leg length | 0.18–0.26 H |
| Arm length | 0.22–0.32 H |
| Foot width | 0.15–0.23 H |
| Eye diameter | Approximately 0.04–0.07 × head width |
| Muzzle patch width | Approximately 0.20–0.35 × head width, species-dependent |

Parts overlap at intended soft joins; the values need not sum exactly. Make the torso an egg-like stuffed volume, taper lightly at shoulders/neck, use shallow taper in the arms, and create compact flattened paw soles. Head may be a sphere-like squashed profile or softened superellipsoid, not a perfect sphere across every species. Limit realistic anatomy: padded mitten-like paws, no visible fingers or claws. Keep enough separation between legs for two readable foot contacts and between arms/body for a visible arm swing.

The rest pose should be neutral upright with both soles planted, arms hanging slightly outward for rigging clearance. No permanent seated posture for the walking family; seated rests can be a separate animation or pose later. Maintain head-to-body connection, and keep species-specific tail short or balanced enough not to dominate the silhouette unless it is the animal's key trait.

### 2.2 Original animal roster to prototype

| Species | Identity-defining geometry | Accent / color direction | Animation personality |
|---|---|---|---|
| Teddy bear | Broad curved head, small circular ears, short soft muzzle, big paws | Cinnamon, warm cream, muted cocoa | Gentle, slightly heavy toddle |
| Rabbit | Long rounded ears, oval head, compact cheeks, cotton tail | Oat cream, dusty rose inner ears | Light bouncy steps, slight ear follow-through |
| Cat | Soft triangular ears, smaller muzzle, curved tail | Cream caramel tabby or soft gray; painted markings | Careful springy walk, tail sway |
| Fox | Broad rounded triangular ears, slightly longer muzzle, fluffy curved tail | Rust, ivory, warm chestnut | Lively compact stride |
| Frog | Wide rounded face with small eye bumps, squat torso, rounded palms/feet | Soft sage, cream or yellow-green belly | Cheerful waddling step |
| Panda | Rounded ear silhouette, plump head and limbs, painted eye patches | Ivory and soft charcoal | Relaxed weighted walk |
| Puppy | Floppy ears, rounded snout, little tail | Biscuit, terracotta highlights | Gentle ear/tail motion |
| Fawn | Rounded large ears, small rounded nose, compact body, optional small spots, no sharp antlers | Fawn tan, ivory, warm taupe | Cautious soft steps |

Do not model them as simply identical bears recolored. Shape-changing species cues must be readable in a grayscale thumbnail. A bear, rabbit and fox make a useful first rig validation group.

### 2.3 Geometry and surface construction

- Begin with independent editable head, ears, torso, arm, leg/paw and accessory volumes or a deliberately connected character mesh. Preserve clean, logical symmetry; create original facial spacing and markings.
- Use rounded low-resolution profiles, tapered capsules and sculpted ellipsoids. For large volumes begin with roughly 12–24 radial sections and only the shape-defining profile rings necessary; adjust where actual silhouette/deformation needs it. Smooth normals cannot hide a jagged silhouette.
- Keep joints softly stuffed: around shoulder/hip/elbow/knee bends where needed, add enough loops for deformation or use rigidly weighted rounded overlapping volumes. Avoid joints with open holes, sharply squared wedges, or detached visible sections.
- Use a modest muzzle contour or material patch; attach facial details close to surface. Eyes may be tiny dark shallow hemispheres with subtle highlight, or atlas/painted dots if that preserves legibility. Avoid huge whites, iris complexity, human lips or photoreal teeth.
- Paint contrast regions (ear lining, tummy patch, markings, optional paw pads) into a compact atlas where practical. Model only large silhouette-affecting shapes or meaningful raised felt patches.
- Cloth shading should be soft and nonmetallic. Suggested roughness initial trial 0.75–0.95 for textile, 0.35–0.60 for very small button eyes if needed; no photoreal fur/hair systems, noisy micro-normal fields or mirror-like gloss. A little diffuse color variation can suggest stuffed fabric, but keep the surface simpler than pastry crust.
- Use a hairless plush stylization; fine fibers in the reference are a visual clue, not a requirement to reproduce costly cloth microscopy. Any felt-like texture must still work at gameplay and thumbnail size.

### 2.4 Standard shared humanoid-like custom rig

For walking plushies, use one custom biped bone schema across animals. This is a suggested **generic in-experience rig**, not the Roblox Marketplace avatar/R15 specification. Reuse animations only after confirming compatible bone names, hierarchy, rest orientation, and proportions; species-dependent motion can be layered or given its own action.

```text
Root (non-deforming; origin)
  Body (pelvis/torso deformation and visual bob)
    Head
      Ear.L  [optional]
      Ear.R  [optional]
    UpperArm.L
      Forearm.L [optional if bend needed]
    UpperArm.R
      Forearm.R [optional]
    Thigh.L
      Shin.L
        Foot.L
    Thigh.R
      Shin.R
        Foot.R
    Tail [optional]
```

A basic rigid plush with simple limb swings may use fewer joints; reserve elbow or accessory joints for meaningful movement. If using the normalized shared rig across animals, keep the schema consistent even if some bones have little motion. Separate non-deforming controls from exported deform bones, preserve the actual hierarchy and source transforms, and test the resulting FBX. Body/head can be rigidly weighted; shoulder/hip/knee areas can use controlled blended weights. Ears/tail may have one extra bone when follow-through visibly enhances personality.

**Roblox general rigging constraints:** Official generic mesh guidance covers root at origin, neutral bone/joint transforms, symmetric influences where practical, at most four bone influences per vertex, and no skin weights assigned to the root bone. It also distinguishes avatar-specific requirements. These are current documented rules to verify against the installed pipeline. Do not rely on R15-only animation packs for a generic custom skeleton. [R1]

Rigging workflow:
1. Lock final neutral mesh proportions and appendage designs.
2. Create the armature at approved scene units. Put pivots inside volumes where soft plush limbs naturally attach.
3. Bind with explicit weights or use automatic weights as a starting point, then inspect and correct. Normalize weights and limit influences to the applicable engine constraints.
4. Test every important extreme pose: inward/outward shoulder swing, thigh movement, knee bend, head tilt, ear/tail motion. Check from front, side and rear.
5. Repair unintended cross-limb weights, collapsing joints, visible gaps, and foot intersections. Surface/eye/muzzle details should follow their associated body part.
6. Preserve editable rig and mesh source plus a clean export-ready rig. Apply required export transformations correctly, and validate imported hierarchy and skinning rather than assuming Blender and Studio agree.

### 2.5 Animation specification — upright teddy-bear walk

Required: `Walk`, a seamless **in-place biped walk**. Recommended companion clip: `Idle`, calm breathing/small body sway. Optional after core validation: `Sit`, `Wave`, `Happy`, `Turn`. Do not require running, jumping, or NPC gameplay logic until requested.

Aim for a charming short-legged toddler-like stuffed-toy toddle instead of a human soldier march or quadruped walk. Use alternating foot contact, fairly short steps and opposing arm swings. The head should remain readable; small side-to-side weight shift and follow-through make softness feel alive. Keep arms relaxed; mitten-like paws swing naturally, never pass through the belly. Slight knee compression on weight acceptance, small toe/foot roll if it works with the chunky paw, and a little upward bob as the other leg passes.

Proposed prototype: 30 frames per second, one loop of approximately 0.9–1.2 s. For a nominal 1-second cycle at 30 fps, use frame 1 through 31 (pose at the last frame matches the first one cycle apart). Ensure the actual exported animation duration/sample handling avoids a hitch at wrap. Frame timings below are a starting point; tune based on rig and strides.

| Phase | Example frame | Pose |
|---|---:|---|
| Left contact | 1 | Left foot ahead and planted, right foot back, right arm forward |
| Left down | 5 | Transfer weight onto left foot; slight torso compression |
| Left passing | 9 | Right foot passes planted left foot; body rises |
| Left up / reach | 13 | Free right leg reaches forward, subtle arm change |
| Right contact | 16 | Mirror initial contact with right foot forward |
| Right down | 20 | Mirror compression |
| Right passing | 24 | Mirror passing |
| Right up / reach | 28 | Left leg reaches forward |
| Repeat | 31 | Same pose as frame 1; seamless wrap |

Use animation curves or equivalent for smoothly varying motion; avoid abrupt pose snaps unless intentional. If the character is moving through the world, separate locomotion from in-place visual animation. Use a root/model motion controller (gameplay code, path following or another user-approved system) and match the playback speed to actual travel distance so planted paws do not skate. A simple target relation is world speed ≈ authored stride length per complete cycle × playback rate ÷ clip duration. Confirm with a ground-contact test, not merely the formula. No unintended root translation in the in-place clip. Start with very subtle vertical bob relative to H (roughly 1–3% H), slight torso sway and a small head delay; adjust per species. Avoid extreme head bounce, distortions or cartoon exaggeration that harms legibility.

For the idle loop, soft small-amplitude Body motion and occasional ear/head response; retain stable ground contact. Use clean blending between idle and walk at actual gameplay speed. Extra species personality should be secondary motion, not a new arbitrary gait for every animal.

### 2.6 Roblox integration and animation validation

Official documentation confirms that rigs for non-Humanoid objects can use an AnimationController containing an Animator; Animation objects reference published animation assets and Animator creates AnimationTracks for playback. A rig alone is not a movement/pathfinding system. For server-replicated non-player rigs, official API guidance describes creating the Animator on the server and starting the animations there. Use a different architecture only if the game's requirements justify it. [R2, R3, R4]

- Preserve stable skeleton and compatible skin data across animation export/import. Use separately named animation exports for individual clips where appropriate; Roblox's custom-character guidance recommends matching character/rig and exporting the animation separately, and cites 30 fps for their workflow. [R5]
- Studio Animation Editor supports custom rigs and clip settings like loop and priority. Set idle/walk behavior appropriately, verify real imported animation tracks, and do not invent animation asset IDs. [R6]
- In Blender, Action frame-range/cyclic settings indicate intended cycle; verify actual keyframes, interpolation and export wrap. [B1]
- Keep collision simple and separate from fine decorative components. Don't attach expensive per-paw physics to every decoration by default. Animated visuals and world movement/root collisions must be validated together.
- Suggested validation: play 3–5 continuous loops; inspect foot plant from side, arms and ears from front/rear; check seam at repeat; inspect texture and skin weights during motion; import into Studio and test playback on the actual rig; confirm no scale/axis flips; test walk and idle blending and real travel speed when gameplay controller exists.
- Clip creation, Studio import, publishing, and runtime validation are separate states. Never mark one complete from a still render alone.

## 3. Category B — Decorative plushies

**Suggested identifier:** `plush_decor_*`. Static collectible-looking display props: no walk, no idle, no rig, no character logic, no NPC behavior. Their purpose is aesthetic decoration only (shelf, counter, bed, décor table). Placement functionality, if any, belongs to the furniture/display system, not bespoke plush AI.

The key is a much simpler, more compressed silhouette: one generous bean, blob, dumpling, egg, pear or cushion mass, with minimally defined paws/flippers/ears attached low or close to the body. No requirement for four limbs. Creature species cues come from head/body outline, one prominent shape feature, two or three color regions and a tiny face. The design should look more squishable than the walking family while retaining the same palette and facial grammar.

Suggested silhouettes (choose original combinations):

| Species | Dominant form | Identifying landmarks |
|---|---|---|
| Narwhal | Bean/teardrop | Slightly blunt tapered horn, tiny flippers, belly panel |
| Seal | Rounded oval | Short foreflippers, tiny tail, muzzle dots or patch |
| Penguin | Egg | Tiny wings, orange beak, pale central belly |
| Axolotl | Rounded broad bean | Simple rounded frill silhouettes, tiny feet |
| Duck | Puffy oval | Rounded beak, small wings, tiny tail |
| Sleeping cat | Curled loaf | Small ears, integrated paws, tail curved against body, closed embroidered eyes |
| Hedgehog | Half-oval | Simplified rounded soft back silhouette, pale face; no sharp spikes |
| Whale | Rounded bean | Broad little tail/flippers, tiny facial dots, subtle contrasting belly |

Design guidelines:
- Prefer one continuous mass or coherent intersecting closed volumes that appear stitched together. Avoid disconnected floating accessories or dozens of independent spheres.
- A static decorative plush has a stable flattened or curved contact underside. Its pivot is centered on contact plane; test fit on a narrow display shelf or cushion.
- Use geometric silhouette cues (e.g., a beak or rounded small flipper) where necessary; paint markings and tiny toe/face details. A sewn panel seam can be a subtle thin texture line, not an embossed dark outline on every contour.
- Tiny dark eyes, muted cream facial panels, gentle color/roughness contrast. Shape and pose are the charm rather than facial overload.
- No animation or armature export. Use minimal object count/material regions, with no collision or a simple approved proxy as appropriate for static decorative placement.
- A seated teddy is also possible as a static item if redesigned for the category, but avoid confusing it with the animated rig family. Separate static meshes and gameplay IDs.

## 4. Technical and scene coherence

The earlier bakery specification already contains platform import and texture rules. Extend that knowledge rather than duplicating it. Current official general geometry requirements and texture recommendations apply to these assets too. Rigged plushes additionally require valid influences and animation import. [R1, R7, R8]

| Asset class | Proposed triangle target (total visible asset) | Suggested starting texture approach |
|---|---:|---|
| Decorative small plush | 200–700 | Flat shared material roles or 256 px shared atlas |
| Decorative hero plush | 500–1,200 | 256–512 px atlas for species details |
| Animated simple plush | 900–1,800 | Shared palette or 256–512 px map |
| Animated complex species | 1,200–2,500 | Extra triangles only if silhouette/skin deformation benefit |
| Ordinary furniture | 350–1,200 | Shared palette; 256–512 px atlas if useful |
| Complex display furniture | 650–1,800 | Functional grouping and separate material where justified |

These are proposed **internal starting targets**, not engine limits or counts measured from references. Track actual evaluated triangles, mesh/material counts, texture memory, bone count, and frame time. Repeated plushes can share underlying mesh/texture assets; avoid uploading needless unique copies, and profile real populated scenes. [R9]

The animated plushie size relative to player avatars depends on whether they are collectibles, helpers, or NPCs. Do not assume gameplay roles beyond the requested visual animation. For first style sheet, use consistent relative size among species: normalized standing plush height and consistent feet plane. Calibrate absolute stud sizes against a real game character and furniture before final export. Decorative plushes should fit a defined display shelf height and depth; test with multiple sizes and actual camera.

## 5. Furniture expansion — companion to both plush families

Goal: original storybook bakery furniture that works alongside food and plush collectibles. The plush softness should be restricted to upholstered areas; rigid wood remains orderly, chunky and softly beveled. Do not turn cabinets or shelves into marshmallow geometry. Avoid modern minimalist thin supports, high-frequency wood grain, photoreal wear, and gratuitous hardware.

**Proposed initial furniture pack:**
- Open cubby plush display shelf: sturdy base, rounded outer silhouette, 2–3 shelves or compartments, usable placement planes.
- Tiered pastry/plush display stand: layered shelf spacing, generous depth and stable support, simple trim.
- Cozy upholstered armchair: chunky chair frame, puffed seat/back and arms, soft textile with broad original pattern.
- Small two-seat loveseat or bench: same structural and textile language, larger continuous cushion plus stable base.
- Low round tea/coffee table: thick top, a few sturdy legs or pedestal, clear functional top.
- Side table/nightstand: compact frame, one readable drawer or shelf and rounded knob.
- Toy basket/bin: tapered thick-walled body, large graphic woven treatment via texture rather than individual strands, genuinely usable open volume if needed.
- Café bookshelf or cabinet: original rounded crown or scalloped accent chosen sparingly, thick shelves/borders, broad two-tone materials.
- Optional display crate, flower stand, floor cushion and storage chest as secondary items.

For each furniture item, provide clear outside shape, visible top/contact surfaces, family-specific motifs, and a stable footprint centered at base pivot. Choose a cohesive original palette: cream, honey wood, dusty rose, muted sage, lavender or soft cocoa. Use broad accent stripes/checks/embroidered patterns at common scale; plain textiles are allowed if compensated by distinctive shape or material contrast. Do not force every furniture item to use a pattern. Avoid copying a reference game's exact chair/case combinations.

Furniture must support gameplay function: shelf slots sized for decorative plushes, clearance for taller horns/ears, no clipping between compartments or against guard rails, and meaningful sit anchors if seating is intended. Oven and cabinet doors or sliding drawers use separate groups/pivots only if functional. Test in a common staged room with current pastry assets and the plush prototypes.

## 6. First production batch and acceptance gates

Do not produce an entire animal roster before proving the style and animation pipeline.

**Phase A — visual baseline:** Create original walking teddy bear, rabbit, and fox in neutral upright pose. Create decorative narwhal, penguin, and sleeping cat. Render front/side/back/top/3-quarter and thumbnail for all. Compare head mass, face scale, material softness, original species cues, and relative height. Approve or refine shared grammar before rigging many variants.

**Phase B — shared rig and animation:** Rig walking teddy prototype; create the Walk and Idle actions; render a cycle/contact sheet and inspect weight paint; perform actual import/playback if supported. Apply the verified shared bone schema to rabbit and fox, test deformation and animation on each; record incompatibilities and retarget only if needed. Static plushes stay unrigged.

**Phase C — furniture:** Create open display shelf, upholstered armchair, small round tea table, and toy basket as a visually cohesive test set. Place both plush types and current pastries together. Verify shelves have enough space, furniture has substantial supports, toy placement anchors are usable, and color contrast suits the environment.

**Phase D — expansion:** Once style approved, add remaining species and furniture in batches, record measured metrics and reject regressions in each batch.

| Quality check | Animated | Decorative |
|---|---|---|
| Species recognizable at small thumbnail without name | Required | Required |
| Matte plush surface, compact soft color hierarchy | Required | Required |
| Four clearly defined arms/legs | Required | Not required |
| Upright biped neutral pose, clean joint clearance | Required | Not applicable |
| Functional bone hierarchy, weight and actual looping test | Required | No rig/animation |
| No foot sliding or obvious clipping during real movement test | Required if movement integration is available | Not applicable |
| Stable origin, valid geometry/UVs and scene fit | Required | Required |
| Actual engine import/performance verified before declaring runtime-ready | Required | Required |

The first render is not the final approval; keep the evidence and revisions. Avoid repeating failed asset types when one style correction is enough.

## 7. Claude production prompt — ready to execute

Read this brief and existing Cozy Bakery GraphRAG style knowledge. Extend the art direction to two original plush animal asset categories and coordinated furniture. Treat the supplied screenshots as general style cues; do not reproduce particular existing characters, meshes, textures or distinctive branded designs.

Category A consists of cute animal plushies with a large soft head, compact stuffed torso, exactly two defined arms and two defined legs, short rounded paws, small button eyes, and original species cues. They MUST be able to walk upright on two legs with opposing swinging arms. Start with an original teddy bear, rabbit, and fox. Use one compatible custom biped rig schema where practical. Create and validate a seamless in-place Walk action and calm Idle action. Preserve soft joints, clean skin weights, and stable foot contact. Separate motion playback from game locomotion. Do not assume Roblox avatar-specific rigs are required for generic non-player plushes. Discover actual Blender/Roblox MCP capabilities, version and export workflow before performing tool actions; record which tests really occurred.

Category B consists of simple static decorative plushies with compressed bean/egg/loaf-like bodies, tiny faces, soft species landmarks and very understated paws or flippers. They serve visual decoration only. Start with an original narwhal, penguin, and sleeping cat. Do not rig, animate, or create NPC behavior for these models. Use stable contact-plane pivots and efficient geometry.

The two categories must feel like one cohesive toy collection with broadly smooth matte fabric, restrained illustrative shading, limited colors, oversized soft forms, and recognizable silhouettes. Avoid photoreal fur, plastic gloss, huge eyes, human fingers, highly detailed seams or microtexture. Preserve the cartoony food collection's aesthetic coherence while maintaining a distinct textile material.

Create a matching original plush display shelf, upholstered armchair, small round tea table, and toy basket. Furniture must stay structurally chunky and functional, with modest bevels on wood and greater softness on upholstery. Use warm cream/honey wood and suitable pastel accents, broad patterns where appropriate, and genuine usable placement surfaces.

Work in phases: first produce all six plush neutral model candidates and a consistent contact sheet for style review. Then rig and animate the walking teddy, validate actual deformation and loop before adapting the rig to rabbit and fox. Keep decorative plushes unrigged. Create the furniture pack, test relative scale and display placement alongside pastries, and benchmark/import when available. Do not generate the entire catalog before establishing these prototypes. Save editable model files, export-ready meshes, source textures, triangle counts measured after evaluation, bounds, pivot, rig/clip structure, and validation reports. If actual tool availability prevents modeling, export or Studio testing, state that accurately and provide a staged implementation rather than claiming success.

Add these persistent style and animation decisions to the existing knowledge graph, connect related geometry, rigging, skinning, animation, PBR, collision, placement, scripting, and performance concepts, and research only unresolved implementation issues. Keep confirmed platform facts, user preferences, proposed heuristics, and tested project results separate.

## 8. Knowledge graph additions and recursive research seeds

Extend the existing `bakery_style` namespace instead of replacing the earlier food/furniture guide. User's gait decision is confirmed. Species palette, dimensions, budgets, gait parameters, and initial roster above remain recommendations until approved/tested.

| Entity | Relation | Target | Type |
|---|---|---|---|
| Plush collection | HAS_FAMILY | Walking plush | User requirement |
| Plush collection | HAS_FAMILY | Decorative plush | User requirement |
| Walking plush | HAS_GAIT | Upright biped walk with arm swing | User-confirmed |
| Walking plush | REQUIRES | Two arms, two legs | User requirement |
| Walking plush | IMPLEMENTED_VIA | Compatible custom biped rig | Proposed |
| Biped rig | REQUIRES | Valid vertex weights and rest transforms | Official technical fact (R1) |
| Walk action | SHOULD_USE | Continuous in-place cycle with matched locomotion | Proposed |
| Non-Humanoid rig | USES | AnimationController + Animator | Official technical fact (R2) |
| Decorative plush | EXCLUDES | Rig and walking animation | User requirement |
| Decorative plush | USES | Bean-like compact silhouette and stable placement plane | Art heuristic |
| Plush appearance | USES | Matte soft material, low-frequency texture, simple face | Reference-derived aesthetic |
| Plush display furniture | PROVIDES | Shelf or surface placement anchors | Proposed |
| Furniture | REQUIRES | Chunky stable structure, soft upholstery where appropriate | Existing art direction |
| Rig validation | TESTS | Posed geometry, foot contact, exported clip wrap, Studio import | Proposed |

Prioritized research:
1. **Shared biped plush topology**: compare rigidly weighted overlapping lobes vs connected skinned mesh; inspect joint gaps, compression, deformation loops and four-influence constraint; create test fixture.
2. **Biped walk cycle**: foot-contact phase, mirrored pose spacing, stride-to-speed mapping, loop endpoint and interpolation; test three loops and real displacement.
3. **Species rig reuse**: stable joint names, hierarchy/rest orientation, proportions, accessory bones, retargeting limits; verify bear/rabbit/fox compatibility.
4. **MCP animation path**: discover actual available Blender pose/action/export tools and Studio animation import/playback tools; do not guess tool names or capabilities.
5. **Static vs animated cost**: repeat display plush assets; measure mesh count, memory, shadow, bone evaluation and collision as relevant.
6. **Plush texture technique**: compare clean solid colors, broad gradients, optional felt microdetail; use game-scale preview, do not sacrifice cartoon style for realism.
7. **Furniture fit**: define actual stud dimensions and shelf slots; test decorative plush horns/ears and animated standing footprint against environment.
8. **Animation integration**: test import orientation, asset ownership/permission, published IDs, tracks, replication, idle/walk blending and separately controlled game locomotion.

## 9. Documentation register

Retrieved 2026-12-21. Verify applicable versions and actual engine/tool behavior during implementation.

- **R1** — Roblox, [General specifications](https://create.roblox.com/docs/art/modeling/specifications). Generic mesh, bones, skinning influences, animation export requirements. Avatar categories have additional requirements.
- **R2** — Roblox, [Use animations](https://create.roblox.com/docs/animation/using). Non-Humanoid rigs with AnimationController and Animator.
- **R3** — Roblox, [Animator class](https://create.roblox.com/docs/reference/engine/classes/Animator). Animation playback and replication.
- **R4** — Roblox, [Animation class](https://create.roblox.com/docs/reference/engine/classes/Animation). Animation asset reference and server/client replication guidance.
- **R5** — Roblox, [Custom characters workflow](https://create.roblox.com/docs/resources/beyond-the-dark/custom-characters). Production case-study guidance on matching rig and animation FBX, 30 fps and importing clips into Studio.
- **R6** — Roblox, [Animation Editor](https://create.roblox.com/docs/animation/editor). Custom rig poses, looping and priority.
- **R7** — Roblox, [Rigging and skinning](https://create.roblox.com/docs/art/modeling/rigging), [Rig a simple mesh](https://create.roblox.com/docs/art/modeling/rig-a-simple-mesh), [Skin a simple mesh](https://create.roblox.com/docs/art/modeling/skin-a-simple-mesh). Generic rig workflow; example instructions may target older Blender versions.
- **R8** — Roblox, [Texture specifications](https://create.roblox.com/docs/art/modeling/texture-specifications). UV and map constraints.
- **R9** — Roblox, [Improve performance](https://create.roblox.com/docs/performance-optimization/improve). Resource reuse and rendering mitigation.
- **B1** — Blender manual, [Actions](https://docs.blender.org/manual/en/5.1/animation/actions.html). Action ranges and cycle intent; consult installed Blender version.
- **P1** — User supplied plush reference screenshots, Library files image(20261221-224415).webp, image(20261221-224529).webp, image(20261221-224554).webp. Visual research only.
- **P2** — User decision in chat: walking plushies upright on two legs with swinging arms.

**Limitations:** No actual plush, furniture mesh or animation was generated or imported in this brief. Reference characteristics are visual observations; proportions, performance budgets, bone schema, gait timings, prototype roster, and furniture list are proposed implementation decisions, not measurements or verified asset results.
