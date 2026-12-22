# Roblox performance (as it bears on assets and scripts)

## perf | Roblox performance optimization
topic: Roblox development
depth: 1
parent: rbx.dev
sources: https://create.roblox.com/docs/en-us/performance-optimization/improve.md
tags: performance
leads: How does instancing reduce draw calls? ;; How does collision fidelity affect physics performance? ;; What drives asset memory usage? ;; What slows load times? ;; What are common script performance problems? ;; What makes Humanoids expensive? ;; What wastes network bandwidth?

Roblox's Improve performance guide groups problems by area: script computation, script memory, physics computation and memory, Humanoids, rendering, networking and replication, asset memory and load times, each with MicroProfiler scopes to confirm the cause (for example physicsStepped and worldStep for physics, Prepare and Perform for rendering, ProcessPackets for networking).

## perf.instancing | Instancing and draw calls
topic: Creating assets for Roblox
depth: 2
parent: perf
from_lead: How does instancing reduce draw calls?
sources: https://create.roblox.com/docs/en-us/performance-optimization/improve.md
tags: draw calls, instancing, rendering, palette
leads: How should seeded variations be reused to keep instancing?

Draw calls carry significant overhead; Render Stats (Shift+F2) shows the count. The engine instances identical meshes into one draw call when they share the same MeshContent and either identical SurfaceAppearances or, without one, identical TextureContent; with neither, identical materials. A classic miss is importing a whole scene at once, which gives duplicate meshes separate asset IDs; Roblox recommends uploading each mesh once and duplicating in Studio (Packages help reuse). Decals, textures and particles batch poorly and add draw calls.

## perf.variants | Seeded variations versus instancing
topic: Creating assets for Roblox
depth: 3
parent: perf.instancing
from_lead: How should seeded variations be reused to keep instancing?
sources: derived from the instancing rule in improve.md and the lowpoly-props recipe design
tags: variations, instancing, procedural
leads: How many variants does a scene need before repetition shows?

Every seed of a procedural recipe produces a distinct mesh asset, and distinct meshes can't instance. A shared palette texture keeps TextureContent identical, but MeshContent still differs per variant. The efficient pattern is a small set of variants per prop (for example three to five trees), each uploaded once, then duplicated, rotated and scaled in Studio to fill a scene; rotation and uniform scale don't break instancing because the mesh asset is the same. Scale changes during gameplay are a different matter: they rebuild FastClusters.

## perf.variety | Perceived variety from few variants
topic: Game development
depth: 4
parent: perf.variants
from_lead: How many variants does a scene need before repetition shows?
sources: general environment-art practice (modular kits, set dressing)
tags: environment art, variety, set dressing
answers: How many seeded variants of a prop does a scene need before repetition stops being noticed?

Environment artists hide repetition with placement rather than unique meshes: random yaw rotation, small uniform scale changes (roughly 0.8 to 1.2), clustering in odd-numbered groups, mixing two or three variants, and breaking silhouettes with secondary props. Three to five variants per common prop type is a frequent working number; repetition is most visible in regular grids and at the same distance from the camera.

## perf.collision | Collision fidelity and physics cost
topic: Creating assets for Roblox
depth: 2
parent: perf
from_lead: How does collision fidelity affect physics performance?
sources: https://create.roblox.com/docs/en-us/performance-optimization/improve.md
tags: collision, physics, memory
leads: What is adaptive timestepping?

Physics cost grows with the number and complexity of simulated assemblies, constraint counts, step frequency and collision precision. Mitigations: anchor anything that doesn't need simulation; keep adaptive stepping; minimise constraints and self-collision; use Box for small or non-interactable meshes, Box or Hull for small to medium, invisible-part custom collisions for large complex meshes. Collision geometry is stored in memory even when collisions are off, so non-colliding parts should still use Box or Hull. Default and Precise fidelity use much more memory (watch PhysicsParts). For pure decoration set CanCollide, CanTouch and CanQuery false. The Explorer property filter CollisionFidelity=PreciseConvexDecomposition finds the expensive meshes.

