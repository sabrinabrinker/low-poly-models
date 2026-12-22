# Leads from screening the toolkit (first pass, 2026-12-21)

Answers to leads opened by artifact and discovery notes. Each was screened
with `kg.py screen` first; these are the leads the graph didn't already answer.
Forum and blog sources are community reports, marked as such in the text.

## lead.plugin-dir | Developing a Claude Code plugin without reinstalling
topic: Claude Code tooling
depth: 1
parent: art
from_lead: How can a Claude Code plugin be developed without reinstalling after every edit?
sources: https://code.claude.com/docs/en/plugins/create ; https://code.claude.com/docs/en/plugins/loading
tags: claude code, plugins, plugin-dir, development, reload
leads: Do hooks loaded with --plugin-dir behave the same as hooks from an installed plugin?

Claude Code's docs give `claude --plugin-dir <plugin folder>` for development: it loads the plugin straight from its folder for that session only, without installing or writing settings, and the flag can be repeated (a folder holding several plugins needs v2.1.265 or later). `CLAUDE_CODE_PLUGIN_DIRS` takes absolute paths where a flag can't be added (v2.1.280 or later); managed settings can disable both. `/reload-plugins` picks up file changes mid-session (seen on a translated docs page; check the English one). For this repository, a development session started with `--plugin-dir` on the repo would run the skills and hooks from the source, so the version-bump and update routine is only needed for the installed copy.

## lead.blender-ci | Headless Blender in CI
topic: Blender MCP
depth: 2
parent: art.build-prop
from_lead: Can Blender run headless in GitHub Actions to check recipes on every commit?
sources: https://github.com/mondeja/pytest-blender ; https://developer.blender.org/docs/handbook/testing/python/ ; https://dev.to/unclepomedev/blender-addon-development-needs-more-devops-5c1e
tags: ci, github actions, headless blender, pytest-blender, testing

Yes: Blender runs in background mode on Linux CI runners. pytest-blender runs a pytest suite inside Blender's bundled Python in headless mode and documents a GitHub Actions setup, with blender-downloader to fetch one or several Blender versions (cached between runs); blender-addon-tester and Docker images that bundle Blender are alternatives, and Blender's own tests take the script through `--python` with arguments after `--`. Practitioners warn that operators needing a UI context fail with poll errors in CI, so split pure-Python logic tests (no Blender) from end-to-end tests in background Blender. build_prop.py already uses only the data API and bmesh and exits 1 on failed checks, so it fits a CI job directly.

## lead.provenance | Recording provenance between findings, code and sources
topic: LLM-first game development
depth: 2
parent: art.catalog
from_lead: How do research tools record provenance between findings, code and sources?
sources: https://www.w3.org/TR/prov-primer/ ; https://en.wikipedia.org/wiki/W3C_Prov
tags: provenance, w3c prov, entity, activity, agent, derivation

The W3C PROV model (Working Group Note, 30 April 2013) describes provenance with three concepts: entities (things such as notes, files, datasets), activities (what produced or used them, such as a research pass or a build) and agents (people or software responsible). Derivation (`wasDerivedFrom`) records that one entity exists at least partly because of another. This graph's fields map onto it: a note's `sources` are the entities it was derived from, `parent` and `from_lead` record the research activity that produced it, `based_on` says an artifact was derived from research notes, and a discovery's "observed:" source names the activity and setup. Adding the agent (which session or model wrote a note) and a date to every note would complete the mapping.

## lead.luau-lsp-speed | luau-lsp analyze per edit versus a language server
topic: Roblox scripting
depth: 2
parent: art.hook.after-edit
from_lead: Is luau-lsp fast enough per edit on large projects, or does it need a persistent server mode?
sources: https://github.com/JohnnyMorganz/luau-lsp ; https://github.com/JohnnyMorganz/luau-lsp/releases
tags: luau-lsp, performance, analyze, ci, sourcemap
leads: How long does the after-edit hook take on a game with a few hundred modules?

