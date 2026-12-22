# Follow-up leads (second recursive pass)

## asset.vcol-import | Vertex colours through the Studio Importer
topic: Creating assets for Roblox
depth: 3
parent: asset.vertexcolor
from_lead: Do vertex colours survive Open Cloud model uploads and glTF import?
sources: https://create.roblox.com/docs/en-us/art/modeling/3d-importer.md ; https://create.roblox.com/docs/en-us/art/blender.md (Vertex painting)
tags: vertex colour, importer, gltf, fbx, color attribute
leads: How can a pipeline test vertex colours without a permanent upload?

The 3D Importer documents vertex colour support for .fbx and .gltf (alongside hierarchies, PBR textures, cages, rigs and animation) and has an Ignore Vertex Colors setting, off by default. Roblox's Blender guide recommends vertex painting for lightweight stylised colour that saves texture memory and draw calls, often combined with default materials, MaterialVariants or SurfaceAppearance; the colour attribute should use the Vertex domain and Color data type. What the docs don't state: whether Open Cloud's Model upload path (used by the MCP pipeline) keeps vertex colours the same way the interactive Importer does, and how they combine with a MeshPart.TextureID. Those need an experiment.

## asset.vcol-test | Testing vertex colours without a permanent upload
topic: Creating assets for Roblox
depth: 4
parent: asset.vcol-import
from_lead: How can a pipeline test vertex colours without a permanent upload?
sources: derived from 3d-importer.md, rbx.mcp.moderation and rbx.mcp.minimise-uploads notes
tags: experiment, uploads, vertex colour

Every upload creates a permanent asset, so test once with a single tiny mesh: a cube with each face a different vertex colour, exported as GLB with COLOR_0 and no texture. Import it with the interactive 3D Importer (which shows a preview before anything is created) and inspect the preview; only if the colours show there is one uploaded test asset worth spending. If vertex colours work, a game could skip the palette image entirely, recolour per face in Blender, and keep instancing (identical meshes, no texture), at the cost of recolouring meaning re-export rather than editing one image.

## asset.cages | Cage mesh rules
topic: Creating assets for Roblox
depth: 2
parent: asset.specs
from_lead: What are the cage mesh rules?
sources: https://create.roblox.com/docs/en-us/art/modeling/specifications.md
tags: cages, layered clothing, wraplayer, wraptarget, rigging specs

Inner and outer cages are non-rendered meshes that define a mesh's inner and outer surfaces for WrapLayer (clothing that deforms) and WrapTarget (bodies that clothing wraps onto). Names must be <Mesh>_InnerCage and <Mesh>_OuterCage; targets that don't deform need only an outer cage; never delete cage vertices or edit cage UVs; keep faces evenly sized and symmetric. Character models need an outer cage to wear layered accessories. The same specification page sets rig rules: frozen transforms (scale 1, rotation 0), root at the origin with no influences, symmetric weights where possible, at most 4 influences per vertex, and one animation track per export. Static props need none of this.

## bl.facelayer | Carrying per-face data to UVs
topic: Blender modeling
depth: 2
parent: bl.bmesh
from_lead: How are custom face attributes carried through to UVs?
sources: lowpoly-props lowpoly/prop.py ; Blender Python API (BMesh layers, mesh attributes)
tags: bmesh layers, face attributes, uv, palette

bmesh custom layers (faces.layers.int.new("lp_color")) attach data to each face and survive bmesh operations that copy face data (extrude, inset, bevel copy attributes from source faces; newly created faces from scratch need explicit values). At finish, each face's colour index is converted to UV coordinates on every loop (corner) of that face via the UV loop layer, then the bmesh is written to the Mesh, where the layer also persists as an integer face attribute. Keeping the colour as a face attribute rather than only as UVs means a palette layout change only rewrites UVs, and checks can detect faces with no colour assigned.

## rbx.scriptsync | Script Sync folder mapping
topic: Roblox development
depth: 2
parent: rbx.mcp.harness
from_lead: How does Script Sync map folders to services?
sources: https://create.roblox.com/docs/en-us/scripting/sync.md
tags: script sync, files, git, lsp
leads: How do Script Sync and Rojo split responsibility for assets?

