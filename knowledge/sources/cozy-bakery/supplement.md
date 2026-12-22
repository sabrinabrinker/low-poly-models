# Cozy Bakery Cartoon Low-Poly — GraphRAG Knowledge Supplement

**Version:** calibration 2 · 2026-12-21  
**Audience:** Claude's recursive research and asset-production knowledge graph spanning Roblox, Blender, game development, MCP, scripting, and LLM-first workflows.  
**Purpose:** preserve the project's validated cartoon look and turn it into actionable, searchable, sourced nodes, typed relationships, constraints, implementation strategies, validation tasks and research leads. This is a supplement rather than a replacement for the original detailed art guide.

## 0. How to ingest this package

The companion JSONL contains independently addressable source, entity, claim, and research-lead records. This Markdown supplies narrative context and an ingestion-readable research queue. The JSONL is **schema-neutral**: map these record types into your graph's existing schema instead of assuming GraphRAG Zero or a specific database has a particular import API. No direct access to the user's Claude repository, graph database, or MCP servers was granted. No mutation of that graph has been performed.

Represent best practices as typed claims with provenance rather than flattening them into universal truths. Put project preferences in the `bakery_style` namespace; deduplicate domain concepts against your existing Roblox/Blender entities and add relationships. Preserve stable source IDs, URLs, observed dates and source types. A claim's subject/object refer to namespaced entities. Source references identify the evidence supporting the claim, not necessarily every detail as an independently verified fact.

**Suggested record types:**

- **StyleProfile / AssetFamily / ArtConcept / Technique / MaterialRole / Recipe / PlatformConcept / PipelineConcept / FailureMode / QualityConcept / ProjectArtifact.**
- **Claim kind:** official_fact, project_rule, project_evidence, heuristic, diagnostic. The kind matters more than verbal certainty. A high-confidence heuristic is a recommendation, not a measured specification.
- **ResearchLead:** open question, parent concepts, decomposition, source seeds, testable completion artifact, priority and status.
- **Source:** official documentation, practitioner case study, user-reference screenshot, or project iteration evidence.
- **Decision records to add when actually tested:** approval status, decision date, exact asset revisions, conditions, metric results, alternatives, rejection rationale and evidence path.

**Precedence:** Official applicable platform constraints > explicit current user requirement > current accepted user-owned visual target > proven project benchmark > experiment/recommendation > generic style adjectives. One rule may supersede an older one while its provenance remains in the graph. Avoid propagating all historical advice as simultaneous requirements. Do not recursively browse duplicate topics forever: normalize entities, track URL/version, follow unresolved edges when they can improve an artifact, and close leads only with evidence.

Do **not** include screenshot UI or other-game distinctive asset designs as production targets. The reference game informed general art principles. The user's latest original pastry models, shown in the eight-recipe contact sheet, are the primary calibration target for their own game.

## 1. Style calibration: retain the actual iteration history

The project started with broad cottage bakery references, but the first model sheet showed the danger of telling an LLM only "cozy low-poly": it produced thin furniture, almost plain textiles, and underdeveloped food masses. The following renders refined shape, color and texture. This evidence has greater project relevance than broad generic tutorials.

| Evidence | Observation | Learned correction |
|---|---|---|
| P-REF: seven gameplay screenshots | Sturdy orderly furniture, distinct textile patterns, warm dimensional pastry shading, simple appliances, selective detail. | General style inspiration: preserve hierarchy and tactile material distinction, not specific game assets. |
| P-V1: first generated contact sheet | Flat pink tart, simple spherical berries, thin chair frame and thin table legs, plain runner. | Reject generic box/primitive styling; require function-specific silhouettes, chunky proportions, and coherent décor. |
| P-V2: intermediate tart render | Better volume and garnishes; angular crust perimeter and many small speckles. User wanted more cartoon stylization. | Use more deliberately rounded mass and broad painterly gradients; remove realistic microtexture. |
| P-V3: refined tarts | Puffier scallops, more legible fruit shapes, smooth filling and clean mini-preview. | Keep these visual principles; avoid redesigning accepted geometry. |
| P-V4: eight-recipe contact sheet | Fruit tart, blueberry tart, layered strawberry cake, cinnamon roll, macaron, croissant, blueberry muffin and chocolate chip cookie all read as one family. | Treat as canonical **provisional food visual target**. Continue only controlled polish: stronger taper/crease, broad baked patches and garnish contact when useful. |

Important distinction: the user called the intermediate results great and showed further iterations; assistant evaluated the final direction highly. There is no explicit final approval of the entire original game catalog, no verification of triangle counts, no evidence of original source topology, no actual Roblox performance test. Furniture has not undergone the same successful refinement sequence. Keep different approval states: `food_visual_target` = reference direction candidate; `furniture_visual_target` = pending validation; `runtime_verified` = unknown for all current images.

### Core style sentence

Original cozy storybook-bakery low-poly: substantial orderly furniture, soft but controlled organic food silhouettes, warm selectively painted color, broad distinguishing material regions, readable edible layers, and limited appealing detail. Slightly toy-like, never a realistic food scan, not a uniform primitive-only style, not glossy plastic, and not a flat cel-shaded style by default.

### Critical constraints vs flexible decisions

**Mandatory at style level:** identifiable silhouette, real food structure, distinct material regions, stable support/contact, intentional shape softness, broad baked shading on appropriate dough, low-frequency detail, coherent warm/cartoon visual language, original designs, thumbnail readability.

**Conditional:** patterned fabric on suitable furniture, food surface swirls, crumb/fruit detail, stronger seam shading, pale versus darker colors for recipe identity, trim elements, transparency. Avoid demanding gingham on every chair or caramelized orange on a vanilla macaron.

**Flexible:** exact hues, specific furniture motifs, segment counts, texture maps, triangle targets, camera size and dimensions. Choose from the same design grammar and verify.

## 2. Operational style knowledge: model, paint, evaluate

### 2.1 Geometry by material rather than one global setting

- **Rigid furniture:** chunky readable support section; tabletop and seat have thickness; genuine gaps/openings; preserve wood planes; small bevel per component (try 3–10% of its shortest thickness, 1–2 segments when adequate). Use adjusted normals or sharp edges as needed. Model chair backs/legs that read from rear view. Choose original furniture-family motif rather than a generic minimalist form.
- **Soft upholstery:** rounded rectangle with subtle puff, a real edge profile, physically scaled textile pattern. A first trial may use 15–30% of pad thickness for edge rounding, but do not force a radius if shape becomes inflated. Pair texture with form rather than creating geometry for each square.
- **Food:** rounded profiles with local changes in curvature. Preserve thick recognizable crust rims and layered food identity. use smooth normals over curves but add only enough radial/profile segments for smooth-enough silhouettes at actual screen size. Squash selectively to achieve satisfying toy-like proportions.
- **Appliances:** few bold materials, control region, actual cavity if visible/used, low-cost bowl and shelf geometry. Separate hinge and moving component from static mesh and clearances. Functional architecture is more valuable than gratuitous buttons.
- **Accessories:** small closed shells for mug, pot, bowl if interior visible; simple tray and plate; no gratuitous microscopic geometry.

### 2.2 Food recipe blueprints: parameters, not copied models

Treat the following as an untested procedural implementation sketch. Normalize to maximum width D, then scale to your game's measured tray, shelf and character-hand system. Use Blender's authoring axes internally, with an explicit conversion at export. All numbers are starting ranges, not measured dimensions of the contact sheet or another game.

| Recipe | Controlled silhouette | Shape controls | Surface/detail controls |
|---|---|---|---|
| Open tart | Broad low rounded shell, inset filling, puffed edge | Height 0.18–0.30D, 8–14 broad rim lobes as a trial, low-amplitude rim radius modulation, stable base | Honey dough to golden crown; subtle warm underside/recess; colorful filling, limited fruit |
| Macaron | Two pillowy flattened domes, filling band, thin feet | Height 0.40–0.60D; separate profile rings for two shells and filling, subtle relief close to both inner edges | Pastel shell, cream band, restrained darker edge; no extra fake gloss |
| Cinnamon roll | Soft spiral with visible dough volume and progressive coil | Height 0.45–0.65D; centerline and width taper; avoid uniform mechanical spacing and disconnected seams | Warm dough, deep cinnamon tint in folds, restrained broad toast, optional garnish |
| Croissant | Bent crescent with thick center and tapered ends | Height 0.40–0.60D, curved sweep centerline, decreasing radius toward tips, 2–4 strong ridge groupings | Gold raised regions, warm recessed seams, slightly darker exposed baked flank |
| Cake slice | Stable layered wedge with frosting and plump garnish | Wedge thickness per tier; real colored cake/filling layers, short soft icing overhang | Light sponge, cake filling, contrasting frosting; visible cut face |
| Muffin | Tapered fluted wrapper, dome overhang | Total height 0.75–1.05D, wrapper radial ridges at economical resolution, dome and contact | Warm broad dome patches, several embedded blueberries, paper/crumb separation |
| Cookie | Irregular, thick flattened disk | Height 0.12–0.22D, varied radial outline, flat base, subtly curved top | Honey or caramel dough, fewer chunky partially embedded chips, darker baked edge |

