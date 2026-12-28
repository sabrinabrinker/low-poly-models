# Collections, atmosphere, customers and friends of Build a Plushie Factory

Four orders of the user of 2026-12-25. Their words are in the game's folder under docs/orders; the plan's
section 15 sums them up with what is ordered, built or approved.

## bakery.stock_by_hand | Shelves are stocked by hand, for good
topic: Plushie Factory game design
depth: 7
parent: bakery.shop_furniture
scope: cozy_bakery
sources: user:message, interface and feel, 2026-12-25 ; repo:docs/orders/2026-12-25-interface-and-feel.md in the game's folder
based_on: bakery.shop_furniture, bakery.held_plushies, bakery.world_prompts
tags: display shelf, stock, place, held plushie, committed, sale, no menu, store, prompt, nearest, workbench, preparing, server time
leads: How does a player notice before the first press that a stocked plushie can't be taken back?

USER: no menu for displaying plushies. The plushie in the hand goes straight onto an empty place, is then committed to sale and can't be taken back. A shelf with goods can't be stored. Kits can't be collected before the server says they are ready; an animation never decides it. Only the nearest thing offers itself. Making sounds are for the maker alone.
Built on 2026-12-25; looks and feel wait for the user's yes. Items appear in every interface as transparent renders of the approved models from one registry.

## bakery.cozy_corner | The Cozy Corner and furniture collections
topic: Plushie Factory game design
depth: 7
parent: bakery.shop_furniture
scope: cozy_bakery
sources: user:message, furniture and atmosphere, 2026-12-25 ; repo:docs/orders/2026-12-25-furniture-and-atmosphere.md in the game's folder
based_on: bakery.shop_furniture, bakery.furniture_paint, bakery.asset_quality
tags: furniture shop, catalog, collection, picnic, strawberry shortcake, banana pudding, cloud and cotton, decoration, surface, wall, ceiling, rug, showroom, theme, day, night, weather, rain, lamps
leads: Which few pieces of a collection make a room recognisable, so that the rest can follow later?

USER: a permanent furniture shop at one end of the street replaces the planned rotating furniture stock. 23 collections, one after the other, beginning with Picnic; "Do not attempt to complete hundreds of models in one unreviewed production pass." Small decorations stand on surfaces, hang on walls or from the ceiling; decorative rugs may lie under furniture.
Day of about 30 minutes (20 light, 10 dark), Clear, Cloudy and Light rain: only for the eye, never for prices, pace or making.
Stuffing Central is the new name of Cotton Corner; its id in the code stays, because saves use it.

## bakery.customer_collection | Customers to discover
topic: Plushie Factory game design
depth: 6
parent: bakery.factory_customers
scope: cozy_bakery
sources: user:message, customer discovery and Collection Book, 2026-12-25 ; repo:docs/orders/2026-12-25-customer-collection.md in the game's folder
based_on: bakery.factory_customers, bakery.shop_furniture
tags: customer, npc, animal, rarity, common, uncommon, rare, epic, legendary, discovery, collection book, portrait, silhouette, hint, mutation, attract
leads: How rare may a Legendary customer be before looking for them feels like waiting?

USER: about twelve original animal customers with name, look and rarity. Rarer plushies on sale make rarer customers likelier, mutations add a little, plushies in the Bag count for nothing. Rarity decides who comes, never how many come or what they pay. Discovered with the first paid purchase in that player's shop, recorded by the server for good. Not wanted: reputation, feeding, large multipliers.
The plushies' four rarity words are kept; Legendary exists for customers only.

## bakery.village_friends | Villagers, visitors, friendship and mail
topic: Plushie Factory game design
depth: 7
parent: bakery.customer_collection
scope: cozy_bakery
sources: user:message, village friends, special visitors and mail, 2026-12-25 ; repo:docs/orders/2026-12-25-village-friends.md in the game's folder
based_on: bakery.customer_collection, bakery.held_plushies, bakery.world_prompts
tags: villager, friend, friendship, hearts, visitor, wish, gift, request, dialogue, mailbox, letter, mail, village, social, weather, night
leads: How often may a friend be talked to before the talks feel like a chore? ;; Which gift in a letter pleases without becoming income?

