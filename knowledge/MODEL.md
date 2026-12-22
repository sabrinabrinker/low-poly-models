# A model of LLM-first Roblox game development

This document turns the knowledge graph in `knowledge/` into one working model: how a game gets built in Roblox when an agent (Claude Code) does most of the building through the Roblox Studio MCP server, the Blender MCP server and local tools, and a person directs it and approves the steps that can't be undone.

Every claim points to the notes it comes from, written as `[note.id]`. To read one, search `knowledge/corpus/` for `## <id>`, ask `kg.py query` a question, or open it in the graph viewer. The model is current as of December 2026. Treat any API it names as something to look up again before use [rbx.docs-for-agents].

## The model in one paragraph

A Roblox game is built as a sequence of small, tested phases. Each phase is planned in a written brief, built by an agent through tools, checked by machines first and people last, and saved to Git before the next phase begins. Code lives as text in Git and syncs into Studio. Art comes from a reusable, budgeted pipeline, and each art asset is uploaded once and then reused by reference. Engine-native systems (server authority, input actions, streaming, SLIM, procedural models) come before anything hand-rolled. Anything permanent (uploads, publishing, Robux, permissions) waits for the person's approval. The model treats verification as the real product of the workflow: whatever makes checking cheap makes the whole game cheap.

```
 brief ──► plan phase ──► look up APIs ──► build through tools ──► verify ──► commit ──► next phase
   ▲                                            │                    │
   │                                            └── correct (≤3) ◄───┘
   └──────── playtest findings, analytics, live-ops changes ◄────────────────────────────┘
```

## 1. Ten premises

The ground the model stands on: Roblox experiences are multiplayer Luau programs built in Studio and published to every device [rbx] [rbx.luau] [rbx.dev]; their 3D art comes from tools like Blender and arrives as MeshParts [asset] [bl].


1. **The agent builds; the person directs and approves.** The core loop is plan, act through tools, verify, correct. The person sets direction, judges results and owns every irreversible step [llm] [rbx.agentcontext].
2. **Verification is the product.** The economics of LLM-first development depend on checks being cheap and automatic. Run deterministic checks (types, lint, budgets, geometry) before runtime checks, runtime before visual, and visual before human [llm.budget] [gd.gates] [rbx.types.agents].
3. **Reuse tested building blocks; generate parameters, not code.** Short, modular code fails less. A tested library plus saved recipes makes each new thing 20 to 60 lines of calls instead of hundreds of lines of raw API [llm.cheap] [llm.recipes] [bl.apicheck].
4. **Assume your API knowledge is a version behind.** Most failed Blender scripts in benchmarks used removed APIs. Roblox ships a best-practices list precisely to correct stale training data. Look things up before writing them [bl.apidrift] [rbx.bp] [rbx.docs-for-agents].
5. **Permanence is a cost.** Uploads create assets that can't be deleted through Open Cloud, failed imports still leave assets behind, and publishing is public. Minimise one-way doors and route each one through a person [rbx.mcp.moderation] [rbx.mcp.minimise-uploads].
6. **Engine-native beats hand-rolled.** Use Server Authority, the Input Action System, streaming, SLIM, ProceduralModels, Animation Graphs, the Character Controller Library and the new Audio API instead of writing your own [rbx.bp] [rbx.serverauth] [rbx.inputactions].
7. **Performance is designed in, not tuned at the end.** Instancing, anchoring, streaming, collision fidelity and texture reuse are decided when assets and scripts are made, because one badly made asset can slow a whole scene [perf] [gd.pipeline] [perf.instancing].
8. **Text is the source of truth; binaries are regenerated or referenced.** Code, recipes, palettes and metadata live in Git; meshes and images live on Roblox as asset IDs; placed content lives in the place file [rbx.sync-vs-rojo-assets] [rbx.rojo.modes] [gd.meta].
9. **Time is the budget.** The median DevEx creator earns about $1,500 a year, so the workflow must cost nothing per asset: free tools, code-built content and one texture upload per game [rbx.earn] [rbx.earn.cost].
10. **Context is loaded just in time.** The agent queries this graph and Roblox's docs for the few notes a task needs instead of holding everything [llm.kg] [llm.coverage] [rbx.skills].

## 2. The system: who and what does the work