No published benchmarks compare `luau-lsp analyze` with the editor server. The README positions analyze as the standalone CI tool (like luau-analyze, with Rojo resolution and Roblox types), while the server keeps state between edits and can watch sourcemap.json instead of regenerating it. The after-edit hook analyses only the edited file, but that file's requires are still resolved through the sourcemap, and it regenerates the sourcemap each time. If it gets slow on a large game, the cheapest fixes are to skip `rojo sourcemap` when no file was added or renamed, and to time the hook before reaching for a persistent server.

## lead.mcp-permanent | Which Studio MCP tools create permanent assets or cost money
topic: Roblox MCP
depth: 2
parent: art.hook.guard
from_lead: Which other Studio MCP actions are permanent or spend money, such as generation tools or insert_asset?
sources: https://create.roblox.com/docs/en-us/studio/mcp.md
tags: mcp, generation, upload_image, insert_asset, permanent assets
leads: Do generate_mesh and generate_avatar create assets in the user's inventory, and do they draw on a quota?

The MCP tool list describes upload_image as uploading images to the Roblox asset server (permanent assets), and the generation tools (generate_mesh for an AI textured mesh, generate_avatar for a rigged R15 avatar, generate_animation, generate_material, generate_procedural_model) as producing content, without saying whether results are saved as assets or whether they draw on a quota. insert_asset only copies an existing asset into the place (reversible by deleting it), and search_asset reads. save_place never publishes. So the guard's list (non-GET Open Cloud, upload_image, save_place, risky Luau) covers the documented permanent actions; generation tools are a gap to settle by experiment before adding them.

## lead.memory-staleness | Detecting stale notes in agent memory
topic: LLM-first game development
depth: 2
parent: art.kg
from_lead: How do agent memory systems decide when a stored note is stale and must be re-checked?
sources: https://arxiv.org/abs/2605.06527 ; https://arxiv.org/pdf/2609.00243 ; https://arxiv.org/pdf/2610.05732 ; https://arxiv.org/pdf/2610.25123 ; https://arxiv.org/pdf/2606.26511
tags: agent memory, staleness, invalidation, provenance, validity
leads: Should graph notes carry a version or date field that tools check before trusting them?

2026 preprints converge on validity metadata written with each memory, not detection after the fact. STALE benchmarks whether agents notice that a stored memory is outdated, and they often don't. Invalidation Contracts add a version stamp and cacheability hint per memory. PACMI and Tether propagate invalidation along dependency edges, because a stale fact does harm through the memories that depend on it. Temporal-validity work retires facts with validity intervals instead of deleting them. For this graph that means: discoveries and artifacts are the volatile notes (they depend on a Studio build or a file); catalog.py's file hashes already mark artifact notes stale when their files change, and `based_on` edges show which artifacts to re-check when a research note changes.

## lead.mesh-tricount | Reading a mesh's triangle count in Studio
topic: Creating assets for Roblox
depth: 2
parent: art.lowpoly.checks
from_lead: Does Roblox report a mesh's triangle count after import so pipeline checks can be compared with it?
sources: https://create.roblox.com/docs/reference/engine/classes/EditableMesh.md ; https://create.roblox.com/docs/reference/engine/classes/AssetService.md
tags: editablemesh, triangle count, assetservice, validation
leads: Does an EditableMesh's face count match the triangle count of the GLB we uploaded?

MeshPart has no triangle-count property, but AssetService:CreateEditableMeshAsync(content) loads an existing mesh as a fixed-size EditableMesh, and EditableMesh:GetFaces() returns every face ID (IDs can have holes, so count the returned list). Faces in an EditableMesh are triangles, so `#editable:GetFaces()` gives the imported triangle count, which the repair step could compare with the sidecar's count. The API needs the DynamicGeneration capability and returns nil when the device's editable memory budget is exhausted; not yet tried on an uploaded prop.

## lead.gltf-import | What the importer does with glTF files
topic: Creating assets for Roblox
depth: 2
parent: art.lowpoly.exporter
from_lead: Which glTF export options does the Roblox importer honour or ignore?
sources: https://create.roblox.com/docs/en-us/art/modeling/3d-importer.md
tags: gltf, glb, importer, primitives, hierarchy

