# Creating assets for Roblox

## asset | Creating 3D assets for Roblox
topic: Creating assets for Roblox
depth: 0
parent: -
sources: https://create.roblox.com/docs/en-us/art/modeling/specifications.md ; https://create.roblox.com/docs/en-us/parts/meshes.md
tags: assets, meshes, pipeline
leads: What are the general mesh specifications? ;; How are rigged meshes represented in Roblox? ;; Which export settings and formats does Studio expect? ;; How does Studio's Importer treat files? ;; How are meshes textured in Roblox? ;; How do level of detail and collision fidelity work? ;; How do Blender units map to studs?

Custom 3D assets are made in third-party tools such as Blender or Maya and imported as MeshPart objects (descendants of BasePart). A basic mesh is at least one mesh object plus one texture. After import, rendering properties such as textures, level of detail and collision fidelity can be customised. Avatar bodies, accessories and clothing have extra specifications and export settings and can be sold on the Marketplace. Alternative sources: the Creator Store, and Studio's own generators (generate_mesh, generate_procedural_model, Material and Texture Generators).

## asset.specs | General mesh specifications and the triangle limit per MeshPart
topic: Creating assets for Roblox
depth: 1
parent: asset
from_lead: What are the general mesh specifications?
sources: https://create.roblox.com/docs/en-us/art/modeling/specifications.md
tags: triangles per MeshPart, triangle limit, specifications, triangles, watertight, rigging
leads: Why do N-gons matter if exporters triangulate? ;; What are the cage mesh rules?

Geometry: one mesh, and so one MeshPart, can have at most 20,000 triangles (avatar items have their own lower budgets); all geometry must be watertight with no exposed holes or backfaces; no N-gons (quads where possible); meshes need volume, not zero thickness. Rigging: bones frozen with scale 1,1,1 and rotation 0,0,0; root bone at 0,0,0; at most 4 bone influences per vertex; no influences on the root bone; keep influences symmetric. Textures: basic colour textures and PBR. Animation: one animation track per .fbx export. Inner and outer cages (non-rendered meshes used by WrapLayer and WrapTarget) are named <Mesh>_InnerCage and <Mesh>_OuterCage; their vertices and UVs must not be altered.

## asset.ngons | N-gons, triangulation and import
topic: Creating assets for Roblox
depth: 2
parent: asset.specs
from_lead: Why do N-gons matter if exporters triangulate?
sources: Roblox specs page; Blender glTF exporter behaviour; lowpoly-props cylinder caps (create_cone cap_tris=False)
tags: ngons, triangulation, topology

Roblox asks for quads where possible and no N-gons. glTF stores only triangles, so the exporter triangulates N-gons itself, choosing the fan, which can make thin sliver triangles on large caps and shading artefacts on non-planar faces. Controlling triangulation in Blender first (Triangulate modifier, or triangle-fan caps such as create_cone(cap_tris=True)) gives a predictable result and a correct triangle count. For flat-shaded low-poly props a planar N-gon cap is visually harmless, but explicit triangulation is the safer default.

## asset.export | Export settings for Studio
topic: Creating assets for Roblox
depth: 1
parent: asset
from_lead: Which export settings and formats does Studio expect?
sources: https://create.roblox.com/docs/en-us/art/modeling/export-requirements.md ; https://create.roblox.com/docs/en-us/art/blender.md
tags: fbx, gltf, export, blender
leads: How do Blender units map to studs? ;; How does glTF import differ from FBX import?

Roblox's docs default to .fbx for full import features (rig and influence data). Blender FBX: Path Mode Copy with Embed Textures, Apply Scalings set to FBX Unit Scale, Add Leaf Bones off, Bake Animation off unless exporting keyframes. The Blender guide also lists .obj, .fbx and glTF (.glb/.gltf) exports with Forward Z and Up Y, and states glTF needs no extra scaling configuration while default Blender FBX exports often arrive much too large. Maya FBX: Smooth Mesh and Referenced Asset Content on, Embed Media for textures, Units Automatic, Up Axis Y.

## asset.units | Blender units and studs
topic: Creating assets for Roblox
depth: 2
parent: asset.export
from_lead: How do Blender units map to studs?
sources: https://create.roblox.com/docs/en-us/art/blender.md ; rbx-import-asset skill
tags: units, scale, studs
leads: What is a stud in real-world terms?

