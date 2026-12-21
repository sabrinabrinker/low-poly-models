# Discoveries (learned by doing)

Things found by running the tools on this machine, not read from a source.
Each has `kind: discovery`, the observation as its source, and leads that
check or extend it. Record the date and the setup, since Studio and tools change.

## disc | Discoveries made while building the toolkit
kind: discovery
topic: Discoveries
depth: 0
parent: -
sources: observed: sessions on 2026-12-20 with Roblox Studio (build experiments place) and Blender 5.3 on macOS
tags: discoveries, observations, experiments, empirical
based_on: art

Observations from building and testing the toolkit live against Roblox Studio (MCP, place "build experiments") and Blender 5.3 on macOS 15 (Darwin 24.6). Each child note states what was seen, how it was seen, and what it changes. They are as true as the day they were observed; re-check one before relying on it after a Studio or tool update.

## disc.luau-sort-types | Strict Luau rejects untyped table.sort comparators
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: observed: luau-lsp 1.71.0 analyze in strict mode on template/src/shared/Loader.luau, 2026-12-20
tags: luau, type solver, strict, table.sort, luau-lsp
based_on: rbx.types, art.template.loader
leads: Which common Luau patterns does the new type solver reject that the old one accepted?

With `--!strict`, luau-lsp 1.71 reported "unknown cannot be compared" and a nil-versus-number mismatch for `table.sort(list, function(a, b) return (a.priority or 0) < (b.priority or 0) end)` over a table of modules. The fix was a named type for the entries (`type Entry = { name: string, system: System }`), an annotated comparator `function(a: Entry, b: Entry): boolean`, and annotated locals (`local pa: number = a.system.priority or 0`). Generated Luau should type comparator parameters up front.

## disc.plugin-cache | Installed plugins run from a read-only cache
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: observed: claude plugin install and update for lowpoly-props@lowpoly-local, 2026-12-20
tags: claude code, plugins, cache, versioning, skills
based_on: art
leads: How can a Claude Code plugin be developed without reinstalling after every edit?

Claude Code copies an installed plugin to ~/.claude/plugins/cache/<marketplace>/<plugin>/<version>/ and runs skills and hooks from there, even for a local directory marketplace. Repository edits reach that copy only after bumping the version in plugin.json, `claude plugin marketplace update lowpoly-local`, `claude plugin update lowpoly-props@lowpoly-local` and a restart. Skills therefore tell Claude to work in the source repository (the "Read from" path in `claude plugin list`) when their base directory is in the cache, so exports land in Studio's allowed upload folders and recipe edits persist.

## disc.system-python | macOS system Python is 3.9
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: observed: /usr/bin/python3 --version on this Mac (Python 3.9.6), 2026-12-20
tags: python, hooks, stdlib, compatibility, macos
based_on: art.hook.after-edit

Hooks run with /usr/bin/python3, which is Python 3.9.6 (Command Line Tools) and has no numpy. Type hints such as `Path | None` in function signatures raise at import time on 3.9, so every stdlib script used by hooks starts with `from __future__ import annotations`. Numpy work (kg.py) runs with Blender's bundled Python 3.13 instead.

## disc.studio-tag-noise | Studio UI tags show up in GetAllTags
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: observed: CollectionService:GetAllTags() through execute_luau (Edit) in build experiments, 2026-12-20
tags: collectionservice, tags, studio, noise
based_on: rbx.tags, art.verify.snapshot

In Edit, CollectionService:GetAllTags() returned tags used by Studio's own interface, not the game: gui-object-defaults, size-full, TagEditorTagContainer and data-testid=--studio-foundation--stylesheet-wrapper. Tools that report a game's tags count only tagged instances inside game services (Workspace, ReplicatedStorage, ServerStorage and so on).

## disc.loghistory-sides | LogService history is readable on both sides of a playtest
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: observed: LogService:GetLogHistory() through execute_luau with datamodel_type Server and Client during a Studio playtest, 2026-12-20
tags: logservice, playtest, console, client datamodel
based_on: rbx.playtestqa, art.verify.logs
leads: How long is LogService history kept, and does it include messages logged before a script asks?