| Part | Role in the model | Notes |
|---|---|---|
| Person | Writes or approves the brief; approves uploads, publishing, permissions and anything involving Robux; sets Studio-only settings such as upload folders; judges feel and fun | [llm] [rbx.permscope] |
| Claude Code (the agent) | Plans phases, writes code and recipes, drives Studio and Blender, runs checks, commits | [rbx.mcp.harness] |
| Roblox Studio MCP server | The live engine: read and edit scripts, run Luau in Edit, Client or Server, explore the data model, playtest with simulated input, capture the screen, insert assets, call Open Cloud with the Assistant's token | [rbx.mcp] [rbx.mcp.tools] [rbx.mcp.opencloud] |
| Studio subagents | Move exploration, screen capture and unit-test work out of the main agent's context, returning a summary | [rbx.mcpsubagent] |
| Roblox Assistant skills | In-Studio procedures (import asset, permissions, scene analysis, profiling, unit tests, server authority) the agent can read and author; one workflow can ship as both a Claude Code skill and a Roblox skill | [rbx.skills] [rbx.skills.builtin] [rbx.skills.vs-claude] |
| Script Sync or Rojo | Mirrors code between Git folders and Studio services | [rbx.scriptsync] [rbx.rojo] |
| Studio CLI | Opens places, runs Luau scripts headlessly for smoke tests, dumps the API surface | [rbx.cli] [rbx.cli.ci] |
| Blender MCP server | The live Blender session: run Python, inspect scenes, render thumbnails, search the bundled API and manual. Use the official Blender Lab server; the community server uses a different add-on and protocol | [blmcp] [blmcp.tools] [blmcp.arch] [blmcp.community] |
| Background Blender | Batch builds and exports of many assets without touching the open scene | [blmcp.cli] [blmcp.batch] |
| `lowpoly` plugin (this repo) | Budgeted, palette-based static prop recipes, checks, export and Studio placement | [llm.recipes] [gd.style] |
| This knowledge graph | Just-in-time context with community-level coverage | [llm.kg] [llm.graphragzero] [llm.emeans-kg] |

Two security facts shape the setup. A connected MCP client can read and modify any place the user can open, not just the open one [rbx.mcp]. The Blender add-on's sandbox is guidance, not isolation: anything Python can do, the agent can do [blmcp.sandbox]. Both mean the agent's own care and the person's approvals are the real safeguards.

## 3. The lifecycle

The game moves through eight phases. Each has an entry condition, the agent's work, an exit gate and the approvals it needs. This follows the standard concept, pre-production, production, polish, launch and live-ops arc, adapted to Roblox, where weekly live updates are central [gd] [gd.greybox].

### Phase 0: Set up the workshop

**Agent work**
- Confirm both MCP servers respond. List Studio instances and address each by `studio_id`, re-listing after a place closes [rbx.mcp.setup] [rbx.mcp.instances].
- Read `bpy.app.version` before writing Blender code [bl.apicheck].
- Read the experience's MCP permissions with `get_permissions`, noting `has_own_permissions` [rbx.mcp.permissions] [rbx.permscope].
- Create the repository: code folders mirroring Studio services, the place file kept out of Git, and pinned toolchain versions [rbx.mcp.harness] [rbx.rojo].
- Install the FOSS toolchain in section 7.

**Exit gate**
- Both MCP servers respond.
- `upload_directories` lists the repository's export folder for this specific experience. If it is empty, check the default-versus-experience split before anything else [rbx.uploaddirs].
- Lint, format and type-check commands run on an empty project.

**Person approves:** installing tools, permission scopes and the upload folders, which only they can add in Studio.

### Phase 1: Write the brief

