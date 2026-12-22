# Build a Plushie Factory — Permanent Art Direction Addendum
**Revision:** 2026-12-21  
**Scope:** original Roblox furniture, machinery, plushies, props, environment, and rendering.  
**Status:** Additive project guidance for Claude and the existing GraphRAG knowledge graph.

## 1. Authority and scope

The project is now named **Build a Plushie Factory**. The previous Cozy Bakery asset documents remain useful foundation material; retain their relevant modeling, texturing, geometry, export, and QA techniques. This addendum establishes the more recent direction and resolves conflicting art preferences. Do not infer new mechanics from cited games.

The user wants an Animal Crossing: New Horizons-inspired *general* visual vocabulary, particularly for furniture, with the original models and art identity already developed for this project. Study broad principles and real-world furniture construction. Do not reproduce Nintendo's specific catalog objects, named designs, characters, textures, icons, patterns, interface, or level layouts. Use original designs throughout.

### Confirmed project constraints (highest priority)

- Decoration is the central creative activity. Furniture must be flexible enough for varied player-created toy shops, not exclusively themed sets.
- Every furniture item must have one structural color theme (wood, wicker or analogous primary material) and one accent theme (textile, panels or other secondary accents). These must be independently recolorable where both are present. No mandatory third decorative color.
- Preserve the approved bear, rabbit and fox walking plushie designs. The user prefers no eyebrows and no decorative stitching (including paw lines and belly crosses), integrated rather than attached-looking muzzle geometry, and padded forms with localized joint transitions.
- Decorative non-moving plushies should have less-defined limbs, no rig, rounded yet structured silhouettes, and more visual richness than a single flat color. Do not return to exaggerated melted forms or candy gradients.
- Maintain the latest broadly approved composed furniture scene: warm wood, readable texture, patterned soft cushions, readable proportions. The armchair's attached-looking rectangular back pillow and raised seat cushion require correction. Other items should receive targeted refinements rather than wholesale redesign.
- Inspect and validate imported physical collisions in Roblox Studio. Attractive Blender renders do not establish correct collision behavior.
- Game scope stays small: plushie production, recipe discovery, retail displays, shop decoration, visitors/likes, and simple worker automation. Reference games are art research, not authorization to add their mechanics.

## 2. Research register and transferable lessons

The sources below were consulted on 2026-12-21. The first two are primary sources; the conference reporting supplies additional details. Source summaries are paraphrases, not extracted game specifications. A project's implementation advice is separate from factual claims about the reference.

| ID | Source | Evidence and useful lesson |
|---|---|---|
| AC-S1 | Nintendo, staff profile on furniture production (Japanese): https://www.nintendo.co.jp/jobs/keyword/90.html | Furniture lead describes retaining individual object personality alongside a coherent overall art style, recognizing familiar object details without pursuing literal realism, and creating shared written art guidance for a distributed production team. Real-world objects are observed with placement-grid constraints in mind. |
| AC-S2 | CEDEC 2020 session listing, Nintendo art director Koji Takahashi and artists Asako Shibata and Hiromi Sugimoto: https://cedec.cesa.or.jp/2020/session/detail/s5e83d23ea16ad.html | Primary confirmation of the developers' symbolic design approach and their process of rethinking the art concept for HD, including character and object production. Session materials are not provided at this URL; do not claim to have read a transcript. |
| AC-S3 | 4Gamer, detailed Japanese coverage of the CEDEC 2020 session: https://www.4gamer.net/games/433/G043370/20200905003/ | Reports the emphasis on recognizable defining features, reductions of less important detail, flexible use of furniture variants, a common scale anchor, balanced visual information between differently sized objects, and furniture that stimulates player creativity. Includes development comparison images useful for understanding visual reasoning, not copying assets. |
| AC-S4 | Nintendo Everything, English translation of AC-S1: https://nintendoeverything.com/animal-crossing-new-horizons-dev-on-how-the-furniture-was-made/ | Accessible translation, corroborates all-angle design and grid considerations. Treat as a translation of the same source, not independent corroboration. |
| AC-S5 | VGC, CEDEC coverage in English: https://www.videogameschronicle.com/news/animal-crossings-developers-say-the-series-must-continue-to-evolve/ | Explains the balance of representational detail and abstraction, including variation according to an object's gameplay role. Closely related to AC-S2/AC-S3, not an independent developer study. |
| AC-S6 | Nintendo, decorating tips: https://play.nintendo.com/news-tips/tips-tricks/animal-crossing-new-horizons-discover-tips/ | Official player-facing confirmation that selected furniture supports variations in colors and patterns and that coordinated interior decoration is encouraged. Not evidence of internal shader or mesh implementation. |
| AC-S7 | Nintendo, island-life guide: https://www.nintendo.com/jp/ichikara/acbaa/03_en.html | Shows how furnishings and architectural color choices can support widely differing room themes. |
| AC-S8 | Roblox Creator Hub, CollisionFidelity: https://create.roblox.com/docs/reference/engine/enums/CollisionFidelity | Documents the physical mesh collision approximation modes and their tradeoffs. |
| AC-S9 | Roblox Creator Hub, Pathfinding: https://create.roblox.com/docs/characters/pathfinding | Documents navigation visualization and pathfinding tests relevant to shop layouts. |
| AC-S10 | Roblox Creator Hub, BasePart: https://create.roblox.com/docs/reference/engine/classes/BasePart | Documents physical part properties, including collision and query behavior. |

