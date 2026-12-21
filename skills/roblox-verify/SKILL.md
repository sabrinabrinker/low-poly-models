---
name: roblox-verify
description: Prove a Roblox game change works in Roblox Studio through the Studio MCP - scripted playtests, the zero-console-errors gate, state probes of players and tagged instances, a place audit for performance and architecture rule breaks, and saved baselines that flag regressions between builds. Use after building or changing anything in a Roblox game, before marking a GAME.md milestone done, and when the user asks to test, audit, profile or check a place.
---

# Verifying a Roblox change

`HERE` is this skill's base directory. If it is inside `~/.claude/plugins/cache/`,
use the source repository's copy instead (on this Mac
`/Users/sabrina.brinker/Claude Code/Blender and Roblox MCPs/low-poly-models/skills/roblox-verify`)
so records land in the project, not the cache.

The scripts in `HERE/studio/` are read-only Luau. To run one, pass its contents to
`execute_luau` with the `datamodel_type` it names. Each returns compact JSON.
Never paste the place tree or whole scripts into the conversation when one of
these answers the question.

| Script | Where | Answers |
|---|---|---|
| `snapshot.luau` | Edit | What is in the place: each service's children with class and size, and tags in use |
| `audit.luau` | Edit (or Server while playing) | Stats to track, workspace settings, and rule breaks with examples |
| `logs.luau` | Server, then Client, while playing | Errors and warnings on that side, with Studio noise removed |
| `probe.luau` | Server while playing | Players (position, health, attributes), tagged instances, server memory and frame time |

## The ladder

Stop at the first rung that fails; fix, then climb again. Static checks and
offline tests come first (see roblox-game-dev).

1. **Code is in Studio.** After `push.py` or Script Sync, run `snapshot.luau`.
   The systems you expect must be there.
2. **Clean start.**
   1. `start_stop_play` (start), wait about 3 seconds.
   2. Run `logs.luau` on Server, then on Client.
   3. Pass when both return `errors: []`. Warnings are for judgement; report
      them, don't block on them.
3. **Behaviour.** Turn the milestone's "done when" into a script:
   1. Set up state through `execute_luau` (Server). Give the player an item,
      or move them with `character_navigation`.
   2. Act like the player: `character_navigation` to walk, `user_keyboard_input`
      or `user_mouse_input` to press.
   3. Assert with `probe.luau`. Edit `WATCH_TAGS` at its top first, so it lists
      the tags the milestone cares about.
   4. State the expectation before you look ("attribute Coins becomes 5"), and
      compare exactly.
   5. Prefer attributes as the observable state: probes read them cheaply, and
      the architecture keeps game state in them.
   6. Run `logs.luau` again: the action must not have produced errors.
4. **Latency**, for anything networked: repeat rung 3 with network simulation
   at 50 to 150 ms. If you can't set it yourself, ask the user to set it in
   Studio.
5. **Stop the playtest** with `start_stop_play`. Changes made in Server or
   Client vanish then. Changes made in Edit stay.
6. **Audit and baseline**, at the end of a milestone or before a commit:
   1. Run `audit.luau` (Edit).
   2. Record it:
      ```
      echo '<audit JSON>' | /usr/bin/python3 HERE/scripts/baseline.py record <project> --label <milestone>
      ```
   3. Compare with the last record of the same kind:
      ```
      /usr/bin/python3 HERE/scripts/baseline.py compare <project>
      ```
      Exit 1 means regressions, listed one per line.
   4. Record probe results during a playtest the same way: they track memory,
      heartbeat time and physics rate.
   5. A regression is a failure unless the user accepts it as the price of a
      feature. Say which.
7. **Look**, only when the look matters: one `screen_capture` from a set
   camera, after the gates above pass.

## Reading the audit

Fix these warnings before moving on:
- `script-in-workspace`
- `precise-collision`
- `streaming-off`
- `big-replicated-storage`
- `motor6d-c0-write`: R15 joints become AnimationConstraints on 18 Feb 2027.
- `context-action-service`

These are info. Fix them when you touch the file:
- `legacy-wait`, `legacy-spawn`, `legacy-delay`
- `not-strict`
- `unanchored-static`: check first that the part is meant to be static.
- `small-part-shadows`
- `touch-enabled-check`
- `network-owner-anticheat`
- `server-tween`

The stats to watch:

| Stat | What it means |
|---|---|
| `instancing_ratio` | MeshParts per unique mesh and texture pair. Higher means better instancing, and it shouldn't fall as content grows. |
| `unique_textures` | Should stay small: props share the palette texture. |
| `replicated_storage_instances` | Everything in ReplicatedStorage replicates on join. |
| `humanoids` | Humanoids are expensive. Use plain models with AnimationControllers where possible. |

## Rules

- These scripts only read. Make a fix through the normal tools, then run the
  script again to show it worked.
- Don't leave test fixtures in the place. Create them under a clearly named
  folder (`_ClaudeTest…`) and destroy it in the same call or the next.
- Never save or publish the place to "keep" a test result. The guard hook will
  ask the user anyway.
- Report the rung each claim was verified at:
  - "type-checked" is not "works";
  - "ran without errors" is not "the player can do it".