The importer reads .gltf and .glb with multiple meshes and hierarchies, basic and PBR textures, cages, rigs, animation and vertex colours. A glTF mesh imports as a Model containing one MeshPart per primitive (where FBX gives one MeshPart), and a node and mesh with the same name get a `_Node` suffix on one. So each material slot in an export becomes a separate primitive and MeshPart: a palette prop must export with exactly one material to stay one MeshPart and one draw call. The docs don't list which glTF extensions (Draco or meshopt compression, KHR material extensions) are honoured, so keep exports plain.

## lead.image-compression | How Roblox compresses uploaded images
topic: Creating assets for Roblox
depth: 2
parent: art.lowpoly.palette
from_lead: How does Roblox compress uploaded images, and can compression shift small palette swatch colours?
sources: https://devforum.roblox.com/t/errors-on-colors-and-artifacts-on-textures/3080944 ; https://devforum.roblox.com/t/how-small-can-i-make-my-texture-size/4174090 ; https://devforum.roblox.com/t/why-is-the-max-image-resolution-1024x1024/1679078
tags: texture compression, palette, colour shift, image upload
leads: Do palette swatch colours survive upload exactly, measured by sampling the uploaded image?

Roblox documents no compression pipeline, but community reports agree that uploaded images are compressed to save memory: colour shifts and grain appear, small images (64 px) look blurred, images above 1024 px are downscaled, and textures can look worse after a place is reopened. One reply blames UV islands without enough margin for the compression. For a palette that means large, flat swatches with gutters (already advised by perf.mipmaps), UVs collapsed to swatch centres, similar colours placed next to each other, and an exact check after the one palette upload.

## lead.editable-repair | Repairing props without a full insert
topic: Creating assets for Roblox
depth: 2
parent: art.place-prop
from_lead: Can AssetService or EditableMesh APIs do the post-insert repair without inserting a full model?
sources: https://create.roblox.com/docs/reference/engine/classes/AssetService.md ; https://create.roblox.com/docs/reference/engine/classes/EditableMesh.md
tags: assetservice, editablemesh, meshpart, repair, insert

AssetService can create an EditableMesh from a mesh's content and build MeshParts from editable meshes, so a script could make a MeshPart from an uploaded mesh ID without inserting the model the upload produced. That doesn't remove the repair: TextureID, anchoring, collision fidelity and placement still have to be set on whatever MeshPart results. insert_asset followed by place_prop.luau stays the simpler path; the EditableMesh route is worth it mainly for reading the imported geometry (triangle count, bounds) as a check.

## lead.skill-triggers | How skill descriptions drive loading
topic: Claude Code tooling
depth: 2
parent: art.skill.lowpoly
from_lead: How do Claude Code skills decide when to load, and how can a skill description be tuned to trigger reliably?
sources: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices.md ; https://code.claude.com/docs/en/skills ; https://agentskills.io/skill-creation/optimizing-descriptions.md
tags: skills, description, triggering, progressive disclosure
leads: Would a session-start hook that names the relevant skill make it trigger more often?

Only each skill's name and description sit in context; the body loads when the description matches the request, so the description is the whole selection signal. Anthropic's guidance and practitioners agree it should say what the skill does and when to use it, with a "Use when" clause and the words users actually type. Too narrow and it never fires; too broad and it fires on unrelated work. Test with should-trigger and should-not-trigger requests. A third-party report puts the description limit at 1,024 characters (unverified). One article reports skill firing rising sharply after adding a session-start hook, which this repository's game_brief hook already does for game folders.

## lead.solver-changes | What the new Luau type solver changes
topic: Roblox scripting
depth: 2
parent: disc.luau-sort-types
from_lead: Which common Luau patterns does the new type solver reject that the old one accepted?
sources: https://devforum.roblox.com/t/general-release-luau%E2%80%99s-new-type-solver/4084991 ; https://create.roblox.com/docs/updates/2026-09-07.md
tags: luau, type solver, strict mode, migration

