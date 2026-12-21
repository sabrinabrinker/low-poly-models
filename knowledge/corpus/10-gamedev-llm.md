# Game development and LLM-first game development

## gd | Game development
topic: Game development
depth: 0
parent: -
sources: https://www.gamedeveloper.com/game-platforms/what-you-should-take-out-of-pre-production ; https://www.seeles.ai/game-glossary/vertical-slice
tags: game development, production, pipeline
leads: What separates greyboxing from a vertical slice? ;; What makes an asset pipeline efficient? ;; How should procedural content be seeded? ;; How is a game's visual style kept consistent?

Game development runs through concept, pre-production (prototypes, the vertical slice, pipeline definition), production (content at scale), polish, launch and live operations. Pre-production should leave behind not just a prototype but a documented pipeline, because production behaves like an assembly line where each stage's output is the next stage's input. On Roblox, live operations are unusually central: games update weekly, and success is measured in engagement and retention.

## gd.greybox | Greyboxing versus the vertical slice
topic: Game development
depth: 1
parent: gd
from_lead: What separates greyboxing from a vertical slice?
sources: https://www.seeles.ai/game-glossary/grayboxing ; https://www.gamedeveloper.com/game-platforms/what-you-should-take-out-of-pre-production ; https://unity.com/en/blog/placeholder-asset-problem
tags: greybox, blockout, vertical slice, placeholder
leads: Does fast asset generation change the greybox-first rule?

Greyboxing (blockout) tests layout, scale and flow with rough geometry while changes are cheap. A vertical slice is a small representative piece of the game at final quality, proving both the experience and that the pipeline can produce content at the needed pace. Common pitfalls: polishing prototypes like production content, and accumulating unoptimised experimental tech that needs cleanup after the slice.

## gd.placeholder | Fast asset generation and greyboxing
topic: LLM-first game development
depth: 2
parent: gd.greybox
from_lead: Does fast asset generation change the greybox-first rule?
sources: https://unity.com/en/blog/placeholder-asset-problem
tags: placeholder art, playtesting, ai assets

Unity's 2026 argument: "greybox first, art later" existed because art was slow, and programmer art can distort playtests (testers judge grey cubes harshly or misread objects). When a pipeline can produce style-consistent props in minutes, playtests can use near-final props early, while layout is still iterated with simple geometry. Cheap, recipe-built low-poly props are effectively greybox-speed final art, provided they stay on budget and on palette.

## gd.pipeline | Asset pipeline design
topic: Game development
depth: 1
parent: gd
from_lead: What makes an asset pipeline efficient?
sources: https://developers.meta.com/horizon/blog/asset-pipeline-design-in-vr/ ; https://gamedeveloper.com/production/a-modern-asset-pipeline-introduction
tags: asset pipeline, ingestion, validation, automation
leads: Which checks belong at pipeline gates? ;; How should asset metadata be tracked?

Meta's VR guidance splits a pipeline into ingestion (getting source files into engine formats), management (versioning, metadata, dependencies) and tools and environment. A pipeline needing heavy manual artist steps can take days per asset. Asset quality drives performance: one badly made asset can slow a whole scene. Good pipelines automate conversion, validate at each gate, keep sources and exports traceable, and make re-export of every asset a single command.

## gd.gates | Validation gates for assets
topic: Creating assets for Roblox
depth: 2
parent: gd.pipeline
from_lead: Which checks belong at pipeline gates?
sources: lowpoly-props lowpoly/checks.py ; https://arxiv.org/html/2606.01057v1 (3DCodeBench)
tags: validation, checks, budgets, manifold
leads: How can floating parts be detected automatically?

Gate checks before export: triangle count within the size-class budget and below Roblox's 20,000 per mesh; transforms applied; origin at bottom centre; no non-manifold edges or loose vertices; required material and colour data present. Checks after upload and insert: real size in studs matches the sidecar, TextureID set, collision fidelity and render fidelity as intended. 3DCodeBench suggests one more geometric gate: no disconnected or floating components, its main failure mode once code runs.