USER: about six named villagers in the public places and about four travelling visitors, one at a time at a player's plot. Five hearts that never fall; talks give a little, wished-for plushies more; at five hearts the friend becomes a customer for good. Wishes only for what the player can make now. A mailbox outside every shop, clear of the patio, letters that never expire. The book has three tabs: Plushies, Customers, Friends.
First one villager, one visitor, one wish and a working mailbox; the cast grows after the user has seen the whole circle. Making, discovering and decorating stay the heart of the game.

## disc.code-as-asset | Bringing a whole code base into Studio as one private model
topic: Toolkit
depth: 4
parent: disc.studio-line-patches
scope: general
sources: experiment: 162 scripts brought into Studio in one step, every source equal afterwards, 2026-12-25
based_on: disc.studio-line-patches, art.push
tags: push, rojo build, rbxm, model asset, private, upload, insert_asset, drift, base, replace, clone, scripts
leads: Could push.py choose this way by itself when more than some thirty scripts changed?

rojo build makes one .rbxm with two folders: New (the branch) and Base (what Studio should hold). Uploaded through Open Cloud as a Model it is private, 720 KB, and insert_asset puts it into ServerStorage. A script then compares every live source with Base and New; equal ones are replaced, others are listed first and looked at.
This cost a few hundred tokens; line patches for the same change would have been some 80,000. Check the code for links, names and brands before the upload, and take the inserted folder out afterwards.
A LocalScript inside the file and a Script with RunContext Client in the place carry the same source: copy the source, keep the live object.

## disc.solid-roofs | Roofs that are solid without dragging the camera in
topic: Discoveries
depth: 4
parent: disc.studio-line-patches
scope: general
sources: experiment: drops and jumps on and under the roofs of a shop and four stalls, one client, 2026-12-25
based_on: bakery.asset_quality
tags: roof, collision, slab, CanCollide, CanQuery, camera, popper, invisible, baked, playtest
leads: Do players who land on a roof always find a way down?

Thin slabs under the shingles with CanCollide on and CanQuery off: characters stand on the roof and can't jump out through it from inside, while the camera ignores the slabs. Slabs are worked out from the building's own measures, and a test compares them with the mesh's profile.
A prompt offered to the player does not prove a visible card: counting prompts by their reach showed one at a time, while the card itself needs a moment more to appear.

## disc.painted-night-sky | A painted night sky instead of Roblox's black one
topic: Discoveries
depth: 4
parent: disc.studio-line-patches
scope: general
sources: experiment: playtest at fixed hours in the eight-shop village, one client, 2026-12-25; repo:games/cozy_bakery/sky/make_sky.py
based_on: bakery.asset_quality
tags: skybox, night, evening, ClockTime, lamps, Neon, bloom, rain, particles, Squash, VelocityParallel, performance
leads: Is the change from one sky to the next visible on low graphics, where no haze covers it?

At night Roblox fades the skybox to black, and haze helps little. Swapping in a second Sky with our own pictures and keeping ClockTime at 14.5 with Brightness 0.45 shows the pictures in full and gives moonlight-like shadows.
With bloom from 0.95, street lights at Brightness 0.9 turned pale walls white; 0.42 at range 15 looked right. Neon window panes need a darker colour than they seem to have (0.85, 0.55, 0.25 at transparency 0.72).
Rain drops with VelocityParallel need a negative Squash (-3), or they lie flat.
Measured on this laptop in a Studio window of 766 x 649 pixels, one player, before customers and villagers were added: 60 frames a second in shop, street and market by day and night, 157 to 234 draw calls, 165,000 to 462,000 triangles. A phone was not measured.
