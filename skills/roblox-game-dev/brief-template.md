# <Game name>

Copy this file to the game project's root as `GAME.md` and fill it in with the user. Keep it under two pages: it is loaded at the start of every session.

## Goal and core loop

- **One sentence:** what the player does and why it's fun.
- **Core loop:** the 3 to 5 steps a player repeats (for example: gather → craft → defend → upgrade).
- **Session length and player count:** for example 10 to 20 minutes, 1 to 8 players per server.
- **Target devices:** default to low-end mobile first, then desktop and console.

## Architecture

- **Code sync:** Script Sync or Rojo. The scaffold maps `src/shared` → `ReplicatedStorage.Shared`, `src/client` → `ReplicatedStorage.Client`, `src/server` → `ServerScriptService.Server`.
- **Entry points:** `src/server/init.server.luau` and `src/client/init.client.luau` start every module in their `Systems` folder; modules expose `init()` and `start()`.
- **Server authority:** on or off, and why.
- **Tags in use:** list each CollectionService tag, with its attributes and the module that handles it.
- **Data:** what is saved and the data store key scheme (key by user ID).
- **Props:** game palette name (`games/<game>/`), library at `ServerStorage.LowPolyProps.<game>`.

## Modern systems to use

List the systems from `best-practices.json` this game relies on, for example: Input Action System, Server Authority, Character Controller Library, Animation Graphs, Audio API, SLIM, ProceduralModels.

## Milestones

Each milestone is one phase of work and ends with a machine-checkable outcome. Mark a milestone `[x]` once its check passes; the session-start hook reports the first open one.

| Status | # | Milestone | Done when (checkable) |
|---|---|---|---|
| [ ] | 1 | Skeleton | Playtest starts with zero console errors; `check.sh` clean; `lune run tests/run.luau` passes |
| [ ] | 2 | <core action> | Scripted playtest: character walks to X, presses E, attribute Y becomes Z |
| [ ] | 3 | <loop closes> | Scripted playtest completes one full loop at 100 ms simulated latency |

## Budgets

- **Frame time:** target per device.
- **Client memory:** target per device.
- **Draw calls:** target for the busiest view.
- **Prop triangles:** size-class budgets from `games/<game>/game.json`.

## Needs the user's approval

Uploads, publishing, monetisation (game passes, products, prices), permission changes, Packages, data schema changes. Add anything specific to this game.

## Open questions

Things to decide or test, with who decides each.
