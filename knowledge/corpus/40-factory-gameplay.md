# Gameplay of Build a Plushie Factory

The user's gameplay rules of 2026-12-24 and what was built from them. The full text is section
07A of the game's master plan (docs/master-plan-v2.md in the game's folder), pictures in docs/gameplay there.

## bakery.recipe_units | A recipe takes exactly one unit of each ingredient
topic: Plushie Factory game design
depth: 6
parent: bakery.factory_recipes
scope: cozy_bakery
sources: user:message, gameplay changes, 2026-12-24 ; repo:docs/market/proposal.md in the game's folder ; experiment: docs/market/progression.py of the game, no faults, 2026-12-24
based_on: bakery.factory_recipes, bakery.factory_production, bakery.market_proposal, bakery.market_baskets
tags: recipe, ingredient, quantity, one unit, one of each, kit, batch, price, cost, balance, economy, bill, saved kit, version, scarcity, quota
leads: Is a share of twelve units still scarce when it means twelve batches, or should a basket hold three or four? ;; What should recipes with a batch of two cost once machine upgrades exist?

USER: every recipe needs one unit of each listed ingredient type, whatever the batch: 1 Plain Stuffing + 1 White Cotton Fabric = 1 Classic Sewing Kit = the configured 4 plushies. Choosing an ingredient at the bench chooses one unit however many are owned, and shows exactly one model. Ingredients are used up only when the kit is successfully prepared. Capacity upgrades, choice of design, discoveries, mutations and batch sizes stay.
USER: major economic changes are never finalised silently; old recipes and inventory stay usable.
APPROVED by the user, 2026-12-24: one unit costs what the largest batch with it cost before (Plain Stuffing $8, White Cotton Fabric $16), so every batch of 4 costs and earns what it did: Classic kit $24, profit $16. The nine recipes with a batch of 2 share those ingredients and became dearer (Garden $38 to $62), sale prices in step; none can be made yet, so they get a second look with the upgrades. Not chosen: the old unit prices, a $6 kit with $34 profit.
Consequence: a personal share of 12 units is now twelve batches instead of three, so scarcity is weaker.
How: amounts in the recipe config are 1 and every version went up by one; a kit from before keeps its version and batch, ingredients in a save are not converted.

## bakery.held_plushies | Plushies held in the hand
topic: Plushie Factory game design
depth: 6
parent: bakery.factory_products
scope: cozy_bakery
sources: user:message, gameplay changes, 2026-12-24 ; repo:src/server/Services/HoldService.luau in the game's folder ; repo:src/client/Controllers/HoldController.luau in the game's folder
based_on: bakery.factory_products, disc.factory-ledger, disc.hud-toolbar
tags: hold, equip, equipped, hand, two hands, huge, carry, pose, arm, toolbar, bag, inventory, stock from hand, display furniture, mutation, R15, AnimationConstraint
answers: Should pressing a toolbar item put it in the hand, and what would holding it do?
leads: Which pose carries a plushie on a very small or very wide avatar? ;; How does a held plushie go onto decorative furniture once that exists?

USER: a player holds a plushie by choosing it from the inventory, a normal one in one hand, a Huge one with both arms; mutations look the same in the hand; what is held can be put straight onto display furniture; letting go returns it safely.
How: what is held never leaves the inventory. The server remembers only which kind is held and hangs the model on the character, so everybody sees it and dying, leaving or selling cannot lose or double one. When none of the kind is left, the hand is empty.
The pose is written to the arm joints on every screen after the animation, so walking goes on. One hand: upper arm forward 22, elbow 68 degrees. Both arms: 25 and 45, with the forearms turned 40 inwards; without that turn the arms pass beside a Huge plushie.
Toolbar slot, keys 1 to 5, a tile in the Bag, R1 and L1 on a gamepad. Shiny and Golden do not exist yet; Huge was tried with a bear and a cat.

## bakery.world_prompts | The game's own prompts and status cards
topic: Plushie Factory art direction
depth: 5
parent: bakery.ui_standards
scope: cozy_bakery
sources: user:message, gameplay changes, 2026-12-24 ; repo:src/client/UI/Prompt.luau in the game's folder ; repo:src/client/UI/StatusCard.luau in the game's folder
based_on: bakery.ui_standards, bakery.ui_typography, bakery.ui_kit, disc.baskets-in-studio
tags: prompt, ProximityPrompt, custom prompt, E key, key cap, touch, gamepad, controller, press feedback, status, timer, progress bar, ready, collect, world space, billboard, cream, cocoa, Fredoka
answers: Do custom proximity prompts in Fredoka keep gamepad and touch behaviour?
leads: Does the card stay readable at arm's length on a small phone in sunlight?

USER: one reusable prompt replaces Roblox's own everywhere: cream ground, brown outline, rounded corners, Fredoka, the key apart from the words, press feedback, a quick way in and out, for touch and controller too.
USER: a compact cream-and-cocoa card in Fredoka stands over a working machine with what it does, the time left and a small bar, and a clear ready-to-collect state. It opens no menu and never stops the player.
Built: two pieces side by side, a round key (letter, "Tap", or the picture of the gamepad button dyed cocoa) and a card with the object small and the action large; the whole card can be tapped, 158 by 51 pixels on an emulated phone. In 0.16 seconds, out 0.1. The ready card is green with a tick.
Two prompts at one place stand side by side with different keys (Serve E, Collect F). On a phone a card belongs above its object: below it lies under toolbar and jump button.