Do not multiply deviations until defining characteristics disappear. For long crescent, diameter means overall maximum extent; ratios need a visual profile check. References suggest warm edible proportions rather than measurable production constants.

Example radial generator math for an original tart:
- Build closed outer/inner ring loops with corresponding angles. Set base, outer rising wall, rim crest, inner wall, and cavity floor profile samples. Choose a periodic radius perturbation such as r(theta,z) = r0(z) * (1 + a(z) cos(k theta + phase)). Use a(z) strongest near the crest, weaker at the lower wall to create integrated scallops; keep amplitude well below rim thickness. At least several angular samples per crest wavelength; verify symmetry and seam.
- Fill the cavity with a separate smooth closed-profile volume and position it below the rim crest. Optional decorative fruit sits at chosen surface positions. Cap all exposed solid geometry. Avoid zero-thickness surfaces; test after modifiers/export.
- UVs use a stable angular seam hidden from priority views; if you require unique shading, do not overlap UV islands with different colors.
- The formula is only a mesh construction starting point. The exact r0, k, phase, cross-section shape, material and toppings should make an original asset.

For dough sweeps: choose a smooth path, radius along path, stable local frame, and closed section; control path resolution as well as section resolution. A spiral must maintain enough clearance so softened neighboring volumes don't produce artifacts; visually close coils may touch if that is an intentional closed geometry design. For croissant curvature, shrink the cross-section toward the ends and vary the pastry-layer ridge spacing. Use geometry only for major ridges and profile changes; paint internal shading to support them.

### 2.3 How to get appetizing cartoon shading without photorealism

**Two distinct failures:**
1. Flat/plastic: uniform pastel material and broad unvarying gradient; insufficient edible construction/creases.
2. Too realistic: excessive fine brown dots, photo-derived pores, overly detailed baked normal maps, crisp tiny seeds everywhere.

**Solution: structured surface variation.** Think in recipe-dependent masks:
- Base dough color.
- Broad exposed golden areas (height/curvature/recipe coordinates).
- Selective warm toasted patches, low-frequency irregularity.
- Darker but not black fold/edge/seam color.
- Slightly pale internal crumb on actual cut surfaces.
- Flavor/filling color patches and garnish.

Conceptual procedural mix: start with base dough; combine normalized baked warmth from 2–3 broad masks (height, regional shape coordinates, low-frequency noise), then blend deep warm tone into actual crease masks. This is not a standardized shader or final formula. The art lead should choose masks by render comparison. Do not make every trough black, multiply AO into all albedo, or encode one strong directional key light into every asset. Use gloss as material-specific support, not cartoon plastic.

Optional starting colors (different from reference game pixels): light gold #F4CD85, dough #D9A05F, toasted amber #AA642F, deep warm recess #744225, vanilla #F6E1AF, berry #A84D79. Derive families from these roles, not mandatory palette values. For purple macarons or pink frosting use hue-specific light/base/darker variants, not toasted gold indiscriminately. Keep texture paint modest enough to survive actual exposure and in-game lighting.

Material roughness starting hypotheses (conventional metal–roughness pipeline; *not* extracted from the game):
- Dough 0.62–0.85; fruit 0.45–0.70; filling/glaze 0.35–0.60; cookie crumb/frosting 0.55–0.85 according to recipe; painted wood 0.68–0.88; fabric 0.78–0.95.
- Food, textile, wood and ceramic are dielectric (metalness 0 unless deliberately non-food metallic decorative object). Use appropriate material contrast, not one shared roughness for the whole set.
- Rely on the scene's actual runtime lighting; bake portable base colors rather than depending on a procedural Blender shader network. If disabled specular/low quality changes appearance, test and adapt; don't assume Blender preview is canonical.

### 2.4 Geometry and texture trade-offs

Geometric relief must change silhouette, convey material boundary, support physical function or improve close-up recognition. If the detail does none of those things, try texture paint or omit it. Examples: scalloped crust is geometry; tiny crumb pores are low-frequency paint or omitted; macaron rough foot may be a small profile ring plus paint; chocolate chips and major fruit are geometry; tiny strawberry seeds can be atlas dots. Wood grain should not distract from food. Bright checks and broad textiles are readable; detailed woven normal maps often are not.

First-pass internal budgets, *not Roblox hard limits*:
| Asset | Proposed target triangles (total visible asset) | Notes |
|---|---:|---|
| Cookie | 180–650 | Include garnish |
| Macaron | 350–1,000 | Cap and filling profiles |
| Tart | 500–1,300 | Shell, filling, all fruit |
| Cinnamon roll/croissant | 700–1,800 | Enough path/profile segments for silhouette |
| Muffin/cake | 400–1,200 | Topping and real layer boundaries |
| Chair/bench/table | 350–1,200 | Wide solid planes, local bevels |
| Display/appliance | 650–1,800 | Functional group count may justify exceptions |

A user-approved render is not an actual measured poly budget. Count evaluated triangles after modifiers and target export triangulation; mesh maximum in the official docs applies per mesh, project targets above apply to aggregate asset. Do not increase a successful lower-count mesh to reach a minimum. Test scene performance, not just per-object counts.

### 2.5 Furniture calibration still needed

Prototype an original matching chair/table/bench set, one framed display, and one oven or mixer. Define a canonical standing reference avatar height H. Initial chair seat height 0.28–0.39H, width 0.35–0.48H, depth 0.32–0.43H, back overall height 0.62–0.82H. For legs begin around 8–14% seat width and adjust to avoid looking flimsy; thicker frame and puffy cushion should be visually distinct. Dining tabletop approximately 0.48–0.60H; verify seated knees, elbows, and actual gameplay animations. Use measured project scale to replace these estimates.

Style gates: stable silhouette without cushion texture; consistent structural proportions and textile periods; deliberate backrest motif; no floating rails; sufficient top thickness; actual tabletop placement plane; visible but not overbuilt supports. Compare with gameplay avatar rather than evaluating the furniture only on a product sheet. Do not treat the food pack as specific instruction for every furniture palette.

## 3. Source-backed platform and tool facts — preserve scope and dates

The graph claim table below carries the detailed source references. Key practical implications:

- Roblox's general mesh guidance specifies closed solid geometry (rather than zero-thickness planes), no n-gons where avoidable and a 20,000-triangle individual mesh maximum. Avatar/accessory limits must be verified separately. The much lower internal targets here are proposals, not Roblox's limit.
- Use a single 0–1 UV set per component and maps no larger than 1024×1024 under the documented texture pipeline. Overlapping UVs are permitted, but avoid overlaps when distinct hand-painted shading is required. If the earlier guide recommended a tileable pattern or thin panel, export the repeat within the compliant UV/image workflow and make a genuinely thin closed solid.
- Standard color/normal/roughness/metalness maps and documented emissive support are available through SurfaceAppearance. Roblox uses OpenGL tangent-space normals. Blender procedural nodes should be converted/baked to supported image maps and tested in Studio; do not promise automatic shader parity. Consult the actual class properties before transfer; do not assume a dedicated AO map slot. For selective recolors, investigate documented tint masks.
- Use official importer and export guidance (FBX is documented); set correct axes and units, retain separate parts for articulation or material as needed, and validate the preview. Do not merge all pieces by default. Define project unit system and test with a known measurement.
- Duplicating the same underlying mesh asset IDs can enable efficient reuse. Avoid unnecessary unique uploads, excessive precise fidelity, shadow casters and layered transparency; profile actual scene/device and quality levels. Triangle count is only one cost.
- Blender smoothing does not change geometry or silhouette. Bevel width/segments and curve geometry resolution are controllable. Use the installed version's manual/API; don't hard-code old Auto Smooth implementations across Blender releases.
- Blender baking and evaluated dependency-graph meshes support portable texture and metric workflows. Use evaluated geometry for tri counts, then release temporary resources. Record actual outputs rather than promising capabilities.

