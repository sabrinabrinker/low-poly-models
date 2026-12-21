# Roblox platform, development and scripting

## rbx | Roblox platform
topic: Roblox platform
depth: 0
parent: -
sources: https://create.roblox.com/docs/llms.txt ; https://create.roblox.com/docs/en-us/projects/client-server.md
tags: roblox, platform
leads: How does Roblox's client-server runtime work? ;; What are the main Creator documentation areas? ;; How do creators earn on Roblox?

Roblox is a platform where creators build experiences (games) in Roblox Studio with the Luau language and publish them to players on desktop, mobile, console and VR. Creator documentation (1,053 indexed pages as of December 2026) spans experiences, avatars and the Marketplace, Open Cloud APIs, monetisation, analytics, education and AI-accelerated workflows. Games are multiplayer by default and run in a client-server model. An llms.txt index, a best-practices JSON, a search API and per-page Markdown make the docs machine-readable for code agents.

## rbx.docs-for-agents | Roblox docs built for code agents
topic: LLM-first game development
depth: 1
parent: rbx
from_lead: What are the main Creator documentation areas?
sources: https://create.roblox.com/docs/llms.txt
tags: llms.txt, docs, agents
leads: What does Roblox's best-practices list replace?

The Creator docs open with a "For Code Agents" table: /docs/best-practices.json to correct out-of-date training data, /docs/api/search?q= to find the page answering a question, the Engine API index (/docs/reference/engine/llms.txt), the Open Cloud index (/docs/cloud/llms.txt), a deprecated-API inventory and release notes. It warns agents never to guess URLs (a wrong path returns an unhelpful HTML 404) and to prefer listed APIs, treat beta features as possibly off, and never use deprecated ones. Pages append related video transcripts, flagged as automatic captions that can misname APIs.

## rbx.clientserver | Client-server runtime and replication
topic: Roblox scripting
depth: 1
parent: rbx
from_lead: How does Roblox's client-server runtime work?
sources: https://create.roblox.com/docs/en-us/projects/client-server.md
tags: client-server, replication, physics, ownership
leads: What is the server authority model? ;; Where should each kind of script live?

The server is the authority for game state. When a game runs, Roblox copies the published edit data model to servers as the runtime data model; clients get a copy too (with streaming, only nearby Workspace content at first). Replication synchronises the data model, physics and chat: client to server, server to one client, server to all clients. Physics is rigid-body; parts form assemblies treated as one rigid body, and ownership of an assembly's simulation can go to the server or a client, normally automatically. The server filters chat. Most players have 100 to 300 ms latency; Studio playtests default to none, so add 50 to 150 ms in Studio's Network Simulation settings when testing.

## rbx.locations | Script types and locations
topic: Roblox scripting
depth: 2
parent: rbx.clientserver
from_lead: Where should each kind of script live?
sources: https://create.roblox.com/docs/en-us/scripting/locations.md
tags: scripts, runcontext, modulescript, collectionservice
leads: How does CollectionService tagging replace per-instance scripts?