## gd.floating | Detecting floating parts
topic: Blender modeling
depth: 3
parent: gd.gates
from_lead: How can floating parts be detected automatically?
sources: https://arxiv.org/html/2606.01057v1 (3DCodeBench failure analysis) ; bmesh connected-component practice
tags: connectivity, floating geometry, validation
leads: How can overlapping closed pieces still count as attached?

Count connected components with a flood fill over bmesh edges; a prop built from separate closed primitives naturally has many components, so connectivity alone isn't the test. Instead check that each component's bounding box touches or overlaps another component (or the ground at z=0) within a small tolerance; a component touching nothing is floating. This catches leaves hovering above a trunk or a lid not resting on a barrel, the errors that renders and similarity metrics miss.

## gd.overlap | Overlapping closed pieces as attachment
topic: Blender modeling
depth: 4
parent: gd.floating
from_lead: How can overlapping closed pieces still count as attached?
sources: derived from lowpoly-props recipes (barrel hoops, tree tiers) ; slim.zfight note
tags: overlap, intersection, kitbashing, z-fighting

Low-poly props are typically kitbashed from closed primitives that interpenetrate (hoops sunk into a barrel, tree tiers overlapping); this is cheap and invisible, since hidden faces are culled, and is fine for rendering. The risks are coplanar touching faces (z-fighting, worse in SLIM composites) and wasted hidden triangles. Rules: sink pieces into each other rather than letting faces touch flush, and offset coplanar surfaces by at least 0.01 studs.

## gd.meta | Tracking asset metadata
topic: Creating assets for Roblox
depth: 2
parent: gd.pipeline
from_lead: How should asset metadata be tracked?
sources: lowpoly-props exporter.py sidecar JSON, place_prop.luau attributes
tags: metadata, provenance, asset ids

Each exported asset needs a record linking source (recipe, seed, parameters, game palette and its hash) to outputs (GLB file, triangle count, size class, expected size in studs) and to platform IDs (asset ID, palette image ID). Keeping it in a sidecar file in Git plus attributes on the Studio master copy lets any prop be rebuilt identically, lets the pipeline skip re-uploads when nothing changed, and lets a palette change be traced to every prop that needs re-export.

## gd.seeds | Seeded procedural content
topic: Game development
depth: 1
parent: gd
from_lead: How should procedural content be seeded?
sources: lowpoly-props prop.jitter (deterministic, sorted vertices) ; https://create.roblox.com/docs/en-us/scripting/multithreading.md (seeded generation example)
tags: procedural generation, seeds, determinism, random
leads: Why must jitter iterate vertices in a stable order?

Procedural content should be a pure function of parameters and a seed so results are reproducible, reviewable and cheap to store (store the seed, not the mesh). Use a dedicated random generator per asset (Python random.Random(seed), Luau Random.new(seed)) rather than global state. Roblox's own Parallel Luau terrain example passes a seed to every worker for the same reason.

## gd.seeds.order | Stable iteration order for deterministic jitter
topic: Blender modeling
depth: 2
parent: gd.seeds
from_lead: Why must jitter iterate vertices in a stable order?
sources: lowpoly-props lowpoly/prop.py (jitter sorts vertices by coordinate)
tags: determinism, bmesh, ordering

A seeded random stream only gives the same mesh if values are consumed in the same order. bmesh vertex order can change with operations or Blender versions, so the lowpoly jitter sorts vertices by rounded coordinates before drawing random offsets; it also applies the same offset to coincident vertices so welded seams stay closed. Without this, a Blender upgrade could silently change every seeded prop.

## gd.style | Keeping a consistent visual style
topic: Game development
depth: 1
parent: gd
from_lead: How is a game's visual style kept consistent?
sources: https://bugnet.io/blog/low-poly-3d-a-style-guide-for-small-teams ; https://unity.com/en/blog/game-art-styles-guide
tags: style guide, consistency, palette, density