Roblox's Blender guide: set Scene, Units, Unit System to None and Rotation to Degrees, so 1 Blender unit = 1 stud; in Studio's Importer set World Forward Front, World Up Top and Scale Unit Stud (the default). Blender is Z-up, Studio is Y-up. The MCP import skill observed that a glTF in metres commonly arrives at 1 m = 1 stud (3.57x too small for real-world-scale models, since 1 stud is about 0.28 m) and that FBX often arrives at 1 cm = 1 stud (28x too big), so pipelines should measure world-space height after import and rescale rather than trust a fixed rule.

## asset.stud | The stud as a unit
topic: Roblox platform
depth: 3
parent: asset.units
from_lead: What is a stud in real-world terms?
sources: rbx-import-asset skill; https://create.roblox.com/docs/en-us/physics/units.md (index entry)
tags: units, scale

A stud is Roblox's length unit; for real-world conversion Roblox's tooling uses about 0.28 m per stud (expected studs = metres / 0.28). A classic Roblox character is about 5 studs tall, so prop scale is usually judged against the character: a door about 7 to 8 studs, a crate about 3 to 4 studs. Default materials put a 1024x1024 texture on an 8x8 stud part face; terrain shows 512x512 across 8x8 studs.

## asset.importer | Studio Importer behaviour
topic: Creating assets for Roblox
depth: 1
parent: asset
from_lead: How does Studio's Importer treat files?
sources: https://create.roblox.com/docs/en-us/studio/importer.md ; https://create.roblox.com/docs/en-us/parts/meshes.md
tags: importer, gltf, fbx, settings
leads: How does glTF import differ from FBX import? ;; Which naming conventions does the Importer convert?

The Importer (File, Import) brings in images, meshes (.fbx, .obj, .gltf/.glb), audio and video. FBX and glTF support multiple meshes and hierarchies, basic and PBR textures, cages, rigs, avatar components, animation and vertex colours. Key settings: Import Only As Model (on), Upload to Roblox (on; turn off to iterate without adding inventory copies), Import as Package (off), Creator, Add to Workspace (also grants the game permission for the asset), Insert Using Scene Position (off), Set Pivot to Scene Origin (on), Anchored (off), Uses Cage, Keep Zero Influence Bones (off, so bones with no weights are removed; see rbx.bones.import), Rig Type (R15, Custom, No Rig), World Forward and World Up, Scale Unit (Studs), Merge Meshes (off), Invert Negative Faces, per-object Use Imported Pivot, Make Double Sided (off; double sided costs more), Ignore Vertex Colors (off). Presets can be saved; an import queue handles bulk files. The Asset Manager bulk-imports but not rigged, skinned or animated meshes.

## asset.gltf-hierarchy | glTF versus FBX import hierarchy
topic: Creating assets for Roblox
depth: 2
parent: asset.importer
from_lead: How does glTF import differ from FBX import?
sources: https://create.roblox.com/docs/en-us/studio/importer.md
tags: gltf, hierarchy

Both formats import as a top-level Model. FBX puts each mesh's MeshPart directly inside it. glTF/GLB puts a Model inside the top-level Model, containing one MeshPart per glTF primitive (one primitive per material). Cages become a WrapLayer inside the MeshPart, and glTF also leaves extra Models for each cage node that can be deleted. When a glTF node and its mesh share a name, one gets a _Node suffix. Repair scripts should therefore walk GetDescendants and match names loosely.

## asset.naming | Importer naming conventions
topic: Creating assets for Roblox
depth: 2
parent: asset.importer
from_lead: Which naming conventions does the Importer convert?
sources: https://create.roblox.com/docs/en-us/parts/meshes.md
tags: naming, attachments, cages

Objects named with _Att become Attachment instances; _OuterCage becomes WrapTarget; _InnerCage with _OuterCage becomes WrapLayer; heads with facial animation data become FaceControls. Naming empties or small meshes <Name>_Att in Blender is therefore a way to ship attachment points (for effects, handles, seats) with a prop.

