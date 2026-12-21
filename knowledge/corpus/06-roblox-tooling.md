# Roblox Studio tooling for agents

## rbx.skills | Assistant skills
topic: Roblox MCP
depth: 1
parent: rbx.mcp
from_lead: What are Assistant skills?
sources: https://create.roblox.com/docs/en-us/assistant/skills.md
tags: skills, assistant, markdown
leads: How do Roblox skills relate to Claude Code skills? ;; Which Roblox-authored skills matter for asset work?

A skill is one Markdown document: frontmatter (name, description, enabled) plus instructions. Assistant loads it automatically when a request matches the description, or manually via the / menu; a Loaded skill indicator shows which ran. Skills belong to the Roblox account, so they work in every place. Roblox-authored skills use the reserved rbx- prefix and are read-only; duplicating one disables the original in favour of the copy, which then stops receiving Roblox's updates. The description is the most important part, because matching depends on it. Through the Studio MCP server, external agents reach the same skills with list_roblox_skills and get_roblox_skill, and can author them with create_skill and edit_skill.

## rbx.skills.vs-claude | Roblox skills versus Claude Code skills
topic: LLM-first game development
depth: 2
parent: rbx.skills
from_lead: How do Roblox skills relate to Claude Code skills?
sources: https://create.roblox.com/docs/en-us/assistant/skills.md ; lowpoly-props SKILL.md
tags: skills, claude code, portability

Both are Markdown with name and description frontmatter, loaded by description match, so one workflow can be written once and shipped to both: a Claude Code plugin skill (which can reference local files, the Blender library and Python scripts) and a Roblox skill for the in-Studio side (Luau repair and placement steps). Differences: Claude Code skills live in plugins or project folders and can bundle files; Roblox skills are single documents tied to a Roblox account, with no bundled files, so code must be inline or fetched.

## rbx.skills.builtin | Roblox-authored skills relevant to assets
topic: Roblox MCP
depth: 2
parent: rbx.skills
from_lead: Which Roblox-authored skills matter for asset work?
sources: https://create.roblox.com/docs/en-us/assistant/skills.md ; list_roblox_skills output (2026-12-20)
tags: skills, import, scene analysis

Built-ins documented: rbx-configs-experimentation (ConfigService, A/B tests), rbx-create-skill, rbx-debug (breakpoints, call stacks), rbx-device-simulator-lua, rbx-docs-search, rbx-instrument-analytics, rbx-perf-profiling (MicroProfiler), rbx-scene-analysis (SceneAnalysisService audits), rbx-unit-test (Jest-Lua, TestEZ, fallback harness). The connected Studio also listed rbx-import-asset (export, upload via Open Cloud, insert, verify and repair), rbx-open-cloud-usage, rbx-permissions, rbx-plugins, rbx-server-authority, rbx-ugc-validation, rbx-network-simulator and rbx-generate-animation. For a prop pipeline the key ones are rbx-import-asset, rbx-permissions, rbx-open-cloud-usage and rbx-scene-analysis (to check that props instance and stay within memory budgets).

## rbx.cli | Studio command-line interface
topic: Roblox development
depth: 1
parent: rbx.dev
from_lead: What testing modes does Studio offer?
sources: https://create.roblox.com/docs/en-us/studio/cli.md
tags: cli, automation, ci, runscript
leads: Can Studio's RunScript task automate asset checks in CI?

The Studio executable (macOS: /Applications/RobloxStudio.app/Contents/MacOS/RobloxStudio) takes double-dash, case-insensitive arguments and prints verbose logs to stdout. --background (Mac) launches without stealing focus. --task EditPlace with --placeId and --universeId opens a published place (EditPlaceRevision with --placeVersion opens an older version); --task EditFile --localPlaceFile opens a local .rbxl/.rbxlx; --openScriptPath or --openScriptFromId opens a script with optional line highlighting; --task RunScript --runScriptFile runs a .lua/.luau file at command-bar permission level, optionally with --outputFile and --quitAfterExecution; --task TryAsset --assetId inserts an asset into a baseplate; --api, --fullApi and --apiV2 dump the API surface as JSON.

## rbx.cli.ci | Automating asset checks with Studio RunScript
topic: LLM-first game development
depth: 2
parent: rbx.cli
from_lead: Can Studio's RunScript task automate asset checks in CI?
sources: https://create.roblox.com/docs/en-us/studio/cli.md
tags: ci, testing, automation

RunScript executes a Luau file after a place loads and can write output to a file and quit, so a smoke test can open a place (or the default baseplate), inspect assets (MeshPart counts, TextureIDs, CollisionFidelity, triangle-heavy parts) and exit with a log for a CI job or an agent to read. Combined with --api dumps, an agent can also check that every API it uses exists in the installed Studio version. It still needs a desktop session with Studio installed and signed in, so it suits a developer machine or self-hosted runner rather than stock cloud CI.