Roblox made the new type solver the default, migrating scripts that weren't strict and leaving strict scripts on the old solver until changed. Roblox publishes no list of patterns that stopped type-checking; release notes describe individual behaviour changes (read-only indexers unifying against invariant ones, inference for singletons disabled in large tables), and forum reports include values inferred as optional (`ModuleScript?`) where the old solver saw them as definite. The reliable check is to analyse the same file with both solvers and compare; for generated code, annotate comparators, table element types and optional results explicitly.

## lead.workspace-props | Why some Workspace properties don't read from MCP Luau
topic: Roblox MCP
depth: 2
parent: disc.workspace-props-nil
from_lead: Why do Workspace.SignalBehavior and PlayerCharacterDestroyBehavior fail to read from MCP-run Luau?
sources: https://create.roblox.com/docs/reference/engine/classes/Workspace.md ; observed: execute_luau (Edit) in Studio 0.751.0.7511593, 2026-12-21
tags: workspace, signalbehavior, not scriptable, studio version, api reference

The API reference lists Workspace.SignalBehavior, PlayerCharacterDestroyBehavior and ModelStreamingBehavior with read security None. In Studio 0.751.0.7511593, reading them from execute_luau failed with "SignalBehavior is not a valid member of Workspace", and GetPropertyChangedSignal("SignalBehavior") failed with "SignalBehavior is not a scriptable property". So these are editor-only (not scriptable) settings in this build, even though the reference shows them: a script can't audit them. Audits report them as unreadable and ask the user to check the Properties panel.

## lead.studio-memory | What Stats measures in a Studio playtest
topic: Roblox performance
depth: 2
parent: disc.studio-stats
from_lead: What does Stats:GetTotalMemoryUsageMb measure in a Studio playtest compared with a live server?
sources: https://create.roblox.com/docs/reference/engine/classes/Stats.md ; observed: Stats.MemoryTrackingEnabled through execute_luau, 2026-12-21
tags: stats, memory, developermemorytag, playtest, baseline
leads: Which DeveloperMemoryTag categories best track a low-poly game's asset growth?

GetTotalMemoryUsageMb asks the operating system for the session's memory, so it matches Activity Monitor and differs a lot from the sum of the developer memory tags; in a Studio playtest that is the Studio process. InstanceCount counts every Instance in memory, not only the data model. Stats:GetMemoryUsageMbForTag(Enum.DeveloperMemoryTag) gives category memory when MemoryTrackingEnabled is true (it was true in Studio here), while GetMemoryUsageMbAllCategories and GetMemoryCategoryNames need the InternalTest capability. Per-tag numbers make better baselines than the total.

## lead.perf-thresholds | Performance regression thresholds in automated builds
topic: Game development
depth: 3
parent: art.baseline
from_lead: How do game studios set performance regression thresholds in automated builds?
sources: https://bugnet.io/blog/how-to-test-game-performance-regression-in-ci ; https://bugnet.io/blog/how-to-gate-merges-on-a-performance-budget ; https://www.codeproject.com/Articles/5296158/World-of-Tanks-Blitz-Automated-Performance-Testing
tags: performance budget, regression gate, frame time, p99, ci

Practitioners run a scripted benchmark scene on fixed hardware, record per-frame times and peak memory per build, and fail when a percentile gets worse than the previous baseline by a margin, for example p99 frame time more than 10 percent worse, alongside absolute budgets (16.6 ms at 60 fps, 33.3 ms at 30 fps) and memory caps. Timing from shared CI runners isn't trusted. Studios also chart trends across nightly builds, not only pass or fail (World of Tanks Blitz tests on a farm of 30+ devices). For baseline.py this argues for repeated probe samples with medians and percentiles, the same scene each time, and fixed tolerances recorded with the baseline. The specific numbers are examples, not standards.

## lead.gdd | What a full game design document contains
topic: Game development
depth: 3
parent: art.brief
from_lead: What do full game design documents contain that a one-page agent brief leaves out?
sources: https://en.wikipedia.org/wiki/Game_design_document ; https://gamedesignskills.com/game-design/gdd-structure-formatting-guidelines/
tags: game design document, gdd, brief, design

