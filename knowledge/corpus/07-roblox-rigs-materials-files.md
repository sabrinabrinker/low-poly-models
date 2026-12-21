# Roblox rigs, PBR materials and file-based workflows

## rbx.rigging | Rigging and skinning for Roblox
topic: Creating assets for Roblox
depth: 1
parent: asset
from_lead: How are rigged meshes represented in Roblox?
sources: https://create.roblox.com/docs/en-us/art/modeling/rigging.md
tags: rigging, skinning, bones, r15, r1
leads: How does the R15 rig specification constrain characters? ;; How is a simple mesh rigged in Blender for Roblox? ;; Do bones affect collision?

Rigging connects a mesh to an internal poseable skeleton; skinning assigns vertex weights so surfaces bend naturally. Rigs are authored in Blender or Maya; on import Studio stores the influence data in the MeshPart asset and creates Bone instances that can be posed and animated (visible with Show Constraint Details or in the Animation Editor). Bones change appearance only, not physical shape: collisions use the unposed geometry. Naming: R plus the number of meshes. R1 is one rigged mesh (good for a swaying tree, accessory, simple NPC); R15 is the 15-part humanoid standard used for all avatars, with strict technical specifications.

## rbx.rigging.collision | Bones don't move collision
topic: Creating assets for Roblox
depth: 2
parent: rbx.rigging
from_lead: Do bones affect collision?
sources: https://create.roblox.com/docs/en-us/art/modeling/rigging.md ; https://create.roblox.com/docs/en-us/performance-optimization/improve.md
tags: bones, collision, skinned mesh, performance

Because animated Bones affect only rendering, a swaying R1 tree keeps the collision hull of its bind pose. Skinned MeshParts also cost more to render: when they move inside a Model without a Humanoid, FastCluster rebuilds spatially, so animated environment props should be few, or grouped under a Humanoid-style unified cluster, and static props should stay unrigged. This supports keeping a low-poly static-prop pipeline rig-free and treating animated props as a separate class.

## rbx.r15 | R15 character specification
topic: Blender rigging
depth: 2
parent: rbx.rigging
from_lead: How does the R15 rig specification constrain characters?
sources: https://create.roblox.com/docs/en-us/art/modeling/rigging.md ; Roblox avatar character-bodies specifications (index entry)
tags: r15, avatar, character, specification
leads: What validation does UGC require?

R15 characters are 15 meshes (Head, UpperTorso, LowerTorso, and Upper/Lower/Hand for each arm and Upper/Lower/Foot for each leg) parented to one R15 rig, with named attachments, cages for layered clothing and FACS facial animation for dynamic heads. Avatars sold on the Marketplace must pass automated UGC validation (triangle budgets per part, texture sizes, cage and attachment rules), which the rbx-ugc-validation skill covers. NPCs can use non-R15 rigs, but then can't use all Humanoid features or SLIM avatars.

## rbx.ugcvalidation | UGC validation
topic: Creating assets for Roblox
depth: 3
parent: rbx.r15
from_lead: What validation does UGC require?
sources: list_roblox_skills output (rbx-ugc-validation) ; Roblox Marketplace docs (index entries)
tags: ugc, marketplace, validation

Items published to the Marketplace (accessories, layered clothing, bodies) pass automated validation before moderation: mesh triangle limits, bounding box limits per asset type, texture resolution, cage mesh matching, attachment placement and, for emissive items, EmissiveStrength between 0 and 40. Failures block publishing. Experience-only props, like those made by a low-poly prop pipeline, aren't subject to UGC validation, only to general asset moderation.

## rbx.pbr | SurfaceAppearance PBR textures
topic: Blender texturing
depth: 2
parent: asset.texturing
from_lead: How do SurfaceAppearance and MaterialVariant differ?
sources: https://create.roblox.com/docs/en-us/art/modeling/surface-appearance.md
tags: pbr, surfaceappearance, normal map, roughness, metalness, emissive
leads: How does SurfaceAppearance tinting enable cheap variation? ;; What does ResampleMode Pixelated do for palette textures?

