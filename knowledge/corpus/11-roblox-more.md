# More Roblox: Luau performance and types, packages, best practices, economics

## rbx.parallel | Parallel Luau
topic: Roblox scripting
depth: 3
parent: perf.scripts
from_lead: How does Parallel Luau work?
sources: https://create.roblox.com/docs/en-us/scripting/multithreading.md
tags: parallel luau, actors, threads, task.desynchronize
leads: Which APIs are safe in parallel phases? ;; How do actors communicate?

Scripts run serially by default. To run in parallel, place scripts under separate Actor instances; scripts under the same Actor still run serially relative to each other. Code enters a parallel phase with task.desynchronize() and returns with task.synchronize(), or uses RBXScriptSignal:ConnectParallel() for callbacks. require() can't be called in a parallel phase. Typical pattern: serial setup, parallel compute (raycasts, generation maths), serial writes to the data model. Use more Actors than cores for load balancing (for example 64 for per-player hit validation), split by logical unit, and avoid long unyielding computations even in parallel.

## rbx.parallel.safety | Thread safety levels
topic: Roblox scripting
depth: 4
parent: rbx.parallel
from_lead: Which APIs are safe in parallel phases?
sources: https://create.roblox.com/docs/en-us/scripting/multithreading.md
tags: thread safety, parallel, api

Each API member has a level: Unsafe (no read, write or call in parallel; the default when unspecified), Read Parallel (read only), Local Safe (usable within the same Actor; others may read but not write), Safe (read and write). The engine detects and blocks unsafe accesses. Most data model instances can be read in parallel, but modifying instances generally needs a serial phase; for example Terrain:WriteVoxels must be called after task.synchronize().

## rbx.parallel.comm | Cross-actor communication
topic: Roblox scripting
depth: 4
parent: rbx.parallel
from_lead: How do actors communicate?
sources: https://create.roblox.com/docs/en-us/scripting/multithreading.md
tags: actor messaging, sharedtable

Actor messaging: Actor:SendMessage(topic, ...) asynchronously, received with BindToMessage (serial) or BindToMessageParallel; only scripts under an actor can receive. SharedTable: a table shared across actors without copying, with atomic updates immediately visible to all actors and cheap structural-sharing clones. Direct data model communication through properties or attributes works but forces frequent synchronisation. Roblox's procedural terrain example clones a worker script into 32 actors and sends each chunk's coordinates and a shared seed.

## rbx.native | Native code generation
topic: Roblox scripting
depth: 3
parent: perf.scripts
from_lead: What is native code generation?
sources: https://create.roblox.com/docs/en-us/luau/native-code-gen.md
tags: native, --!native, @native, performance
leads: How does strict type checking work?

--!native at the top of a script (or @native on one function) compiles Luau to machine code when profitable; supported for server scripts and client scripts on Android only. Best for numeric work on tables and buffers called often; top-level code gains little. Costs: compile time at server start, extra memory, and a per-game native code size limit (check with debug.dumpcodesize()). Deoptimisers: getfenv/setfenv, built-ins called with non-numeric arguments, and arguments that contradict type annotations. Annotate Vector3 parameters so specialised vector code is generated. Limits: 64K instructions per block, 32K blocks per function, 1 million instructions per module. The Script Profiler marks native functions with <native>.

## rbx.types | Luau type checking
topic: Roblox scripting
depth: 1
parent: rbx.luau
from_lead: How does strict type checking work?
sources: https://create.roblox.com/docs/en-us/luau/type-checking.md ; https://luau.org/typecheck
tags: types, --!strict, generics, annotations
leads: Why do types help agents write correct Luau?

Modes per script: --!nocheck, --!nonstrict (default: only annotated variables are checked, the rest are any) and --!strict (all inferred types checked), with a place-wide default in Workspace.LuauTypeCheckMode. Annotations: local x: number, optional T?, literal types, casts with ::, function signatures (x: number) -> number, table types {T} and {[K]: V}, unions and intersections, typeof() for inferred types, generics type List<T> = {T} and generic functions, and export type in ModuleScripts. Roblox classes, datatypes and enums are types (Part, BrickColor, Enum.Material). Mismatches surface in the Script Editor and Script Analysis window.