Right-click folders in the Explorer, Script Sync, Sync with Directory, and pick a local folder; children sync automatically and syncing resumes when the place reopens. On disk: name.luau is a ModuleScript, name.server.luau a Script with RunContext Server, name.client.luau Client, name.local.luau a LocalScript, name.legacy.luau Legacy, name.plugin.luau Plugin, a directory is a Folder, and name/init.*.luau is a script with children. Only Scripts, LocalScripts, ModuleScripts and Folders sync; models, parts, attributes and tags are ignored (don't sync scripts that carry attributes or tags). Limits: 10,000 scripts per top-level synced instance and 128 top-level instances. Conflicts open a Keep Studio or Keep Disk dialog. Works with Team Create; external debugging isn't possible. Recommended tools: Luau Language Server plus its Studio companion plugin, selene, StyLua.

## rbx.sync-vs-rojo-assets | Script Sync, Rojo and where assets live
topic: Roblox development
depth: 3
parent: rbx.scriptsync
from_lead: How do Script Sync and Rojo split responsibility for assets?
sources: https://create.roblox.com/docs/en-us/scripting/sync.md ; https://create.roblox.com/docs/en-us/projects/rojo.md
tags: workflow, assets, git, source of truth

Script Sync puts only code in Git; Rojo partially managed does the same; Rojo fully managed puts models and images in Git as well. For a Blender prop pipeline, the natural split is: Blender recipes, palettes, sidecar metadata and Luau helper scripts in Git; GLBs regenerated from recipes (not committed); meshes and images as uploaded assets referenced by ID; placed props in the place file, edited with Team Create. This avoids binary churn in Git while keeping every prop reproducible.

## rbx.agentcontext | Agent context files for a Roblox game
topic: LLM-first game development
depth: 2
parent: rbx.mcp.harness
from_lead: What makes a good agent context file for a game?
sources: https://create.roblox.com/docs/en-us/ai/coding-harness.md (starter project's WAVE_SURVIVAL.md) ; https://create.roblox.com/docs/en-us/scripting/locations.md
tags: context, agents, design document, claude.md

Roblox's coding-harness starter gives the agent a game-specific Markdown brief (WAVE_SURVIVAL.md) and builds the game one tested phase at a time. A good context file states the game's goal and core loop, the architecture (single client and server entry scripts, ModuleScripts with start(), CollectionService tags), where things live (ReplicatedStorage, ServerStorage library, synced folders), naming and typing rules (--!strict), modern APIs to prefer (from the best-practices list), phase-by-phase milestones each with a testable outcome, and what needs human approval (uploads, publishing, Robux, permissions). Roblox's Planning Mode produces a similar mini design document.

## rbx.insertasset | insert_asset for models and packages
topic: Roblox MCP
depth: 2
parent: rbx.mcp.tools
from_lead: How does insert_asset handle models and packages?
sources: Roblox Studio MCP insert_asset tool description (this session)
tags: insert_asset, models, packages, meshes

insert_asset(assetId, assetName, assetType, parentPath, datamodel_type Edit) loads an asset by numeric ID, validates it and places it, named by assetName. Supported types: Model, Package, Mesh, MeshPart, Image or Decal (both insert as a Decal), Audio, Video, Animation; assetType skips the metadata lookup. It targets the Edit data model even during a playtest (changes persist after the playtest but the running test doesn't see them). parentPath defaults to Workspace. An uploaded GLB Model arrives as a Model (or a MeshPart for single meshes), which is why the lowpoly placement script wraps results in a Model before repairing.

## rbx.playtestqa | Playtest input tools for automated QA
topic: LLM-first game development
depth: 2
parent: rbx.mcp.tools
from_lead: How do playtest input tools support automated QA?
sources: Roblox Studio MCP tool descriptions (start_stop_play, character_navigation, user_keyboard_input, user_mouse_input, get_console_output, screen_capture) ; https://devforum.roblox.com/t/studio-mcp-server-updates-and-external-llm-support-for-assistant/4415631
tags: qa, playtest, automation, input

An external agent can run a scripted playtest: start_stop_play to enter play mode (check get_studio_state first and reset if the state is unexpected), character_navigation to walk the character to a position or instance (speed 0.1 to 10x, Client data model), user_keyboard_input for ordered keyDown, keyUp, keyPress, textInput and wait steps, user_mouse_input for clicks, run_script_in_play_mode for scripted checks with structured logs, errors and duration, get_console_output for logs, and screen_capture for visual checks. For props this enables collision tests: walk into a placed prop and confirm the character is blocked (Hull or Box collision) or passes through (decorative CanCollide false).

## rbx.mcpsubagent | The Studio MCP subagent tool
topic: Roblox MCP
depth: 2
parent: rbx.mcp.tools
from_lead: What does the subagent tool do?
sources: Roblox Studio MCP subagent tool description (this session)
tags: subagent, explore, delegation

subagent launches an autonomous Studio-side assistant with restricted tools and returns a single text summary; there is no back-and-forth and no nesting. Types listed: explore (search scripts and the data model, run Luau queries to understand architecture), screen_capture and unit_test. It moves exploration work and its tool output out of the calling agent's context, the same trade as Claude Code subagents: cheaper context for the caller, at the cost of receiving only a summary.

## rbx.permscope | Experience-specific versus default MCP permissions
topic: Roblox MCP
depth: 3
parent: rbx.mcp.permissions
from_lead: How do experience-specific permissions differ from defaults?
sources: rbx-permissions skill (Studio MCP, December 2026)
tags: permissions, upload_directories, has_own_permissions, defaults
leads: Why can upload_directories stay empty after the user adds folders?

MCP permissions belong to the MCP connection, not Studio's Assistant, and are set under Start Page, MCP, Permissions, either per experience or as a default. Experiences the user owns directly follow the default until they get their own settings; get_permissions reports has_own_permissions (false means it follows the default). get_permissions() covers the open experience; get_permissions(experience_id) any experience; an unsaved place returns PLACE_NOT_PUBLISHED. Agents may request changes with request_permission_change (narrowest change, one-sentence reason, never repeat a declined request); changing the default affects every experience that follows it. Uploads need the file inside a directory listed in upload_directories, and the agent must never copy or move the file to get around that.

## rbx.uploaddirs | Why upload_directories can stay empty
topic: Roblox MCP
depth: 4
parent: rbx.permscope
from_lead: Why can upload_directories stay empty after the user adds folders?
sources: rbx-permissions skill ; this session's get_permissions results (upload_directories [] before and after a successful upload, 2026-12-21)
tags: troubleshooting, uploads, permissions

Observed: it can stay [] even when the folders are shared and uploads from them succeed, so test with the upload itself, not this field. Folders are shared once under Start Page, MCP, Permissions, Local File Access, above the per-experience list. If the upload is really refused ("not a file or inside a directory shared with the Assistant"), likely causes are: the setting wasn't saved; or the folder added is a parent or sibling that doesn't contain the file path the tool checks. The fix is for the user to add the repository's exports and games folders there and save.

## bl.lighting | Lighting that supports faceted art
topic: Game development
depth: 4
parent: bl.lowpoly-look
from_lead: How do lighting choices support faceted art?
sources: https://create.roblox.com/docs/en-us/environment/lighting.md ; https://gamedeveloper.com/design/how-to-make-low-poly-look-good
tags: lighting, shadows, colorshift, low-poly

Faceted art reads through value contrast between faces, so a strong directional key light at an angle (not overhead noon) is the main tool. In Roblox: Lighting.ClockTime and GeographicLatitude set the sun angle; Brightness and ExposureCompensation set contrast; Ambient and OutdoorAmbient tint shadowed faces (cool ambient against warm sun gives the classic low-poly look); ColorShift_Top and ColorShift_Bottom tint faces toward and away from the sun, which mimics hue-shifted palette ramps; GlobalShadows and ShadowSoftness (Realistic style only, 0 hard to 1 soft) control shadow edges; LightingStyle Realistic or Soft chooses modern versus flat retro shading; EnvironmentDiffuseScale controls ambient from the sky. Preview props in Blender under similar sun angles so palette values are judged in comparable light.

## llm.emeans | e-means clustering (Meta FAIR, 2026)
topic: LLM-first game development
depth: 8
parent: llm.communities
from_lead: Which clustering algorithm suits embedding corpora at scale?
sources: https://arxiv.org/html/2611.09501v2 ; https://raw.githubusercontent.com/facebookresearch/faiss/main/contrib/e_means/README.md ; https://github.com/facebookresearch/faiss/releases/tag/v1.16.0 ; https://e-means.github.io/ ; https://alphasignal.ai/deep_dive/meta-fixes-rags-huge-clustering-bottleneck-with-e-means
tags: e-means, k-means, clustering, faiss, ema, revival
leads: How can e-means principles refine a small knowledge graph?

"e-means: outperforming k-means (in one-tenth the epochs)" (Bessa, Mazaré, Szilvasy, Cabannes, Touvron, Picard, Douze, Jégou; arXiv 2611.09501, November 2026), shipped in Faiss 1.16.0 as contrib/e_means. It replaces Lloyd k-means with mini-batch passes where each centroid is a ratio of exponential moving averages of batch sums and counts (c = S/N), with a cosine-annealed step size from alpha0 down to 0.1 alpha0. Every 5 batches it revives useless centroids: by default each cluster tracks a removal cost (how much error rises if its points go to their second-nearest centroid) and its long axis (Oja's rule); cheap clusters (cost under 0.3 times the median, or zero) are moved to split the cluster with the longest axis along that axis. A final step relabels and sets each centroid to the exact mean of its last-epoch points. Variants: spherical (unit-norm inputs, dot-product assignment) and balanced (per-cluster dual biases). Results: matching Flash-KMeans error in 0.7 to 1.6 epochs with 13 to 102 times GPU speedups; without revival, ablation error rises 2.6%. Limits: scaling laws fit on one dataset, high-dimensional data, offline snapshots only; third-party notes report mass-based revival can lose a global optimum.

## llm.emeans-kg | Applying e-means principles to this knowledge graph
topic: LLM-first game development
depth: 9
parent: llm.emeans
from_lead: How can e-means principles refine a small knowledge graph?
sources: this repository's knowledge/kg.py (emeans command) ; https://arxiv.org/html/2611.09501v2
tags: e-means, refinement, topics, gaps, redundancy

At about 160 notes, e-means's speed is irrelevant; its principles still help. Spherical clustering of note embeddings gives centroid topics that complement graph communities; cost-based revival exposes structure: a cluster with low removal cost is redundant (its notes are nearly as close to another centroid, so the topics could merge), and a cluster with a long axis spans two subtopics that should be split. Finalising centroids as exact means gives stable representatives. Running several seeds and measuring agreement shows which topic boundaries are real. Applied to research, redundant clusters suggest consolidating notes and long-axis or tiny clusters suggest where new research leads are needed.