These technical statements are grounded in the official source list below; the aesthetic advice is project-derived and supplemented by practitioner case studies. Hand-painted 3D art articles show both direct low-poly painting and baked-map-assisted painting as useful workflows; neither is the only valid implementation. The food illustration case is an artistic exploration, not proof of mobile/Roblox readiness.

## 4. LLM-first modeling and MCP production contract

### 4.1 Capability-first, staged tool loop

Do not invent MCP tools or assume Blender's Python interfaces are exposed. Use the current negotiated MCP and connected tool inventory; inspect schemas, permission scope, whether commands change the scene, and server/version information. Read-only inspect existing scene and paths first. Use a reversible asset workspace and versioned source. If a connected tool can't bake, render, export, or publish, say so and provide a validated local workflow instead of claiming success.

1. **Retrieve:** Query style node, asset family, current reference artifact, relevant recipe/functional technique, official constraints, known rejected outputs.
2. **Plan:** Write structured original asset brief (bounds, geometry recipe, identity cues, coordinates, pivot, target count, materials, seed, variants, collision/interaction). Establish desired difference from earlier model.
3. **Block out:** Large shape and stable ground plane first. Render untextured silhouette front/side/top/3/4. Diagnose shape before detail.
4. **Refine:** Material-dependent bevels or swept/radial profiles; add identified recipe/functional landmarks. Render close enough to inspect edges.
5. **Surface:** Establish material regions, painterly color masks, compliant UV/atlas, bake only what matters. Save source/procedural settings separately.
6. **Measure:** Evaluated triangles, positions, bounds, volume/face issues per solid, UV count/bounds, material grouping. Recompute after modifications and on export where possible. Logical texture resolution and map count.
7. **Import:** Use verified tools to open Studio importer or an authorized workflow. Validate import diagnostics, units, axes, pivot, textures/appearance, collision and grouping. If no import performed, status = not_tested.
8. **Benchmark:** Representative shelf/tray, avatar seating, appliance open/closed, inventory thumbnail and multiple graphics levels; retain measured results and screenshots.
9. **Record:** Current version, evidence, actual source/import assets and IDs, approved/rejected/pending observations. Change one dominant variable per refinement; don't wholesale regenerate strong results.

A sample evaluated-triangle check concept for Blender Python (version verify; not run in this report): obtain depsgraph, use object.evaluated_get(depsgraph), obtain evaluated mesh with to_mesh(), calc_loop_triangles(), count loop_triangles, clear via to_mesh_clear() in finally. Repeat across visible export members and ensure not double-counting instancing. A triangle count from the raw mesh ignores modifiers; an evaluated count may still differ from importer processing. Record both.

### 4.2 Art manifest and gameplay bridge

Maintain one asset manifest per stable recipe/furniture ID. Store source and export paths, content identifiers only once obtained, seed, version, intended palette roles, measured bounds, pivot, required attachments, placement surface/slot transform, visual parent and child parts, collision policy, state/variant mapping, import settings, QC evidence paths and verification status. No published asset ID can be guessed.

Example conceptual manifest fields (not an existing importer schema):

```yaml
asset_id: bakery_food_cinnamon_roll
style_profile: bakery_style:style
source_reference: P-V4
asset_state: candidate
generation:
  recipe: spiral_bun
  seed: 173
  geometry_strategy: variable_radius_sweep
  change_intent: broaden_puffed_fold_and_reduce_plastic_uniformity
  original_design: true
  triangle_target: [700, 1800]
  actual_triangles: null
appearance:
  roles: [dough_base, toast_highlight, warm_fold, cinnamon_seam]
  uv_set_target: 1
  map_resolution_target: 512
runtime:
  coordinate_convention: project_verified_axis_and_unit_contract
  pivot_role: bottom_center
  attachments: [tray_contact]
  collision_policy: gameplay_dependent_simple_proxy
  asset_ids: null
validation:
  screenshots: []
  source_checked: false
  studio_imported: false
  appearance_verified_in_studio: false
  runtime_benchmark: null
  user_acceptance: pending
```

Place food by local tray or shelf slot transforms, not hand-authored world positions. Author stable asset origins and use actual verified pivot placement APIs, e.g. GetPivot/PivotTo where appropriate. Validate rotations and do not attach collision to decorative berries. A held tray should be an independent asset that references slots, not baked into every food mesh. Dynamic cooking/quality/rarity effects can be independent of the ordinary model. Avoid creating unique mesh uploads for equivalent repeated items.

### 4.3 Quality gates and diagnostics

**Hard technical gate:** platform constraints met, no gross artifact/invalid geometry, meaningful scale, stable pivots, closed volumes, compliant UVs, material maps verified where import is claimed. Additional requirements apply to specific asset classes.

**Visual gate:** primary recipe visible at thumbnail without name; no generic sphere/bowl substitute; cartoon material distinction, readable silhouette, appropriate saturation, visual continuity with P-V4. Furniture must pass original family coherence and avatar/function test. Review against current original asset reference sheet rather than cloning the inspiration game.

**Performance gate:** benchmark actual target device, realistic shelf and display density, many repeated instances, transparency, shadows, avatars and gameplay systems. Capture memory, frame time distribution, draw call/geometry stats if available, and compare against baseline. 12/48/120 food instances are suggested sweep points for testing, not suitable device limits. Use Studio and real-device tests before approving production budget.

**Common diagnoses:**
- Too thin or minimalist → adjust structural widths/height ratios, distinctive shape motif, meaningful upholstered pattern.
- Too polygonal at silhouette → selectively increase radial/profile samples or adjust silhouette curve; smoothing alone cannot fix outline.
- Too realistic → remove micro-speckling and fine pore textures, preserve large hue/temperature gradients and edible layers.
- Too plastic → tweak roughness and scene lighting then add broad baked variation; no arbitrary grain or black shadow outlines.
- Food resembles generic object → strengthen physical recipe geometry before painting.
- Garnishes float/are too uniform → surface-constrained embedding, seed-controlled changes in sizes/positions, keep fruit recognizable.
- Shape appears good only in one render → use all orthographic views and actual gameplay camera; check illumination parity.
- Source render/import mismatch → verify axes, units, texture connection, alpha, normals, material groups, and exported mesh.
- Scene slows with little triangle load → investigate unique assets/materials, repeated model grouping, transparency, shadow and physics costs; profile.

**Do not** automatically apply every lead to every asset. Close a lead when its proposed evidence artifact resolves uncertainty; reopen only when versions, user preference, target hardware, or pipeline changes.

## 5. Atomic graph claims and source provenance

Each row below is an independently ingestible thesis. `heuristic` and `diagnostic` are recommendations; `official_fact` is scoped to its linked current/versioned documentation. None of these records asserts benchmark or imported model results that were not performed.