Do not assert Nintendo's proprietary topology, poly counts, texture resolutions, UV layout, shader math, material parameters, collision strategy or exact numerical style ratios from these articles. The technical guidance below is a project-specific implementation hypothesis and must be tested.

## 3. Permanent style thesis

**A believable miniature world of familiar everyday objects, with friendly proportions, controlled rounding, illustrative material definition and restrained detail.** Make the subject immediately identifiable, then retain enough material and construction cues for it to feel like a useful, desirable object. Let the player create the visual personality of their room.

- Begin with real-world references, combining independently observed construction details. Avoid blindly generating “cozy low-poly.”
- Design primary silhouettes, secondary functional landmarks, and a few meaningful material details in that order.
- Preserve essential construction: e.g., chair frame and back, cushion contact, cabinet divisions, handles, tabletop support, sewing-machine needle assembly. Omit nonessential hardware at game distance.
- Do not give every object the same degree of roundness. Wood has controlled bevels, textile forms are plump and compliant, ceramics have smooth profiles, metal is structurally firm.
- Allocate detail where the player pays attention. Products, furniture and interactive equipment deserve richer close-up reads; floors and walls should support rather than compete with them.
- A piece must be appealing from every playable angle, as a thumbnail, in isolation, and beside several unrelated pieces.
- Cute is a consequence of simplified proportions, material warmth, clean silhouettes and composition. It is not a requirement for hearts, bows, face motifs, extreme pastels or oversoft geometry.
- Favor natural wood tones, warm neutrals and selective colorful accents. The original plushie collection remains the character reference; don't replace it with the reference game's villagers.

## 4. Furniture: shape, texture and customization

### Geometry grammar

Design functional, familiar furniture with a slight toy-scale exaggeration. Use real-world reference boards or sketches for the actual construction, rather than a specific game item as a blueprint.

- Legs and supports should look stable, subtly thicker than ordinary furniture when useful for distant readability. Avoid spindly details and featureless giant cuboids.
- Preserve parallel structural edges and flat working surfaces. Use narrow bevels on wood and broader curves on soft materials. A model can use smooth normals and still have moderate polygon counts.
- Let cushion volumes contact and compress against their frame. Avoid pillow-on-pillow stacking, gaps, disconnected limbs/forms, pinched creases, or one mass melted into everything else.
- Give each furniture family a distinct silhouette. Experiment with cottage, simple painted wood, modern and craft-workshop designs over time; no need to implement all families immediately.
- Use believable thickness for shelves, legs, fabric and panels. Keep visible openings and practical placement surfaces.
- Model back and sides intentionally; furniture is placeable and rotatable.