## rbx.types.agents | Why types help agents write correct Luau
topic: LLM-first game development
depth: 2
parent: rbx.types
from_lead: Why do types help agents write correct Luau?
sources: https://create.roblox.com/docs/en-us/luau/type-checking.md ; https://create.roblox.com/docs/en-us/luau/native-code-gen.md ; roblox-dev:luau-strict-typing skill
tags: strict mode, verification, agents

Strict types turn many runtime errors (nil instances from FindFirstChild, wrong argument types, misspelled fields) into static warnings an agent can read before running code, the same cheap deterministic feedback that benchmarks show matters most. Types also speed native code. Typical friction: FindFirstChild returns Instance?, so narrow with if checks or :: casts; WaitForChild returns Instance and needs casting to the expected class.

## rbx.packages | Packages
topic: Creating assets for Roblox
depth: 1
parent: rbx.dev
from_lead: How do Packages support asset reuse?
sources: https://create.roblox.com/docs/en-us/projects/assets/packages.md
tags: packages, reuse, versioning, auto-update
leads: Should pipeline props be packages?

A package is an object hierarchy converted with Convert to Package; a PackageLink child marks each copy (deleting or moving it turns the copy back into a normal object). Packages give version history, diffs (visual, properties, scripts), permissions (Use & View or Edit for users, groups and games by universe ID), mass update across places and per-copy AutoUpdate. Wrap single objects in a Model first. Root attributes become default configurations that copies can override and keep across updates. Moving or rotating a package's root doesn't count as a modification; other edits mark it modified and stop auto-update until published or reverted. Ownership can't be transferred later. Roblox suggests using placeholder packages to greybox and auto-update as detailed versions are published.

## rbx.packages.props | Props as packages
topic: Creating assets for Roblox
depth: 2
parent: rbx.packages
from_lead: Should pipeline props be packages?
sources: https://create.roblox.com/docs/en-us/projects/assets/packages.md ; https://create.roblox.com/docs/en-us/performance-optimization/improve.md (use packages to reuse meshes) ; https://create.roblox.com/docs/en-us/parts/procedural-models.md (ProceduralModels can't be packages)
tags: packages, props, workflow
leads: How should a prop library be organised in ServerStorage?

Packaging each prop Model gives one source of truth across places: republishing a fixed or re-exported prop updates every placed copy (with AutoUpdate on, when places open), and every copy keeps referencing the same mesh asset, so instancing holds. Costs: an extra permanent package asset per prop, and an asset owner chosen at creation. A reasonable rule: keep masters as plain Models in ServerStorage during iteration, and convert stable props to packages once a game uses them in several places or by several collaborators.

## rbx.library | Organising a prop library in ServerStorage
topic: Creating assets for Roblox
depth: 3
parent: rbx.packages.props
from_lead: How should a prop library be organised in ServerStorage?
sources: https://create.roblox.com/docs/en-us/scripting/locations.md ; https://create.roblox.com/docs/en-us/performance-optimization/improve.md (load times) ; lowpoly-props place_prop.luau
tags: serverstorage, library, organisation, cloning

ServerStorage is for large server-side objects that shouldn't replicate on join; scripts don't run there. A library of masters at ServerStorage.LowPolyProps.<game>.<PropName> keeps join times low, lets server code Clone() props into Workspace on demand, and holds metadata as attributes (recipe, seed, triangles, asset ID). Placed copies in Workspace reference the same mesh asset, so they instance. Clients never see the library, so client-side placement tools must ask the server or use ReplicatedStorage copies.

## rbx.bp | Roblox best practices list (December 2026)
topic: Roblox development
depth: 2
parent: rbx.docs-for-agents
from_lead: What does Roblox's best-practices list replace?
sources: Roblox Studio MCP get_best_practices (updated 2026-12-15) ; https://create.roblox.com/docs/best-practices.json
tags: best practices, deprecations, modern apis
leads: What changes when avatars move to AnimationConstraint joints?

