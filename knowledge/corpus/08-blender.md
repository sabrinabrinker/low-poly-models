# Blender modeling, texturing and rigging

## bl | Blender modeling
topic: Blender modeling
depth: 0
parent: -
sources: Blender 5.x manual (bundled with the Blender Lab MCP server): modeling/meshes/structure.rst, modeling/modifiers/index.rst
tags: blender, modeling, meshes
leads: How is a Blender mesh structured? ;; Which modifiers matter for low-poly game props? ;; How does a script build meshes without operators? ;; When are Geometry Nodes better than Python for props? ;; How is dense geometry reduced to game budgets?

Blender is the free, open-source 3D suite (version 5.3 installed here). Modeling is built on mesh objects edited in Edit Mode, non-destructive modifier stacks, Geometry Nodes, curves, and sculpting, all scriptable through the bpy Python API. For game assets the core loop is: block out from primitives, refine topology, set shading and normals, UV map, texture, then export (glTF or FBX for Roblox).

## bl.mesh | Mesh structure: vertices, edges, faces, normals
topic: Blender modeling
depth: 1
parent: bl
from_lead: How is a Blender mesh structured?
sources: Blender manual modeling/meshes/structure.rst
tags: vertices, edges, faces, n-gons, normals, shading
leads: How do flat and smooth shading interact with low-poly style? ;; Why do N-gons matter if exporters triangulate?

Meshes are vertices (points), edges (two vertices) and faces (three or more vertices: tris, quads, n-gons). Triangles are always planar and cheap; quads deform well and suit animation and subdivision. Normals are perpendicular directions per face (and per corner for custom split normals) that drive shading. Shading can be flat (each face uniform) or smooth (normals interpolated across vertices), set per object with shade_flat / shade_smooth / shade_auto_smooth, or per face. Custom split normals fake shading by pointing normals elsewhere. The object origin is distinct from any vertex and is the pivot used by export and by Roblox's pivot.

## bl.flatshade | Flat shading as the low-poly signature
topic: Blender modeling
depth: 2
parent: bl.mesh
from_lead: How do flat and smooth shading interact with low-poly style?
sources: Blender manual modeling/meshes/structure.rst ; https://gamedeveloper.com/design/how-to-make-low-poly-look-good ; https://bugnet.io/blog/low-poly-3d-a-style-guide-for-small-teams
tags: flat shading, low-poly, normals, style
leads: Does glTF export keep flat shading in Roblox? ;; What makes low-poly art look good?

Low-poly style reads as faceted because each face shows one normal; smooth shading over few polygons averages normals and produces the blurry "cheap mobile" look. In Blender, flat shading means each face's corners get the face normal, so the exporter writes split vertices per face; this raises vertex count (not triangle count) but is what makes facets survive export. Mixed approaches (Auto Smooth by angle, Weighted Normal modifier) keep large flat faces crisp while softening small bevels.

## bl.flatshade.export | Flat shading survives glTF export
topic: Creating assets for Roblox
depth: 3
parent: bl.flatshade
from_lead: Does glTF export keep flat shading in Roblox?
sources: lowpoly-props GLB inspection (NORMAL attribute present, per-face split vertices) ; https://create.roblox.com/docs/en-us/art/modeling/specifications.md (via 02-roblox-assets notes)
tags: gltf, normals, export, vertices
leads: How does vertex count from split normals affect Roblox limits?

The glTF exporter writes per-corner normals; flat-shaded faces export as separate vertices with the face normal, and Roblox's Importer keeps those normals, so facets look the same in Studio. Exporting without normals would make Studio recompute smooth normals and lose the style, so export_normals must stay on. The lowpoly library sets flat shading on finish and exports normals, and the GLB check confirmed a NORMAL attribute.

## bl.flatshade.vertexcount | Split normals and vertex budgets
topic: Creating assets for Roblox
depth: 4
parent: bl.flatshade.export
from_lead: How does vertex count from split normals affect Roblox limits?
sources: derived from glTF vertex model and Roblox mesh specifications (triangle limit 20,000 per MeshPart; vertex limits apply per mesh)
tags: vertices, limits, gltf