Small teams keep style consistent with a written style guide: fixed palette, polygon-density targets per object size, shape language, bevel rules, lighting setup, and reference sheets. Inconsistency usually comes from mixing density levels and colour sources. Encoding the guide in tools (palette files, size-class budgets, building-block functions) enforces it automatically, which is what makes it workable when an LLM is the artist.

## llm | LLM-first game development
topic: LLM-first game development
depth: 0
parent: -
sources: https://about.roblox.com/newsroom/2026/04/roblox-studio-going-agentic ; https://devforum.roblox.com/t/studio-mcp-server-updates-and-external-llm-support-for-assistant/4415631
tags: llm, agents, mcp, ai-assisted development
leads: How is Roblox making Studio agentic? ;; What do code-based 3D benchmarks teach about verification? ;; How do agents playtest games? ;; What makes LLM-built assets cheap?

LLM-first development means an agent does most of the building (code, assets, scene edits) through tools such as MCP servers, while the human sets direction, approves irreversible steps and judges results. The core loop is plan, act through tools, verify (run, render, playtest, check), and correct. Its economics depend on verification being cheap and automatic, and on the agent reusing tested building blocks instead of regenerating everything.

## llm.roblox-agentic | Roblox Studio going agentic (2026)
topic: Roblox MCP
depth: 1
parent: llm
from_lead: How is Roblox making Studio agentic?
sources: https://about.roblox.com/newsroom/2026/04/roblox-studio-going-agentic (15 April 2026) ; https://devforum.roblox.com/t/studio-mcp-server-updates-and-external-llm-support-for-assistant/4415631 (21 and 25 February 2026)
tags: assistant, planning mode, playtesting agent, mcp
leads: How do agents playtest games?

April 2026: Planning Mode turns Assistant into a multistep partner that reads code and the data model, asks clarifying questions and produces an editable plan, a mini design document agents use to run tasks in parallel and check work against. Mesh Generation adds textured meshes; Procedural Models (code-controlled, prompt-generated, attribute-driven) followed. A Playtesting Agent beta uses the player character as an automated QA tester against the plan. Roblox says 44% of its top 1,000 creators used Assistant or third-party AI via MCP in March to April 2026, and that Claude, Cursor and Codex can work with Studio through the built-in MCP server. February 2026: new MCP tools get_console_output, start_stop_play, run_script_in_play_mode (Edit mode only, structured logs, errors and duration) and get_studio_mode; Assistant can use external LLM API keys (Anthropic, OpenAI, Gemini). Roadmap: parallel agents, long-running cloud agents, smarter NPCs, node-graph workflow views.

## llm.playtest | Agents as playtesters
topic: LLM-first game development
depth: 2
parent: llm.roblox-agentic
from_lead: How do agents playtest games?
sources: https://arxiv.org/html/2604.02648 ; https://arxiv.org/html/2605.28258 ; https://arxiv.org/abs/2507.11633 ; Roblox Studio MCP tools (character_navigation, user_keyboard_input, start_stop_play)
tags: playtesting, qa, bug finding, harness

Research in 2025 to 2026: QA agents running ReAct loops find implanted bugs in generated games and file structured reports; a game-generating agent paired with a GUI playtester that shares memory across rounds improves builds, with playtester feedback more traceable than human reports though idiosyncratic; modular harnesses (perception, memory, reasoning) beat bare LLMs at playing games; harness-as-verifier designs reject illegal actions and retry. In Roblox, the Studio MCP server exposes play-mode control, character navigation, keyboard and mouse input, console output and screen capture, so an external agent can play a build and read results.

## llm.benchmarks | What 3D code benchmarks teach
topic: LLM-first game development
depth: 1
parent: llm
from_lead: What do code-based 3D benchmarks teach about verification?
sources: https://arxiv.org/html/2606.01057v1 (3DCodeBench, 2026) ; https://arxiv.org/html/2504.01786v1 (BlenderGym, 2025) ; https://arxiv.org/pdf/2310.12945 (3D-GPT)
tags: benchmarks, blender python, verification, inference scaling
leads: How should retries and verifiers be budgeted? ;; Why does API drift break generated Blender code?