| Claim | Relation | Kind | Statement | Source IDs | Scope |
|---|---|---|---|---|---|
| C001 | style → HAS_FAMILY → food | project_rule | Baked goods use soft organic forms, clearly separated edible layers, and selectively richer color than the furniture. | P-REF, P-V4 | project |
| C002 | style → HAS_FAMILY → furniture | project_rule | Furniture uses substantial rigid supports and orderly construction, softened edges, and distinctive cozy accents. The latest approved visual direction for food does not establish final approval of furniture. | P-REF, P-V1 | project |
| C003 | furniture → INCLUDES → appliance | project_rule | Equipment maintains the chunky construction grammar but requires specific functional landmarks such as cavity, door, bowl, controls, and usable work surfaces. | P-REF, P-GUIDE | project |
| C004 | style → PRIORITIZES → silhouette | project_rule | A recognizable untextured silhouette precedes surface decoration; low-poly is not equivalent to visually low-detail. | P-V1, P-V4, A-STYLE | project |
| C005 | silhouette → USES → chunk | project_rule | Amplify a few identifying proportions: thickness of structural supports, cushion puff, crust rim, filling band, pastry lobes and garnish size. Avoid enlarging every dimension equally. | P-REF, P-V3, P-V4 | project |
| C006 | style → USES → hierarchy | project_rule | Reserve the most detail for identity and function: overall form first; major structural or recipe divisions second; sparse garnish or accents third. | P-REF, P-GUIDE, A-FLOWER | project |
| C007 | round → REQUIRES → smooth | project_rule | Rigid structural parts retain broad planar faces; food and cushions warrant broad smooth curves; sharpen only genuine material and construction changes. | P-REF, P-V4, B-SHADE | project |
| C008 | furniture → USES → wood | project_rule | Large matte warm wood or painted-wood color areas; surface grain is optional and restrained. Avoid realistic scratches and thin modern legs. | P-REF, P-V1 | project |
| C009 | furniture → USES → fabric | project_rule | Patterned cushions or a cloth runner are high-value cottage cues for a suitable furniture family; textile can remain plain where the furniture has another compelling motif. | P-REF, P-V1 | project |
| C010 | fabric → USES → checks | heuristic | Use a shared physical pattern period across compatible cushions and benches; create checks or stripes through texture, not one mesh per colored cell. | P-REF, P-GUIDE | project |
| C011 | food → USES → toast | project_rule | Vary dough from light gold on raised surfaces to amber and deeper warm recesses. Use broad patches rather than high-frequency realistic dots. | P-REF, P-V2, P-V3, P-V4 | project |
| C012 | toast → REALIZED_BY → texture | heuristic | Use large painted value/color transitions linked to geometry, sometimes procedural masks baked to image; keep directional lighting and specular highlights largely under runtime control. | P-V4, A-BAKED, A-FLOWER, B-BAKE | project |
| C013 | plastic → MITIGATED_BY → toast | diagnostic | Uniform golden surfaces and smooth specular highlights can resemble molded plastic. First add restrained toasted gradients, selective seam value and material differentiation rather than global noise. | P-V4 | project |
| C014 | realism → MITIGATED_BY → texture | diagnostic | Earlier tart crusts had excessive fine speckles; the more successful iteration used broad shape and tonal cues. Reduce microtexture while preserving broad gradients. | P-V2, P-V3 | project |
| C015 | generic → MITIGATED_BY → chunk | diagnostic | The first chair, table and tart were too thin, plain or primitive. Strengthen structure and recipe-specific landmarks before adding details. | P-V1, P-REF | project |
| C016 | food → USES → crust | project_rule | Dough is a nonmetallic, relatively matte, tactile surface; substantial crust has a visible profile and meaningful top edge. | P-V3, P-V4 | project |
| C017 | food → USES → fill | project_rule | Filling is clearly differentiated from dough in color and profile; slightly softer highlights or curved surface detail may distinguish it, without mirror-like gloss. | P-V2, P-V3, P-V4 | project |
| C018 | food → USES → fruit | project_rule | Make fruit plump, edible and identifiable. Blueberries should suggest the calyx instead of a deep bowl; strawberry slices need thickness, vivid skin and pale interior. | P-V2, P-V3, P-V4 | project |
| C019 | fruit → USES → placement | heuristic | Constrain toppings to the food surface and partially embed them. Seed slight changes in size, pose and position; preserve pattern intent, no floating or intersection artifacts. | P-V4, P-GUIDE | project |
| C020 | tart → USES → profile | heuristic | Construct a closed shallow radial shell with a stable base, inset filling, continuous scalloped or rolled rim, and real rim volume. Avoid disconnected rim spheres. | P-V3, P-V4 | project |
| C021 | tart → USES → cut | heuristic | If a sliced gameplay state is required, generate actual cross-section thickness, cap the cut and keep footprint/pivot consistent with whole state; do not simply hide a wedge. | P-REF, P-GUIDE | project |
| C022 | macaron → USES → profile | project_rule | Two softly rounded shell caps, a thick centered cream band, and a thin irregular foot region give the recipe identity. Keep relief localized and shells broadly smooth. | P-V4 | project |
| C023 | bun → USES → sweep | heuristic | Use a variable-radius dough spiral or original shaped fold with puffy visible cross-sections and warm cinnamon separation. Avoid a mechanical, uniform concentric coil. | P-V4, P-REF, B-CURVE | project |
| C024 | croissant → USES → sweep | heuristic | Use a bent tapered centerline with larger middle segments and narrowing tips; retain a crescent and two to four strong layered ridges. Avoid straight cone-stack silhouettes. | P-V4 | project |
| C025 | muffin → USES → profile | project_rule | Distinct tapered fluted wrapper or base plus an overhanging soft dome; distribute fruit accents on the dome and embed them rather than arranging as dots on a flat disk. | P-V4 | project |
| C026 | cake → USES → hierarchy | project_rule | Wedge with actual sponge/filling strata, thick but smooth frosting cap, readable cut face, and a few oversized edible garnishes; avoid copying a reference-specific garnish arrangement. | P-V4 | project |
| C027 | cookie → USES → placement | project_rule | Flattened rounded irregular dough disk with recognizable chocolate pieces embedded in the top surface; subtly vary edge shape and chip size. | P-V4 | project |
| C028 | food → HAS_RECIPE → tart | project_rule | The current style set includes two open tart flavors. | P-V4 | project |
| C029 | food → HAS_RECIPE → macaron | project_rule | The current style set includes a purple macaron with a pale filling. | P-V4 | project |
| C030 | food → HAS_RECIPE → bun | project_rule | The current style set includes a spiral cinnamon roll. | P-V4 | project |
| C031 | food → HAS_RECIPE → croissant | project_rule | The current style set includes a curved tapered croissant. | P-V4 | project |
| C032 | food → HAS_RECIPE → cake | project_rule | The current style set includes a strawberry cake wedge. | P-V4 | project |
| C033 | food → HAS_RECIPE → muffin | project_rule | The current style set includes a blueberry muffin. | P-V4 | project |
| C034 | food → HAS_RECIPE → cookie | project_rule | The current style set includes a chocolate chip cookie. | P-V4 | project |
| C035 | stylepack → CALIBRATES → style | project_evidence | Use the latest eight-recipe render sheet as the food look anchor; earlier unsuccessful sheets are counterexamples, not templates. No mesh data or import test was provided. | P-V1, P-V2, P-V3, P-V4 | visual_only |
| C036 | food → USES → reward | project_rule | Normal-quality goods should not glow by default. Separate reward presentation effects from the reusable recipe asset. | P-REF, P-GUIDE | project |
| C037 | mesh → REQUIRES → qc | official_fact | The published general Roblox geometry specification caps an individual mesh at 20,000 triangles, calls for closed geometry with volume, and advises quad topology where possible rather than n-gons. Avatar asset categories have separate requirements. | R-MESH | general_3d_assets |
| C038 | uv → REQUIRED_BY → pbr | official_fact | Roblox texture guidance specifies one UV set per component, UV coordinates within 0–1, a 1024×1024 texture-map ceiling, and permits overlapping UVs. | R-TEX | documented_texture_pipeline |
| C039 | pbr → USES → texture | official_fact | SurfaceAppearance provides color, normal, roughness and metalness mapping; the documented texture formats also cover emissive masks. Tangent-space normal maps use OpenGL orientation. | R-TEX, R-PBR, R-PBR-API | documented_texture_pipeline |
| C040 | uv → SUPPORTS → checks | heuristic | Keep Roblox export UVs in the documented 0–1 range; repeat a textile pattern as an image inside the atlas or a baked texture, not an assumption that arbitrary out-of-range coordinates will import correctly. | R-TEX, P-GUIDE | project |
| C041 | bake → REQUIRES → uv | official_fact | Blender Cycles can bake procedural or lighting information to images; baking needs a UV map and an active image target or supported color attribute target. | B-BAKE | Blender_version_review |
| C042 | bake → REALIZES → texture | heuristic | For food, create reusable masks from height, radial position, fold or seam relationships, and low-frequency noise, then bake chosen base color to UV images. Optional AO is a subtle painting guide, not a required separate Roblox AO input. | B-BAKE, A-BAKED, R-PBR-API | project |
| C043 | round → SUPPORTED_BY → smooth | official_fact | Blender bevel controls edge width and segment count; smoothing alters surface-normal interpolation but not the actual silhouette. Use enough profile segments where the silhouette truly changes. | B-BEVEL, B-SHADE | Blender_version_review |
| C044 | sweep → SUPPORTED_BY → profile | official_fact | Blender curves can receive a bevel cross-section with adjustable depth/resolution and sealed ends; verify converted/exported mesh topology. | B-CURVE | Blender_5_0 |
| C045 | uv → REQUIRES → qc | official_fact | Blender UV packing can arrange islands with an explicit separation margin; preserve sufficient texture padding for sampling and inspect seams. | B-UV | Blender_3_3_docs_validate_version |
| C046 | import → PRODUCES → mesh | official_fact | The Blender-to-Studio workflow supports mesh import; Roblox documents FBX export and importer controls for up/forward axis, unit interpretation and optional mesh merging. | R-IMPORT, R-EXPORT, R-PART | documented_3d_pipeline |
| C047 | import → REQUIRES → pbr | heuristic | Do not assume arbitrary Blender shader-node networks export. Bake portable images, inspect supported texture connections, and verify the material in Studio after import. | R-ASSIGN, B-BAKE | project |
| C048 | pivot → SUPPORTS → placement | official_fact | Roblox exposes GetPivot and PivotTo for runtime pivot-based placement on applicable instances; author a meaningful local origin and verify imported coordinates. | R-PIVOT | Roblox_API |
| C049 | collision → SUPPORTS → performance | heuristic | Choose simple collision fidelity or proxies for repeated food, seating, and counters; test actual avatar/access and shelf interactions. Keep decorative fruit and cloth nonblocking where permitted by gameplay. | R-COLL, P-GUIDE | project |
| C050 | variant → SUPPORTS → performance | official_fact | Roblox recommends reusing identical underlying mesh IDs rather than importing duplicates to enable rendering reuse. Actual batching must be measured in the scene. | R-OPT, R-PERF | Roblox_runtime |
| C051 | pbr → SUPPORTS → variant | official_fact | SurfaceAppearance supports color tinting, and documented AlphaMode options include TintMask. A compatible tint scheme may avoid unique recolor textures. | R-PBR, R-ALPHA | Roblox_runtime |
| C052 | performance → MEASURED_BY → benchmark | official_fact | Choose a baseline device and test visual quality, memory and performance in real representative scenes. MicroProfiler provides frame-task timings. | R-PERF, R-PROFILE | Roblox_runtime |
| C053 | performance → CONSTRAINS → mesh | official_fact | Roblox performance documentation recommends avoiding unnecessary unique meshes, excessive precise render fidelity, numerous shadows and overlapping transparency. | R-OPT, R-PERF | Roblox_runtime |
| C054 | qc → INSPECTS → mesh | heuristic | Compare modifier-aware triangle counts, bounds, material slots, UV sets, topology, and contact planes. Check both the authored file and actual imported result. | B-EVAL, B-BMESH, R-MESH, R-IMPORT | project |
| C055 | qc → USES → render | project_rule | Review a neutral three-quarter view, front/side/top, untextured silhouette, small thumbnail, material views and in-engine gameplay lighting. Use fixed camera/exposure between versions. | P-V1, P-V3, P-V4, P-GUIDE | project |
| C056 | render → TESTS → silhouette | project_rule | The small previews in the final contact sheet retain recipe identity; use this as visual evidence, not a guarantee that all Roblox inventory views will match. | P-V4 | visual_only |
| C057 | evidence → SUPPORTS → priority | project_rule | Official platform restrictions override art heuristics; later user style feedback overrides earlier suggestions; untested numeric targets are experiments, not engine facts. | P-GUIDE, P-V2, P-V3, P-V4 | project |
| C058 | llm → USES → mcp | heuristic | Discover connected tools, argument schemas, filesystem and approval scope, and negotiate actual capabilities before choosing a Blender or Roblox execution path. Do not invent a server-specific operation. | MCP-TOOLS | tool_deployment_specific |
| C059 | llm → REQUIRES → qc | project_rule | An LLM should generate procedural assets in reversible stages, render evidence, measure the result, and make one controlled change per refinement rather than regenerating all accepted assets. | P-V1, P-V3, P-V4 | project |
| C060 | style → CONSTRAINS → llm | project_rule | Keep the current food style target while independently designing new geometry, textures, motifs and assets rather than reproducing another game's specific asset. | P-REF, P-V4 | project |
| C061 | profile → SUPPORTS → round | heuristic | For a regular low-poly circular profile choose enough radial samples to keep the outer contour softly segmented. Smooth normals cannot erase silhouette corners. | B-SHADE, P-V2, P-V3 | project |
| C062 | variant → PRESERVES → stylepack | project_rule | Reuse a recipe's shape grammar across flavors, modifying meaningful garnish/material cues instead of producing unrelated food forms. | P-V4 | project |