A GDD is a living document covering selling points, target audience, gameplay and mechanics, story and characters, level and environment design, art, sound and music, UI and controls, sometimes monetisation, and a revision history; practitioners keep core sections short and move content detail into linked documents such as an art bible or test plan. The one-page brief keeps the parts an agent acts on (loop, architecture, checkable milestones, budgets, approvals) and drops story, characters, sound, art direction and revision history. Those belong in linked files when a game needs them, with the brief pointing to them.

## lead.selene-deprecated | Linting deprecated Roblox APIs with selene
topic: Roblox scripting
depth: 3
parent: art.check-sh
from_lead: Can selene lint for deprecated Roblox APIs from the best-practices list?
sources: https://kampfkarren.github.io/selene/roblox.html ; https://docs.rs/selene-lib/0.30.0/src/selene_lib/lints/deprecated.rs.html ; https://create.roblox.com/docs/reference/engine/deprecated.md
tags: selene, deprecated, lint, roblox std
leads: Does selene's generated Roblox std mark the engine members that the deprecated API list names?

selene has a `deprecated` lint for fields, functions and parameters marked deprecated in the standard library in use, and `std = "roblox"` uses a Roblox std that selene regenerates from Roblox's API (`selene update-roblox-std` refreshes it). Roblox's reference lists 583 deprecated engine members. Whether the generated std carries those marks wasn't confirmed. Patterns that aren't deprecated APIs but are replaced by newer systems (ContextActionService, Motor6D C0 writes) still need audit.luau's source rules.

## lead.wally-types | Wally packages and type checking
topic: Roblox scripting
depth: 3
parent: art.new-game
from_lead: How should Wally packages be added to the scaffold without breaking type checking?
sources: https://lib.rs/crates/wally-package-types ; https://devforum.roblox.com/t/installing-fusion-via-wally-is-confusing-luau-lsp/3069958
tags: wally, packages, types, sourcemap, luau-lsp

Wally's generated thunks re-export a package's module but not its exported types, so strict code that uses a package's types fails. wally-package-types fixes this: after `wally install`, run `rojo sourcemap default.project.json --output sourcemap.json`, then `wally-package-types --sourcemap sourcemap.json Packages/`, which writes the types into each thunk. Rerun both after every install. The scaffold would map Packages/ (gitignored already) into ReplicatedStorage.Packages in default.project.json; wally-package-types isn't installed on this machine.

## lead.script-history | Who last edited a script in Studio
topic: Roblox MCP
depth: 3
parent: art.push
from_lead: Does Studio expose when or by whom a script was last edited, so drift can be attributed?
sources: https://create.roblox.com/docs/projects/version-history.md ; https://devforum.roblox.com/t/script-draft-commits-logged-in-studio-activity-history/3571609 ; https://devforum.roblox.com/t/script-version-history-phased-rollout/1079061
tags: script history, version history, collaborative editing, activity history

Studio keeps script version history in the cloud: right-click a script and choose View Script History to see commits (with messages under collaborative editing), and Activity History lists collaborators' script draft commits. Versions are created on Apply Edits (Team Create) or Save to Roblox. This is a Studio interface, not a script API, so push.py can't attribute drift itself; when it reports drift, the user can open the script's history to see who changed it.

## lead.frameworks | Roblox frameworks after Knit
topic: Roblox scripting
depth: 3
parent: art.template
from_lead: How do popular Roblox frameworks such as Knit structure services and controllers, and what did the community move to after them?
sources: https://devforum.roblox.com/t/life-after-knit-should-i-use-it-is-it-outdated-how-to-move-on/3605691 ; https://devforum.roblox.com/t/so-whats-the-deal-with-frameworks/3106501 ; https://devforum.roblox.com/t/next-generation-roblox-framework-prvd-m-wrong/3136463
tags: knit, frameworks, services, controllers, architecture