### Material grammar

| Material | Stylized cues | Avoid |
|---|---|---|
| Wood | Broad warm variation, softly readable grain following the plank direction, restrained edge light, joints or plank divisions when useful | Photographic scans, hard black grain, excessive tiny knots, noisy all-over texture, generic one-color beige |
| Upholstery | Plush curvature, broad matte tonal variation, gentle compression/contact shading, a readable woven or printed pattern | Glossy plastic, abrupt blobs, heavy fake AO, dense fabric fibers, floating cushions |
| Wicker | Repeated broad woven segments with depth from geometry and/or illustrative shading | Modeling every fiber, noisy granular detail |
| Painted wood | Opaque painted color with faint tonal structure and crisp shape reading | Treating all painted wood as shiny plastic |
| Machinery | Recognizable operating components, restrained matte painted body, contrasting neat functional details | Hyper-real industrial machinery, decorative greebles, meaningless gears |
| Ceramic/glass/metal | Selective appropriate surface response indicating material identity | Uniform gloss across all asset types |

Keep local painted shading subtle and lighting-independent enough to survive different shop lighting. Do not paint in harsh sun directions or large cast shadows. Texture is not a substitute for structural geometry. In particular, do not confuse "flat texture" with "needs realistic noise": use broad material gradients, soft seam/contact values where natural, readable grain and clean color boundaries.

### Two color channels (mandatory)

- **PrimaryColor:** main structural material, including its grain and tonal values.
- **AccentColor:** secondary material or textile color, including patterned elements and matching decorative details.
- White/cream may remain as a neutral component of a gingham or stripe pattern; glass, hardware or other functional neutral cues can stay neutral where appropriate. These do not constitute additional player-selectable themes.
- If no accent is needed, provide only the primary channel. Do not artificially add ornaments.
- Design tintable or masked neutral texture regions and separate logical mesh regions as required by the verified Roblox rendering path. Neutral value maps preserve local tone and texture while recoloring. Test patterns with their desired fixed neutral areas, not only a single multiply-tinted texture.
- Store semantic channel identity independently of arbitrary Blender material names; ensure neutral collision proxies never receive appearance recolors.
- Validate light and dark woods and several saturated/desaturated accents using the same mesh, UVs, collision footprint, and scale. Do not approve a model only because the initial light pastel preset looks attractive.

## 5. Apply the same art language to the world

- **Environment:** warm wooden and painted architectural surfaces, simple silhouettes, calm and somewhat restrained wall/floor texture, readable architecture and window shapes. The relatively quiet backdrop makes plushies/furniture stand out. Preserve the player's freedom to make a bright colorful shop or a muted natural shop.
- **Plushies:** primary product/character focus. Keep approved original proportions, clean facial details, tactile padded volumes, controlled soft shading and species-identifying silhouettes. Avoid copying any existing character or toy designs; use original animal shapes.
- **Decorative plushies:** compressed stable base, minimal appendages, restrained blush only where it helps personality, subtle material hue/value variation. The narwhal should have defined soft fins and a horn, penguin leg/wing forms should be recognizable, sleeping cat should have readable head and curled tail. Use a deliberate silhouette rather than a melted form.
- **Machinery:** match the same scale and painted-material vocabulary as the rest of the shop. Sewing workbench and sewing machine must unmistakably communicate their distinct functions. Give machinery an original friendly character without mapping an existing furniture item.
- **Lighting:** broad pleasant illumination, soft but readable contact shadows, natural warmth balanced by neutral fills. Test material readability in actual Studio lighting, not just one Blender studio setup.
- **Existing food props:** retain the approved illustrative baked-good material work where used as decorations. They are not the production focus of the plushie game.

## 6. Scale, placement and collision validation

Use the existing character/player interaction scale and a project-specific placement grid. Establish a dining chair + compatible table as dimensional anchors; compare workbench and display levels to those anchors and the player/NPC interaction heights. These anchors are a project recommendation, not an assertion of Nintendo's measurements.

