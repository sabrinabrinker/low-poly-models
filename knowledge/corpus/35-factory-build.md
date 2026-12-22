# Building the game: what worked and what Studio did

First milestone of Build a Plushie Factory, 2026-12-22, Studio 0.751. The game is
its own project beside this repository, in the folder build-a-plushie-factory; its
GAME.md has the state of the build. The design is in 34-factory-plan.md.

## disc.factory-first-sale | First sale played through on desktop and phone
kind: discovery
topic: Discoveries
depth: 1
parent: disc
scope: cozy_bakery
sources: experiment: scripted playtests in Studio 0.751 with real key presses and clicks, 32 offline tests, 2026-12-22 ; user:choice of own folder, new place and local commits in the game project, 2026-12-22
based_on: bakery.factory_plan, bakery.factory_phases, bakery.factory_customers, art.skill.gamedev, art.skill.verify, art.template, disc.factory-ledger
tags: milestone, verified test, first sale, phone, latency, double click, customer, greybox, status, game project
leads: Do saves survive leaving in the middle of sewing on a real server? ;; Can two players run their shops side by side without touching each other's?

One recipe runs the whole loop: $30 buys 4 cotton and 4 stuffing, one kit, 12 seconds of sewing, four Classic Bears on the stand, four customers, $40 in the register, $46 after collecting. Passed twice: on desktop with no delay, and on an emulated iPhone 13 with 50 ms added each way (147 ms measured round trip). Every button was pressed twice and nothing was charged or granted twice; no errors on client or server. Requests from too far away, with wrong types, NaN or unknown ids were refused, and of 30 rapid calls 26 were cut off. Not tested: saving to a real data store, rejoining, two players, a real phone, a gamepad. The shop is built from parts; only stand-ins, no approved model is in it yet.

## disc.factory-ledger | One function for each economy change, and plushies as single records
kind: discovery
topic: Discoveries
depth: 2
parent: disc.factory-first-sale
scope: cozy_bakery
sources: experiment: Ledger, Recipes and SessionStore tests under Lune, 2026-12-22 ; repo:knowledge/sources/factory-plan/supplement.md
based_on: bakery.factory_code, bakery.factory_products, bakery.factory_production, art.template.tests, art.template.remotes, art.template.ratelimit
tags: idempotency, double click, sold twice, paid twice, transaction, duplicate, profile, state machine, session lock, pure luau, string require, lune, economy, server
leads: Should finished plushies become stack counts once a player owns thousands?

Every change to money or goods is one plain Luau function that takes the profile, checks everything first, then changes it, and never yields. It returns true and a value, or false and a sentence for the player. One service call runs them and tells the client what changed, so no other code writes to a profile. Kits, jobs and plushies have ids that are used up: a kit becomes a job, a job becomes plushies, and a second request finds nothing. A plushie is one record with a state (inventory, retail, reserved, decor); selling deletes it and pays the register, collecting moves the register's balance. A plushie reserved when the player left goes back to the stand on loading. Because the functions use relative string requires and no engine calls, Lune tests them in under a second. Saves hold a lock for 180 seconds through UpdateAsync, and a failed load kicks the player, never handing out an empty profile.

## disc.studio-place-cycle | Closing a local place in Studio writes over the file
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: experiment: close_place, open_place and rojo build on a local .rbxl, Studio 0.751, 2026-12-22
based_on: art.push, art.skill.gamedev, disc.factory-first-sale
tags: close_place, open_place, rbxl, rojo build, save prompt, studio_id, lost build, legacy chat
leads: Can a local place be closed through the MCP without saving it?

close_place saves a local file. A Rojo build written while the place was open was overwritten, and the old scripts came back on opening. Build under another name, close, wait for the .lock file to go, then move the new file into place. If the file on disk changed while the place was open, closing waits for Studio's save prompt and times out. The studio_id is a new one after every close, the device preset resets, and a simulated network delay stays, so set it back to 0. A Rojo-built place starts on the legacy chat unless the project sets TextChatService.ChatVersion.

## disc.studio-light-convert | Studio changes the lighting of a Rojo-built place
kind: discovery
topic: Discoveries
depth: 6
parent: disc.studio-paler
sources: experiment: Lighting values in the project file against those in Studio 0.751, 2026-12-22
based_on: disc.studio-paler, disc.studio-place-cycle
tags: lighting, brightness, exposure, overexposed, white ground, lighting style, rojo, conversion
leads: Which property in a built file marks its lighting as already converted?

Brightness 2.2 arrived as 3.135 and 1.9 as 3.129, and ExposureCompensation -0.1 as 0, so pale ground went pure white. Setting LightingStyle in the project file did not stop it. Set both by script when the server starts, or in Studio once the place is saved. Read the values back in Studio before blaming a colour.

## disc.playtest-traps | Scripted playtests: when a miss is the test's fault
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: experiment: captures, clicks and prompts through the Studio MCP on desktop and an emulated iPhone 13, Studio 0.751, 2026-12-22
based_on: art.skill.verify, art.verify.probe, disc.factory-first-sale
tags: screen_capture, billboard, AlwaysOnTop, proximity prompt, user_mouse_input, safe area, notch, device simulator, camera, double click
leads: Does the click offset also appear on devices without a notch?

screen_capture leaves out billboards with AlwaysOnTop, proximity prompts among them, so a missing marker proves nothing; check its properties, or turn AlwaysOnTop off for one picture. On the emulated phone a click by instance path landed 47 pixels too far left, the width of the safe area: small buttons were missed while wide ones still worked. Give x plus that inset instead. A prompt behind the camera ignores its key although the player is close enough, and character_navigation doesn't turn the camera, so aim it at the station first. A double click can outrun the server: with no delay the answer came between the two clicks and one more item was bought. Keep a button closed for about 0.35 seconds after its action ends.