Roblox's machine-readable list names current systems and what they replace: Player.Presence and pre-roll ads (not starting rounds on PlayerAdded); Avatar Joint Upgrade (AnimationConstraint joints, not Motor6D C0/C1 edits); TextService filtering for signs and names; orthographic camera for 2D/isometric views; custom terrain material slots (Terrain:SetMaterialSlot); friends and global leaderboards on OrderedDataStore; Animation Graphs (AnimationTrack:SetParameter); Server Authority (not SetNetworkOwner anti-cheat); the Input Action System (not ContextActionService); PolicyService and odds for paid random items; Procedural Models (not one-off part loops); SLIM (not StreamingMesh or hand-made LOD swaps); user IDs in data store keys for automated right-to-be-forgotten; the Character Controller Library (not WalkSpeed hacks); UserInputService.PreferredInput (not TouchEnabled checks); the Party API; and the new Audio API (AudioPlayer, AudioEmitter, AudioListener, Wire instead of Sound).

## rbx.joints | AnimationConstraint avatar joints
topic: Blender rigging
depth: 3
parent: rbx.bp
from_lead: What changes when avatars move to AnimationConstraint joints?
sources: Roblox Studio MCP get_best_practices (Avatar Joint Upgrade) ; https://create.roblox.com/docs/reference/engine/classes/AnimationConstraint.md
tags: animationconstraint, motor6d, r15, ik
leads: How do Animation Graphs drive rigs?

From 18 February 2027 every R15 avatar spawns with AnimationConstraint and BallSocketConstraint joints instead of Motor6Ds, with no opt-out; R6 and saved Motor6D rigs are unchanged. Code that searches for Motor6Ds, writes C0/C1/Part0/Part1 (now an error) or moves RigAttachments breaks. Poses: set joint.Transform = offset * joint.Transform in a client PreSimulation handler unless Animator.EvaluationThrottled; use IKControl for look-at; ragdolls via StarterPlayer.CharacterBreakJointsOnDeath = false. Find joints by class and attachments with FindFirstChild(name, true).

## rbx.animgraph | Animation Graphs
topic: Roblox scripting
depth: 4
parent: rbx.joints
from_lead: How do Animation Graphs drive rigs?
sources: Roblox Studio MCP get_best_practices (Animation Graphs) ; https://create.roblox.com/docs/animation/graph-editor.md
tags: animation graph, state machine, blend, parameters

An animation graph is one animation asset that blends, layers, masks and switches clips with nodes, state machines (StateMachineNode), 1D blends (Blend1DNode) and Luau expressions. Scripts load it like a clip and set parameters with AnimationTrack:SetParameter(name, value) (prefer number and boolean, at most 16), and the engine handles blending and replication. Graphs are built in the Graph Editor on the Avatar tab; agents should write scripts that drive parameters and give the user the parameter names. Replaces AdjustWeight blending and script state machines that pick tracks.

## rbx.earn | How creators earn on Roblox
topic: Roblox platform
depth: 1
parent: rbx
from_lead: How do creators earn on Roblox?
sources: https://create.roblox.com/docs/production/earning-on-roblox ; https://about.roblox.com/newsroom/2026/04/roblox-fuels-high-fidelity-games-over-18-players-increases-qualifying-devex-rate-42 ; https://www.ibtimes.co.uk/roblox-top-creators-devex-payouts-2026-1819403 ; https://www.techspot.com/news/113855-roblox-top-creators-making-65-million-year-while.html
tags: monetisation, devex, robux, payouts
leads: Why does asset cost matter for small creators?

Creators earn Robux from game passes, developer products, subscriptions, private servers, engagement-based payouts for Premium playtime, immersive ads, and Creator Store or Marketplace sales, and convert Robux to cash through Developer Exchange (DevEx). In April 2026 Roblox raised the DevEx rate by 42% for spend by US players aged 18+ in eligible games from 8 June 2026. Reported totals: about $1.7 billion paid through DevEx in the 12 months to June 2026 (up about 50%), more than 42,000 DevEx participants, top 10 averaging about $65 million each, and a median participant near $1,500 (Roblox's own figure: $1,550 median for calendar 2025).

## rbx.earn.cost | Asset cost for small creators
topic: LLM-first game development
depth: 2
parent: rbx.earn
from_lead: Why does asset cost matter for small creators?
sources: derived from rbx.earn figures and lowpoly-props SPEC.md goals
tags: cost, indie, budget

With median DevEx earnings around $1,500 a year, most creators can't pay for commissioned art or per-generation AI credits at scale; their real budget is time. An asset pipeline that costs nothing per prop (free Blender, code-built recipes, one palette upload per game) and produces performant props aligns with this economics, and performance itself matters because engagement-based payouts and retention depend on games running well on low-end mobile devices.
