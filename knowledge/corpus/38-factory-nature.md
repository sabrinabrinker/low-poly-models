# Nature and landscape of Build a Plushie Factory

The user's environment art direction of 2026-12-23. The full text is
references/environment-standards.md; agents get these notes from brief.py for every plant,
ground or landscape request.

## bakery.nature | Nature standards: trees, bushes, flowers and ground
topic: Plushie Factory art direction
depth: 4
parent: bakery.plushie_factory
scope: cozy_bakery
sources: user:message, environment art direction, 2026-12-23 ; repo:references/environment-standards.md
based_on: bakery.plushie_factory, bakery.architecture, bakery.asset_quality
tags: nature, tree, canopy, foliage, leaf, trunk, bush, shrub, hedge, climber, vine, ivy, grass, triangle grass, tuft, dirt, soil, worn grass, transition, ground, flower, daisy, tulip, pansy, rose, hyacinth, lavender, flower bed, garden, plant
leads: How many leaf clusters does a canopy need before it stops reading as a ball at the gameplay camera?

USER, permanent: a cohesive, lush miniature garden town. Study Animal Crossing: New Horizons closely for vegetation outlines, stylised materials, flower construction, grass pattern, planting density and movement; all models and textures are original.
USER, trees: broad, rounded, irregular canopies of several connected masses, rounded leaf clusters modelled at chosen places, painted leaves elsewhere; rich green middle tones, warm highlights, darker undersides; chunky tapered trunk with a subtle root flare. Never disconnected leaves, sharp triangular cards or featureless balls. One excellent broadleaf tree first, then three outlines: broad round, taller oval, flowering. Never one model recoloured pink and purple.
USER, bushes and hedges: compact and rounded with subtle single leaves; hedges dense, soft, continuous, slightly irregular. Climbers have rounded recognisable leaves that follow their arch. All spiky foliage in the town is replaced.
USER, ground: an original seamless grass texture with subtle low-contrast triangle marks, soft green variation, warm palette, no photographic noise. Same family: meadow grass, shaded grass, packed dirt, worn grass with bare soil, grass-to-dirt transitions. Reused textures, never modelled markings. Occasional dirt patches, uneven path edges, pebbles, clustered tufts.
USER, flowers: daisies, tulips, pansies, roses, hyacinths, lavender, each recognisable, with rounded petals, raised centres, substantial curved leaves and compact stems; natural clusters; leafy volume under the blossoms of a bed; each stand's themed planting stays. The older flat pinwheel flowers are rejected.

## bakery.nature_landscape | Landscape, plots, wind and outdoor light
topic: Plushie Factory art direction
depth: 5
parent: bakery.nature
scope: cozy_bakery
sources: user:message, environment art direction, 2026-12-23 ; repo:references/environment-standards.md
based_on: bakery.nature, bakery.factory_customization, bakery.architecture
tags: landscape, hills, horizon, tree group, layering, cluster, path edge, paving scale, street lamp, plot, patio, setback, wind, sway, fountain, water, lighting, sun, glare, bloom
leads: How far back can the shops move before the walk from sidewalk to door feels long? ;; Does the wind need to follow Roblox's reduced motion setting?

USER, permanent: rolling hills and layered tree groups round the horizon, never an isolated garden on an endless flat lawn; layers of tufts, flowers, low plants, shrubs and trees in deliberate clusters with breathing room; planting along chosen path edges; warm dirt and worn grass where it fits; review the scale of paving and lamps; walking routes, gates and shops stay clear. The market's layout, stands, gates and spool fountain are approved in concept and stay.
USER, plots: shops stand farther back from the public sidewalk; everyone starts with a usable patio for outdoor furniture; the greatest patio is reserved, further columns are bought, the rest stays grass; indoor and patio floors stay independent; permanent planting stays outside the greatest patio; the door stays free; saved furniture keeps its place.
USER, movement: one shared light wind. Canopies sway a little, flowers bend from their roots, near tufts and bushes move with restraint; one direction, varied phase and strength; trunks, roots and collision stay still; no single leaf is animated; one central, client-side, distance-aware controller without physics or replication. Subtle fountain water if cheap.
USER, light: review the harsh sun glare; warm soft daylight, readable colours, gentle shadows, one pastel mood; no washed-out highlights, heavy bloom or photographic effects; neither too yellow nor too grey.

## bakery.nature_performance | Environment quality profiles and approval order
topic: Plushie Factory art direction
depth: 5
parent: bakery.nature
scope: cozy_bakery
sources: user:message, environment art direction, 2026-12-23 ; repo:references/environment-standards.md
based_on: bakery.nature, bakery.nature_landscape
tags: performance, quality profile, low, medium, high, auto, mobile, low-end device, streaming, SLIM, level of detail, approval, sample scene, rollout
leads: Which measured frame time should move Auto one profile down, and which one up again?

USER, permanent: low-end devices are a major priority. Reused meshes, shared textures, lean geometry, simple collision, less detail with distance. Profiles Auto, Low, Medium, High; phones start low, but input type is not a reliable measure of hardware. Cut first: far foliage movement, particles, secondary plants, costly extra light. Low keeps buildings, paths, surfaces and the main plant outlines. Use Roblox's own scaling, evaluate instance streaming, and profile the whole populated place, not single assets.
USER, order: first a small sample scene with one broadleaf tree, one bush or hedge, several flowers, triangle grass, dirt transitions, a piece of the existing path and wind, shown close, from the player's camera and in Low and High. Only after approval over the marketplace and the shop plots. Market progression, stock, shop functions and approved buildings stay. No gardening system, no other new gameplay.
STATUS 2026-12-23: the user approved the sample's style ("Approve the style") for the marketplace and the shop plots. The marketplace has the new ground, plants, hills and light in the open place, unsaved, and waits for its own approval; pictures exports/previews/nature/market-*.jpg. Still to come, each shown first: oval and flowering trees, the gates' vines, the shop plots with their patio space, phones, two players.

## fact.terrain-ground | Own ground pictures on Roblox terrain
topic: Roblox platform facts
depth: 5
parent: bakery.nature
sources: https://create.roblox.com/docs/reference/engine/classes/Terrain ; https://create.roblox.com/docs/parts/terrain
based_on: bakery.nature
tags: terrain, material slot, MaterialVariant, tint, blend, voxel, grass, dirt, WriteVoxelChannels
leads: How soft is the blend between two own materials on a 4-stud grid seen from the player's camera?