Knit organised code into server Services and client Controllers started by a central loader, with remotes declared on services. Its author archived it, and forum consensus moved away from it. Successors exist (Prvd 'M Wrong, OwlKnit, Knight and others), but a common view is that the best framework is none: plain ModuleScripts with an explicit init and start order, typed requires and a small networking layer. That is the template's shape (Loader with init and start, Remotes, Tags), and it keeps strict types working without framework magic.

## lead.cleanup-libs | Maid, Janitor and Trove
topic: Roblox scripting
depth: 4
parent: art.template.cleanup
from_lead: How do Maid, Janitor and Trove differ, and which edge cases do they handle that a minimal cleanup misses?
sources: https://sleitnick.github.io/RbxUtil/api/Trove ; https://howmanysmall.github.io/Janitor/docs/why-use-janitor ; https://github.com/devSparkle/Maid
tags: maid, janitor, trove, cleanup, memory leaks
leads: Should Cleanup gain a custom cleanup method and a link-to-instance helper?

All three collect things and tear them down together. Maid only destroys, disconnects or calls. Janitor lets each entry name the method to call, can link to an Instance so cleanup runs when that Instance is destroyed, and supports promises. Trove accepts instances, connections, functions and tables with an optional method-name override, has helpers for render-step bindings, promises and wrapping, and separates Clean (reusable) from Destroy (unusable). The template's Cleanup matches Maid plus threads and newest-first order; what it lacks is a custom method name and link-to-instance, both easy to add if systems need them.

## lead.circular-require | Circular requires in the loader
topic: Roblox scripting
depth: 4
parent: art.template.loader
from_lead: Should a system loader detect circular requires and slow init functions?
sources: observed: two ModuleScripts requiring each other, required through execute_luau in Studio 0.751, 2026-12-21
tags: require, circular dependency, loader, init

Studio already catches a require cycle: requiring module A, which requires B, which requires A, fails with "Requested module experienced an error while loading", and the Loader's pcall turns that into a warning naming the module. The message doesn't name the cycle, so a loader could add value only by timing each init and warning on slow ones (a yielding init delays every later system), not by detecting cycles itself.

## lead.player-destroy | Are Player objects destroyed when players leave
topic: Roblox scripting
depth: 4
parent: art.template.playerscope
from_lead: Are Player instances destroyed when players leave, and what does that change for per-player cleanup?
sources: https://create.roblox.com/docs/reference/engine/classes/Workspace.md ; https://create.roblox.com/docs/reference/engine/classes/Players.md
tags: player, playerremoving, destroy, characters, memory

The reference documents Workspace.PlayerCharacterDestroyBehavior: when enabled the engine destroys a player's old character on respawn and when the player leaves. Player objects themselves have no documented destroy behaviour, and in Studio 0.751 that Workspace property isn't scriptable (see lead.workspace-props). So code can't rely on the engine to disconnect anything keyed by a Player, and PlayerScope's clean-on-PlayerRemoving stays necessary.

## lead.remote-limits | Roblox's own remote rate limits
topic: Roblox performance
depth: 4
parent: art.template.ratelimit
from_lead: What remote request rates does Roblox itself throttle, and what limits do exploit-hardened games use?
sources: https://devforum.roblox.com/t/remote-event-limitations/3882204 ; https://devforum.roblox.com/t/what-is-the-remote-event-client-server-limit/3327869 ; https://devforum.roblox.com/t/unreliableremoteevent-documentation-doesn%E2%80%99t-mention-any-limit-to-packets-per-second/3959995
tags: remoteevent, throttling, rate limit, queue exhausted

Roblox doesn't document remote limits. Community reports conflict: older docs reportedly said 20 calls per second, posters cite about 15 per second client to server and a server-side limiter around 600 to 700 per second per player with bursts, and UnreliableRemoteEvent reportedly treats above 60 per second from a client as spam. "Remote event invocation queue exhausted" is per player and usually means nothing was listening yet. So the engine won't protect game logic: per-remote budgets in RateLimit (single digits per second for actions, higher only for input streams) are the real defence, and batching keeps legitimate traffic low.

## lead.buffer-networking | Buffer-based networking libraries
topic: Roblox performance
depth: 4
parent: art.template.remotes
from_lead: How do buffer-based networking libraries reduce remote bandwidth on Roblox?
sources: https://github.com/red-blox/zap ; https://github.com/ffrostfall/ByteNet ; https://devforum.roblox.com/t/blink-an-idl-compiler-written-in-luau-for-roblox-buffer-networking-0111/2959671 ; https://devforum.roblox.com/t/packet-networking-library/3573907
tags: buffer, networking, zap, blink, bytenet, bandwidth

They serialise arguments into a Luau buffer with a fixed schema instead of sending Roblox-encoded values, and batch many calls into one remote fire per frame. Zap and Blink generate typed Luau from a schema file (an IDL); ByteNet declares packets in Luau. Authors claim large bandwidth cuts (Blink says up to 1000x less than plain remotes), and community benchmarks put Blink and Zap ahead of ByteNet, all ahead of plain remotes; most benchmarks are by the libraries' own authors. A generated schema also gives free validation of types and sizes. Worth adopting when a game streams frequent state; the template's Remotes is enough for occasional actions.

## lead.jest-lune | Jest-Lua outside Studio
topic: Roblox scripting
depth: 4
parent: art.template.tests
from_lead: How do Jest-Lua or TestEZ tests run outside Studio, and could they replace the harness?
sources: https://github.com/jsdotlua/jest-lua ; https://github.com/lune-org/lune ; https://devforum.roblox.com/t/run-roblox-code-without-studio-for-unit-and-other-testing/3215695
tags: jest-lua, lune, testez, unit tests

Jest-Lua runs only inside Roblox for now; its repository asks for help porting it to Lune or Luvit, and its CLI path (run-in-roblox) still runs tests in Roblox. Lune runs plain Luau and is not meant to emulate the engine; shims such as bloxy-luau cover a few Roblox APIs. So Jest-Lua (through Studio and the rbx-unit-test skill) suits tests that need the engine, and the template's Lune harness suits pure logic in milliseconds. Keeping game logic in pure modules is what makes the fast path possible.

## lead.network-sim | Setting Studio's network simulation from a script
topic: Roblox MCP
depth: 3
parent: art.verify.probe
from_lead: Can a script set Studio's network simulation, such as incoming replication lag, for latency tests?
sources: https://create.roblox.com/docs/studio/network-simulator.md ; https://create.roblox.com/docs/reference/engine/classes/NetworkSettings.md ; observed: settings().Network through execute_luau (Edit), Studio 0.751, 2026-12-21
tags: network simulation, latency, jitter, packet loss, networksettings
leads: Do NetworkSettings changes made in Edit apply to a playtest that is already running?

Yes. Every Network Simulator control is a NetworkSettings property: InboundNetworkMinDelayMs and OutboundNetworkMinDelayMs (latency), InboundNetworkJitterMs and OutboundNetworkJitterMs, InboundNetworkLossPercent and OutboundNetworkLossPercent, plus the older IncomingReplicationLag in seconds. From execute_luau, `settings().Network.InboundNetworkMinDelayMs = 50` worked and read back 50, and was restored to 0. The docs' presets give realistic targets: Home Wi-Fi 30 ms each way with 12 to 15 ms jitter, 4G/LTE 45 to 55 ms with 20 to 30 ms jitter, bad 3G 150 to 180 ms. Values add to the real connection, apply to an active playtest immediately when set through the simulator, and aren't kept after a Studio restart. Apply them before starting the interaction for clean comparisons, and reset to 0 afterwards.

## lead.loghistory | LogService history scope
topic: Roblox MCP
depth: 3
parent: art.verify.logs
from_lead: How long is LogService history kept, and does it include messages logged before a script asks?
sources: https://create.roblox.com/docs/reference/engine/classes/LogService.md ; https://create.roblox.com/docs/studio/testing-modes.md
tags: logservice, log history, team test, console gate

GetLogHistory returns every message the side has shown in its Output since the session started (message, MessageType, timestamp, and context for structured logs), so a gate run after an action sees earlier messages too. Only LogService:ClearOutput() empties it; a gate that wants only new messages can clear first or compare timestamps. In a Team Test, GetLogHistoryAsync(player.User) reads a participant's client log, and User.fromId(0) reads the server's, from a participant's client.

## lead.memory-apis | Script APIs for memory and draw calls
topic: Roblox performance
depth: 3
parent: art.verify.audit
from_lead: Which Studio APIs let a script read memory by category or draw calls?
sources: https://create.roblox.com/docs/reference/engine/classes/Stats.md
tags: stats, memory, draw calls, developermemorytag, microprofiler

Stats gives scripts total memory (operating system figure), InstanceCount, MovingPrimitivesCount, frame and network timings, and per-category memory through GetMemoryUsageMbForTag with a DeveloperMemoryTag when MemoryTrackingEnabled is true; the all-categories methods are InternalTest-only. Stats also holds a tree of StatsItem values plugins can read. Stats also documents SceneDrawcallCount, SceneTriangleCount, ShadowsDrawcallCount and CPU and GPU render times, readable from a client script; an earlier version of this note wrongly said no script API returns draw calls (corrected 2026-12-21, see disc.bakery-reuse). They describe what the camera sees that frame, so fix the camera first. Audits run in Edit still use the instancing ratio and unique textures.

## lead.test-selection | Choosing what to test after a change
topic: LLM-first game development
depth: 2
parent: art.skill.verify
from_lead: How do automated game-testing agents choose what to test after a change?
sources: https://arxiv.org/abs/2512.00560 ; https://arxiv.org/pdf/2603.17973 ; https://arxiv.org/pdf/2512.12706
tags: regression test selection, impact analysis, game testing, agents

Three approaches appear in 2025 to 2026 research: code-graph impact analysis (GameRTS builds a state-transition graph from code and re-tests what a diff touches), LLM reading of change logs mapped to tests (SAGE), and a knowledge graph the LLM reasons over to scope an update's impact (KLPEG). For coding agents, TDAD uses graph impact analysis to tell the agent which tests to verify, cutting regressions. Here, the milestone's "done when" plus the systems the change touched (tags, remotes, attributes named in the diff) pick the scripted playtests; the knowledge graph's based_on links play KLPEG's role for the toolkit itself.

## lead.studio-test-services | Studio services for scripted testing
topic: Roblox MCP
depth: 3
parent: art.verify.probe
from_lead: Do NetworkSettings changes made in Edit apply to a playtest that is already running?
sources: https://create.roblox.com/docs/studio/testing-modes.md ; https://create.roblox.com/docs/reference/engine/classes/StudioTestService.md ; observed: GetService through execute_luau, Studio 0.751, 2026-12-21
tags: studiotestservice, virtualinput, multi-client, device simulator, scripted testing
leads: Can execute_luau call StudioTestService:ExecuteMultiplayerTestAsync, given it may need plugin security?

Found while answering the network lead: Studio exposes three Studio-only services for scripted testing, and all three were available from execute_luau here. StudioTestService starts a solo Test (ExecutePlayModeAsync) or Run session, or a server with up to 8 simulated clients (ExecuteMultiplayerTestAsync), adds players mid-test (AddPlayers), passes arguments in (GetTestArgs), lets clients leave (LeaveTest), and ends the test from the server with a result value (EndTest) that the launching call returns. VirtualInput (from UserInputService:CreateVirtualInput) sends mouse, keyboard and pointer events processed like real hardware. StudioDeviceSimulatorService switches device presets. The docs say whether a playtest picks up network values set in the simulator (immediately), but not for values set from Edit, so that lead stays open.

## lead.source-crlf | Script.Source keeps line endings and trailing spaces
topic: Roblox MCP
depth: 2
parent: disc.source-roundtrip
from_lead: Does Studio normalise line endings or trailing whitespace in Script.Source set by plugins?
sources: observed: ModuleScript.Source set to "a\r\nb  \n" through execute_luau (Edit), Studio 0.751, 2026-12-21
tags: script source, line endings, crlf, whitespace, sync

No. Setting a ModuleScript's Source to a string with a CRLF line ending and trailing spaces and reading it back returned the same bytes, carriage return and spaces included. So push.py's hashes stay valid whatever line endings the files use, and a file with CRLF endings will keep them in Studio; formatting (StyLua) is the place to normalise them, not the push.