Keep physical collisions, furniture placement bounds, and decorative placement surfaces distinct. Use simplified collision primitives for compound open furniture as needed; do not indiscriminately force all MeshParts into one bounding box or the most expensive precision setting.

For example:
- Table: fitting slab and structural supports, no invisible solid volume under tabletop.
- Shelf: distinct shelf boards and sides, clear compartments, independent placeable surface planes/attachments.
- Chair/armchair: base, back and appropriate arm supports; preserve usable approach and seating space.
- Small display plush: normally noncollidable while remaining selectable by the building/placement mechanism.
- Machinery: collision shape represents accessible outer form; interaction attachments are separate.

Custom proxies must follow the model's transform, remain stable when placed, and have deliberate CanCollide, CanTouch, CanQuery and collision group settings. If the visual mesh has a proxy, avoid double physical collision. Do not make visual geometry impossible to select by disabling queries without verifying the placement raycast system. Existing working imports need not be changed.

In Roblox Studio, verify collision visualization, navigation mesh visualization, avatar and NPC movement, approaches to surfaces and seating, placement at rotated orientations, floor contact and picking/selecting furniture. Preserve usable negative space. Test by walking between furniture and placing several plushies on individual shelves. Report what was actually tested, with evidence; no claims of engine validation from Blender renders.

## 7. Immediate corrective task — armchair

The latest approved scene already has strong warm wood, readable tactile material, harmonious plushies, and original furniture forms. Do not restart the collection.

The chair's small separately attached rectangular back pillow reads as a bolted-on cushion. The striped seat also appears excessively thick and lifted. Replace the back pillow with a continuous padded inner backrest following the outer chair curvature (or a fully fitted upholstered back panel). Seat cushioning should fill the armrest gap and rest on its base with mild compression and clean transitions. Maintain the current pink accent, wood, silhouette and original design. Verify all angles and recoloring in Studio. Audit other assets' physical collision proxies according to section 6.

## 8. Production review gate

For each furniture asset, record:
1. Real-world concept reference and essential landmarks (not traced existing game asset).
2. Orthographic front, back, side, top plus three-quarter view; inspect construction and silhouette on neutral material before texture.
3. Fully textured render and small gameplay-size preview. Assess wood, upholstery and other material distinction.
4. Several independent primary/accent color combinations.
5. In-world view with approved original plushies and other mixed furniture.
6. Scale, pivot, placement anchors, triangle count, material/texture usage, visual mesh and collision proxy inventory.
7. Evidence of actual in-engine collision/placement tests, where available. If MCP cannot run or observe a test, report the limitation and ask for human validation rather than certifying it.
8. Compare against latest approved objects before making systemic changes. Apply targeted revisions; never globally smooth or replace approved models to fix isolated defects.

Review questions: Is the item immediately recognizable? Does its form communicate construction? Is the material rich without noise? Can it be recolored in a wide range of shop themes? Does it complement plushies instead of overpowering them? Are placement and collision independent and functional?

## 9. GraphRAG ingestion and research plan

Treat these as distinct claim types:
- **UserConfirmedPreference:** Animal Crossing-inspired overall art direction; decorating focus; two furniture color channels; no eyebrows/stitches on plushies; latest collection approved with armchair correction; validate collisions.
- **ExternalSourceClaim:** cited design philosophy, reference art direction and documented engine behavior. Store exact source URL, date, paraphrase and primary/secondary provenance.
- **ProjectRule:** adopted translation of the user preference and the existing approved art; scope to Build a Plushie Factory.
- **ImplementationHypothesis:** e.g., choice of mesh segmentation, proxy construction, roughness, placement anchor strategy. Validate before converting into a production decision.
- **ObservedIssue:** visual armchair cushion attachment/seat fit; user-reported wonky collisions. Collision cause and specific affected meshes are not established until inspected.
- **VerifiedTest:** record actual Roblox/Blender test result, environment and asset version. Never manufacture evidence.