## perf.timestep | Adaptive physics timestepping
topic: Roblox platform
depth: 3
parent: perf.collision
from_lead: What is adaptive timestepping?
sources: https://create.roblox.com/docs/en-us/performance-optimization/improve.md
tags: physics, timestep

By default physics runs in adaptive mode, stepping each mechanism at 60, 120 or 240 Hz depending on its complexity. A fixed mode forces 240 Hz (four steps per frame) for accuracy at a large CPU cost. Anchored static props don't participate, which is the main reason static environment art should be anchored.

## perf.memory | Asset memory usage
topic: Creating assets for Roblox
depth: 2
parent: perf
from_lead: What drives asset memory usage?
sources: https://create.roblox.com/docs/en-us/performance-optimization/improve.md
tags: memory, textures, streaming, duplication
leads: How does instance streaming work? ;; What are trim sheets?

Biggest lever: instance streaming. Other issues: uploading the same asset several times (separate IDs load separately), missed reuse, audio, and high-resolution textures. GPU memory depends on pixel count, not file size: 1024x1024 uses four times the memory of 512x512; uploads are transcoded to a fixed format, so fewer bytes per pixel or stripping alpha doesn't help. Guidance: most images need at most 512x512 and minor ones under 256x256; reuse one texture and tint it with SurfaceAppearance.Color instead of uploading colour variants; use trim sheets for maps and sprite sheets for UI (ImageRectOffset/ImageRectSize). The Importer doesn't de-duplicate meshes, so import assets individually, not whole maps.

## perf.trimsheet | Trim sheets and atlases
topic: Blender texturing
depth: 3
parent: perf.memory
from_lead: What are trim sheets?
sources: https://create.roblox.com/docs/en-us/performance-optimization/improve.md ; Roblox Beyond the Dark resource (index entry)
tags: textures, trim sheet, atlas, uv
leads: How is a palette atlas different from a trim sheet?

A trim sheet is a texture laid out in horizontal (or vertical) strips of reusable surface detail, such as mouldings, panels and edges, that many meshes UV-map onto, so one texture serves a whole architecture set. An atlas packs several assets' textures into one image. Both raise texture reuse, cut memory, and keep TextureContent identical across meshes.

## perf.palette | Palette atlas as an extreme trim sheet
topic: Blender texturing
depth: 4
parent: perf.trimsheet
from_lead: How is a palette atlas different from a trim sheet?
sources: lowpoly-props design; low-poly art practice
tags: palette, low-poly, uv
leads: How do mipmaps affect small palette swatches?

A palette atlas is a tiny texture of flat colour swatches; every face's UVs collapse to a swatch centre, so the mesh needs no unwrapping and the colour is constant per face. It is the low-poly limit of the trim-sheet idea: one image (often 64 to 256 px) for an entire game, trivially recoloured by editing the image, and identical TextureContent across every prop. Costs: colour changes need the swatch to exist in the palette, and gradients need dedicated gradient swatches.

## perf.mipmaps | Mipmaps and palette swatch bleeding
topic: Blender texturing
depth: 5
parent: perf.palette
from_lead: How do mipmaps affect small palette swatches?
sources: general GPU texture-sampling behaviour; Roblox texture streaming note in texture specifications
tags: mipmaps, filtering, palette

GPUs sample smaller mip levels for distant or small-on-screen surfaces; each mip halves resolution, so a 256 px palette with 32 px swatches keeps swatches distinct down to the 8 px mip (swatches become 1 px), after which neighbouring colours average together. Roblox also streams textures low-mip first. Mitigations: larger swatches, a gutter of duplicated colour around each swatch, sampling at swatch centres, and grouping similar colours next to each other so any bleed is subtle.