## 6. Entity index

Use stable canonical IDs with aliases; merge against existing domain nodes as appropriate.

| Node | Type | Name | Aliases |
|---|---|---|---|
| bakery_style:style | StyleProfile | Cozy bakery cartoon low-poly | cozy stylized, storybook bakery, tactile toy-like, cartoony low-poly |
| bakery_style:food | AssetFamily | Baked goods | pastry, bakery food |
| bakery_style:furniture | AssetFamily | Cottage bakery furniture | bakery props, café furniture |
| bakery_style:appliance | AssetFamily | Bakery equipment | oven, mixer, display case |
| bakery_style:silhouette | ArtConcept | Silhouette readability | shape language, thumbnail readability |
| bakery_style:chunk | ArtConcept | Selective chunky exaggeration | toy proportions, puffy |
| bakery_style:hierarchy | ArtConcept | Primary-secondary-tertiary detail hierarchy | visual hierarchy |
| bakery_style:round | Technique | Material-dependent edge softness | bevel, rounded profile |
| bakery_style:smooth | Technique | Controlled normals and smoothing | shade smooth, sharp edges, weighted normal |
| bakery_style:crust | MaterialRole | Golden baked crust | toasted dough, pastry shell |
| bakery_style:fill | MaterialRole | Differentiated filling | custard, jam, cream |
| bakery_style:fruit | MaterialRole | Stylized fruit garnish | berries, strawberries |
| bakery_style:toast | Technique | Broad baked coloration | painted gradient, caramelization, warm recess shading |
| bakery_style:texture | Technique | Low-frequency painterly surface variation | hand-painted textures, stylized albedo |
| bakery_style:uv | Technique | UV layout and atlas | UV mapping, texel density, island padding |
| bakery_style:bake | Technique | Texture baking | Cycles render baking, procedural-to-image |
| bakery_style:fabric | MaterialRole | Patterned textile | gingham, stripes, cushion, runner |
| bakery_style:wood | MaterialRole | Matte warm wooden structure | painted wood |
| bakery_style:tart | Recipe | Open tart / pie | fruit tart, blueberry tart |
| bakery_style:macaron | Recipe | Macaron | shells, ruffled feet |
| bakery_style:bun | Recipe | Cinnamon roll | spiral bun |
| bakery_style:croissant | Recipe | Croissant | crescent pastry |
| bakery_style:cake | Recipe | Layer cake slice | strawberry cake |
| bakery_style:muffin | Recipe | Muffin | blueberry muffin |
| bakery_style:cookie | Recipe | Chocolate chip cookie | cookie |
| bakery_style:profile | Technique | Radial profile mesh | lathe, ring mesh, radial scallop |
| bakery_style:sweep | Technique | Variable-radius curve sweep | curve bevel, spiral, taper |
| bakery_style:placement | Technique | Surface-constrained garnish placement | seeded scatter, contact |
| bakery_style:variant | PipelineConcept | Shared meshes and palette variants | recipe family, recolor, reuse |
| bakery_style:pbr | PlatformConcept | Roblox SurfaceAppearance | PBR, ColorMap, RoughnessMap, NormalMap, MetalnessMap |
| bakery_style:mesh | PlatformConcept | Roblox MeshPart | mesh specifications |
| bakery_style:import | PipelineConcept | Blender-to-Roblox import | FBX, 3D Importer |
| bakery_style:pivot | Technique | Placement and articulation pivots | PivotTo, GetPivot, anchors |
| bakery_style:collision | Technique | Simplified collision | CollisionFidelity, proxy |
| bakery_style:performance | QualityConcept | Runtime performance | draw calls, memory, frame time |
| bakery_style:evidence | QualityConcept | Reference and iteration evidence | visual target, asset approval |
| bakery_style:plastic | FailureMode | Molded-plastic appearance | uniform specular, synthetic food |
| bakery_style:generic | FailureMode | Generic minimalist low-poly | thin furniture, primitive masses |
| bakery_style:realism | FailureMode | Photorealistic microtexture | speckling, pores, noise |
| bakery_style:qc | PipelineConcept | Multi-view asset validation | visual QC, geometry QC |
| bakery_style:llm | PipelineConcept | LLM-first asset production | Blender MCP, Roblox MCP, tool-assisted modeling |
| bakery_style:mcp | PipelineConcept | Runtime tool capability discovery | MCP tools/list, tool contracts |
| bakery_style:benchmark | QualityConcept | Representative scene benchmark | baseline mobile, inventory thumbnail |
| bakery_style:stylepack | ProjectArtifact | Current eight-recipe visual target | approved direction, latest contact sheet |
| bakery_style:priority | PipelineConcept | Style constraint precedence | project preferences, official limits |
| bakery_style:cut | Technique | Cut-state geometry | pie wedge, cut face |
| bakery_style:reward | PipelineConcept | Separate quality-state effects | rarity VFX, glow |
| bakery_style:checks | Technique | Procedural patterned textiles | physical repeat scale, UV tile |
| bakery_style:render | Technique | Neutral review lighting | orthographic contact sheet, render parity |