3DCodeBench: 212 categories from Infinigen, prompt to Blender 5.0 script to mesh; 12 VLMs; failures mostly API mismatches, and successful renders still have disconnected or floating parts. Retry with the traceback raised executability from about 0.70 to 0.97 (as summarised), while coding harnesses fixed API errors but barely changed shape quality. BlenderGym: 245 start-to-goal scene edits across geometry, lighting, material, blend shape and placement; humans far ahead of VLMs; failures include hallucinated differences, node-wiring code that won't run, and edits not matching the stated intent past about 80 lines. Earlier, 3D-GPT and SceneCraft used multi-agent LLMs calling procedural functions in Blender.

## llm.budget | Budgeting retries, verifiers and thinking
topic: LLM-first game development
depth: 2
parent: llm.benchmarks
from_lead: How should retries and verifiers be budgeted?
sources: https://arxiv.org/html/2504.01786v1 (BlenderGym verifier scaling) ; https://arxiv.org/html/2606.01057v1 (thinking budget, temperature, judge study)
tags: inference scaling, verifier, temperature, thinking budget
leads: What makes LLM-built assets cheap?

BlenderGym: with more total compute, a higher share should go to verification; a scaled small verifier beat unscaled frontier models; verifiers showed position bias, so randomise order. 3DCodeBench: thinking budget helps small models (about +19 executability points) but saturates early for frontier models, so low thinking suits the strongest models; temperatures of 1.5 or more hurt; render-based judges agree with humans more than code-only judges. For a prop pipeline: cap retries at two or three with tracebacks, run cheap deterministic checks before any visual review, and keep visual review to a few fixed angles.

## llm.cheap | What makes LLM-built assets cheap
topic: LLM-first game development
depth: 3
parent: llm.budget
from_lead: What makes LLM-built assets cheap?
sources: lowpoly-props SPEC.md and SKILL.md ; derived from 3DCodeBench and BlenderGym findings
tags: cost, tokens, recipes, reuse
leads: How can recipe libraries grow without bloating context?

Costs are tokens (reading docs, writing and fixing code), wall time, platform resources (uploads) and money for paid generators. Cheapest pattern: a tested building-block library so each prop is 20 to 60 lines of calls, not 400 lines of raw API; saved recipes rerun with new seeds for nearly zero tokens; automatic checks returning compact JSON instead of screenshots; one texture upload per game; and asking for visual review only on new recipes. This mirrors the benchmark lesson that short, modular code fails less.

## llm.recipes | Growing a recipe library without bloating context
topic: LLM-first game development
depth: 4
parent: llm.cheap
from_lead: How can recipe libraries grow without bloating context?
sources: lowpoly-props lowpoly/__init__.py (recipes() lists names) ; Claude Code skill progressive disclosure
tags: recipes, context window, skills, retrieval
leads: How can a knowledge graph give agents just-in-time context?

Keep the skill file short (workflow and API cheat sheet) and list recipes by name and parameter signature only; load a recipe's source only when adapting it. Group recipes by category, keep each one small and documented by its docstring, and prefer adding parameters to an existing recipe over cloning it. This is progressive disclosure: the agent pulls detail on demand rather than holding every recipe in context.

## llm.kg | Knowledge graphs as just-in-time agent context
topic: LLM-first game development
depth: 5
parent: llm.recipes
from_lead: How can a knowledge graph give agents just-in-time context?
sources: https://www.microsoft.com/en-us/research/story/the-evolution-of-graphrag-advancing-systems-and-evaluation-together/ ; https://neo4j.com/blog/genai/graphrag-manifesto/
tags: graphrag, retrieval, context, knowledge graph
leads: How does GraphRAG Zero build a graph without LLM calls?