## bakery.register_cash | Takings lie beside the register as cash and coins
topic: Plushie Factory game design
depth: 6
parent: bakery.factory_customers
scope: cozy_bakery
sources: user:message, gameplay changes, 2026-12-24 ; repo:src/shared/Rules/Till.luau in the game's folder ; repo:src/client/Machines/CashPile.luau in the game's folder
based_on: bakery.factory_customers, bakery.factory_workers, disc.factory-ledger
tags: cash, coin, bank note, bundle, pile, register, earnings, uncollected, collect, cashier, sign, pooling, animation
leads: Do coins, notes and bundles need modelled shapes, or do plain parts read well enough at that size?

USER: no register menu. Payments pile up beside the register as cash and coin models under one floating amount, exactly what is not collected yet. The pile grows with a limited number of reused models. The owner's press animates the collection, pays out and clears the pile. The cashier serves, the owner collects.
Built: bundles of 100, notes of 10, coins of 1, at most 24 models. Below $700 the pieces add up to the amount, above only the sign grows. Every piece has its own fixed place, so a growing pile only gets new ones. The amount is the server's; the pile is drawn from it on every screen.

## bakery.lounge | Customers sit down with their new plushie
topic: Plushie Factory game design
depth: 6
parent: bakery.factory_customers
scope: cozy_bakery
sources: user:message, gameplay changes, 2026-12-24 ; repo:src/shared/Config/Lounge.luau in the game's folder ; repo:src/shared/Rules/Lounge.luau in the game's folder
based_on: bakery.factory_customers, bakery.factory_building, bakery.factory_customization, disc.factory-placement-routes
tags: lounge, seat, chair, armchair, couch, bench, play rug, picnic blanket, patio, sit, hug, play, tip, satisfaction, customer, decoration, optional
leads: Does a tip make players fill the shop with seats instead of decorating freely? ;; Which look should couch, bench, play rug and picnic blanket get?

USER: optional furniture for customers, indoors and on the patio: chairs, couches, benches, play rugs, picnic blankets. After buying, a customer may carry the plushie to a free seat, sit, hug it or play with it for a moment, then leave. Without a seat customers buy and leave as always. No decoration score, no happiness meter, no required furniture.
PROTOTYPE, waits for the user's yes: one tip per customer who sat, a tenth of the price and at least $1, into the register; one word in the configuration switches it off. It is the only exception to "decoration never changes money".
Built: seats are points in the furniture config; only seats a customer can walk to count; two guests of a shop at a time, 9 seconds. Taking the seat away makes the guest get up and go, without a tip. Rugs are no obstacle. One pose fits all: thighs forward 86 degrees, legs straight out; bent knees sank into the cushions.
Couch, bench, rug and blanket are plain stand-ins without an approved look.

## bakery.sounds | The user's sounds and where they play
topic: Plushie Factory art direction
depth: 4
parent: bakery.plushie_factory
scope: cozy_bakery
sources: user:messages, 2026-12-24 ; repo:src/shared/Config/Sounds.luau in the game's folder
based_on: bakery.plushie_factory, bakery.stitch_check
tags: sound, sfx, audio, music, background music, error, level up, missed stitch, SoundService, volume
leads: Which sound belongs to picking up a plushie and to the cash flying over?

USER: the sounds lie under SoundService in the place. Error plays for every kind of error (too little money, no room, wrong stand). LevelUp plays for new discoveries and machine upgrades. Missed plays for a missed stitch. The music plays everywhere, quietly.
The Sound objects exist only in the place, not in the repository.

## disc.gameplay-in-studio | Held plushies, prompts, cash and guests in Studio: traps
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: experiment: playtests, one client, desktop Studio 0.751, 2026-12-24 ; repo:.roblox/discoveries.md in the game's folder
based_on: bakery.held_plushies, bakery.world_prompts, bakery.register_cash, bakery.lounge, disc.baskets-in-studio
tags: PlayerGui, respawn, ResetOnSpawn, InputContext, InputAction, Highlight, WaitForChild, streaming, StudioDeviceSimulatorService, emulated phone, xbox, gamepad, GetImageForKeyCode, Fabric material, BillboardGui, StudsOffset, playtest
leads: Does an InputAction fire from a real gamepad in Studio where the simulated button does not?

A respawn empties PlayerGui of everything that lies loose in it: InputContexts and Highlights vanished and with them keys 1 to 5 and the closing keys of panels. Put them into a ScreenGui with ResetOnSpawn off; there they keep working.
Parts of a model can reach the client after the model and its tag: use WaitForChild in a task of its own, or a display silently stays empty.
StudioDeviceSimulatorService sets phone, console or default from a script on the client, also during a playtest; PreferredInput follows, so touch and gamepad looks can be checked. It stays set afterwards. Simulated gamepad buttons reach InputBegan but no InputAction; InputAction:Fire tries the action.
GetImageForKeyCode gives white pictures: dye them on a light button. Material Fabric turns pastel parts into a dark coarse knit: use SmoothPlastic. A billboard with AlwaysOnTop off is cut by parts in front of its place: move it a stud to the camera with StudsOffset.
Played with a trial profile and saving off. Not tried: real phone, real gamepad, two players, rejoining.