## 7. Recursive research queue

For each open lead, decompose into branches, retrieve reliable primary references, verify tooling against installed versions, implement a bounded experiment where relevant, then write the new claims and evidence with linked source IDs. Treat artistic sources as methods, not universal mandates. Prioritize high leads that de-risk model generation, approval, or import.
### L01 · How can a radial section generate stable pastry shells and scallops?

- Priority: **high**; status: open.
- Branches: Parametric radial rings; periodic radius perturbation; profile construction; cap triangulation; nonmanifold check.
- Completion artifact: One deterministic shell generator with three silhouette variants and checked triangle counts.
- Links: bakery_style:profile, bakery_style:tart, bakery_style:crust.
- Source seeds: P-V4, B-BMESH, R-MESH.

### L02 · How can a cinnamon roll be swept as coherent puffy dough?

- Priority: **high**; status: open.
- Branches: Archimedean vs logarithmic spiral; taper; cross-section frame; end cap; self-clearance; cinnamon seam mask.
- Completion artifact: Three spiral shapes plus evaluated mesh and contact sheet; compare seam width.
- Links: bakery_style:bun, bakery_style:sweep, bakery_style:toast.
- Source seeds: B-CURVE, P-V4.

### L03 · How can a crescent croissant be made distinctive without looking like stacked cones?

- Priority: **high**; status: open.
- Branches: Variable radius sweep; curved spine; asymmetric taper; layered ridge masks; silhouette test.
- Completion artifact: One crescent mesh with visible taper and three controlled shading variants.
- Links: bakery_style:croissant, bakery_style:sweep, bakery_style:silhouette.
- Source seeds: B-CURVE, P-V4.

### L04 · How can a macaron retain tiny foot detail with low cost?

- Priority: **medium**; status: open.
- Branches: Radial profile; foot relief band; texture-only vs geometry; mips; seam placement.
- Completion artifact: A/B geometry and painted-foot variants; 96px and close render.
- Links: bakery_style:macaron, bakery_style:profile, bakery_style:texture.
- Source seeds: P-V4, B-BAKE.

### L05 · How can muffin wrappers and cake frosting be procedural without excessive geometry?

- Priority: **medium**; status: open.
- Branches: Low-frequency corrugation; tapered profile; frosting edge profile; cut faces; material island layout.
- Completion artifact: Closed wedge and muffin prototypes; thumbnail and topology review.
- Links: bakery_style:muffin, bakery_style:cake, bakery_style:profile, bakery_style:uv.
- Source seeds: P-V4, R-MESH.

### L06 · What creates credible edible-looking fruit at game scale?

- Priority: **high**; status: open.
- Branches: Blueberry calyx; strawberry cut-face thickness; seeds as atlas marks; local normals; palette contrast.
- Completion artifact: Berry and strawberry mesh/material modules at three screen sizes.
- Links: bakery_style:fruit, bakery_style:placement, bakery_style:silhouette.
- Source seeds: P-V3, P-V4.

### L07 · How can garnish be placed stably and reproducibly?

- Priority: **high**; status: open.
- Branches: Ray casting; surface normal alignment; controlled embedding; seeded Poisson-like spacing; collision avoidance.
- Completion artifact: Deterministic seeds; no floating or penetrating beyond intended depth.
- Links: bakery_style:placement, bakery_style:fruit, bakery_style:llm.
- Source seeds: P-V4, B-BMESH.

### L08 · Which low-frequency gradients make dough look baked instead of plastic?

- Priority: **high**; status: open.
- Branches: Convex raised highlights; height and radial masks; fold coordinates; warm crease colors; noise frequency.
- Completion artifact: A/B comparison with flat base, broad paint, and micro-noise; user chooses preferred treatment.
- Links: bakery_style:toast, bakery_style:plastic, bakery_style:texture.
- Source seeds: B-BAKE, A-BAKED, P-V4.

### L09 · Which material settings preserve cartoon food in actual Roblox lighting?

- Priority: **high**; status: open.
- Branches: Diffuse vs glaze highlight; roughness; nonmetal; ColorMap; environment specular scale; mobile graphics settings.
- Completion artifact: Controlled bake/import/render matrix under selected in-game lighting.
- Links: bakery_style:pbr, bakery_style:toast, bakery_style:fill, bakery_style:render.
- Source seeds: R-PBR, R-PBR-API.

### L10 · What is the smallest viable food texture and map set?

- Priority: **high**; status: open.
- Branches: 256/512/1024; color-only versus roughness and normal; mips; memory; atlas.
- Completion artifact: Measure small previews, close renders and actual memory; record source texture budgets as policy only after tests.
- Links: bakery_style:uv, bakery_style:pbr, bakery_style:performance.
- Source seeds: R-TEX, R-PERF.

### L11 · How do normal policy and bevel settings affect furniture?

- Priority: **high**; status: open.
- Branches: Scale application; modifier width; angle limit; weighted normals alternative; export split normals; corner silhouette.
- Completion artifact: Chair leg and tabletop swatches across 1–2 segments, verified after export.
- Links: bakery_style:round, bakery_style:smooth, bakery_style:furniture.
- Source seeds: B-BEVEL, B-SHADE, R-IMPORT.

### L12 · How do we create a furniture style as distinctive as the food pack?

- Priority: **high**; status: open.
- Branches: Chunky proportions; crest/back motifs; support thickness; fabric patterns; companion bench; avatar fit.
- Completion artifact: New matching original chair/table/bench trio; user approval required before locking style.
- Links: bakery_style:furniture, bakery_style:fabric, bakery_style:wood, bakery_style:chunk.
- Source seeds: P-REF, P-V1.

### L13 · How should repeating fabric patterns remain consistent across furniture sizes?

- Priority: **high**; status: open.
- Branches: Physical repeat scale; UV seam alignment; single 0–1 UV; pattern atlas; filtering.
- Completion artifact: Chair and bench with same cell dimensions and correctly aligned cloth.
- Links: bakery_style:fabric, bakery_style:checks, bakery_style:uv.
- Source seeds: R-TEX, B-UV.

### L14 · How should a tablecloth be constructed for gameplay furniture?

- Priority: **medium**; status: open.
- Branches: Thin closed shell; limited drape folds; placement plane; separate cloth; opaque pattern bake.
- Completion artifact: Three-quarter and side view plus Studio tabletop placement test.
- Links: bakery_style:fabric, bakery_style:furniture, bakery_style:pivot.
- Source seeds: R-MESH, P-REF.

### L15 · How should glass display cases balance visibility and overdraw?

- Priority: **medium**; status: open.
- Branches: Opaque frame; viewing panel; shelf spacing; transparent layering; AlphaMode; glass-free variant.
- Completion artifact: A/B display scene with repeat food and frame-time comparison.
- Links: bakery_style:appliance, bakery_style:pbr, bakery_style:performance.
- Source seeds: R-PERF, R-ALPHA, P-REF.

### L16 · How should functional appliances be split and animated?

- Priority: **high**; status: open.
- Branches: Static chassis; hinge CFrame; bowl anchor; open/closed clearance; attachment transform; replication.
- Completion artifact: Testable oven door motion and food slots; verify with Roblox MCP only if exposed.
- Links: bakery_style:appliance, bakery_style:pivot, bakery_style:llm.
- Source seeds: R-PIVOT, R-IMPORT.

### L17 · How should recipe cut-state mesh reuse work?