Checked 2026-12-23. Terrain has 62 material slots; SetMaterialSlot(slot, baseMaterial, variantName, tint) puts an own MaterialVariant with a tint in a free slot (23 to 63), so one grass picture serves fresh, meadow and shaded grass. WriteVoxelChannels paints them through SolidMaterialIndex and SolidOccupancy. Neighbouring materials melt into each other by themselves; a voxel is 4 studs, so small worn edges must be in the picture. Terrain thinner than 16 voxels may vanish with a small streaming radius.
DECISION: the ground is terrain with our three pictures; the paved path stays a mesh on top.

## fact.wind-and-quality | Wind for meshes and what a script may know of graphics quality
topic: Roblox platform facts
depth: 6
parent: bakery.nature_performance
sources: https://create.roblox.com/docs/reference/engine/classes/Workspace ; https://create.roblox.com/docs/reference/engine/classes/WorldRoot ; https://create.roblox.com/docs/reference/engine/classes/UserGameSettings
based_on: bakery.nature_landscape, bakery.nature_performance
tags: GlobalWind, BulkMoveTo, SavedQualityLevel, shadow, SLIM, LevelOfDetail, reduced motion, draw call, SurfaceAppearance
leads: How many BulkMoveTo parts a step does a weak phone take before the frame time shows it?

Checked 2026-12-23. Workspace.GlobalWind moves terrain grass, clouds and particles only, never meshes: plants need an own client controller, and BulkMoveTo with FireCFrameChanged moves many parts at once. Scripts read the chosen quality from UserGameSettings.SavedQualityLevel, but Automatic does not tell the level in use, so our Auto measures frame time. Shadows go below quality level 4: plants must carry their shading in the picture. SLIM levels of detail need streaming, a published place and Team Create. The same MeshId with the same SurfaceAppearance is one draw call.

## art.nature.plants | Plants of the garden town (lowpoly/nature.py)
kind: artifact
topic: Toolkit
depth: 5
parent: bakery.nature
scope: cozy_bakery
sources: repo:lowpoly/nature.py
path: lowpoly/nature.py ; games/cozy_bakery/nature
based_on: bakery.nature, disc.nature-foliage
tags: tree, crown, trunk, bush, hedge, daisy, tulip, pansy, rose, hyacinth, lavender, tuft, cover, pebbles, tint mask, sheet
leads: Can the tall oval and the flowering tree come from new masses and blossoms alone?

nature.build(name) makes TreeCrown 2402, TreeTrunk 248, Bush 924, Hedge 882, Daisy 674, Tulip 640, Pansy 550, Rose 1010, Hyacinth 826, Lavender 966, Tuft 63, Cover 182 and Pebbles 80 triangles. All share one 1024 picture (nature.png); its alpha is the share of tint, so PETALS colours a flower and leaves stay green. Crown and trunk are separate, because only the crown sways about HINGE; flowers bend at the ground. The painted skins are kept in the temporary folder: a second run is ready in seconds.

## art.nature.ground | Seamless ground pictures (lowpoly/ground.py)
kind: artifact
topic: Toolkit
depth: 5
parent: bakery.nature
scope: cozy_bakery
sources: repo:lowpoly/ground.py
path: lowpoly/ground.py
based_on: bakery.nature, fact.terrain-ground
tags: grass, triangle grass, dirt, worn grass, seamless, texture, tint
leads: Does one picture every 14 studs show its repeat across the whole market?

ground.write() makes GroundGrass, GroundDirt and GroundWorn (1024, one picture each 14 studs). Rounded triangles on a loose lattice show only in drifting patches, in two quiet tones, with calm grass between. Meadow and shaded grass are tints of the grass (TINT).

## art.nature.scene | Plant pictures, sample garden, wind preview and export (scripts/nature.py)
kind: artifact
topic: Toolkit
depth: 5
parent: bakery.nature
scope: cozy_bakery
sources: repo:scripts/nature.py
path: scripts/nature.py ; references/environment-standards.md
based_on: art.nature.plants, art.nature.ground, bakery.nature_performance
tags: sample scene, render, wind, gif, low quality, export, NatureSample
leads: Which outdoor light suits the market as well as the sample garden?

