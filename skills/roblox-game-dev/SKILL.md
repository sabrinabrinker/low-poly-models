---
name: roblox-game-dev
description: Plan and build a Roblox game (experience) with the Roblox Studio MCP server, phase by phase - game briefs, client/server architecture, gameplay systems, levels and greyboxing, scripted playtests, performance, polish, publishing and live updates. Use whenever the user asks to start, design, extend, test, optimise or ship a Roblox game or a feature in one. For individual low-poly props, hand off to the lowpoly-props skill.
---

# Building a Roblox game, LLM-first

`REPO` is two folders above this skill's base directory.
If that base directory is inside `~/.claude/plugins/cache/`, it is a read-only
installed copy: use the source repository instead (the "Read from" path in
`claude plugin list`; on this Mac `/Users/sabrina.brinker/Claude Code/Blender and Roblox MCPs/low-poly-models`),
so exports land in the folders Studio allows for upload and recipe edits persist.
The full model, with
the research behind every rule, is `REPO/knowledge/MODEL.md`. Don't load it whole:
read only the section a step names (`grep -n "^##" REPO/knowledge/MODEL.md` lists them).

The shape of the work: **brief → phase plan → look up → build through tools →
verify → commit → next phase.** You build; the user directs, judges fun and
approves anything permanent.

## 0. Orient

1. Find the game's project folder and its brief (`GAME.md` at its root). The
   session-start hook names it and the next open milestone when the session
   starts inside one. No brief means Phase 1. Ask which folder if it's unclear.
2. Read the brief's milestone list to find the current phase.
3. `list_roblox_studios`, then address every Studio call by `studio_id`; re-list
   after closing a place.
4. Read `https://create.roblox.com/docs/best-practices.json` with `http_get`
   once per session, and load the Roblox skills that fit the task
   (`list_roblox_skills`, `get_roblox_skill`). Your Roblox and Blender API
   knowledge is probably a version behind: look up anything you're unsure of
   in the docs (`/docs/api/search?q=`, never a guessed URL).
5. For background on a topic, query the knowledge graph:
   `/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 REPO/knowledge/kg.py query "<question>"`
   (add `-g` for broad questions).

## 1. Phases

Work one phase at a time. Each ends with its exit gate and a Git commit.

| Phase | Goal | Exit gate | MODEL.md section |
|---|---|---|---|
| 0 Workshop | Tools, MCP connections, permissions, repo | Both MCP servers answer; `get_permissions` for **this** experience allows `asset:read`/`asset:write`, and the export folder is under Local File Access (`upload_directories` can wrongly read `[]`); `scripts/check.sh` runs | Phase 0, section 7 |
| 1 Brief | `GAME.md`: `new_game.py` writes it from `brief-template.md` | Every milestone has a machine-checkable outcome; user approved | Phase 1 |
| 2 Skeleton | `new_game.py` scaffold, pushed to Studio; server authority if needed; streaming | Playtest with zero console errors (`logs.luau` both sides); check.sh clean; Lune tests pass | Phase 2, 5.1 |
| 3 Greybox | Playable core loop with parts, ProceduralModels and near-final props | Scripted playtest completes the loop at 50 to 150 ms simulated latency; user judges it worth continuing | Phase 3 |
| 4 Vertical slice | One area at final quality; asset rules fixed | Gates passed; draw calls flat as copies are added; memory and frame time within budget | Phase 4, 5.2, 5.3 |
| 5 Production | Features and content at scale | Per feature: tests, scripted playtest, commit | Phase 5 |
| 6 QA | Unit tests, playtest agents, profiling | No regressions against the last build | Phase 6 |
| 7 Polish | Lighting, animation, audio, UI and effects to `references/STYLE.md` (native Frames, one menu manager, client-only effects with a stop function) | Budgets still met | Phase 7 |
| 8 Launch and live ops | Publish checklist, analytics, weekly updates | User publishes | Phase 8 |

## 2. Start a game

```
/usr/bin/python3 REPO/skills/roblox-game-dev/scripts/new_game.py <folder> --name "Game Name" [--git]
```

It refuses a non-empty folder and creates:

- a Rojo project (`emitLegacyScripts: false`, so `.server.luau` and
  `.client.luau` files become Scripts with RunContext);
- strict `.luaurc`, `selene.toml` and `stylua.toml`;
- `GAME.md`;
- shared modules in `src/shared`:

  | Module | Does |
  |---|---|
  | `Loader` | priority-ordered `init()` then `start()` for every system in a folder |
  | `Cleanup` | undo bag for connections, instances, threads and functions |
  | `Tags` | `observe(tag, setup)` with undo on untag or stream-out |
  | `PlayerScope` | per-player setup, cleaned on leave |
  | `RateLimit` | token bucket, pure Luau |
  | `Remotes` | named remotes; `listen` adds a rate limit and validation |

- `tests/run.luau`, a Lune harness with a spec example.

New systems are ModuleScripts in `src/server/Systems` or `src/client/Systems`;
the Loader finds them. Pure logic goes in `src/shared` with a
`tests/<Name>.spec.luau` beside it.

## 3. The loop for every task

1. **Reuse first:** an engine system from best-practices.json, a Roblox skill,
   an existing module, a recipe, or a Creator Store asset (`search_asset`)
   before new code.