- Priority: **medium**; status: open.
- Branches: Wedge topology; closed faces; original footprint; slice extraction; placement anchors; texture seam.
- Completion artifact: Whole, partial and slice models with clean cross-section and shared style.
- Links: bakery_style:cut, bakery_style:tart, bakery_style:qc.
- Source seeds: R-MESH, P-REF.

### L18 · How do we automate evaluated geometry quality checks in Blender?

- Priority: **high**; status: open.
- Branches: Dependency graph; evaluated temporary mesh; BMesh manifold/degenerate tests; UV count; triangle tessellation; bounds.
- Completion artifact: Version-pinned script returning machine-readable measured metrics, not guessed counts.
- Links: bakery_style:qc, bakery_style:llm, bakery_style:mesh.
- Source seeds: B-EVAL, B-BMESH, R-MESH.

### L19 · How do we guarantee Blender-to-Studio scale and pivot parity?

- Priority: **high**; status: open.
- Branches: Axis transforms; source units; Studio importer; origin; attachments; transforms; fixture objects.
- Completion artifact: One known-size cube, chair and tray import round-trip with measured dimensions and pivot.
- Links: bakery_style:import, bakery_style:pivot, bakery_style:qc.
- Source seeds: R-IMPORT, R-EXPORT, R-PIVOT.

### L20 · How do materials survive Blender-to-Roblox conversion?

- Priority: **high**; status: open.
- Branches: Principled/image node connection; procedural bake; tangent-space convention; image color spaces; alpha; material grouping.
- Completion artifact: Small numbered material fixture with saved Blender and Studio results.
- Links: bakery_style:import, bakery_style:pbr, bakery_style:bake.
- Source seeds: R-ASSIGN, R-PBR, B-BAKE.

### L21 · How much should recipe instances reuse identical IDs and materials?

- Priority: **high**; status: open.
- Branches: Upload once; clone; palette changes; material splits; texture identity; batching measurement.
- Completion artifact: Benchmark repeated foods at 12/48/120 displayed instances, track actual frame and memory.
- Links: bakery_style:variant, bakery_style:performance, bakery_style:benchmark.
- Source seeds: R-OPT, R-PERF.

### L22 · What LOD and collision strategy is appropriate for repeated shelf goods?

- Priority: **high**; status: open.
- Branches: Automatic versus Performance fidelity; minimal proxies; shadow controls; close-view silhouette; touch interaction.
- Completion artifact: Representative scene under graphics levels and baseline device; no speculative platform thresholds.
- Links: bakery_style:collision, bakery_style:performance, bakery_style:benchmark.
- Source seeds: R-COLL, R-OPT, R-PERF.

### L23 · How should an LLM maintain approved visual style across repeated generation?

- Priority: **high**; status: open.
- Branches: Canonical sample set; positive/negative examples; project palette roles; stable prompt; change diff; approval states.
- Completion artifact: A style-regression contact sheet and versioned decision log with user-approved snapshots.
- Links: bakery_style:stylepack, bakery_style:evidence, bakery_style:qc, bakery_style:llm.
- Source seeds: P-V1, P-V2, P-V3, P-V4.

### L24 · What reusable tooling is actually available through the user's MCP servers?

- Priority: **high**; status: open.
- Branches: List tools; inspect schemas; distinguish read/write; Blender version; Studio connection; execution constraints; failure receipts.
- Completion artifact: Local capability inventory, version pin, dry-run on disposable asset; never assume connector-specific commands.
- Links: bakery_style:mcp, bakery_style:llm, bakery_style:qc.
- Source seeds: MCP-TOOLS.

### L25 · How should a game-ready asset manifest link art, scripting and deployment?

- Priority: **high**; status: open.
- Branches: Stable IDs; source paths; mesh IDs; palette roles; anchors; recipe tags; variant dependencies; revisions; verification state.
- Completion artifact: Manifest schema and one real verified import record, avoid duplicating authoritative external IDs.
- Links: bakery_style:variant, bakery_style:pivot, bakery_style:llm.
- Source seeds: R-PIVOT, R-OPT, P-GUIDE.

### L26 · How do we distinguish base food appearance from reward and cooking effects?

- Priority: **medium**; status: open.
- Branches: Material roles; optional tint; particles; time-bound VFX; render parity; emissive masks.
- Completion artifact: Normal and reward render comparison with base mesh unchanged.
- Links: bakery_style:reward, bakery_style:pbr, bakery_style:variant.
- Source seeds: R-PBR, R-ALPHA, P-REF.

### L27 · Can controlled style evaluation be automated without confusing lighting with geometry?

- Priority: **high**; status: open.
- Branches: Fixed neutral camera; orthographic silhouette; normal/albedo views; thumbnail crops; human preference gate; image similarity limitations.
- Completion artifact: Versioned visual regression fixtures; human comparison, not a similarity-only pass.
- Links: bakery_style:render, bakery_style:qc, bakery_style:evidence.
- Source seeds: P-V4, P-GUIDE.

### L28 · How can UV island padding and color atlas design avoid visible seams?

- Priority: **medium**; status: open.
- Branches: UV stretch; atlas padding; color dilation; mip distance; island scale; overlap policy.
- Completion artifact: A textured-atlas test with visible seams checked near and far in Studio.
- Links: bakery_style:uv, bakery_style:texture, bakery_style:qc.
- Source seeds: R-TEX, B-UV.

### L29 · How can the full bakery scene be profiled before scaling catalog size?

- Priority: **high**; status: open.
- Branches: Scene density; visibility; draw calls; CPU/GPU frame time; memory; shadows; transparency; avatar count.
- Completion artifact: Baseline device data, reproducible scene and budget derived from measured performance.
- Links: bakery_style:performance, bakery_style:benchmark, bakery_style:appliance.
- Source seeds: R-PERF, R-OPT, R-PROFILE.

### L30 · What are the durable visual cues separating whimsical from photorealistic or excessively flat food?

- Priority: **high**; status: open.
- Branches: Analyze successful and failed sheets; compare mass, pattern scale, hue/value, silhouette and surface detail; record user preference.
- Completion artifact: A labeled visual difference matrix with approved and rejected render pairs.
- Links: bakery_style:style, bakery_style:plastic, bakery_style:generic, bakery_style:realism, bakery_style:evidence.
- Source seeds: P-V1, P-V2, P-V3, P-V4, A-STYLE.

### L31 · How should standardized scale and physical interactions be scripted for shelf and tray assets?

- Priority: **high**; status: open.
- Branches: Manifest local CFrames; bounds; stable slot ordering; PivotTo; collision checks; server authority for game state.
- Completion artifact: Place items in slots at every orientation and verify overlap/access, then store validated offsets.
- Links: bakery_style:pivot, bakery_style:placement, bakery_style:variant.
- Source seeds: R-PIVOT, R-IMPORT.

### L32 · Where should procedural texture work end and authored painting begin?

- Priority: **medium**; status: open.
- Branches: Compare manually painted swatches, analytic masks, AO-assisted paint and noise; portability; art QA.
- Completion artifact: Three methods for one original tart and one original chair with documented quality/cost comparison.
- Links: bakery_style:texture, bakery_style:bake, bakery_style:toast, bakery_style:wood.
- Source seeds: A-STYLE, A-BAKED, B-BAKE.


## 8. Suggested graph retrieval queries

- Style breakdown: style → family → silhouette/detail/material role → technique → negative example → source.
- New recipe generation: recipe → construction technique → material masks → validated stylepack → related failure modes → QC → importer.
- Actual Blender modeling: style → recipe/asset family → geometry technique → Blender manual/API evidence → version-matched implementation → evaluated metrics.
- Roblox performance: asset family → mesh/texture reuse → rendering/collision → official constraints → benchmark → measured decisions.
- Furniture iteration: furniture → counterexample P-V1 → chunky shape and fabric rules → avatar fit/prototypes → pending acceptance.
- Source-sensitive query: filter official_fact for platform requirements; filter project_rule/project_evidence for visual direction; include heuristic only when implementing or researching.
- Change management: query by stable asset ID, asset revision, failure observation, corrective decision and before/after evidence, never use an old iteration as the default look.
- Research recursion: from unverified claim, find open lead, inspect its source seeds, investigate sub-questions, capture new entity/edge/claim and artifact; deduplicate and stop when resolved.

## 9. Source register