--show draws plants, --scene the sample garden, --low the same shots without shadows and extras, --wind one 4-second loop of frames, --export NatureSample.glb with a sidecar (each plant once, where each stands, the ground's cells). The scene draws 47,568 triangles in 101 copies of 15 meshes. The path is the market's own, with its joints tinted as warm dirt: a proposal the user has to see. The standards file has 17 sections; 11 is modelling depth, 12 to 17 are the lived-in village (2026-12-23).

## disc.nature-foliage | Leaves on a soft canopy: what works and what looked wrong
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: experiment: Blender 5.3 renders, 2026-12-23
based_on: bakery.nature
tags: leaf cluster, canopy, normals, flap, painted leaves, facet, rounded petal, jagged, tuft
leads: Do the leaf clusters still read when the crown stands 60 studs away in Low?

One soft skin over eleven overlapping masses, overlapping leaves painted in 3D, and 62 modelled clusters of three broad leaves lie on it. First tries looked like stray dark flaps: leaves lifted off the skin, faces wound against their normals, and tones of their own. They belong once their base sinks into the skin, their normals are the skin's and their tone is the painted light at that spot. Rank the places by the skirt of each mass and give each of eight sides its share, or one side goes bare. Paint at double size and shrink it, or leaf edges look like stairs. Petals and grass blades need a short last row before the tip to look round. Flower beds look like loose stalks until low leaf cover fills the ground between them.

## disc.nature-studio | The sample garden in Studio: terrain, tint, wind and texture packs
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: experiment: Edit and playtests in the cloud place, Studio, 2026-12-23
based_on: art.nature.scene, fact.terrain-ground, fact.wind-and-quality, disc.nature-foliage
tags: terrain, MaterialVariant, EditableImage, TexturePack, rate limit, DoubleSided, tint mask, wind, quality, lighting, shadow, occupancy
leads: How does one import set every plant's SurfaceAppearance without Studio trying an upload for each copy? ;; Does a rough map take the pale sheen off the round bushes?

Works: 15 meshes came in at exact size; own materials in terrain slots 40 to 44 show the triangle grass, dirt and worn edges and melt into each other softly, also in play. Full voxels put the ground 2 studs above their top border, so place plants by raycast. Leaves, petals and grass need MeshPart.DoubleSided or blades vanish from behind.
Wind and quality in play: crowns lean up to 0.015 radians, flowers 0.05, tufts 0.09; trunks, hedge and path 0; roots stay put. Low put 42 small pieces away, High brought them back; 60 frames a second at all three on this computer (one screen, sample only). No script errors.
Texture packs: a picture from memory (EditableImage) shows on a SurfaceAppearance in Edit without any upload, but not on a terrain material and not in play. Setting ColorMap to an asset ID on 7 kinds and cloning them made Studio try a TexturePack upload for many copies, about 20 of which hit the rate limit; how many succeeded cannot be read by a script. Make the surfaces once, keep masters, and tell the user the number is not known beforehand.
Light: with the sun high (latitude 25) the stones burn out white and the crowns go dark. ClockTime 14.2, latitude -22, Brightness 1.9, OutdoorAmbient 0.62 0.58 0.55 and GlobalShadows on gave soft shadows and clear colours: a proposal, put back afterwards.
Not tested: phones, the full market with the new plants, two players.

## art.nature.town | The market's planting plan (scripts/town.py)
kind: artifact
topic: Toolkit
depth: 5
parent: bakery.nature
scope: cozy_bakery
sources: repo:scripts/town.py
path: scripts/town.py ; exports/glb/cozy_bakery/TownNature.json
based_on: art.nature.plants, art.nature.ground, bakery.nature_landscape
tags: marketplace, planting, clusters, drifts, hills, terrain cells, tuft, path edge, stand floor
leads: Can the same plan plant the shop plots around a patio reserve?

Keeps the places of paths, rooms, hedges, beds and trees from architecture/garden.py and says what grows there: 592 plants in drifts, tufts at path edges and trunks, 48 trees on hills all round, one ground letter for each 4 studs. Two wide crowns that hid Rainbow Threads and Dreamy Goods from the shops moved outward. Small plants on a stand's floor or in the fountain are dropped: 30 grew through the boards unseen until the counters were looked at from close by.

## art.nature.petals | Petal colours as four pictures (scripts/petals.py)
kind: artifact
topic: Toolkit
depth: 5
parent: bakery.nature
scope: cozy_bakery
sources: repo:scripts/petals.py
path: scripts/petals.py ; games/cozy_bakery/nature/PetalsA.png ; games/cozy_bakery/nature/PetalsB.png ; games/cozy_bakery/nature/PetalsC.png ; games/cozy_bakery/nature/PetalsD.png
based_on: art.nature.plants, disc.nature-market
tags: tint, petal, TextureID, texture, TexturePack, shine, picture, upload
leads: Would a separate mesh for the petals, coloured by the part, save the four pictures?

nature.png with the petal colours painted in: A everybody's usual colour, B orange tulips with cream roses and lilac hyacinths, C yellow tulips, D red tulips. For MeshPart.TextureID, which cannot tint. Not uploaded yet: until then the game uses the plain sheet and those petals are white.

## disc.nature-market | The market's new nature in Studio: no shine, no bundles, stale modules
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: experiment: Edit and playtests in the cloud place, Studio, 2026-12-23
based_on: disc.nature-studio, art.nature.town
tags: SurfaceAppearance, TextureID, Plaster, shine, specular, roughness, TexturePack, require cache, MaterialVariant, RenderFidelity, triangles, draw call
leads: How many triangles does a hill tree need at 90 studs, and does a lean copy pay for its upload? ;; What does the market cost on a real phone?

Shine: a SurfaceAppearance gives leaves a wet highlight that the part's Material does not change. EnvironmentSpecularScale 0 took the sky out of it, not the sun; a white in-memory roughness map made the spots smaller and sharper, not gone. MeshPart.TextureID with Material Plaster has none, looks the same otherwise, shows in play and needs no texture bundle. It ignores the picture's alpha and the part's colour, so petal colours must be in the picture.
Bundles: a test with three clones of an asset-ID SurfaceAppearance started new TexturePack uploads by itself: one was refused by the rate limit, up to two may have been saved. Do not clone such surfaces in Workspace without a yes.
Stale modules: require in Edit keeps the first version of a shared module. A rebuild after a push used the old plan without any error until build_world.luau put a copy of ReplicatedStorage.Shared in its place for the build.
Terrain: after a MaterialVariant leaves MaterialService and returns, the slots show Roblox's own ground until SetMaterialSlot is called again.
Cost on this computer, 60 frames a second in Low, Medium and High: arrival 157 draw calls and 453,000 triangles, above 232 and 674,000 (before the new nature 136 and 213,000, 241 and 416,000). Crowns are 94,000 of the arrival view, hedges 61,000. RenderFidelity Performance changed nothing in Studio. In play the first stand sold goods, and with the barriers off every counter can be reached.
Not tested: phones, two players, the four petal pictures in play.

## bakery.nature_depth | Modelling depth of plants, rocks and ground
topic: Plushie Factory art direction
depth: 5
parent: bakery.nature
scope: cozy_bakery
sources: user:message, sculpted nature models, 2026-12-23 ; repo:references/environment-standards.md
based_on: bakery.nature, bakery.asset_quality
tags: sculpted, volume, depth, flat, grey, canopy, pine, blossom, flowering tree, trunk, root, bark, rock, stone, moss, fern, mushroom, stump, bush, ambient occlusion, contact shade, gradient, demonstration area, silhouette
leads: Does the sculpted depth still read on a small phone screen at the normal camera distance?

USER, permanent: the environment feels like a premium, handcrafted miniature cartoon village, warm, rich and dimensional, with original assets. Textures complement well-sculpted models and never compensate for simple geometry. Judge each model in plain grey first.
USER, shapes: broadleaf crowns of full, overlapping, irregular volumes, never textured cones, spheres or flattened clouds; pine boughs thick, round, layered, slightly drooping; flowering trees with voluminous blossom clusters and subtle tones; thick trunks, real branch connections, exposed roots, shaded bark; rocks with distinct rounded faces and irregular moss; ferns, mushrooms, bushes and stumps with thick geometry and strong outlines.
USER, surface: subtle baked ambient occlusion, contact shade and gradients stress the geometry; neither texture nor light hides weak modelling. Grass shows intentional original triangles, worn patches, dirt variation, pebbles, clover, occasional fallen leaves. Flower species differ in shape and have their real colours in Studio, not only in Blender.
USER, proof: several angles, no disconnected parts, texture faults or awkward overlaps; close-up, elevated and player-height pictures under Studio's real light. Phones first: richness from modelling, shared textures and placement, not from polygons.
STATUS 2026-12-23: the models of the first market rollout are NOT approved (too flat). The rebuilt ones are "a significant improvement", but the user asked for softer foliage, more varied crowns and a lived-in place (bakery.village_life, bakery.village_paths). The village corner with them was approved on 2026-12-23; uploads need their own yes.

## art.nature.flora | Sculpted plants, rocks and garden in Luau (tools/flora of the game)
kind: artifact
topic: Toolkit
depth: 5
parent: bakery.nature
scope: cozy_bakery
sources: repo:../build-a-plushie-factory/tools/flora
path: ../build-a-plushie-factory/tools/flora/Sculpt.luau ; ../build-a-plushie-factory/tools/flora/Trees.luau ; ../build-a-plushie-factory/tools/flora/Small.luau ; ../build-a-plushie-factory/tools/flora/Ground.luau ; ../build-a-plushie-factory/tools/flora/Garden.luau ; ../build-a-plushie-factory/tools/flora/Brush.luau ; ../build-a-plushie-factory/tools/flora/Run.luau ; ../build-a-plushie-factory/tools/flora/Sheet.luau
based_on: bakery.nature_depth, disc.nature-flora
tags: EditableMesh, EditableImage, vertex colour, foliage, pom, bough, limb, smooth union, rock, moss, fern, blossom, turf edge, loose piece check, lune, far version
leads: Does an uploaded mesh keep its vertex colours, or must the shade be baked into a picture first?

One Luau generator runs offline in lune and in Studio's Edit. dump.luau lists triangles and loose pieces, plancheck.luau the garden's total, look.py and scene.py draw it in Blender (--grey for shape alone), Run.luau sets it up in Studio, Sheet.luau shows all models front, back and grey.
Triangles, crown + trunk: broad 2500 + 335, oval 2055 + 258, pine 1170 + 190, flowering 4407 + 440, little 1810 + 272; far crowns 341 to 566 with a 24-triangle trunk. Bush 913, hedge 1062, fern 446, mushrooms 824, stump 869, boulder 636, moss rocks 489, flowers 380 to 952. Whole garden 197,649 in 540 parts with three pictures.

## disc.nature-flora | Sculpted plants: what gives depth and what went wrong
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: experiment: Edit in the cloud place, Studio 0.751, and Blender 5.3 renders, 2026-12-23
based_on: bakery.nature_depth, disc.nature-foliage, disc.nature-market
tags: foliage, thick leaf, spiral, ambient occlusion, vertex colour, branch, rock bevel, moss, fern, sheen, EditableMesh, playtest, Stats, Camera.Focus, hole, underside
leads: How much of the frame time does the garden cost on a phone when all six tree kinds are in view?

Depth: a crown is 12 to 18 ellipsoid masses, each under thick overlapping leaves in a spiral like a pine cone's, with hidden faces removed and shade from the neighbouring masses in the vertex colours. Branches and roots are pushed onto one smooth surface, so they swell out of the stem; add a ring just outside the stem, or the fork shows a hard collar. Rocks are cut by planes and bevelled; moss is one uneven sheet above the stone, thick enough that no corner pokes through. Ferns read once a frond is one toothed blade, not single leaflets.
Went wrong: leaf masses open at the top let light through; blossoms smeared over undersides; single blossoms floated; plants stood inside bushes. Found by looking from below, against a plain wall, and by a check of close pairs.
Studio: EditableMesh works in Edit but is refused in a playtest until the owner allows it in the experience's security settings. Vertex colours multiply with a pale TextureContent under Plaster. The grey sheen against the sun is the same on ten materials. Soft lighting draws no crisp shadows, so contact shade is baked into the ground too. For Stats in Edit move Camera.Focus with the camera, or distant places stay in the count.
Cost on this computer in Edit, player height: 44 to 57 draw calls, 153,000 to 165,000 triangles, 60 frames a second. Not tested: phones, playtest, wind on the new crowns, upload.

## bakery.village_life | Lived-in village: props, little scenes, market rules
topic: Plushie Factory art direction
depth: 5
parent: bakery.nature
scope: cozy_bakery
sources: user:message, environment polish, 2026-12-23 ; repo:references/environment-standards.md
based_on: bakery.nature, bakery.nature_depth, bakery.asset_quality
tags: village, lived-in, storytelling, prop, crate, barrel, watering can, garden tools, terracotta pot, wheelbarrow, wicker basket, fabric box, thread box, signpost, mailbox, bicycle, picnic, birdbath, bench, fence, scene, composition, patio, stand, approval
leads: Do the scenes proposed in the game's docs/market/village-plan.md suit the approved look of each stand?

USER, permanent: a cozy, stylised, handcrafted miniature village. Animal Crossing: New Horizons gives landscaping and mood only; assets and designs are original. The map feels inhabited, not a procedurally populated forest or an asset demonstration.
USER, props: crates and barrels, watering cans and garden tools, terracotta pots, wheelbarrows, wicker baskets, fabric and thread boxes, signposts, mailboxes, bicycles, picnic blankets, birdbaths, rustic benches and fences. They stand in intentional little scenes that suggest somebody just used the place (a watering can beside a planter, cotton baskets beside Cotton Corner, a bench under a flowering tree with petals nearby). Asymmetrical, purposeful groups, open walking space; never scattered, never everywhere.
USER, surface: softer foliage without repeated leaf arrangements, varied crowns, subtle painted detail on wood, stone, leaves and cloth, warm highlights, subtle baked occlusion, gentle contact shade; no realism, glossy plastic, texture noise or needless geometry.
USER, market: the four stands and their gameplay stay; each gets its own landscaping and props; circulation gets wider; the reserved patio, customer routes, gates and players' furniture are never blocked. Decoration only, no new mechanics; reused meshes, shared sheets, simple collision, distant detail and wind by graphics quality.
APPROVED 2026-12-23: the user approved the look of the village corner in Studio; it is the reference for paths, props, planting and their density. Every upload and the new market plan still need their own yes.

## bakery.village_paths | Paths and terrain of the village
topic: Plushie Factory art direction
depth: 5
parent: bakery.nature
scope: cozy_bakery
sources: user:message, environment polish, 2026-12-23 ; repo:references/environment-standards.md
based_on: bakery.nature, bakery.nature_landscape
tags: path, cobblestone, flagstone, brick, stepping stone, dirt, worn grass, pebble, moss, joint, turf edge, medallion, paw print, button, clover, fallen leaves, path width, paving
leads: Is 12 studs wide enough when four players with large avatars meet?

USER, permanent: a modular library of irregular cobblestone, flagstone, brick, stepping-stone, dirt and worn-grass paths. Stones have subtle bevels, imperfections, different sizes, natural colour changes and occasional moss, with pebbles, partial stones and grass in the joints and soft transitions between dirt and grass. Never evenly spaced stones on a uniformly coloured dirt strip.
USER, ground: subtle original designs (paw prints, buttons, flowers, clover, fallen leaves). The triangle grass stays, with varied density and colour and no visible repeat.
USER, width: market paths let several players pass each other comfortably; stepping stones only for decorative side areas. Working value here: 12 studs for main ways.

## art.nature.village | Paths, props and the village corner in Luau (tools/flora of the game)
kind: artifact
topic: Toolkit
depth: 5
parent: bakery.nature
scope: cozy_bakery
sources: repo:../build-a-plushie-factory/tools/flora
path: ../build-a-plushie-factory/tools/flora/Paths.luau ; ../build-a-plushie-factory/tools/flora/Make.luau ; ../build-a-plushie-factory/tools/flora/Props.luau ; ../build-a-plushie-factory/tools/flora/Corner.luau ; ../build-a-plushie-factory/tools/flora/Village.luau ; ../build-a-plushie-factory/tools/flora/glb.py ; ../build-a-plushie-factory/tools/flora/Library.luau ; ../build-a-plushie-factory/tools/flora/Market.luau ; ../build-a-plushie-factory/tools/flora/marketplan.luau ; ../build-a-plushie-factory/tools/flora/market_picture.py ; ../build-a-plushie-factory/tools/flora/MarketVillage.luau ; ../build-a-plushie-factory/tools/flora/RunMarket.luau ; ../build-a-plushie-factory/tools/flora/Detail.luau ; ../build-a-plushie-factory/tools/flora/groundcheck.luau ; ../build-a-plushie-factory/docs/market/village-plan.md
based_on: bakery.village_life, bakery.village_paths, art.nature.flora, disc.village
tags: paths, cobble, flagstone, brick, stepping stone, medallion, props, crate, barrel, bench, bicycle, mailbox, signpost, picnic, birdbath, corner, collision, EditableMesh
leads: Which props keep their charm at half the triangles, so that a phone can show three scenes at once?

Paths.luau: Voronoi stones in modules that join in any order (Street 12.4 wide, Flag 6.6, of which turf covers the rims, BrickWalk, Step, DirtPatch, WornPatch, Court), three inlays (button, paw, flower), PawPrints, Fringe (blades over the turf's hem) and GrassMotif. Paths.lay strings pieces along a heading. Props.luau: 24 props from Make's shared parts (boards, staves, wicker, cloth rolls, yarn). Corner.luau is the plan, Village.luau builds it in Studio with collision boxes and clones the shop, one stand, lamps, furniture and three plushies.
Triangles: street piece 2050 to 2350, flagstones 600 to 710, brick walk 1017, round place 4293, step 175; crate 960, barrel 532, bench 726, bicycle 1794, picnic 1106, mailbox 557, signpost 479, birdbath 666, planter 820, wheelbarrow 812 (with cotton 1460), pots 220 to 940. Corner: 597 parts of 87 kinds, 237,857 triangles, 57 collision boxes, three pictures shared by all.
Market.luau is the plan of the whole market, approved by the user on 2026-12-24 (see disc.market-plan); RunMarket.luau with MarketVillage.luau sets it up in Studio (look approved by the user the same day, see disc.market-build; every mesh and picture uploaded with the user's yes, ids in Library.luau), Detail.luau says what is drawn at which distance; marketplan.luau checks it and counts what the arrival view holds, market_picture.py draws it in Blender from the real models. Path pieces made for it, not uploaded: Ring 5178 (half of a place round a fountain), StreetGate 1890, StreetHalf 1200, MedalRose 456, MedalMoon 326.

## disc.village | A lived-in corner: what makes it work and what went wrong
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: experiment: Edit in the cloud place, Studio 0.751, 2026-12-23
based_on: bakery.village_life, bakery.village_paths, disc.nature-flora
tags: path, turf, hem, stone, rope, bark, blossom, petal, prop scene, clearance, patio, collision, Stats, floating origin, wind, upload
leads: Does the corner keep 60 frames a second on a phone, and which scene is dropped first at low quality?

Works: a turf sheet with a rolled hem that ends over the outer stones, so no path has a cut edge; Voronoi cells of unequal weight, shrunk and rounded one by one, with a few left out for pebbles; one inlay per way; each prop scene written as one sentence before it is placed.
Went wrong: thin handles with the bark tile looked like rope (use the plain paint tile); stones level with the turf poked through as slivers (sink street pieces 0.19); a round place laid over the end of a street gave stones on top of each other (leave its side open where a way joins); grass blades at even distances on the hem looked like a comb (three small fans per piece); petals cut straight at the tip looked angular (a tip point with two shoulders costs 1,150 triangles a tree); pink blossoms turned murky mauve in shadow until their shade colour was lighter; a plushie stood in the picnic basket, a lamp in the fence and a bicycle wheel on a stepping stone until each view was looked at and a script tested every box against its neighbours.
Copied building: the shop's own collision holds boxes for planters beside its lot; they stay behind as invisible walls when only the shop is cloned.
Measured in Edit on this computer with a copy far from everything else, player height: 180,000 to 287,000 triangles and 123 to 201 draw calls, from above 341,000 and 206; 3 to 6 ms on the graphics chip, 60 frames a second. Nature and props alone 122,000 to 199,000. The first count was wrong because the island and the older market stood behind the corner. Not tested: phones, wind. Upload: see disc.vertex-colour-upload.

## disc.vertex-colour-upload | An uploaded GLB keeps its vertex colours, as plain numbers
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: experiment: Open Cloud upload and playtest in the cloud place, Studio 0.751, 2026-12-24
based_on: asset.vcol-import, disc.nature-flora
answers: Does an uploaded mesh keep its vertex colours, or must the shade be baked into a picture first?
tags: upload, Open Cloud, vertex colour, COLOR_0, GLB, glTF, linear, sRGB, TextureContent, Plaster, DoubleSided
leads: Does Roblox make lower-detail versions of an uploaded mesh that keep its vertex colours at a distance?

A bench, a blossom crown and its trunk went up as one GLB (one model, one mesh asset for each part). Compared corner by corner with the models in memory: places, normals and UVs equal, colours within 0.02 of 1. They multiply with the part's Color and its texture picture, and show in a playtest, where EditableMesh is refused.
Roblox reads the numbers in COLOR_0 unchanged. glTF asks for linear ones; written that way the parts came out far too dark. Write plain sRGB numbers (a strip of greys written both ways proved it); Blender then shows the file too pale.
The import leaves each part Color 0.64 grey, Plastic and one-sided: set white, Plaster, DoubleSided and the shared picture. 1 glTF unit = 1 stud. Turning the mesh half round for Roblox's front was right. Faces come back in another order, so compare by place. Writer: tools/flora/glb.py of the game.
The whole library followed the same day: 84 models in three GLB files and one shared picture, plain numbers, all equal to the generator (colours within 0.008), all shown in a playtest. IDs and a rebuild function: tools/flora/Library.luau.

## disc.market-plan | A market plan drawn from the real models finds faults a list of rules misses
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: experiment: Lune and Blender, plan of the lived-in market, 2026-12-24
based_on: bakery.village_life, bakery.village_paths, disc.village, art.nature.village
tags: plan, layout, view, gate, signpost, lamp, bench, triangles, far version, budget, Blender, front, crescent
leads: Do Roblox's simplified distant models keep the approved stands recognisable at 60 studs, without an upload?

The plan is one Luau file with numbers; a script tests every box against ways, counters, gates, patios, views and its neighbours, and the same data draws the picture with the real meshes in about twelve seconds. Rules alone passed a signpost and a lamp that hid two gates: the view was tested from where the player stands, not from the camera 12 studs behind. Test from both.
Pieces of paving meet cleanly when each place leaves room for the way: a round place ends in a ragged ring, the way starts there with its own seam, and no two pieces overlap. A place round a fountain needs its own piece.
Count triangles by kind for the arrival view before building: 395,000 of 605,000 were in view, a third of them the four approved stands with their gates, so thinner planting alone cannot reach 300,000. Flowers in borders cost more than hedges (lavender 952, hyacinth 772, coral tulip 380).
In a GLB the front of an approved model is +Z; Roblox turns it half round on import, so a Blender picture in Roblox axes has to turn it as well, or shops show their backs.
A crescent with one star in its opening reads as a flag; a moon with three small stars does not.

## disc.market-build | The planned market in Studio: what the numbers and the camera showed
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: experiment: Edit in the cloud place, Studio 0.751, 2026-12-24
based_on: disc.market-plan, disc.village, slim
answers: Do Roblox's simplified distant models keep the approved stands recognisable at 60 studs, without an upload?
tags: market, build, far version, ApplyMesh, SLIM, LevelOfDetail, RenderFidelity, collision, convex decomposition, hills, EditableImage, Stats, triangles, worn patch
leads: How much do simple distant versions of the four approved stands save, and can one still tell the stands apart at 60 studs?

Roblox's simplified distant models (Model.LevelOfDetail = SLIM) are no way round an upload: they need a saved place, and Studio sends the models to a cloud service on publish or playtest (read in the documentation, not tried). Ask the user first. RenderFidelity Performance changed no number.
What worked without an upload: beyond a distance set for each quality level the smallest things vanish, every second flower goes, and a crown takes the mesh of its simple version with MeshPart:ApplyMesh, stretched to its own size so the outline stays. Trunks stay: they cost 200 to 440 triangles and make the tree. A straight simple trunk under a flowering tree was the first thing one noticed.
Measured in Edit on this computer, arrival: 370,000 triangles and 152 draw calls in full, high 313,000, medium 294,000, low 284,000; old market the same day 409,000 and 139. No phone, no playtest.
One collision shape for the whole ring of hills stood up to 14 studs over the valleys; 16 pieces brought it to 1.7 at most. A small hole in a ground sheet with a grid of 3.2 studs looks like a cut pentagon: lay a soft-edged piece on the turf instead. An EditableImage in memory can turn black on screen while its pixels still read correctly; a new image with the same pixels helps.
Uploaded the same day with the user's yes: VillageGround 83561343204328, VillagePathsMarket 98761786684744, pictures VillageGrass 137401874256694 and VillageDirt 135293164825793. Size, collision (0.003 studs) and triangle counts equal the models in memory. In a playtest a figure walked ten routes at full speed without a stumble and up a hill without falling. Still open: phone, closed stands in play, quality levels in a client script, replacing the old market.
Look at each scene from the player's camera after every change: worn patches and stepping stones sank under the turf by 5 hundredths of a stud, and no list of numbers told.

## bakery.village_map | The village for eight players: one main street
topic: Plushie Factory art direction
depth: 5
parent: bakery.nature
scope: cozy_bakery
sources: user:message, village map, 2026-12-24 ; user:message, main street layout, 2026-12-24 ; repo:build-a-plushie-factory/docs/village/README.md
based_on: bakery.nature_landscape, bakery.village_life, bakery.village_paths, bakery.factory_customization, disc.market-plan
tags: village, town, map, layout, main street, promenade, plot, lot, eight players, spacing, setback, patio, market, midpoint, bench, lamp, flowerbed, reserved, grass, turf
leads: Does a simple far version of the toy shop keep the street recognisable and halve the triangles seen from its ends?

USER, first order: eight players, exactly eight claimable plots, generous spacing measured between fully expanded lots, primary streets 12 to 16 studs, secondary paths 8 to 10, a charming inhabited miniature town, one muted natural turf for public ground, lots and hills without visible lot rectangles, a reversible separate layout.
USER, after seeing two looping neighbourhoods (an improvement, but a little too uneven): one central pedestrian shopping street, four shops on each side facing one another, all entrances to the street, set back for the starter patio and its largest expansion, one wide continuous stone promenade, the market joined at the street's midpoint, flowerbeds, benches, lamps and small garden paths between the properties, nothing permanent inside expandable lots, plot-relative furniture and saves kept, room at both ends for later town facilities. A walkable shopping district, not scattered houses in a forest.
State 2026-12-24: built as a switched-off model beside the live map and tested in a playtest; the user approved the look the same day; the ground was uploaded (TownGround 101536489120406) and walked on in a playtest; switched on in Studio on the user's word the same evening, old map kept for going back. Names Main Street, Button Green and Ribbon Green are provisional.

## disc.main-street | A straight street: calm edges, equal steps and what it costs
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: experiment: Lune plan, Edit and playtest in the cloud place, Studio 0.751, 2026-12-24
based_on: disc.market-plan, disc.market-build, disc.village
tags: street, straight, edge, zigzag, soft minimum, joint, step, copse, EditableImage, black, camera, Focus, triangles, draw calls, far version, playtest, stand-in player, turned plot
leads: How many triangles may a phone draw in the longest view of a street before it drops under 30 frames a second?

Uneven edges had two causes: noise on the turf's edge, and a soft minimum that widens a path by 0.58 studs wherever two stretches meet. A quarter of the noise and one stretch per street gave a straight, still handmade edge; the turf covers the ragged ends of the outer stones.
Equal steps (70 studs), one pattern for all eight front gardens with changing flowers, and lamps every 35 studs make a street; many scattered trees round it make houses in a forest again, so the groups stand back and the lawns stay open.
Saves need no change: furniture, doors, patio and customers' routes are all in plot space. Turned plots were tested by swapping two plot numbers so that the tester owned a turned one.
A straight street shows everything at once. Desktop Studio, triangles and draw calls: from either end 647,000 and 161 at Low, 788,000 and 178 at High; in front of a shop 83,000 and 110; at the market's arrival 209,000 and 138. The eight shops with their interiors are 266,000 of the long view.
With the uploaded ground counted, in a playtest: from either end 808,000 and 256 at Low, 979,000 and 266 at High; in front of a shop 159,000 and 143; arrival 287,000 and 149. The earlier numbers left the ground out.
After a playtest the ground's EditableImage was black in Edit though its pixels read correctly; only building it again helped. In Edit, set the camera Scriptable and move its Focus, or counts come from the wrong direction.

## disc.village-levels | Hewn stone stairs, ramps and garden walls for a village with levels
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: experiment: Lune meshes, renders, Edit and one playtest in the cloud place, 2026-12-26 ; repo:build-a-plushie-factory/docs/village/levels.md
based_on: bakery.village_map, bakery.nature_depth, disc.main-street
tags: levels, height, terrace, stairs, steps, ramp, slope, ledge, retaining wall, stone block, moss, corner, jump, barrier, brook, hill
leads: How do paths that follow a fixed height take customers and villagers up stairs without floating or sinking?

A worn hewn stone is a box of 24 corners, one per face at each corner, pulled in by the bevel and slipped a little: up to 48 triangles without hidden faces, round enough in the game's light. The street's eight stone colours and the shared picture make it belong to the paving.
The bed between stones has to lie deeper than the bevel and the slip together, or its edge shows as a thin dark line across a tread. A wall that stands before a solid block has to stand clear of it, or the block's colour fills the joints.
Moss on whole stones reads as painted green tiles; letting it in from some corners only reads as growth.
Steps of 1 stud on 2 and ramps of 1 on 4 were walked without a stop. A 6 stud ledge and a 7 stud hedge are cleared by the default jump of 7.2: a locked raised place needs an unseen barrier all round.
A flat village's code learns levels from one small table (boxes with a height, stairs with foot and top) and one function height(x, z): feet, camera and travel ask it, and a test compares it with the plan. The map is built on a spare copy and imported by tools/levels/import.luau, which can run again after every change.
Generator tools/levels/Pieces.luau in the game's repository; uploaded as VillageLevels 97517532423346: 12 models, 31,544 triangles, a wall piece of 8 studs 708.
The ground of such a village comes from one turf generator run once per level with its own box, height and ways, and holes cut where another level lies; the ledge's grass lip hides the sheets' edges. The strip of earth that lines a cut must be dropped where it would reach over a lower level. An approved village moves by copying its groups: rigid for the market, outward by row for the shops, and leaving out only what would stand on a new way or ledge (131 of about 1,950). Seen in Edit only, never played.

## bakery.sugar_stitch | Sugar Stitch, a candy stand from the market's kit
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: experiment: Blender renders, --inspect and Edit pictures in the cloud place, 2026-12-26 ; repo:build-a-plushie-factory/docs/village/levels.md
based_on: disc.village-levels
tags: market, stand, candy, peppermint, icing, sprinkles, wafer, lollipop, swirl, candy cane, roll, patterned cloth, bevel, mark
leads: Which of the six candy cloths stay readable on a plushie as small as a mouse?

APPROVED look (user, 2026-12-26): keep it as it is.
A fifth stand joins by registering itself in the market's tables after the export list is made, so the approved four keep their file.
Build.mark() goes by vertices and fails once a bevel has replaced some: later pieces are missed or older ones move. Marking by piece number is safe (sugar.mark, sugar.place).
A striped post needs each stripe as one connected skin; separate squares give every square a shade of its own in Roblox. A patterned roll has no loose end, which would hide the pattern.

## art.architecture.petal-pine | Petal & Pine, garden shop with greenhouse (architecture/petal_pine.py)
kind: artifact
topic: Toolkit
depth: 4
parent: art.lowpoly.architecture
scope: cozy_bakery
sources: experiment: Blender renders, --check and Edit pictures in the cloud place, 2026-12-26 ; repo:build-a-plushie-factory/docs/village/levels.md
path: architecture/petal_pine.py ; scripts/petal_pine.py
based_on: art.lowpoly.architecture, disc.village-levels
tags: building, cottage, greenhouse, glass, lean-to, tulip, flowerpot, chimney, roses, lattice, daisy, plaque, flared eaves, garden shop
leads: none

APPROVED look (user, 2026-12-26): keep it as it is.
A second building from The Cozy Corner's own hands: load its module as a copy, set other measures, write only what differs; the approved shop's files stay untouched. scripts/petal_pine.py runs scripts/cozy_corner.py with swapped names.
Sloped glass is listed apart (`sloped`, with a tilt), because `glass` knows only a turn about the upright.
insert_asset turns a model towards the camera: PivotTo(CFrame.identity) before reading mesh positions, then two known meshes prove where the origin is.

## art.architecture.petal-rooms | Petal & Pine within: boutique and walk-in conservatory (architecture/petal_rooms.py)
kind: artifact
topic: Toolkit
depth: 5
parent: art.architecture.petal-pine
scope: cozy_bakery
sources: experiment: Blender renders, --check and a playtest in the cloud place by day, night and rain, 2026-12-26 ; repo:build-a-plushie-factory/docs/village/levels.md
based_on: art.architecture.petal-pine
tags: petal pine, conservatory, greenhouse, interior, archway, counter, chandelier, kit, wallpaper, wicker
path: architecture/petal_rooms.py ; scripts/petal_pine.py ; exports/glb/cozy_bakery/PetalPine.glb

Two rooms joined by a round arch: cut a square hole in the wall, put a flat casing over its corners on both sides, then a raised ring. The conservatory stands clear of the house's eaves: a gutter beam carries its first frame and glass closes the strip under the eave. Plants, lamps and baskets are a kit at their own origin with a list of places (KIT), so Roblox loads each mesh once; approved catalog furniture is only listed (FURNISH) and cloned in the game. Thin stems: build a three-sided tube, a beam with fixed axes turns into a broad ribbon where the stem runs along them. Panes one sees rain through are clear plastic, not Glass. APPROVED look (user, 2026-12-26): keep it as it is. Tested by walking on a copy.

## art.architecture.flower-cart | The Flower Cart, flower barrow stand (architecture/cart.py)
kind: artifact
topic: Toolkit
depth: 5
parent: art.architecture.petal-pine
scope: cozy_bakery
sources: experiment: Blender renders, --inspect and Edit pictures in the cloud place, 2026-12-26 ; repo:build-a-plushie-factory/docs/village/levels.md
based_on: art.architecture.petal-pine, bakery.sugar_stitch
tags: flower cart, stand, barrow, wheel, awning, sunflower, hydrangea, daisy, petal silk, roll, two-sided flower
leads: none
path: architecture/cart.py ; scripts/market.py ; exports/glb/cozy_bakery/FlowerCart.glb

APPROVED look (user, 2026-12-26): keep it as it is. A stand with a file of its own is one entry in OWN and FILE of scripts/market.py; its goods come from the module's GOODS.
beam() takes half widths, and a ring or arch needs its up direction as a function of the station; a fixed one flattens and twists the rim.
Build.flower() has petals on one side only: a stand seen from behind needs an underside (cart.both).
Three rolls on a counter hide a seller in the middle: stand them in the gap between two rolls. The sign's text has a fixed size, so a long name needs a smaller one, not a narrower part.

## art.architecture.woodland-stall | The Woodland Stall, toadstool stand on the hilltop (architecture/woodland.py)
kind: artifact
topic: Toolkit
depth: 5
parent: art.architecture.petal-pine
scope: cozy_bakery
sources: experiment: Blender renders, --inspect and Edit pictures in the cloud place, 2026-12-26 ; repo:build-a-plushie-factory/docs/village/levels.md
based_on: art.architecture.flower-cart, bakery.sugar_stitch
tags: woodland stall, stand, toadstool, mushroom, gills, moss, acorn, log, bark, trunk, moss velvet, toadstool fabric
leads: none
path: architecture/woodland.py ; scripts/market.py ; exports/glb/cozy_bakery/WoodlandStall.glb

APPROVED look (user, 2026-12-26): keep it as it is. Helpers to use again: limb() sweeps a trunk or log with soft bark ridges and cut ends with rings; cap() draws a toadstool's hat with rolled rim and gills; dome() lays a cushion (spot, moss) on any surface that egg() or a function describes; acorn(), toadstool(), oak(), ledge().
A cushion on a wavy or ridged surface needs its rim sunk by as much as the surface waves, or it hangs in the air on one side.
A light patch with a darker, shifted one under it reads as a hole. Moss on cloth is flat lobes in two greens without a dark edge.
A vine has to wind round its post and follow the post's lean; a straight line beside it looks like a string in the air.

## art.architecture.hill-gate | The gate of Flower Hill, rose arch with picket doors (architecture/hill_gate.py)
kind: artifact
topic: Toolkit
depth: 5
parent: art.architecture.petal-pine
scope: cozy_bakery
sources: experiment: Blender renders, --inspect and Edit pictures in the cloud place, 2026-12-26 ; repo:build-a-plushie-factory/docs/village/levels.md
based_on: art.architecture.petal-pine, art.architecture.woodland-stall
tags: gate, arch, rose, climbing roses, picket, door, hinge, fieldstone, pier, daisy, notice, unlock
leads: none
path: architecture/hill_gate.py ; scripts/hill_gate.py ; exports/glb/cozy_bakery/HillGate.glb

APPROVED look (user, 2026-12-26): keep it as it is. Moving parts are pieces of their own with the hinge at the origin; a leaf that is the same from both sides is used twice, turned by 180 degrees.
Climbing roses: overlapping foliage() clumps along a curve over ONE pair of bows with slats; a second bow and rungs showed through the leaves as ragged white bits.
In the door, Build.mark() and place() also moved pieces made before the mark (cause unknown, the frame was fine): draw both sides directly with a look sign instead.

## art.architecture.village-scenes | Small village scenes and town motifs (architecture/scenes.py)
kind: artifact
topic: Toolkit
depth: 5
parent: art.architecture.petal-pine
scope: cozy_bakery
sources: experiment: Blender renders, --inspect and Edit pictures in the cloud place, 2026-12-26 ; repo:build-a-plushie-factory/docs/village/levels.md
based_on: art.architecture.petal-pine, art.architecture.hill-gate
tags: noticeboard, lending library, garden cart, crates, picnic, terracotta pots, spool table, statue, button inlay, embroidery, stitched kerb, hanging basket, finial
leads: none
path: architecture/scenes.py ; scripts/scenes.py ; exports/glb/cozy_bakery/VillageScenes.glb

APPROVED look (user, 2026-12-26): keep it as it is. Many small pieces travel in ONE upload: each is built round its own origin, and the script in Studio reads the places from the inserted model, measured from one known mesh, so no table of centres is needed. An upload can fail with "Unknown Error" and pass unchanged the second time.
A street stops looking copied when each front has another subject (rocks, pots, notices, goods) and half the lamps go, not when flowers are added. A big simple shape on the ridge (daisy, heart cushion) changes a building's silhouette from afar.
The lawn is not level: flat things (worn earth, picnic blanket) need about 0.13 studs more height, or grass cuts through them. Measure new solids against the villagers' ways, also the ways customers take from the map's edge.

## art.architecture.notice-board | Village noticeboard with real papers (architecture/notice_board.py)
kind: artifact
topic: Toolkit
depth: 6
parent: art.architecture.village-scenes
scope: cozy_bakery
sources: experiment: Blender renders from 13 sides, --inspect and Edit pictures in the cloud place, 2026-12-26 ; repo:build-a-plushie-factory/docs/village/levels.md
based_on: art.architecture.village-scenes
tags: noticeboard, shingles, small roof, posters, atlas, texture sheet, photographs, carved sign, cork, curled paper, drawing pins
leads: Would the Lending Library's little roof gain from the same shingles? Its look is approved, so ask first.
path: architecture/notice_board.py ; scripts/notice_papers.py ; scripts/notice_board.py ; exports/glb/cozy_bakery/NoticeBoard.glb ; references/noticeboard

Ordered by the user 2026-12-26, the new look approved by the user 2026-12-27. A small roof needs closed shingles: each course reaches 2.3 courses up, so the joints of one course always show the shingle below and never the boards. One closed wooden body lies under it; the white gable board is one sawn piece over both slopes, so its ridge joint cannot gape.
Printed things on a model: compose one 2048 px sheet with Pillow from Studio photographs and item renders, 600 px to a stud, give every paper its own part of the sheet with the picture running a few pixels over the edge, and use it as TextureID of one mesh. Papers hang in layers 0.03 studs apart; only free corners curl.

## art.levels.natural-banks | Natural banks for raised and sunken ground (tools/levels)
kind: discovery
topic: Toolkit
depth: 6
parent: art.architecture.village-scenes
scope: cozy_bakery
sources: experiment: Edit pictures, 9,000 raycasts and one short walk in the cloud place, 2026-12-27 ; repo:build-a-plushie-factory/docs/village/levels.md
based_on: art.architecture.village-scenes
tags: terrain, bank, slope, height function, noise, rocks, pond, brook, culvert, collision, district, inkwood, lantern grove
leads: Would the approved shop plots gain from a slight swell of the lawn round them, now that height is one function?

One pure height function serves the drawn land, the walked floor, the camera and the villagers. Outline = rounded box or ellipses plus two sizes of noise; bank width varies; steep under a crisp brow, soft at the foot. Noise fades out beside stairs, where the bank gets exactly the stair's length, so stonework and grass meet.
Rocks belong in groups with gaps on the steeper parts; evenly ringed they look like a necklace. Flat slabs on a curved bank sink in: lift each by the largest height above its own plane.
The look is APPROVED (user, 2026-12-27).
