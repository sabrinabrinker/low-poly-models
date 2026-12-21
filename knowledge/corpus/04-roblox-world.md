# Roblox world systems: SLIM, streaming, procedural models

## slim | SLIM (Scalable Lightweight Interactive Models)
topic: Roblox development
depth: 2
parent: asset.lod
from_lead: What is SLIM and how does it treat distant models?
sources: https://create.roblox.com/docs/en-us/workspace/streaming/slim.md
tags: slim, lod, streaming, performance
leads: How should props be grouped for SLIM? ;; How does instance streaming work? ;; What causes z-fighting in composites?

SLIM generates cloud-transcoded, composited, multi-LOD representations of Models and platform avatars, so streamed-out models stay visible as cheap stand-ins and many parts collapse into fewer draw calls. Prerequisites: Workspace.StreamingEnabled true, the place saved to Roblox (not a local file) and Team Create enabled. Enable per model with Model.LevelOfDetail = SLIM (replacing the legacy StreamingMesh). Rendering zones by distance: near, full instances; next, full instances but SLIM composite when more efficient; further, instances streamed out with a minimal placeholder and SLIM rendering; furthest, not rendered. Supported: static, fully anchored models of Parts, MeshParts, Decals, Textures, SurfaceAppearance, PartOperations and SpecialMeshes, moved only via MoveTo/PivotTo on the root. Excluded: models changed at runtime, animated or physics models, Humanoids (NPCs not yet supported), runtime-generated models, Scale 0, ParticleEmitters. Debug with SlimTintMode (LOD, DataModelState, TranscoderStatus).

## slim.grouping | Grouping props for SLIM
topic: Creating assets for Roblox
depth: 3
parent: slim
from_lead: How should props be grouped for SLIM?
sources: https://create.roblox.com/docs/en-us/workspace/streaming/slim.md
tags: slim, set dressing, props

Do group many nearby models under one SLIM-enabled model, group spatially, and use SLIM on large or gameplay-important models. Don't enable SLIM on thousands of individual models, don't group far-apart models, and don't use it on small insignificant props that needn't be seen from afar. For a prop pipeline this means: keep each prop a plain Model; when set-dressing an area (a forest clearing, a village street), put that area's props under one parent Model and set SLIM on the parent.

## slim.zfight | Z-fighting and UV shifts in SLIM composites
topic: Creating assets for Roblox
depth: 3
parent: slim
from_lead: What causes z-fighting in composites?
sources: https://create.roblox.com/docs/en-us/workspace/streaming/slim.md
tags: slim, z-fighting, uv

Coplanar or overlapping faces between parts flicker in composites; moving parts apart by even 0.01 studs fixes it. SLIM regenerates UVs during transcoding, so default-material tiling can shift; important surfaces should use custom textures via SurfaceAppearance. Unions (PartOperation) may render wrongly and can be split into their own model. Low-poly props built from overlapping closed pieces should avoid exactly coplanar touching faces for the same reason.

## streaming | Instance streaming
topic: Roblox development
depth: 3
parent: slim
from_lead: How does instance streaming work?
sources: https://create.roblox.com/docs/en-us/performance-optimization/improve.md ; https://create.roblox.com/docs/en-us/workspace/streaming/slim.md
tags: streaming, memory, load times
leads: What are model streaming modes?

Instance streaming loads only the part of Workspace near the player and streams the rest in as they move; it is on by default for new places and is the biggest lever on client memory and join time. Aggressiveness is tuned with Workspace.StreamingMinRadius and StreamingTargetRadius, and by limiting ModelStreamingMode.Persistent. Scripts must tolerate Workspace instances that aren't present on the client yet (use WaitForChild or events rather than assuming).

## streaming.modes | Model streaming modes
topic: Roblox scripting
depth: 4
parent: streaming
from_lead: What are model streaming modes?
sources: https://create.roblox.com/docs/reference/engine/enums/ModelStreamingMode.md
tags: streaming, modelstreamingmode

Model.ModelStreamingMode only matters with streaming on. Default (subject to change). Atomic: the model and all descendants stream together, in when any descendant BasePart is eligible, out when all are. Persistent: sent as one unit soon after join, before Workspace.PersistentLoaded fires, and never streamed out (use sparingly; it defeats streaming's memory savings). PersistentPerPlayer: persistent for players added with Model:AddPersistentPlayer(), Atomic for everyone else. Nonatomic: descendants are sent except part descendants; nonatomic models not under parts are sent during loading. A single-MeshPart prop is effectively atomic; multi-part props whose scripts expect every part should be Atomic.

## procmodel | ProceduralModel (Roblox-native procedural models)
topic: Roblox development
depth: 2
parent: rbx.mcp.tools
from_lead: How do generate_mesh and generate_procedural_model compare with Blender-made assets?
sources: https://create.roblox.com/docs/en-us/parts/procedural-models.md
tags: procedural, generator, attributes
leads: When should a prop be a ProceduralModel instead of a Blender mesh?

A ProceduralModel is a Model driven by a generator ModuleScript (its Generator property) that defines Attributes (parameter defaults) and OnGenerate(params, targetContainer). params holds Attributes, Size (normalised to scale 1) and a Pause method for yielding. Changing Size or attributes marks the model dirty; regeneration happens later in the frame, results go into a GeneratedFolder, are positioned with PivotTo, rescaled with ScaleTo when Scale isn't 1, and undo waypoints group them with the triggering change. Works at edit time and at runtime; generators can nest; too much work without Pause triggers a Script Timeout. Creator Store procedural models are sandboxed (needs RunServerScript, CreateInstances, Basic capabilities). Limits: not inside Actors, can't become packages, joints from Joint Surfaces aren't kept.

## procmodel.vs-mesh | ProceduralModel versus Blender-made mesh props
topic: LLM-first game development
depth: 3
parent: procmodel
from_lead: When should a prop be a ProceduralModel instead of a Blender mesh?
sources: derived from procedural-models.md, improve.md (instancing, draw calls) and meshes.md
tags: procedural, meshes, trade-offs

ProceduralModels shine for objects whose structure depends on size or parameters at edit time or runtime (stairs, fences, tables with chairs, bridges), need no upload, and stay editable in Studio. They are built from parts, though, so a detailed prop becomes many parts, each a potential draw call and physics body, and they can't be packages. A Blender mesh prop is one MeshPart with one texture, instances perfectly when duplicated, and can be any shape, but its parameters are frozen at export and every variant is a permanent upload. Rule of thumb: parametric structural props as ProceduralModels; organic, detailed or massively repeated props as meshes.