A SurfaceAppearance child of a MeshPart overrides its texture with PBR maps: ColorMap (albedo, with alpha), NormalMap (OpenGL tangent space only; flat is [127,127,255]), RoughnessMap, MetalnessMap (metalness workflow; usually 0 or 1) and EmissiveMaskContent with EmissiveStrength and EmissiveTint. Its properties generally can't be changed by scripts at runtime because of pre-processing. AlphaMode: Overlay (default; transparent areas reveal MeshPart.Color), Transparency (cut-outs; MeshPart.Transparency 0 for hard edges, at least 0.02 for soft blends), TintMask (alpha controls where SurfaceAppearance.Color tints) and Opaque (beta). Albedo maps should hold colour only, not baked lighting, because PBR handles shading.

## rbx.pbr.tint | Tinting for cheap variation
topic: Creating assets for Roblox
depth: 3
parent: rbx.pbr
from_lead: How does SurfaceAppearance tinting enable cheap variation?
sources: https://create.roblox.com/docs/en-us/art/modeling/surface-appearance.md
tags: tint, variation, memory, surfaceappearance

SurfaceAppearance.Color multiplies the colour map (texel times colour), costs nothing in performance, and lets one colour map serve many variants, saving memory. Near-white greyscale colour maps tint most strongly. Tint applies to the colour map, not MeshPart.Color. Note the trade-off with instancing: identical SurfaceAppearances instance together, so different tints may split draw calls even though they share texture memory. For a palette-textured prop, MeshPart.TextureID with MeshPart.Color white is simpler; recolouring is done by editing the palette.

## rbx.pbr.pixelated | ResampleMode Pixelated for crisp textures
topic: Blender texturing
depth: 3
parent: rbx.pbr
from_lead: What does ResampleMode Pixelated do for palette textures?
sources: https://create.roblox.com/docs/en-us/art/modeling/surface-appearance.md
tags: pixel art, sampling, palette, surfaceappearance

SurfaceAppearance.ResampleMode = Pixelated keeps pixel art sharp (nearest-neighbour style sampling); every map is sampled on the colour map's pixel grid, so all maps should match its size. It doesn't apply to MeshPart.TextureID. A palette texture whose UVs sit at swatch centres doesn't need it, because each face samples a single flat swatch; it helps only when UVs span swatch borders, such as gradient strips.

## rbx.rojo | Rojo file-system-first workflow
topic: Roblox development
depth: 1
parent: rbx.dev
from_lead: How does Rojo compare with Script Sync?
sources: https://create.roblox.com/docs/en-us/projects/rojo.md
tags: rojo, git, rokit, ci, file-based
leads: What do partially and fully managed Rojo projects own?

Rojo (community-maintained, not Roblox) runs a local server and a Studio plugin that sync files on disk into the data model, and builds .rbxl/.rbxm files from a project file, enabling Git, external editors and CI. Install it with Rokit (a toolchain manager, like nvm) via a pinned rokit.toml (for example rojo 7.7.1, wally 0.3.2, lune 0.10.4), then rojo plugin install, rojo init, rojo build -o place.rbxl, rojo serve. Troubleshooting: pin versions; servePlaceIds restricts syncing to listed places; $ignoreUnknownInstances true stops Rojo deleting content artists added.

## rbx.rojo.modes | Partially versus fully managed Rojo
topic: Roblox development
depth: 2
parent: rbx.rojo
from_lead: What do partially and fully managed Rojo projects own?
sources: https://create.roblox.com/docs/en-us/projects/rojo.md
tags: rojo, assets, source of truth

Partially managed: Rojo manages code and Git is its source of truth, while places and assets stay on Roblox, edited by artists through Team Create and Packages; recommended for most teams. Fully managed: Rojo manages everything including models and images, Git is the source of truth for all of it, and CI builds and publishes places. For an asset pipeline, partially managed fits best: props are uploaded assets referenced by ID, with their recipes and metadata in Git, not their binary meshes in the place file.