## asset.texturing | Texturing meshes in Roblox
topic: Creating assets for Roblox
depth: 1
parent: asset
from_lead: How are meshes textured in Roblox?
sources: https://create.roblox.com/docs/en-us/parts/meshes.md ; https://create.roblox.com/docs/en-us/art/modeling/texture-specifications.md
tags: textures, pbr, surfaceappearance, materialvariant
leads: What are the texture resolution guidelines? ;; How do vertex colours compare with a palette texture for low-poly art? ;; How do SurfaceAppearance and MaterialVariant differ?

A MeshPart takes one texture through TextureID, or up to four PBR maps through a SurfaceAppearance child or a MaterialVariant (set via MeshPart.MaterialVariant). If both exist, SurfaceAppearance's maps win while the MaterialVariant still supplies physical properties. A TextureID can't override existing PBR textures. Mesh objects can only have one material assigned. UVs: one UV set, coordinates inside 0 to 1, overlapping UVs allowed.

## asset.texres | Texture resolution guidelines
topic: Creating assets for Roblox
depth: 2
parent: asset.texturing
from_lead: What are the texture resolution guidelines?
sources: https://create.roblox.com/docs/en-us/art/modeling/texture-specifications.md
tags: textures, memory, budgets

Up to 4096x4096 supported; the engine streams lower mips first and ramps up by device resources, and may downsample when many textures render. Guidance: 256 for 5x5 stud objects, 512 for 10x10, 1024 for 20x20. PBR budget: 256x256 per 2x2x2 unit volume (64 to 128 for 1x1x1, 1024 max for 8x8x8). Map formats: albedo RGB 24-bit, normal RGB OpenGL tangent space, roughness, metalness and emissive mask single-channel 8-bit. A shared palette atlas sidesteps per-asset textures entirely: one small image serves every prop.

## asset.vertexcolor | Vertex colours versus palette textures for low-poly props
topic: Creating assets for Roblox
depth: 2
parent: asset.texturing
from_lead: How do vertex colours compare with a palette texture for low-poly art?
sources: https://create.roblox.com/docs/en-us/art/blender.md (Vertex painting) ; https://create.roblox.com/docs/en-us/studio/importer.md (Ignore Vertex Colors)
tags: vertex colors, palette, performance, low-poly
leads: Do vertex colours survive Open Cloud model uploads and glTF import?

Roblox's Blender guide recommends vertex painting for stylised, performance-sensitive games because it stores colour per vertex with no UVs or images, reducing texture memory and draw calls; creators combine it with default materials, MaterialVariants and SurfaceAppearance. The Importer imports vertex colours from FBX and glTF unless Ignore Vertex Colors is set. For flat-shaded low-poly props, face-corner colours give crisp per-face colour like a palette atlas, but with zero image uploads. Trade-off: a palette texture can be recoloured game-wide by swapping one image, while vertex colours are baked per mesh and need re-export to change. Unverified in this project: whether Open Cloud model uploads keep vertex colours exactly like the Importer.

## asset.lod | Level of detail (RenderFidelity)
topic: Creating assets for Roblox
depth: 1
parent: asset
from_lead: How do level of detail and collision fidelity work?
sources: https://create.roblox.com/docs/en-us/parts/meshes.md
tags: lod, renderfidelity, performance
leads: What is SLIM and how does it treat distant models?

MeshPart.RenderFidelity defaults to Automatic: highest detail under 250 studs from the camera, medium from 250 to 500, lowest beyond 500. The engine generates the reduced versions, so low-poly props mainly benefit from already being cheap at the highest tier.

## asset.collision | Collision fidelity
topic: Creating assets for Roblox
depth: 1
parent: asset
from_lead: How do level of detail and collision fidelity work?
sources: https://create.roblox.com/docs/en-us/parts/meshes.md
tags: collision, physics, performance
leads: How does collision fidelity affect physics performance?

MeshPart.CollisionFidelity options: Box (bounding box; small or non-interactive objects), Hull (convex hull; few cavities), Default (approximate, supports concavity), PreciseConvexDecomposition (most precise, most expensive, slowest to compute), and Tunable (reveals a CollisionPrecision slider; the engine picks a size-based default). Collision shapes can be visualised from the viewport's Visualization Options. For props players only bump into, Box or Hull is the cheap choice; CanCollide false plus CanQuery/CanTouch false removes physics cost entirely for pure decoration.