2. **Act through the right tool:**
   - Code: edit the `.luau` files on disk. A hook formats, lints and
     type-checks every edit and hands problems back at once: fix them before
     anything else. Then send the code to Studio with
     `/usr/bin/python3 REPO/skills/roblox-game-dev/scripts/push.py <project>`:
     1. Pass the contents of the `.roblox/push.luau` it writes to `execute_luau` (Edit).
     2. Pipe the JSON result into `push.py <project> --confirm`.

     It pushes only changed scripts and never overwrites a script someone edited
     in Studio: that shows up as `drift`. Ask the user which version to keep, then
     copy the Studio version into the file or rerun with `--force`. If the user
     runs Script Sync or the Rojo plugin instead, skip push.py.
   - Instances, properties, tags and attributes: `execute_luau` (Edit) or `multi_edit`.
   - Props: the lowpoly-props skill.
   - Large explorations: the Studio `subagent` tool (explore type).
3. **Verify cheapest first and stop at the first failure:**
   1. Static: `bash REPO/skills/roblox-game-dev/scripts/check.sh <project folder>`.
      It runs format, lint and Roblox-aware strict type checks, and prints only problems.
   2. Offline: `lune run tests/run.luau` in the project.
   3. Runtime and behaviour: follow the roblox-verify skill. It covers the
      scripted playtest, the console gate, state probes, the place audit and
      baselines, which catch regressions between builds.
   4. Visual: one `screen_capture` from a chosen camera, only when the look
      matters.
   5. The user: feel, fun and approvals.
4. **Correct with a cap:** retry with the error text at most three times, then
   stop and report what's failing.
5. **Commit** after each verified step. Commit only if the user has allowed
   commits in this project; otherwise say what's ready to commit.

## 4. Architecture rules

- One Script with RunContext Server in ServerScriptService and one with
  RunContext Client in ReplicatedStorage. Everything else lives in
  ModuleScripts exposing `start()`.
- `--!strict` in every file.
- Behaviour attaches through CollectionService tags and attributes, never
  scripts inside Workspace models.
- Shared code goes in ReplicatedStorage. Large server-only objects, including
  the prop library, go in ServerStorage.
- Movement or combat that matters uses Server Authority:
  - `AuthorityMode = Server` and its prerequisites;
  - `BindToSimulation`;
  - `time()`;
  - InputActions for input;
  - attribute names and values of at most 50 characters.
- Every input uses the Input Action System, not ContextActionService.
- Streaming stays on. Code waits for instances instead of assuming they exist.
- Remotes send small deltas rarely. Tweens and effects run on the client.
- Per-frame work only when essential. Heavy maths outside the data model goes
  to Parallel Luau; hot numeric server code gets `--!native`.
- Connections and player-keyed tables are cleaned up on PlayerRemoving.
- Furniture players place: look, collision boxes, grid footprint and decoration
  surfaces are separate (`studio/FurniturePhysics.luau`), and climbing is off
  (`studio/NoLadderClimb.client.luau`), or avatars climb tabletops.
- Static art is anchored, with cheap collision. Nearby static set dressing is
  grouped under one Model with SLIM.

Details and reasons: MODEL.md 5.1 to 5.3.

## 5. Never without the user's explicit yes

- **Uploads:** every asset upload is permanent. Ask each time and name the file.
  Never re-upload to get past moderation.
- **Publishing:** publishing a place, or changing its public settings.
- **Money:** game passes, developer products, prices, ads, anything involving Robux.
- **Permissions:** changing MCP permission scopes (`request_permission_change`
  only with a one-sentence reason, never repeated after a refusal), or
  converting objects to Packages.
- **Players' data:** data store schema changes that touch players' saved data.
- **Upload folders:** only the user can add them in Studio. Never copy or move
  files to get around the folder check.

A plugin hook asks the user before Roblox Studio calls that can't be undone:
- non-GET Open Cloud calls;
- image uploads and place saves;
- Luau that writes data stores, publishes, creates assets, teleports or prompts purchases.

That prompt is the approval. Never rephrase code to slip past it.

## 6. Tools on this machine

All tools are FOSS. Check with `command -v`, and ask before installing anything new.

- **rojo:** `rojo sourcemap default.project.json -o sourcemap.json`; `rojo build`.
  Keep a `default.project.json` that mirrors the synced folders even when using
  Script Sync, so type checking knows the data model.
- **luau-lsp:** `luau-lsp analyze` with the Roblox definitions at
  `~/.cache/luau-lsp/globalTypes.None.d.luau`. They come from the luau-lsp
  repository's `scripts/` folder; ask before refreshing them.
- **selene, stylua:** lint and format.
- **lune:** run plain Luau scripts and tests outside Studio.
- **wally:** packages such as Jest-Lua or TestEZ.

## 7. Report

At the end of each phase or task, report:
- what now works and how it was verified (which rung);
- what was committed;
- any assets created, with their IDs;
- anything that still needs the user: approvals, fun judgements, Studio-only settings;
- anything learned by experiment (Studio behaving differently from the docs, a tool quirk), logged in
  the game's `.roblox/discoveries.md` with the Studio version and date, so it can be cataloged in the
  toolkit's knowledge graph and screened for leads (`knowledge/MODEL.md` 5.6).