In glTF a vertex is a unique combination of position, normal and UV; a flat-shaded triangle mesh with per-face palette UVs therefore has up to 3 vertices per triangle (an 800-triangle prop can carry 2,400 vertices). This is far below Roblox's per-mesh limits for low-poly props, and GPU cost for such small meshes is dominated by draw calls, not vertices, so the trade is worth it. It matters only for very large meshes near the 20,000-triangle cap.

## bl.lowpoly-look | What makes low-poly art look good
topic: Game development
depth: 3
parent: bl.flatshade
from_lead: What makes low-poly art look good?
sources: https://gamedeveloper.com/design/how-to-make-low-poly-look-good ; https://bugnet.io/blog/low-poly-3d-a-style-guide-for-small-teams ; https://unity.com/en/blog/game-art-styles-guide
tags: style, silhouette, colour, lighting
leads: How should a game palette be designed? ;; How do lighting choices support faceted art?

Practitioner guides converge on: silhouette first (a prop must read as a black shape; spend polygons on the outline and major form changes, remove loops on flat areas); flat shading; colour as the main carrier of detail when geometry is simple, from a small hand-picked palette; consistent polygon density across props so nothing looks out of place; deliberate shape language (chunky, slightly exaggerated proportions, rounded through bevels rather than subdivision); and directional light with strong shadows to define faces.

## bl.palette-design | Designing a game palette
topic: Blender texturing
depth: 4
parent: bl.lowpoly-look
from_lead: How should a game palette be designed?
sources: https://bugnet.io/blog/low-poly-3d-a-style-guide-for-small-teams ; https://pixune.com/blog/low-poly-game-art-guide/ ; lowpoly-props games/default/palette.json
tags: palette, colour, ramps, consistency
leads: How do colour ramps keep palettes coherent?

A game palette is a small fixed set of colours chosen for the whole game so assets match without coordination. Good palettes are organised as ramps: each material has a base, a light (top-lit faces, highlights) and a dark (undersides, crevices) shade, plus a few accents. Saturation and value are tuned for the target lighting, since Roblox's lighting and post-processing shift colours. The default lowpoly palette uses this pattern (wood, wood_light, wood_dark; stone, stone_light, stone_dark) with 32 named sRGB colours.

## bl.ramps | Colour ramps and hue shifting
topic: Blender texturing
depth: 5
parent: bl.palette-design
from_lead: How do colour ramps keep palettes coherent?
sources: general colour theory practice in pixel and low-poly art
tags: ramps, hue shift, colour theory

A ramp is a sequence of shades of one material ordered by value. Artists usually hue-shift across a ramp, moving shadows toward cool hues (blue or purple) and highlights toward warm hues (yellow), instead of only darkening or lightening, which looks muddy. Ramps sharing the same shadow and highlight hues tie different materials together. In a palette texture, ramps placed in adjacent swatches also limit mip bleeding to related colours.

## bl.bmesh | Building meshes in Python with bmesh
topic: Blender modeling
depth: 1
parent: bl
from_lead: How does a script build meshes without operators?
sources: Blender Python API docs (bundled data/api) ; lowpoly-props lowpoly/prop.py
tags: bmesh, python, procedural, bpy
leads: Why does API drift break generated Blender code? ;; How are custom face attributes carried through to UVs?

bmesh is Blender's editable mesh API: create a bmesh.new(), add geometry with bmesh.ops (create_cube, create_cone, create_icosphere, bevel, remove_doubles, recalc_face_normals, triangulate), store per-face data in custom layers (faces.layers.int), and write it to a Mesh with to_mesh. It needs no viewport, selection or mode, so it runs identically in background and interactive Blender, unlike bpy.ops operators that depend on context. Removed elements raise ReferenceError if accessed afterwards, so read element data before destructive ops like bevel.

## bl.apidrift | Blender API drift and generated code
topic: LLM-first game development
depth: 2
parent: bl.bmesh
from_lead: Why does API drift break generated Blender code?
sources: https://arxiv.org/html/2606.01057v1 (3DCodeBench)
tags: api drift, blender 5, code generation, errors
leads: How should an agent check Blender APIs before using them?