Candidate reusable nodes/edges (map into existing schema; do not create a parallel graph):
- Build a Plushie Factory -> HAS_STYLE_REFERENCE -> Animal Crossing: New Horizons (general principles, no copied assets)
- Symbolic design -> BALANCES -> recognizability and visual simplicity (AC-S2, AC-S3, AC-S5)
- Object personality -> CONSTRAINED_BY -> world coherence (AC-S1, AC-S4)
- Furniture detail budget -> SUPPORTS -> gameplay role and mixed-scene readability (AC-S3, AC-S5)
- Furniture -> SUPPORTS -> independent primary/accent recoloring (user constraint; inspiration AC-S6)
- Common scale anchor -> CONSTRAINS -> furniture proportions, interaction heights, grid fit (AC-S1, AC-S3; project anchor proposed)
- Material-aware edge treatment -> IMPROVES -> illustrative furniture readability (project rule)
- Decorative plush -> HAS_CONSTRAINT -> static, tactile, recognizable, no visible stitching (project rule)
- Visual geometry -> DISTINCT_FROM -> physical collision geometry; placement footprint; placement surface (project architecture; AC-S8–S10 for relevant documentation)
- Armchair -> NEEDS_REVISION -> fitted seat and integrated padded backrest (latest observation)
- In-engine validation -> TESTS -> recoloring, physical collisions, placement, pathfinding (project acceptance gate)

Recursive research leads (use when they materially improve asset work, not as a reason to delay production):
1. Read the full CEDEC session report, examine the rationale behind changes to everyday silhouettes and proportions, extract original transferable examples; research reduction of detail by gameplay distance and role.
2. Study real-world furniture joints, upholstered chair construction, wood grain orientation, cushion compression, craft sewing-machine silhouettes.
3. Compare stylized hand-painted texture and PBR hybrid workflows; use controlled value/hue variation, tame baked AO and neutral lighting. Verify Roblox texture tinting, neutral pattern regions and supported export using official documentation and test meshes.
4. Develop repeatable character-relative scale anchors and furniture grid-fit tests.
5. Research modular color naming, masks, material separation, UV atlas reuse, variants and independent wood/textile recolors, and validate on extreme palette tests.
6. Research collision approximation choices, explicit primitive proxies, raycast/query filtering, placement bounds and Roblox navigation mesh diagnostics. Validate on open shelves, chairs, gates and narrow pathways.
7. Study composition in mixed-style decorated rooms, preserving calm backgrounds and desirable collectible focal points. Investigate inventory thumbnail readability in parallel.
8. Record failed iterations and corrective methods; distinguish the too-angular sterile and oversmoothed melted failures from the successful controlled soft forms.
9. For each lead, prioritize primary sources and independently verify specific technical assertions, deduplicate graph records, trace contradictions, and connect useful results to project QA procedures.

## 10. Ingestion prompt (copy to Claude)

Read this addendum and incorporate it into the existing GraphRAG Zero-style project knowledge. Use Build a Plushie Factory as the project identity; preserve earlier useful Cozy Bakery modeling and technical knowledge, but treat explicit newer user requirements as superseding contradictory earlier preferences. Do not recreate specific Animal Crossing objects or assets. Research and retain the underlying general art principles, beginning with Nintendo's furniture designer article and CEDEC 2020 talk/report. Distinguish source facts from our project decisions and testable implementation heuristics. Add links to the furniture, styling, shader/texturing, Blender, Roblox MCP, placement, collision, NPC and iteration nodes already in the graph; deduplicate and retain provenance. Recursively investigate the highest-value leads, and update the reusable generation/QA guidance so ALL future asset agents retrieve these rules before modeling. Do not add reference-game gameplay systems to the project. Preserve approved existing designs. Execute the targeted armchair refinement and collision/placement audit if the current task grants asset access, and substantiate results in Roblox Studio rather than claiming tests from renders. Return a short changelog of graph records updated, conflicts superseded, visual revisions, actual tests performed and any unverified assumptions.