During a playtest, execute_luau works in both the Server and the Client data models, and LogService:GetLogHistory() returns that side's messages with their MessageType, so a console gate can be scripted without parsing get_console_output text. The server side held the game's prints ("[Welcome] ... joined", "... says hi from the client"). An error thrown by the code passed to execute_luau comes back as the tool's error, wrapped in the Assistant's internal stack (AssistantUI ... ExecuteLuauTool).

## disc.source-roundtrip | Script.Source round-trips byte for byte
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: observed: push.py payloads through execute_luau (Edit), FNV-1a hashes compared between Python and Studio, 2026-12-20
tags: script source, hashing, fnv, long strings, sync
based_on: rbx.mcp.harness
leads: Does Studio normalise line endings or trailing whitespace in Script.Source set by plugins?

Source written through execute_luau as a Luau long-bracket string reads back identically: a 32-bit FNV-1a hash computed in Studio (bit32 with the multiply split as h*403 + h<<24, to stay inside double precision) matched Python's for every pushed script. Luau drops one newline right after an opening long bracket, so the payload adds one. This makes hash-based drift detection between files and Studio reliable.

## disc.workspace-props-nil | Some Workspace properties read as nil from MCP Luau
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: observed: pcall-guarded reads of Workspace properties through execute_luau (Edit) in build experiments, 2026-12-20
tags: workspace, properties, signalbehavior, streaming, security
based_on: art.verify.audit, streaming.modes
leads: Why do Workspace.SignalBehavior and PlayerCharacterDestroyBehavior fail to read from MCP-run Luau?

Reading Workspace.StreamingEnabled (true), AuthorityMode (Enum.AuthorityMode.Automatic) and LuauTypeCheckMode (Default) worked, but SignalBehavior, PlayerCharacterDestroyBehavior and ModelStreamingBehavior failed inside pcall and came back nil. Either those properties aren't scriptable from the Assistant's security context or their names differ in this Studio build. Audits should report such settings as unknown rather than wrong, and ask the user to check them in the Properties panel.

## disc.studio-stats | Studio playtest stats measure the whole Studio process
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: observed: probe.luau on an empty baseplate playtest in build experiments, 2026-12-20
tags: stats, memory, playtest, baseline, performance
based_on: perf.memory, art.verify.probe
leads: What does Stats:GetTotalMemoryUsageMb measure in a Studio playtest compared with a live server?

On an empty baseplate with one player, the server side reported about 3,000 MB total memory, about 60,000 instances (Stats.InstanceCount) against 367 in Workspace, 60 physics FPS and 0.1 ms heartbeat. Those totals include Studio itself, so absolute numbers can't be compared with live servers or budgets; only changes between baselines recorded on the same machine and Studio build mean anything.

## disc.rojo-runcontext | With emitLegacyScripts off, the sourcemap hides RunContext
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: observed: rojo 7.8.1 sourcemap of the template project, 2026-12-20
tags: rojo, sourcemap, runcontext, scripts
based_on: rbx.rojo, art.push

With `emitLegacyScripts: false`, `rojo sourcemap` lists both init.server.luau and init.client.luau as className Script, with no RunContext. Tools that build instances from the sourcemap (push.py) must take RunContext from the file name (.server. means Server, .client. means Client), or client code would run on the server.

## disc.shell-json | zsh echo breaks JSON test inputs
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: observed: piping sample hook events with echo in zsh, 2026-12-20
tags: testing, hooks, shell, json, fail open
based_on: art.hook.guard

zsh's echo turns `\n` inside a JSON string into a real newline, which makes the JSON invalid; the guard hook then treated it as unparseable and allowed the call (fail open), which looked like a missed match. Test hooks with `printf '%s'` or a quoted heredoc. The guard failing open on bad input is deliberate, since Claude Code always sends valid JSON.

## disc.brew-cacerts | Homebrew can fail linking ca-certificates on first install
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: observed: brew install rojo wally selene stylua luau lune, 2026-12-20
tags: homebrew, install, toolchain, macos

The first `brew install` of the Luau toolchain stopped with "Cannot link ca-certificates"; rerunning the install for the formulae that hadn't finished succeeded without changes. luau-lsp isn't in Homebrew core here and was installed from its GitHub release into ~/.local/bin, with its Roblox definitions file fetched from the luau-lsp repository's scripts folder into ~/.cache/luau-lsp/.