In 3DCodeBench, most failed scripts failed because models wrote Blender 4.x code for Blender 5.0: removed Principled BSDF sockets, Mesh.use_auto_smooth and similar. Weaker models fell below 10% executability largely from drift. Stateless retry with the traceback recovered most of these errors. Since models learn APIs from older code, an agent should assume its Blender knowledge is a version behind.

## bl.apicheck | Checking Blender APIs before use
topic: Blender MCP
depth: 3
parent: bl.apidrift
from_lead: How should an agent check Blender APIs before using them?
sources: Blender Lab MCP server tools (search_api_docs, get_python_api_docs, search_manual_docs) ; bundled data/api RST
tags: docs, api, verification
leads: What tools does the Blender Lab MCP server provide?

Practical defences: read bpy.app.version first; look up unfamiliar calls in the bundled API RST (search_api_docs or get_python_api_docs in the Blender Lab MCP server, or grep the data/api folder); prefer bmesh and data-API calls, which change less than operators and shader node sockets; wrap version-sensitive calls in a small library tested once (as lowpoly/prop.py does) so each new prop reuses tested code rather than regenerating API calls.

## bl.modifiers | Modifiers useful for low-poly props
topic: Blender modeling
depth: 1
parent: bl
from_lead: Which modifiers matter for low-poly game props?
sources: Blender manual modeling/modifiers/generate/mirror.rst, array.rst, decimate.rst ; modeling/modifiers/normals/weighted_normal.rst
tags: modifiers, mirror, array, decimate, bevel, weighted normal

Modifiers are non-destructive operations applied in a stack until applied or exported (the glTF exporter applies them when export_apply is on). Mirror mirrors across the object origin on X, Y and/or Z with Merge and Clipping to weld the seam and Bisect to cut, so symmetric props need only half the work; it can mirror UVs and left/right vertex groups. Array repeats geometry in linear, circular or custom patterns (fences, planks, stairs). Bevel rounds edges with a segment count (1 segment adds a chamfer, cheap and very low-poly). Weighted Normal sets custom normals weighted by face area or corner angle, keeping big faces flat when edges are bevelled. Decimate reduces faces.

## bl.decimate | Reducing polygon count: Decimate and remesh
topic: Blender modeling
depth: 2
parent: bl.modifiers
from_lead: How is dense geometry reduced to game budgets?
sources: Blender manual modeling/modifiers/generate/decimate.rst ; modeling/meshes/retopology.rst
tags: decimate, remesh, retopology, polycount
leads: When does Planar decimation suit hard-surface props?

Decimate has three modes. Collapse merges vertices progressively by shape; Ratio is the fraction of triangles to keep, with Symmetry and Triangulate options and a vertex group to protect areas. Un-Subdivide reverses grid subdivisions (use even iteration counts). Planar dissolves faces whose angles are below an Angle Limit, delimited by normals, materials, seams, sharp edges or UVs. The manual notes Decimate is for meshes from sculpting or subdivision, not for economically modeled meshes. Remesh (Voxel, Quad) rebuilds uniform topology and can make simplified physics stand-ins. For generated low-poly props, build to budget from primitives instead; decimation is the fallback for imported or AI-generated meshes.

## bl.decimate.planar | Planar decimation for hard-surface props
topic: Blender modeling
depth: 3
parent: bl.decimate
from_lead: When does Planar decimation suit hard-surface props?
sources: Blender manual modeling/modifiers/generate/decimate.rst
tags: planar, dissolve, hard surface
leads: How can AI-generated meshes be converted to the palette style?

Planar mode removes coplanar detail while keeping silhouettes, so it suits crates, buildings and furniture where triangles are wasted on flat panels. With Delimit set to Material or UVs, colour regions stay intact. It produces n-gons, which glTF export triangulates; triangulating first gives control over the final triangle count.