**Agent work:** draft a game context file (like Roblox's `WAVE_SURVIVAL.md`) [rbx.agentcontext] [llm.roblox-agentic]. It covers:
- the goal and the core loop;
- the target devices, defaulting to low-end mobile;
- the architecture rules from section 4;
- where things live;
- modern APIs to prefer;
- phase-by-phase milestones, each with a testable outcome;
- the list of actions that need approval.

Roblox's Planning Mode produces a similar mini design document and can be used alongside it.

**Exit gate:** every milestone has a check a machine can run.

**Person approves:** the brief.

### Phase 2: Build the skeleton

**Agent work**
- One server entry Script and one client entry Script; nearly all code in ModuleScripts with `start()` [rbx.locations].
- `--!strict` everywhere [rbx.types] [rbx.types.agents].
- CollectionService tags as the hook for instance behaviour, instead of scripts inside Workspace [rbx.tags].
- If the game has competitive movement or combat, Server Authority from day one [rbx.serverauth] [rbx.attrlimits]:
  - `AuthorityMode = Server` and its prerequisites;
  - `BindToSimulation`;
  - `time()`;
  - InputActions for every simulation-affecting input [rbx.inputactions].
- Streaming on, and scripts written to tolerate missing instances [streaming].

**Exit gate**
- A playtest starts with zero errors in `get_console_output`.
- The type checker and linter are clean.
- The sync status reports every synced script in place [rbx.mcp.harness].

### Phase 3: Make it playable (greybox)

**Agent work**
- Lay out the world with parts and ProceduralModels for anything whose structure depends on size, such as stairs, fences and bridges [procmodel] [procmodel.vs-mesh].
- Because recipe-built low-poly props are as fast to make as grey boxes, use near-final props for anything players must recognise, so playtests aren't distorted by programmer art [gd.placeholder].
- Build the core loop one milestone at a time, each verified by a scripted playtest [rbx.playtestqa] [llm.playtest].
- Test with 50 to 150 ms of simulated latency, because Studio defaults to none [rbx.clientserver].

**Exit gate:** a scripted playtest completes the core loop.

**Person approves:** that it is fun enough to continue, a judgement no check replaces.

### Phase 4: Vertical slice and pipeline

**Agent work:** produce one small area at final quality, proving that the content pipeline can keep pace [gd.greybox] [gd.pipeline]. This is when the asset decisions in section 5 are fixed:
- the palette (or vertex colours, if the open test in section 6 passes);
- size-class budgets;
- variants per prop;
- the library location;
- metadata sidecars [gd.meta] [rbx.library].

**Exit gate**
- Every slice asset passed the pre-export and post-insert gates.
- The Render Stats draw-call count stays flat as copies of a prop are added, showing that instancing holds.
- Memory and frame time meet the target device's budget [perf.instancing] [perf.memory].

**Person approves:** each upload, and the look of the slice.

### Phase 5: Production

**Agent work**
- Features continue one tested phase at a time.
- Content scales by recipes and seeds, not new code: three to five variants per common prop, placed with random yaw and 0.8 to 1.2 uniform scale [perf.variants] [perf.variety] [gd.seeds].
- Set dressing groups nearby props under one parent Model with SLIM on the parent [slim] [slim.grouping].
- Stable shared props become Packages once several places or collaborators use them [rbx.packages] [rbx.packages.props].

**Exit gate (per feature):** unit tests, scripted playtest, a Git commit.

### Phase 6: Verification and quality assurance

Run continuously from Phase 2, and in depth before launch.

**Agent work**
- **Unit tests** with Jest-Lua or TestEZ, through the `rbx-unit-test` skill or Lune outside Studio [rbx.skills.builtin].
- **Playtest agents** that walk, press keys and click, then read logs and screenshots [rbx.playtestqa] [llm.playtest].
- **Collision tests:** walk into props and confirm block or pass-through [rbx.playtestqa].
- **Profiling:** MicroProfiler scopes for each performance area, scene analysis for instancing and memory, and Developer Console memory counters [perf] [perf.scripts] [rbx.skills.builtin].
- **Headless smoke tests** through the Studio CLI for asset audits [rbx.cli.ci].

**Exit gate:** no regressions against the previous build's numbers.

### Phase 7: Polish

**Agent work**
- Lighting tuned for the art style: angled sun, cool ambient against warm sun, ColorShift for hue-shifted shading [bl.lighting].
- Shadows off on small parts, transparency kept in check, RenderFidelity left on Automatic [perf.rendering] [asset.lod].
- Animations through Animation Graphs, driven by parameters [rbx.animgraph].
- Joints handled the AnimationConstraint way before the 18 February 2027 avatar switch [rbx.joints].
- Audio through the new Audio API [rbx.bp].
- UI and effects to the house style in `references/STYLE.md`: native Frames with UICorner, UIStroke and UIGradient, one menu manager with gamepad selection, shine by tweening a gradient's Offset, chat highlights through TextChannel:DisplaySystemMessage on each client; effects client-only with a play call that returns a stop function, Beams for shape and a lite mode for phones [ref.ui] [ref.ui.shine] [ref.ui.gamepad] [ref.ui.chat] [ref.fx] [ref.fx.beams].

**Exit gate:** performance budgets still met.

### Phase 8: Launch and live operations

**Agent work**
- Prepare a publish checklist: policy checks for paid random items, text filtering, data-store keys by user ID, monetisation [rbx.bp] [rbx.earn].
- Analytics and A/B configs through the Roblox skills [rbx.skills.builtin].
- Weekly updates follow the same phase loop.

**Person approves:** publishing, every product and price, and anything touching players' data.

## 4. The inner loop: how each task is done

Every task, from a function to a prop, runs the same loop. This is where the cost savings come from.

1. **Load context.** Query the graph and Roblox's docs index for the task; read `best-practices.json` for anything new [llm.kg] [rbx.docs-for-agents]. Never guess a docs URL.
2. **Prefer existing blocks.** Use a library function, recipe, Roblox skill, engine system or Creator Store asset before writing new code [llm.cheap] [rbx.bp].
3. **Act through the right tool.**
   - Code: synced files.
   - Instances and settings Script Sync can't reach: `execute_luau` or `multi_edit`.
   - Assets: background Blender for batches, live Blender for previews.
   - Large explorations: Studio subagents [rbx.scriptsync] [blmcp.batch] [rbx.mcpsubagent].
4. **Verify up the ladder**, stopping at the first failure:

   | Rung | What it checks | Cost | Notes |
   |---|---|---|---|
   | Static | Types, lint, format, API existence (from the `--api` dump), triangle budgets, manifold and floating-part checks | Milliseconds, no engine | [rbx.types.agents] [rbx.cli] [gd.gates] [gd.floating] |
   | Runtime | Console output in a playtest, unit tests, `run_script_in_play_mode` structured results | Seconds | [rbx.playtestqa] [llm.roblox-agentic] |
   | Behavioural | Scripted playtest with navigation and input; collision walk-ins | Tens of seconds | [rbx.playtestqa] |
   | Visual | Renders or screen captures from a few fixed angles, answering checklist questions | Images in context, so costly | [blmcp.visual] [llm.budget] |
   | Human | Feel, fun, look, approvals | The scarcest resource | [llm] |

5. **Correct with a cap.** Retry with the traceback, at most two or three times; tracebacks recover most API errors [llm.benchmarks] [llm.budget]. If the cap is hit, stop and report.
6. **Checkpoint.** Commit after every verified step, so a bad step is one revert away [rbx.mcp.harness].

## 5. Sub-models

### 5.1 Code architecture

| Rule | Why | Notes |
|---|---|---|
| One client and one server entry; ModuleScripts with `start()` | Predictable load order, one place to look | [rbx.locations] |
| Shared modules in ReplicatedStorage; large server-only objects in ServerStorage | Everything in ReplicatedStorage replicates on join | [rbx.locations] [perf.loadtimes] |
| Behaviour attached by CollectionService tags and attributes | Assets stay script-free, SLIM-eligible and safe to share | [rbx.tags] |
| `--!strict` and typed module exports | Turns runtime errors into warnings the agent reads before running | [rbx.types] [rbx.types.agents] |
| Server authority for movement or combat that matters; InputActions for input | Prevents speed and fly exploits; inputs replay in resimulation | [rbx.serverauth] [rbx.inputactions] |
| Short attribute names and values on predicted instances | Mismatch triggers rollback; only the first 64 attributes, names of at most 50 characters | [rbx.attrlimits] |
| Remote traffic as small, infrequent deltas; tweens and effects on the client | Replication cost and jitter | [perf.network] |
| Per-frame work only when essential; Parallel Luau for heavy maths outside the data model; `--!native` for hot numeric server code | Luau runs on the main thread until it yields | [perf.scripts] [rbx.parallel] [rbx.parallel.safety] [rbx.parallel.comm] [rbx.native] |
| Clean up connections and player-keyed tables on leave | Leaks keep values alive | [perf.scripts] |
| Humanoids only where needed; AnimationController for static NPCs; pooled NPCs | Humanoids are expensive | [perf.humanoid] |

### 5.2 Asset decisions

Pick the cheapest source that meets the need:

| Need | Source | Notes |
|---|---|---|
| Structure that depends on size or parameters (stairs, fences, bridges, tables) | ProceduralModel from parts | [procmodel] [procmodel.vs-mesh] |
| Static prop with a simple form, repeated often | Blender recipe in the lowpoly library, palette-coloured | [bl.ai-vs-code] [llm.recipes] |
| Organic or one-off complex form | AI mesh (`generate_mesh`), then decimate, shade flat and snap to the palette | [bl.ai-mesh-convert] [bl.decimate] [bl.decimate.planar] |
| Something that already exists in good quality | Creator Store via `search_asset` and `insert_asset` | [rbx.mcp.tools] [rbx.insertasset] |
| A prop that sways or flaps | A separate class: rigged R1 mesh, few per scene, no SLIM; weights from vertex groups, at most four influences per vertex | [rbx.rigging] [rbx.rigging.collision] [bl.rig.roblox] [bl.rig] [bl.rig.deform] [bl.rig.parenting] [bl.rig.influences] |
| Characters and avatar items | R15 rules, cages, UGC validation; out of scope for the static prop pipeline | [rbx.r15] [asset.cages] [rbx.ugcvalidation] |

**Modelling rules for Blender assets**
- Silhouette first, flat shading, consistent polygon density [bl.lowpoly-look] [bl.flatshade].
- Explicit triangulation [asset.ngons].
- Sink overlapping pieces into each other rather than letting faces touch flush [gd.overlap].
- Origin at bottom centre; transforms applied; one Blender unit equals one stud [asset.units] [asset.stud].
- Export as glTF with normals [bl.flatshade.export] [asset.export].
- Build with bmesh rather than operators [bl.bmesh] [bl.mesh] [bl.modifiers].
- Carry colour as a face attribute converted to UVs at finish [bl.facelayer].
- Stable vertex ordering so seeds reproduce [gd.seeds.order].

**Texturing choices, in order of cost**

| Choice | When to use it | Notes |
|---|---|---|
| Vertex colours | Zero images; must be verified first (section 6) | [asset.vertexcolor] [bl.tex.vcol] |
| One palette atlas per game | Collapsed UVs, ramps with hue shift, gutters against mip bleed | [perf.palette] [bl.uv.collapse] [bl.palette-design] [bl.ramps] [perf.mipmaps] |
| Gradient swatches | Cheap vertical shading on tall props | [bl.uv.gradient] |
| Trim sheets | Architecture | [perf.trimsheet] |
| SurfaceAppearance PBR | Hero assets only, at the resolutions in the guidelines | [rbx.pbr] [asset.texres] [asset.texturing] |

- Tint with `SurfaceAppearance.Color` rather than uploading colour variants, noting that different tints can split instancing [rbx.pbr.tint].
- Use Pixelated resampling only when UVs cross swatch borders [rbx.pbr.pixelated].
- Baked AO goes into darker swatches unless vertex colours prove to work [bl.tex.ao] [bl.tex.bake].

**Collision** [asset.collision] [perf.collision]

| Kind of object | Setting |
|---|---|
| Decoration | CanCollide, CanTouch and CanQuery off, with Box fidelity |
| Small props | Box |
| Medium props | Hull |
| Large complex props | Invisible part colliders |
| Anywhere | Never Precise without a reason |

Anchor everything static [perf.timestep].

**Gates and records**
- Gates before export and after insert [gd.gates] [gd.floating].
- A metadata sidecar in Git and attributes on the ServerStorage master [gd.meta] [rbx.library].
- Masters in `ServerStorage.LowPolyProps.<game>`, with copies placed by Clone [rbx.library].

**Importer and hierarchy details**
- Use the Importer with "Upload to Roblox" off to iterate without permanent copies [asset.importer] [rbx.mcp.minimise-uploads].
- Repair scripts walk descendants, because glTF nests a Model per primitive [asset.gltf-hierarchy].
- Objects named `_Att` in Blender arrive as Attachments [asset.naming].
- Texture work in Blender covers material nodes, image textures, painting and baking [bl.tex] [bl.uv].
- Geometry Nodes scatter previews how many variants a scene needs before anything is uploaded [bl.geonodes] [bl.geonodes.scatter].

### 5.3 Performance budgets

| Lever | Rule of thumb | Notes |
|---|---|---|
| Draw calls | One mesh asset per prop variant, duplicated in Studio; never import whole scenes at once | [perf.instancing] [perf.memory] |
| Triangles | Under 200 for props below 4 studs, 800 for 4 to 16 studs, 2,500 above; hard cap 20,000 per mesh | [asset.specs] [bl.flatshade.vertexcount] |
| Texture memory | Pixel count matters, not file size; most images at most 512 px; one palette for all props | [perf.memory] [asset.texres] |
| Physics | Anchored static art, adaptive stepping, cheap fidelity | [perf.timestep] [perf.collision] |
| Join time | Streaming on; library in ServerStorage; light ReplicatedFirst; no PreloadAsync on all of Workspace | [perf.loadtimes] [streaming] [streaming.modes] |
| Distance | SLIM on grouped static areas; avoid exactly coplanar faces | [slim] [slim.grouping] [slim.zfight] |
| Rendering | Fewer shadow casters, less overdraw, sensible cluster sizes | [perf.rendering] |

### 5.4 Safety and permanence

| Action | Reversible? | Who decides | Notes |
|---|---|---|---|
| Editing code or instances in Studio | Yes (Git, undo, place versions) | Agent | [rbx.mcp.harness] |
| Saving the place | Yes; `save_place` never publishes | Agent | [rbx.mcp.tools] |
| Uploading a model or image | No: permanent asset, can't be deleted through Open Cloud | Person, each time | [rbx.mcp.moderation] |
| Re-uploading after a rejection | Never | Nobody | [rbx.mcp.moderation] |
| Changing MCP permission scopes | Yes, but changing the default affects every experience that follows it | Person | [rbx.permscope] |
| Adding upload folders | Only the person can, in Studio; never copy files to get around it | Person | [rbx.mcp.permissions] |
| Converting to a Package | Ownership can't be transferred later | Person | [rbx.packages] |
| Publishing, products, prices, ads | Public and financial | Person | [rbx.earn] |

### 5.5 Cost

The four costs are tokens, wall time, permanent platform resources and money [llm.cheap].

- **Tokens:** short skills that load recipes by name only, compact JSON check output instead of screenshots, and visual review only for new recipes [llm.cheap] [llm.recipes].
- **Wall time:** background batch builds, Studio subagents, and parallel work where the engine allows it [blmcp.batch] [blmcp.mainthread] [rbx.mcpsubagent].
- **Permanent resources:** one palette upload per game, a few variants per prop, and Importer iteration without uploading [rbx.mcp.minimise-uploads].
- **Money:** none per asset: Blender, code-built recipes and FOSS tools; paid generators only when a form is out of reach [bl.ai-vs-code] [rbx.earn.cost].

Verification compute is the one cost to spend more on as the project grows: a scaled small verifier beats an unscaled large model [llm.budget].

### 5.6 Knowledge upkeep

This graph is a dated snapshot.
- Rebuild it after adding notes and re-run `kg.py validate` to catch retrieval regressions [llm.eval].
- Run `kg.py refine` to find redundant topics to merge and thin or long-axis topics that need research [llm.emeans] [llm.emeans-kg] [llm.communities].
- Search locally with `kg.py query`; use `-g` for broad questions that need one note per community [llm.coverage].

**Imported packages.** A package of claims from outside goes in `knowledge/sources/<name>/` and is imported with `ingest_seed.py`, never pasted into notes: its ids, sources and claim kinds stay attached, and later corrections go in `crosswalk.json` [art.ingest]. A note with a `scope` applies to that game only.

**Before building an asset**, run `brief.py "<asset>" --game <game>`; after changing it or the graph, run `brief.py --test` [art.asset-brief].

**Cataloging.** Every discovery, invention, script, skill and protocol goes into the graph, then gets screened for leads [art.catalog] [lead.provenance] [lead.memory-staleness]:
1. Anything built in the repository gets a `kind: artifact` note: `path` (the files), `based_on` (the research it applies), and one lead, the most useful open question it raises.
2. Anything learned by experiment gets a `kind: discovery` note whose source says how it was observed (tool, Studio or Blender version, date). Game sessions log these in the game's `.roblox/discoveries.md` for later cataloging here.
3. `kg.py screen --kind artifact --kind discovery` matches each lead against the graph. Read the best match: add `answers:` to a note that really answers it, research the rest (each answer becomes a note with `from_lead` and its own leads), or leave it open as an experiment.
4. `kg.py check`, `build`, `validate`, then `knowledge/catalog.py stamp`. File hashes in the stamp mark artifact notes stale when their files change, and `based_on` edges show which artifacts to re-check when research changes.
5. A Stop hook (`hooks/catalog_check.py`) runs `catalog.py scan` in this repository and blocks the stop once while anything is uncataloged.

## 6. Open questions to test before relying on them

| Question | Cheapest test | Notes |
|---|---|---|
| Do Open Cloud model uploads keep vertex colours like the Importer, and do they combine with a TextureID? | A six-colour cube through the interactive Importer preview first; spend one upload only if it shows | [asset.vcol-import] [asset.vcol-test] |
| Why did `upload_directories` stay empty here? | Re-read `get_permissions` for the specific experience after the person adds folders there | [rbx.uploaddirs] |
| Is Script Sync (beta) stable enough, or should code use Rojo? | Sync one service, run `GetStatus` during a playtest | [rbx.scriptsync] [rbx.sync-vs-rojo-assets] |
| Do Server Authority's prerequisites fit the game's other systems (tools aren't fully supported yet)? | Enable it in the skeleton phase on a copy | [rbx.serverauth] |

## 7. FOSS toolchain, requested upfront

Already on this Mac: Blender 5.3 with the Blender MCP add-on, Roblox Studio, Git, GitHub CLI, Homebrew, uv and Python. Everything below is free and open source; versions are what Homebrew offered on 20 December 2026.

Installed on 20 December 2026: the core code tier (Rojo 7.8.1, Wally 0.3.2, Selene 0.33.0, StyLua 2.7.0, Luau 0.751, Lune 0.11.2, luau-lsp 1.71.0). The other tiers are not installed; install them when a phase needs them.

| Tier | Tool | What it does in the model | Phase | Install |
|---|---|---|---|---|
| Core code | Rojo 7.8.1 | Builds places from files; an alternative to Script Sync for code and CI | 0, 2 | `brew install rojo` |
| Core code | Wally 0.3.2 | Luau package manager, which brings in Jest-Lua or TestEZ | 2, 6 | `brew install wally` |
| Core code | Selene 0.33.0 | Luau linter, the static rung of the ladder | every phase | `brew install selene` |
| Core code | StyLua 2.7.0 | Formatter, so diffs stay readable | every phase | `brew install stylua` |
| Core code | Luau 0.751 | `luau-analyze` type checks plain `--!strict` Luau outside Studio (Roblox code is checked by luau-lsp, below) | every phase | `brew install luau` |
| Core code | Lune 0.11.2 | Runs Luau scripts and tests outside Studio | 6 | `brew install lune` |
| Core code | luau-lsp 1.71.0 | Roblox-aware strict type checking (`luau-lsp analyze` with the Roblox definitions file and a Rojo sourcemap), for the editor and the agent | every phase | GitHub release from JohnnyMorganz/luau-lsp; definitions from its `scripts/globalTypes.None.d.luau` |
| Assets | Node.js 26 with glTF-Transform | Inspect and validate GLBs (triangles, attributes such as COLOR_0) before any upload | 4, 5 | `brew install node`, then `npm i -g @gltf-transform/cli` |
| Assets | ImageMagick 7.1 | Build and check palette PNGs, swatch gutters, UI sprite sheets | 4, 7 | `brew install imagemagick` |
| Content | Krita 5.3 | Paint textures, UI art and icons | 7 | `brew install --cask krita` |
| Content | Audacity 4.0 | Edit and loudness-match sound effects | 7 | `brew install --cask audacity` |
| Content | FFmpeg 9.1 | Convert audio and video into upload formats | 7 | `brew install ffmpeg` |
| Optional | darklua 0.19 | Transform Luau (for example bundle or strip code) | 8 | `brew install darklua` |
| Optional | Blockbench 5.2 | Boxy and voxel-style models and pixel textures | 4 | `brew install --cask blockbench` |
| Optional | GIMP, Inkscape | Image editing, vector UI | 7 | casks need `brew update` first |

Jest-Lua or TestEZ come through Wally once a project exists, not as system installs. The `roblox-game-dev` skill's `scripts/check.sh` runs StyLua, Selene and luau-lsp in one command. Nothing in this table needs an account, an API key or a payment.