## perf.loadtimes | Load times
topic: Roblox development
depth: 2
parent: perf
from_lead: What slows load times?
sources: https://create.roblox.com/docs/en-us/performance-optimization/improve.md
tags: loading, replicatedstorage, serverstorage, streaming

Before play, the client receives ReplicatedFirst, ReplicatedStorage, initial Workspace and preloaded assets. Problems: streaming off; bloated ReplicatedStorage (everything there replicates to every client on join); heavy ReplicatedFirst; over-using ContentProvider:PreloadAsync (never preload all of Workspace); heavy startup LocalScripts. Keep large models and audio in ServerStorage and move them to the client when needed. This is why a prop library belongs in ServerStorage rather than ReplicatedStorage.

## perf.scripts | Script computation and memory
topic: Roblox scripting
depth: 2
parent: perf
from_lead: What are common script performance problems?
sources: https://create.roblox.com/docs/en-us/performance-optimization/improve.md
tags: luau, runservice, memory leaks
leads: How does Parallel Luau work? ;; What is native code generation?

Luau runs synchronously on the main thread until it yields. Costly patterns: deep serialisation or cloning of large tables, and expensive work on every RunService frame event (PreAnimation, PreRender, PreSimulation, PostSimulation, Heartbeat). Fixes: run per-frame code only when essential, split work with task.wait(), use Parallel Luau for work that doesn't touch the data model, enable native code generation for hot server scripts, and profile with debug.profilebegin/profileend. Memory leaks: connections keep callbacks and referenced values alive; Player objects and characters aren't destroyed automatically when users leave unless Workspace.PlayerCharacterDestroyBehavior is enabled; tables keyed by player must be cleaned on PlayerRemoving. Watch LuaHeap, InstanceCount and PlaceScriptMemory in the Developer Console.

## perf.humanoid | Humanoid cost
topic: Roblox scripting
depth: 2
parent: perf
from_lead: What makes Humanoids expensive?
sources: https://create.roblox.com/docs/en-us/performance-optimization/improve.md
tags: humanoid, npc, animation, fastcluster

Humanoids are expensive; disable unused HumanoidStateTypes; static NPCs should use an AnimationController instead; play NPC animations on the client; pool NPCs instead of respawning; spawn only near players; update Motor6D.Transform rather than C0/C1 for procedural animation; avoid size or scale changes at runtime (they rebuild FastClusters; long updateInvalidatedFastClusters tags over 4 ms are a symptom). Moving skinned MeshParts in a Model without a Humanoid force spatial FastCluster rebuilds; embedding a Humanoid makes one unified cluster. Playing on the client is advice for many NPCs; a clip that every player must see together still has to start on the server (see rbx.anim.playback).

## perf.network | Networking and replication
topic: Roblox scripting
depth: 2
parent: perf
from_lead: What wastes network bandwidth?
sources: https://create.roblox.com/docs/en-us/performance-optimization/improve.md
tags: networking, remotes, replication, tweens

Costs: too much or too frequent RemoteEvent/RemoteFunction traffic, sending whole data sets instead of deltas, creating or destroying large instance trees on the server (they replicate), leftover Animation Editor metadata in rigs, and server-side TweenService (replicates every frame and jitters). Fixes: send only changes at low frequency, chunk large trees, strip animation metadata, create visual effects and tweens on the client.

## perf.rendering | Other rendering costs
topic: Roblox development
depth: 2
parent: perf
from_lead: How does instancing reduce draw calls?
sources: https://create.roblox.com/docs/en-us/performance-optimization/improve.md
tags: rendering, shadows, transparency, culling

Beyond draw calls: dense object clusters, triangle-heavy scenes and many RenderFidelity Precise meshes, shadow-casting lights and many small shadowed parts (disable CastShadow on small or distant parts; shadows switch off below graphics quality 4), transparency overdraw, and too many parts in one Model with FastCluster. The engine already does frustum and occlusion culling; room or portal systems can cull further indoors. SLIM (Model.LevelOfDetail = SLIM with streaming) renders lightweight distant meshes.