Instead of loading whole docs, an agent queries a local knowledge graph for the few notes relevant to its task. Graph structure adds what plain vector search misses: neighbouring notes (prerequisites, consequences) and coverage across topics (global questions). Built from curated research notes like this corpus, it gives reusable, citable, version-dated context that stays small.

## llm.graphragzero | GraphRAG Zero
topic: LLM-first game development
depth: 6
parent: llm.kg
from_lead: How does GraphRAG Zero build a graph without LLM calls?
sources: https://www.microsoft.com/en-us/research/story/the-evolution-of-graphrag-advancing-systems-and-evaluation-together/ ; https://x.com/MSFTResearch/status/2122779387888103867
tags: graphrag zero, embeddings, communities, lazygraphrag
leads: How are communities found in an embedding graph?

Microsoft Research's lineage: GraphRAG (LLM-extracted entities and community reports), fast indexing (NLP co-occurrence), LazyGraphRAG (LLM only at query time, about 0.1% of the indexing cost), then GraphRAG Zero, which uses no LLM calls at indexing and optionally none at query time. Its graph comes entirely from embedding geometry: chunks with close meanings become neighbours, and retrieval picks relevant, representative chunks across topical clusters in under a second. Microsoft reports global coverage rising from 53.4% to 57.4% at a 50-chunk budget with 0.93 s context preparation, with vector RAG keeping higher chunk precision. It ships in Foundry IQ and GitHub Repo Mind Light. Exact chunking, embedding model, edge rule and clustering algorithm aren't published in the sources read.

## llm.communities | Community detection in an embedding graph
topic: LLM-first game development
depth: 7
parent: llm.graphragzero
from_lead: How are communities found in an embedding graph?
sources: Blondel et al. 2008 (Louvain method) ; Raghavan et al. 2007 (label propagation) ; this repository's knowledge/kg.py
tags: louvain, modularity, label propagation, knn graph
leads: How can retrieval cover several clusters at once? ;; Which clustering algorithm suits embedding corpora at scale?

A common pipeline: embed each chunk, connect each to its k nearest neighbours by cosine similarity (weighted edges), then cluster. Louvain greedily moves nodes between communities to maximise modularity (edges within communities versus a random baseline), then merges communities and repeats; label propagation repeatedly adopts the most common weighted label among neighbours. Communities approximate topics without any LLM labelling; their most central members (highest similarity to the community centroid) act as representatives.

## llm.coverage | Retrieval across clusters
topic: LLM-first game development
depth: 8
parent: llm.communities
from_lead: How can retrieval cover several clusters at once?
sources: Carbonell and Goldstein 1998 (maximal marginal relevance) ; GraphRAG Zero description (representative context across clusters)
tags: mmr, diversity, global queries, coverage
leads: How should retrieval quality be evaluated on a small corpus?

Plain top-k similarity returns near-duplicates from one cluster. Coverage-aware retrieval scores candidates by relevance, then spreads the budget: take the best seed per relevant community, expand through graph neighbours, and penalise candidates similar to ones already chosen (maximal marginal relevance). Local questions use a tight neighbourhood around the best matches; global questions ("what are the main themes?") use one representative per community, ranked by community relevance.

## llm.eval | Evaluating retrieval on a small corpus
topic: LLM-first game development
depth: 9
parent: llm.coverage
from_lead: How should retrieval quality be evaluated on a small corpus?
sources: standard IR practice (recall at k, hit rate) ; this repository's kg.py validate command
tags: evaluation, recall, test queries

With a hand-built corpus, write test questions paired with the note IDs that should answer them, then measure hit rate at k (does any expected note appear in the top k) and recall at k, comparing plain vector retrieval with graph-expanded retrieval. Also measure community coverage for broad questions (how many distinct topics the answer spans). Re-run after adding notes to catch regressions; this is the cheap, deterministic verification loop the rest of this graph recommends.