Three script types: Script (server or client depending on location and RunContext; Legacy default runs only in server containers like ServerScriptService or Workspace), LocalScript (client only, runs from StarterPlayerScripts, StarterCharacterScripts, StarterGui, StarterPack) and ModuleScript (reusable, no run context). Roblox recommends one Script with RunContext Client in ReplicatedStorage and one with RunContext Server in ServerScriptService, with nearly all code in ModuleScripts that expose a start() function, so each side has a single entry point. Shared modules live in ReplicatedStorage; large server-only objects in ServerStorage (scripts don't run there). Avoid scripts inside Workspace instances: tag instances and handle them with CollectionService from one module. Exception: Creator Store models and packages may embed scripts, with an explicit RunContext.

## rbx.tags | CollectionService tags as the behaviour hook for assets
topic: Roblox scripting
depth: 3
parent: rbx.locations
from_lead: How does CollectionService tagging replace per-instance scripts?
sources: https://create.roblox.com/docs/en-us/scripting/locations.md
tags: collectionservice, tags, assets, attributes
leads: What are attribute replication limits?
answers: Does instance streaming fire CollectionService instance-removed signals when tagged instances stream out?

CollectionService:GetTagged(tag) returns tagged instances; GetInstanceAddedSignal and GetInstanceRemovedSignal fire as tagged instances appear or disappear (including through streaming). A module calls setup for existing tagged instances, then connects the signals. For an asset pipeline, this means imported props stay script-free: the pipeline adds tags (for example Harvestable or Breakable) and attributes (HP, loot table) at insert time, and one gameplay module gives every tagged prop its behaviour. Script-free props also stay SLIM-eligible and safe to share.

## rbx.serverauth | Server authority model
topic: Roblox scripting
depth: 2
parent: rbx.clientserver
from_lead: What is the server authority model?
sources: https://create.roblox.com/docs/en-us/projects/server-authority.md
tags: server authority, anti-cheat, exploits, prediction, rollback, netcode
leads: What is the Input Action System? ;; What are attribute replication limits?

The server is the single source of truth and clients only report inputs, which prevents fly and speed hacks. Latency is hidden by client prediction (simulating a few frames ahead), with misprediction detection and rollback plus resimulation. Setup: Workspace.AuthorityMode = Server, which also requires NextGenerationReplication, PlayerScriptsUseInputActionSystem, SignalBehavior Deferred, UseFixedSimulation and StreamingEnabled. Core logic goes in functions bound with RunService:BindToSimulation() in a ModuleScript initialised on both client and server; use time() (synchronised fixed-step time), not tick/os.time/os.clock. Only APIs labelled Simulation Access work inside bound functions. Instances can be created in simulation (instance stitching) but not destroyed or reparented; record intent in an attribute and destroy in PostSimulation. Tools aren't fully supported yet (weld a model instead). Inputs that affect the simulation must use InputActions, not UserInputService.InputBegan. Effects and sounds run from RenderStepped and must cope with mispredictions. Animations with Simulation Access are rolled back too; look tracks up with Animator:GetTrackByAnimationId() instead of caching.

## rbx.attrlimits | Attribute replication limits under server authority
topic: Roblox scripting
depth: 3
parent: rbx.serverauth
from_lead: What are attribute replication limits?
sources: https://create.roblox.com/docs/en-us/projects/server-authority.md
tags: attributes, replication, limits

On predicted instances, attributes are the main way to sync custom state, and any server/client mismatch triggers a full rollback. To replicate, an attribute must be among the first 64 on its instance, have a name of at most 50 characters and, for strings, a value of at most 50 characters. Only write attributes on predicted instances inside BindToSimulation functions. Asset pipelines that stamp metadata attributes on props (recipe, seed, asset ID) should keep names short and values small; prop metadata is static, so it can also live only on the ServerStorage master copy.

## rbx.inputactions | Input Action System
topic: Roblox scripting
depth: 3
parent: rbx.serverauth
from_lead: What is the Input Action System?
sources: https://create.roblox.com/docs/en-us/projects/server-authority.md ; get_best_practices index (Studio MCP)
tags: input, inputaction, inputcontext

The Input Action System (InputContext and InputAction instances) is Roblox's current input layer and replaces ContextActionService:BindAction() and UserInputService.InputBegan for gameplay actions. Under server authority, InputActions are sent to the server and replayed during resimulation, so all simulation-affecting input must use them and be sanity-checked. InputContexts must be descendants of a Player; a common pattern clones a folder of contexts from ReplicatedStorage into each player on PlayerAdded.

## rbx.luau | Luau language
topic: Roblox scripting
depth: 0
parent: -
sources: https://create.roblox.com/docs/en-us/luau.md
tags: luau, types, language
leads: How does strict type checking work? ;; How does Parallel Luau work? ;; What is native code generation?

Luau is Roblox's fast, small, safe, gradually typed embeddable language derived from Lua 5.1. Types: nil, boolean, number (64-bit double), string, table (arrays and dictionaries), enums, plus userdata for engine objects; stacks, queues and metatables are built from tables. Dynamically typed by default, with optional annotations and strict type checking (--!strict). Studio's Script Editor provides autocompletion, linting, type checking and API docs. Roblox invites creators to contribute scripts for training Luau-focused AI tools.

## rbx.dev | Roblox development workflow
topic: Roblox development
depth: 0
parent: -
sources: https://create.roblox.com/docs/en-us/ai/coding-harness.md ; https://create.roblox.com/docs/llms.txt (Projects, Rojo, File-based workflows sections)
tags: studio, workflow, rojo, script sync, team create
leads: How does Rojo compare with Script Sync? ;; What testing modes does Studio offer? ;; How do Packages support asset reuse?

Development happens in Roblox Studio: building in the 3D workspace, scripting in Luau, testing in play modes, then publishing. Collaboration uses Team Create with version and activity history. File-based workflows keep code in Git: Roblox's own Script Sync (beta) syncs services to folders, and Rojo (community tool, partially or fully managed, with Syncback) builds places from a file tree. Tooling around Studio includes the Studio CLI, plugins, the Developer Console, MicroProfiler and Scene Analysis. AI-accelerated workflows add Assistant, Build, the Studio MCP server and skills.