## bl.ai-mesh-convert | Converting AI-generated meshes to a palette style
topic: Creating assets for Roblox
depth: 4
parent: bl.decimate.planar
from_lead: How can AI-generated meshes be converted to the palette style?
sources: derived from decimate.rst, baking.rst and lowpoly-props design ; Roblox generate_mesh tool (Studio MCP)
tags: ai generation, decimate, palette, conversion
leads: How do paid AI mesh generators compare with code-built props?

Text-to-3D generators (including Roblox's generate_mesh) return dense, textured meshes. To fit a palette pipeline: decimate (Collapse to the size-class budget, then Planar), shade flat, then assign each face the nearest palette colour by sampling the original texture at the face centre (or baking to a colour attribute first) and snapping UVs to that swatch. The result keeps the AI silhouette and gains palette consistency and instancing. Quality depends on how clean the source silhouette is.

## bl.ai-vs-code | AI mesh generators versus code-built props
topic: LLM-first game development
depth: 5
parent: bl.ai-mesh-convert
from_lead: How do paid AI mesh generators compare with code-built props?
sources: https://arxiv.org/html/2606.01057v1 (3DCodeBench) ; lowpoly-props SPEC.md decision (no paid AI generation)
tags: text-to-3d, procedural code, cost, control

Generators produce organic shapes quickly but give little control over topology, budgets and style, cost money or credits per call, and produce one frozen mesh. Code-built props (an LLM writing Blender Python) are free to rerun, deterministic with seeds, parametric, exactly on budget and style, and editable as text; their weakness is complex organic forms (3DCodeBench's hardest classes were birds, crabs and dragonflies at 400+ lines of code) and floating or disconnected parts. For low-poly static props, simple forms dominate, so code wins on cost and consistency.

## bl.geonodes | Geometry Nodes
topic: Blender modeling
depth: 1
parent: bl
from_lead: When are Geometry Nodes better than Python for props?
sources: Blender manual modeling/geometry_nodes/introduction.rst
tags: geometry nodes, procedural, instancing
leads: Can Geometry Nodes scatter props for set dressing previews?

Geometry Nodes is a node-based modifier that processes meshes, curves, point clouds, volumes and instances; its node group receives the prior geometry at Group Input and passes a result to Group Output. It is ideal for artist-tweakable procedural assets with live parameters in the modifier panel, scattering instances, and procedural layouts. For an LLM, node trees are harder to author and verify than Python (BlenderGym found node-wiring code among the least executable), so Python with bmesh is the better default for agent-built props; Geometry Nodes suits interactive human tweaking.

## bl.geonodes.scatter | Previewing set dressing with instance scattering
topic: Game development
depth: 2
parent: bl.geonodes
from_lead: Can Geometry Nodes scatter props for set dressing previews?
sources: Blender manual modeling/geometry_nodes/instances.rst (index) ; perf.variety note
tags: scattering, instances, set dressing

Distribute Points on Faces plus Instance on Points with random rotation and scale previews how a handful of prop variants fills a scene, mirroring how they will be duplicated in Roblox. Instances share mesh data, like Roblox instancing of one mesh asset. This helps choose how many variants a prop needs before uploading any.

## bl.uv | UV mapping
topic: Blender texturing
depth: 0
parent: -
sources: Blender manual modeling/meshes/uv/unwrapping/introduction.rst, seams.rst, modeling/meshes/editing/uv.rst
tags: uv, unwrapping, seams, smart uv project
leads: When is unwrapping unnecessary? ;; Which projection suits hard-surface props?

Every face corner has UV coordinates mapping it into a 2D image. Unwrapping flattens the surface: mark seams (Ctrl-E, Mark Seam) where the UV map may be cut, unwrap, adjust, repeat; fewer seams means more stretch, more seams means more islands. Hide seams where they won't be seen. Projection operators: Smart UV Project (cuts by angle limit, projects each group along its average normal; good for mechanical and architectural objects), Cube, Cylinder and Sphere projection, Project from View, and Lightmap Pack (each face separately, for baking).

## bl.uv.collapse | Collapsed UVs for palette textures
topic: Blender texturing
depth: 1
parent: bl.uv
from_lead: When is unwrapping unnecessary?
sources: lowpoly-props lowpoly/palette.py, prop.py ; https://pixune.com/blog/low-poly-game-art-guide/
tags: palette, uv, flat colour

When every face is one flat colour, unwrapping is unnecessary: all of a face's UVs are set to the centre of its colour's swatch, so the face samples one texel colour regardless of size or orientation. This removes the slowest texturing step, scales to any number of props, makes recolouring a matter of editing the palette, and keeps every prop on the same texture. The lowpoly library does this from an integer face layer (lp_color) at finish time.

## bl.uv.gradient | Gradient swatches in a palette
topic: Blender texturing
depth: 2
parent: bl.uv.collapse
from_lead: Which projection suits hard-surface props?
sources: https://rocketbrush.com/blog/low-poly-art-in-games ; https://pixune.com/blog/low-poly-game-art-guide/
tags: gradient, palette, uv

A variant of the palette technique reserves some cells for gradients (for example dark-to-light vertical strips); mapping a face's UVs along a gradient strip by vertex height gives cheap vertical shading on tall props like trees or cliffs. It still uses the one texture but requires per-vertex UVs rather than a single swatch centre, and is more sensitive to mip bleeding.

## bl.tex | Blender texturing
topic: Blender texturing
depth: 0
parent: -
sources: Blender manual render/cycles/baking.rst ; sculpt_paint/vertex_paint/introduction.rst
tags: texturing, baking, vertex paint, color attributes
leads: How does texture baking produce game maps? ;; How do color attributes compare with textures?

Texturing in Blender covers material node trees (Principled BSDF), image textures mapped by UVs, texture painting, vertex painting into color attributes, and baking procedural or high-poly detail into images. For game engines the material must end up as textures the engine understands (for Roblox: colour, normal, roughness, metalness and emissive maps via SurfaceAppearance, or a single TextureID).

## bl.tex.bake | Render baking for game maps
topic: Blender texturing
depth: 1
parent: bl.tex
from_lead: How does texture baking produce game maps?
sources: Blender manual render/cycles/baking.rst
tags: baking, cycles, normal map, ambient occlusion
leads: Can baked ambient occlusion enrich palette props cheaply?

Cycles bakes shaders and lighting to an image texture (the active Image Texture node) or to a color attribute; it needs a UV map and uses render settings. Bake types: Combined, Ambient Occlusion, Shadow, Position, Normal, UV, Roughness, Emit, Environment, Diffuse, Glossy, Transmission, with direct/indirect and per-contribution toggles. Selected to Active bakes high-poly detail onto a low-poly mesh (normal maps); Bake from Multires bakes normals or displacement between multires levels. Typical game uses: base colour and normal maps for export, AO as a painting base, and lightmaps.

## bl.tex.ao | Baked AO into vertex colours for palette props
topic: Blender texturing
depth: 2
parent: bl.tex.bake
from_lead: Can baked ambient occlusion enrich palette props cheaply?
sources: Blender manual render/cycles/baking.rst (bake target can be a Color Attribute)
tags: ambient occlusion, vertex colour, palette
leads: Do vertex colours survive Open Cloud model uploads and glTF import?

Cycles can bake ambient occlusion straight into a color attribute, giving per-vertex darkening in crevices without any extra texture. Combined with a palette texture this would multiply the swatch colour if the engine multiplies vertex colours with the texture. Whether Roblox renders glTF COLOR_0 on MeshParts with a TextureID is the open question; if not, the alternative is darker palette swatches painted on recessed faces (what the lowpoly recipes already do with _dark shades).

## bl.tex.vcol | Color attributes (vertex colours)
topic: Blender texturing
depth: 1
parent: bl.tex
from_lead: How do color attributes compare with textures?
sources: Blender manual sculpt_paint/vertex_paint/introduction.rst
tags: vertex paint, color attribute
leads: Do vertex colours survive Open Cloud model uploads and glTF import?

Vertex Paint stores colour in a color attribute on the mesh, per vertex or per face corner; painting a vertex blends towards connected vertices. Color attributes feed materials through the Color Attribute node and display in Solid shading with the Attribute colour option. They need no image and no UVs, export to glTF as COLOR_0, and cost no texture memory, which makes them a zero-upload alternative to palettes when the engine supports them.

## bl.rig | Blender rigging
topic: Blender rigging
depth: 0
parent: -
sources: Blender manual animation/armatures/introduction.rst, bones/structure.rst, skinning/introduction.rst, skinning/parenting.rst
tags: armature, bones, rigging, skinning
leads: How do bones deform meshes? ;; Which parenting mode should a simple prop rig use? ;; How is a simple mesh rigged in Blender for Roblox?

An armature is an object made of bones, the controls that pose a mesh like a marionette's strings. Each bone has a head (root), body and tail (tip); its local Y axis runs root to tip and roll turns around it. Bones are edited in Edit Mode and posed in Pose Mode. Skinning links the mesh: either parent or constrain whole objects to bones (rigid, never deforming), or use an Armature modifier with vertex groups so bones deform vertices.

## bl.rig.deform | Bone deformation: envelopes and vertex groups
topic: Blender rigging
depth: 1
parent: bl.rig
from_lead: How do bones deform meshes?
sources: Blender manual animation/armatures/bones/structure.rst, skinning/parenting.rst
tags: envelopes, vertex groups, weights

A bone influences vertices either through its envelope (a distance around the bone defined by head and tail radii and a distance property) or through a vertex group named after the bone holding per-vertex weights. Only bones marked Deform create or use vertex groups. Weight painting edits those weights. Game engines, Roblox included, use vertex-group weights (skin weights), not envelopes, so envelopes must be converted to weights before export.

## bl.rig.parenting | Armature Deform parenting modes
topic: Blender rigging
depth: 2
parent: bl.rig.deform
from_lead: Which parenting mode should a simple prop rig use?
sources: Blender manual animation/armatures/skinning/parenting.rst
tags: automatic weights, bone heat, parenting
leads: How many bone influences per vertex does Roblox allow?

Ctrl-P, Armature Deform parents meshes to an armature and adds an Armature modifier. With Empty Groups creates empty vertex groups per deform bone for manual weighting; With Automatic Weights computes weights by the bone heat algorithm (easy but can mis-assign overlapping regions, needing manual fixes); With Envelope Weights converts envelope influence to weights. For a simple R1 prop (a swaying tree, a flag), Automatic Weights on a few bones is usually enough, then check by posing.

## bl.rig.influences | Bone influences per vertex for Roblox
topic: Creating assets for Roblox
depth: 3
parent: bl.rig.parenting
from_lead: How many bone influences per vertex does Roblox allow?
sources: https://create.roblox.com/docs/en-us/art/modeling/specifications.md ; https://create.roblox.com/docs/en-us/art/modeling/skin-a-simple-mesh.md
tags: skin weights, influences, export

At most four bones may influence a vertex. That is a stated requirement on Roblox's general specifications page, which also bans weights on the root bone. (Corrected 2026-12-21: this note used to credit the skinning guides, but they give no limit; and what the importer does with a fifth influence is not documented there.) Before export, limit total weights to four per vertex (Weight Paint, Weights, Limit Total) and normalise them. The deepest rig-specific rules for avatars come from the R15 specification and UGC validation.

## bl.rig.roblox | Rigging a simple mesh for Roblox
topic: Blender rigging
depth: 1
parent: bl.rig
from_lead: How is a simple mesh rigged in Blender for Roblox?
sources: https://create.roblox.com/docs/en-us/art/modeling/rigging.md ; Roblox rig-a-simple-mesh guide (index entry)
tags: r1, export, bones, animation

A simple R1 rig is one mesh with an armature: add bones along the parts that move, parent with Automatic Weights, check deformation in Pose Mode, then export the mesh and armature together (FBX or glTF with the armature included). Studio creates Bone instances from the armature and stores skin data in the MeshPart; animations are made in Studio's Animation Editor or imported. Static prop pipelines skip rigging entirely; a rigged prop costs more to render and can't use SLIM.