Online sources were retrieved on 2026-12-21. A text/search result was inspected; verify version, current UI, and applicability as part of each actual implementation. Practitioner sources are case studies, not measurements of the current project. Source IDs allow citations to remain stable after graph import. Retain the original independent user references as image evidence without copying someone else's assets.

- **R-MESH** — [Roblox Creator Hub — General specifications](https://create.roblox.com/docs/art/modeling/specifications). Type: official_docs. Mesh geometry constraints and asset-category distinctions.
- **R-TEX** — [Roblox Creator Hub — Texture specifications](https://create.roblox.com/docs/art/modeling/texture-specifications). Type: official_docs. UV coordinate rules, texture map format and supported resolution.
- **R-PBR** — [Roblox Creator Hub — PBR textures](https://create.roblox.com/docs/art/modeling/surface-appearance). Type: official_docs. Texture map interpretation, tangent-space normal convention and tinting.
- **R-PBR-API** — [Roblox Creator Hub — SurfaceAppearance](https://create.roblox.com/docs/reference/engine/classes/SurfaceAppearance). Type: official_docs. Engine properties governing surface maps and material response.
- **R-ASSIGN** — [Roblox Creator Hub — Blender and Maya texture settings](https://create.roblox.com/docs/art/modeling/assign-textures). Type: official_docs. Supported texture connection workflow for import.
- **R-IMPORT** — [Roblox Creator Hub — Importer](https://create.roblox.com/docs/studio/importer). Type: official_docs. Axis, unit, mesh merging options and preview.
- **R-EXPORT** — [Roblox Creator Hub — Export settings](https://create.roblox.com/docs/art/modeling/export-requirements). Type: official_docs. Documented FBX export workflow.
- **R-PART** — [Roblox Creator Hub — Meshes](https://create.roblox.com/docs/parts/meshes). Type: official_docs. MeshPart appearance, LOD and collision concepts.
- **R-PERF** — [Roblox Creator Hub — Design for performance](https://create.roblox.com/docs/performance-optimization/design). Type: official_docs. Baseline-device testing, reuse, graphics quality and transparency.
- **R-OPT** — [Roblox Creator Hub — Improve performance](https://create.roblox.com/docs/performance-optimization/improve). Type: official_docs. Mesh identity reuse, fidelity, rendering, shadow and transparency trade-offs.
- **R-PROFILE** — [Roblox Creator Hub — MicroProfiler](https://create.roblox.com/docs/performance-optimization/microprofiler). Type: official_docs. Timing measurement and performance investigation.
- **R-COLL** — [Roblox Creator Hub — CollisionFidelity](https://create.roblox.com/docs/reference/engine/enums/CollisionFidelity). Type: official_docs. Mesh collision approximation options.
- **R-PIVOT** — [Roblox Creator Hub — PVInstance](https://create.roblox.com/docs/reference/engine/classes/PVInstance). Type: official_docs. Object placement and runtime pivot APIs.
- **R-ALPHA** — [Roblox Creator Hub — AlphaMode](https://create.roblox.com/docs/reference/engine/enums/AlphaMode). Type: official_docs. Color-map alpha interpretations, including tint masks.
- **B-BEVEL** — [Blender Manual — Bevel Modifier](https://docs.blender.org/manual/id/5.0/modeling/modifiers/generate/bevel.html). Type: official_docs. Non-destructive edge treatment, adjustable width/segments and limits; Blender 5.0.
- **B-SHADE** — [Blender Manual — Shading](https://docs.blender.org/manual/en/latest/scene_layout/object/editing/shading.html). Type: official_docs. Flat/smooth and angle-controlled normal treatment; check installed Blender version.
- **B-CURVE** — [Blender Manual — Curve Geometry](https://docs.blender.org/manual/en/5.0/modeling/curves/properties/geometry.html). Type: official_docs. Curve bevel profile, depth, resolution and end caps; Blender 5.0.
- **B-UV** — [Blender Manual — Editing UVs](https://docs.blender.org/manual/en/3.3/modeling/meshes/uv/editing.html). Type: official_docs. Packing, island margins and scale; version 3.3, use matching version for UI/API.
- **B-BAKE** — [Blender Manual — Render Baking](https://docs.blender.org/manual/en/latest/render/cycles/baking.html). Type: official_docs. UV/image-target baking of surface information into image maps.
- **B-EVAL** — [Blender Python API — Dependencies and evaluated meshes](https://docs.blender.org/api/5.0/bpy.types.Depsgraph.html). Type: official_docs. Evaluated modifier-aware geometry and cleanup; version 5.0.
- **B-BMESH** — [Blender Python API — BMesh Module](https://docs.blender.org/api/current/bmesh.html). Type: official_docs. Mesh topology operations and triangle tessellation in Mesh.
- **MCP-TOOLS** — [Model Context Protocol — Tools specification](https://modelcontextprotocol.io/specification/2026-07-28/server/tools). Type: official_docs. Tool capability discovery and listing; check negotiated version and actual server.
- **A-STYLE** — [80 Level — Advice for Stylized 3D Art Production](https://80.lv/articles/advice-for-stylized-3d-art-production). Type: practitioner. A low-poly direct-modeling and painted-texture art workflow.
- **A-FLOWER** — [80 Level — Making a Stylized Hand-Painted Flower Shop](https://80.lv/articles/making-a-stylized-hand-painted-flower-shop). Type: practitioner. Selective modeled versus painted details in a mobile-oriented stylized environment.
- **A-BAKED** — [Sketchfab Community Blog — Viking Shield: Creating Stylized Textures Using Baked Maps](https://sketchfab.com/blogs/community/viking-shield-creating-stylized-textures-using-baked-maps/). Type: practitioner. Use of baked maps as a foundation for intentionally painted values.
- **A-FOOD** — [80 Level — Watercolor-Style 3D Coffee & Cookies Illustration in Blender](https://80.lv/articles/delicious-latte-cookies-recreated-in-3d-with-a-watercolor-style). Type: practitioner. Painterly food modeling and shading. Illustration workflow, not Roblox performance evidence.
- **P-REF** — User-provided reference screenshots (IMG_2063–2069.webp). Type: user_reference. Seven screenshot references, 2026-12-20. Visible traits only; no source mesh inspection or permission to reproduce individual assets. References IMG_2063 through IMG_2069 were supplied in that order.
- **P-V1** — First generated model sheet (image(9).webp). Type: project_evidence. Flat berry tart, slender ladder chair, straightforward table with runner; 2026-12-21. Library ID libfile_b5223dcf49a48191a7655368275182ee.
- **P-V2** — Intermediate generated pie/tart sheet (image(10).webp). Type: project_evidence. Thicker crust and fruit improvements, but angular rim and realistic speckling; user wanted greater cartoon stylization. Library ID libfile_d35357b65b388191b1af7549190c892b.
- **P-V3** — Refined tart sheet (image(20261221-211615).webp). Type: project_evidence. Smooth scallops, more pillowy geometry, recognizable fruit and improved thumbnail readability. Library ID libfile_143dd0e9e534819198db282f8bbf2d6b.
- **P-V4** — Latest eight-recipe sheet (image(20261221-212941).webp). Type: project_evidence. Current visual target: fruit tart, blueberry tart, strawberry cake, cinnamon roll, macaron, croissant, muffin, cookie. Library ID libfile_328c15e904cc819190f1547ee3305c20.
- **P-GUIDE** — Earlier Cozy Bakery - Roblox 3D Asset Style Guide.md. Type: project_evidence. First-pass art specification; this supplement overrides earlier ambiguity with calibrated preferences and current official constraints. Library ID libfile_46882164acbc8191980aa5b8b3329d1b.

## 10. Limitations and next actions

This package is curated to augment a graph, not to replace all foundational knowledge in the user's existing graph. It does not import into Claude, reconstruct existing game meshes, execute Blender, test Roblox Studio, measure screenshots as exact geometry, or guarantee that proposed parameters produce a specific look. The latest contact sheet is the visual calibration target, not evidence of final engine performance. The external documentation and practitioner methods have been paraphrased; all new heuristics are explicitly identified. Numeric ranges require project testing.

Start with L08 (baked shading), L12 (furniture style validation), L19–L21 (import/material/reuse), L23–L24 (LLM visual regression and actual MCP capability), and L29 (runtime benchmark). Preserve P-V4's recipe silhouettes and avoid excessive redesign. Once one style-consistent set survives Studio and baseline device tests, convert those measured choices into versioned project decisions and use the graph to drive batch production.

