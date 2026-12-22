# Build a Plushie Factory
**Master Plan v2.0 | December 21, 2026 | Canonical game design and implementation blueprint**

**Core pitch:** Make adorable collectible plushies, sell them in your own shop, and spend the proceeds designing a space other players love to visit.

This is the replacement for the December 20, 2026 master plan. It incorporates the user's subsequent design decisions, the approved original plushie and furniture assets, and the permanent Animal Crossing-inspired art direction. It is the governing design specification for production. Older plans are historical reference, not parallel specifications.

**How to read this document:** **Confirmed** means explicitly decided by the user. **Recommended** means a proposed implementation or default consistent with those decisions. **Tunable** means an initial playtest or content-design value, not an approved price, probability, or promise. **Deferred** means do not build for the initial release without new authorization. The distinction applies to all tables and examples.

## 01 | Vision, priorities and boundaries

Build a Plushie Factory is an original, cozy Roblox collection and shop-decoration tycoon. Players own a prebuilt open shop, buy materials, produce plushies from recipes, stock retail displays, serve visiting NPCs, and reinvest the cash into more plushies, production capacity and furniture. Other players visit and like their shops. Players can keep produced plushies as decorations.

**Confirmed priorities**

- Decorating and creative expression are the primary long-term focus. Manufacturing and selling fund this activity.
- Recipe discovery and collecting desirable plushies are the complementary motivation. Ingredients are shown rather than obscured behind puzzles.
- Accessible, low-stress play. Only two core production stations; no timing or stuffing minigame.
- Exactly three collectible mutation types at launch: Huge, Shiny, Golden. A plushie has at most one mutation.
- Gradual worker automation reduces repetitive tasks, not creative choices.
- A friendly, tactile, cartoony miniature world; original furniture and animals informed by the general artistic principles of Animal Crossing: New Horizons, not replicas of its catalog, characters or interface.
- Mobile-first interaction with readable PC and gamepad equivalents. A new player should be able to make their first sale quickly without external guides.

**Launch scope**

| Category | Target or decision |
|---|---|
| Recipe Book entries | 25–40 original plushie variants |
| Furniture and decor | 50–80 functional and decorative items |
| Core production station types | 2: sewing workbench, sewing machine |
| Retail equipment | Display stands/shelves and checkout counter |
| Worker roles | 3: cashier, production worker, stocking worker |
| Mutations | 3 exclusive mutations, plus normal |
| Shop plots | 6–8 per server; performance-tested |
| Building expansions | 2–3 predetermined shop-shell upgrades, subject to testing |
| Earned currency | One: cash; no secondary gameplay currency |

Do not build stuffing grades, minigames, cotton farming, collectible worker leveling, rebirths, secret timing combinations, conveyors, trading, crafting trees, decoration power scores, full architectural construction, or extra currencies into the MVP. Keep seasonal events, co-op construction, customizable packaging and photo mode in the future backlog. The reference bakery game informs broad genre patterns only; no copied branded content, assets, layouts, or interfaces.

## 02 | Core loop and first session

**Core loop**

1. Visit the physical Materials Market and buy the required ingredients.
2. Use the sewing workbench to prepare an unfinished recipe kit.
3. Carry or transfer the kit to a compatible sewing machine, select the desired output, then start the timed job.
4. Collect the completed batch. Reveal any newly discovered plushie, award its small one-time discovery reward, and show any mutations.
5. Deposit products in a retail display for NPC purchases, or place selected individual plushies as personal decorations.
6. Handle checkout; collect accumulated earnings from the register.
7. Buy materials, machine upgrades, workers, or furniture at the physical market stores.
8. Decorate and display collections; visit other players and like appealing shops.

Cash flows from retail sales and small first-discovery rewards toward both production and furnishing. Furnishing has no mechanical effect on customer traffic, prices, recipe quality, or production speed. Likes have no financial value.

**Starting state (recommended defaults)**

- One assigned, prebuilt open-plan shop with a clear entrance, simple floor and walls, and enough space to rearrange equipment.
- One level 1 sewing workbench (no ingredient-capacity upgrades), one level 1 sewing machine, one basic retail display stand and one checkout counter.
- A few starter furniture items and enough cash or materials to complete a first batch. Initial grant and stock quantities are tunable.
- Shop ownership, placing/moving furnishings, and basic color customization are available immediately. No tutorial lock preventing casual decoration.
- Start with the first basic recipe visibly available in the Recipe Book; the finished design is unknown until first collected.

**First five minutes (target experience, not enforced timing)**

A short tutorial highlights the material stall and required ingredients; player prepares a kit, starts the machine, collects a batch, gets the first discovery reward, stocks the stand, watches a customer complete a purchase and collects cash. Then prompt the player to place or recolor a free furniture item. Reveal cashier hire and level 2 machine upgrade as next optional goals.

Target first meaningful sale within roughly two minutes in a normal mobile onboarding test. Provide a skip option and contextual tool hints after tutorial. Do not require an extra mini-game, specific building aesthetic or tutorial purchase.

## 03 | Production stations and raw recipes

**Confirmed station roles**

| Station | Actions and limits |
|---|---|
| Sewing workbench | Select ingredients in a recipe bill; consume them once and prepare a raw kit. It is not the station that determines upgrade capacity. |
| Sewing machine | Accept a raw kit, choose one allowed output if the kit supports multiple, run a timer, then produce the recipe's fixed batch. |
| Retail display | Stock and present individual completed plushies for sale. |
| Checkout counter | Handle queued customers and hold cash until the owner collects it. |
| Materials/Furniture stores | The physical shared shopping locations; not production stations. |

**Recipe semantics**

A raw recipe is a server-recognized combination of distinct ingredient IDs and quantities. Ingredient order does not matter. Each recipe group has an exact bill of materials, a minimum sewing-machine level, a fixed batch yield, a timer and one or more intentionally authored output choices. It is not a free-form character generator. There is no separate pattern shop, pattern unlock purchase, eye-slot progression, or universal formula generating hundreds of recolors.

Players select ingredients at a workbench (tap/click owned materials or load a known bill from the Recipe Book). Show required counts, usable slots, bill cost, required machine level, and expected quantity. Validate availability before consuming. Give clear feedback for invalid combinations; **don't charge materials for an invalid recipe**. A valid prepared kit stores a recipe-group ID and versioned bill, not arbitrary client claims. Preparing a kit does not select the final output or record a discovery.

Once prepared, the raw kit is a persistent inventory entry or equivalent carry state backed by the server. The player inserts it into a compatible idle sewing machine. If a group has one output, start after confirmation. If multiple, show all output choices; each is available immediately once the raw kit is valid and the machine meets the level requirement. No further pattern cost/unlock. For undiscovered choices, use a recognizable species silhouette or simple form label (e.g. bear, sheep) while keeping the finished model, published name and sale value unrevealed in the book. Show the exact finished option once discovered.

**Example: themed ingredients**

| Stage | Example |
|---|---|
| Workbench | Stuffing + Strawberry Fabric → Strawberry kit |
| Machine | Select strawberry bear **or** strawberry sheep |
| Completion | One batch of the selected animal; independent mutation rolls |
| Discovery | Each output is its own book entry; selecting bear does not discover sheep |

The player chooses one output for the entire batch, not a randomized assortment. The same group uses the same recipe bill and batch yield for every option; base sale prices within a group should be comparable so one choice does not make the other pointless. Discovering one does not unlock extra choices because all are available from the start.

**Upgrade levels**

| Sewing machine level | Max distinct ingredient slots | Initial batch examples |
|---|---:|---|
| 1 | 2 | 4 for introductory recipes |
| 2 | 3 | 4 for simple themed recipes |
| 3 | 4 | 2 for more complex recipes, 4 where authored |
| 4 | 5 | 2 for advanced recipes |
| 5 | 6 | 2 for advanced collectible recipes |

Individual sewing machines are upgraded with cash, never the whole factory at once. Each upgrade increases its capacity by exactly one ingredient slot. Lower-tier recipes remain usable on higher-level machines. Initial cap of six and all costs are recommended/tunable. A workbench can prepare a valid kit only if the player can reasonably use a compatible owned machine (recommended: validate owned capacity and explain the required upgrade). Do not require upgrading both stations. Show each machine's level and status before inserting a kit.

The batch yield is authored per recipe group, **not** an additional upgrade statistic. Simple examples produce 4 and complex examples 2; balance exceptions as needed, not random quantity rolls. Each ingredient slot represents a distinct ingredient ID; per-slot amount is shown explicitly. Prototype can consume one unit each per unit of output or tune the batch bill directly; the full bill is previewed and consumed once at kit creation. Never charge again at machine start. Use a cost table for batch totals, not ambiguous “one per slot” arithmetic.

**Job state**

Prepared → inserted/output selected → processing → ready → collected. Server records job ID, machine ID, selected output ID, recipe definition version, finish time and generated result state. Machines are independent, with one active batch apiece initially. Use a short visible countdown and pleasant completion animation, not player timing. Completed batches remain ready until collected by player or assigned worker; if inventory full, preserve the batch. A missing connection must not delete the kit or reroll results. Do not delete/move a busy machine in a way that loses its job: either restrict relocation while busy or preserve job association with its stable ID.

Additional workbenches and machines can be purchased and arranged; extra machines are the main throughput expansion, not conveyors. Timers, prices and maximum machine counts are tunable to keep the shop performant.

## 04 | Recipes, materials and discovery catalog

**Recipe Book (confirmed)**

Every authored output has its own book entry and a persistent first-discovered flag. Before discovery, display the full ingredient bill, minimum machine level and batch yield. Use a silhouette; hide finished model, full name and selling value until collected. At the machine, show enough form cues to select between available outputs without forcing a blind choice. Upon successful completion and first grant, reveal the original plushie, name, value and discovery celebration. Pay a small one-time cash reward per distinct output. Do not award repeated bonuses for normal/mutated versions. Record completion progress, with the 25–40 target referring to base outputs, not multiplied by mutations.

Known recipes have a convenient workbench shortcut that fills the exact ingredient bill but does not grant ingredients or bypass the sewing process. Help players understand missing material, slot requirements, and whether the required materials are currently available. All recipes are hinted by exact ingredients; no riddle gates, secret time windows or failed experimental crafting cost. New recipes may enter the book in future updates.

**Recommended pilot inventory and material vocabulary**

Use purpose-built ingredient icons and consistent fabric appearances. Keep basic materials always available. A starting catalog might include Staple: Stuffing, Cotton Fabric, Brown Felt; Common: Pink Felt, Soft Blue Felt, Mint Fabric, Orange Felt, Ribbon, Buttons; Rotating themed materials: Strawberry Fabric, Yellow Felt, Cream Fleece, Cow Print, Gingham Fabric, Lavender Fabric, Star Fabric, Velvet, Golden Thread, Cloud Fluff, Leaf Felt, Dark Felt. These names and stock classes are provisional. Materials aren't a separate collectible economy; they're consumed only in the explicit kit bill. The player's final plushie appearance is a handcrafted output, not a generic shader recolor or improvised accessory system.

**Illustrative recipe matrix (30 possible outputs across 23 recipe groups)**

Each row lists distinct ingredient IDs; actual required quantities are balancing fields in the batch bill. This table is a content-design seed, not a final price list or an instruction to replace approved plush models. Use existing compatible original assets first; create distinct merchandising forms as needed. The selected recipe group and minimum level must remain unambiguous.

| Level | Recipe group ingredients | Authored outputs | Batch |
|---|---|---|---:|
| 1 | Stuffing + Cotton Fabric | Classic Bear | 4 |
| 1 | Stuffing + Strawberry Fabric | Strawberry Bear; Strawberry Sheep | 4 |
| 1 | Stuffing + Brown Felt | Cocoa Bear | 4 |
| 1 | Stuffing + Soft Blue Felt | Blue Penguin; Blue Narwhal | 4 |
| 1 | Stuffing + Pink Felt | Pink Bunny | 4 |
| 1 | Stuffing + Mint Fabric | Mint Frog | 4 |
| 2 | Stuffing + Cotton Fabric + Pink Felt | Cream Bunny; Sleeping Cat | 4 |
| 2 | Stuffing + Orange Felt + Cream Fleece | Fox Plushie | 4 |
| 2 | Stuffing + Yellow Felt + Cream Fleece | Duckling | 4 |
| 2 | Stuffing + Cream Fleece + Brown Felt | Cappuccino Cat | 4 |
| 2 | Stuffing + Cotton Fabric + Dark Felt | Panda | 4 |
| 2 | Stuffing + Cow Print + Buttons | Calf Plushie; Spotted Bunny | 4 |
| 2 | Stuffing + Lavender Fabric + Ribbon | Lavender Sheep | 4 |
| 3 | Stuffing + Mint Fabric + Yellow Felt + Leaf Felt | Garden Frog; Sprout Turtle | 2 |
| 3 | Stuffing + Soft Blue Felt + Yellow Felt + Cream Fleece | Narwhal Deluxe | 2 |
| 3 | Stuffing + Cream Fleece + Brown Felt + Ribbon | Toasted Bear | 2 |
| 3 | Stuffing + Gingham Fabric + Pink Felt + Ribbon | Picnic Bunny | 2 |
| 3 | Stuffing + Velvet + Dark Felt + Buttons | Velvet Bat; Velvet Cat | 2 |
| 4 | Stuffing + Star Fabric + Cloud Fluff + Lavender Fabric + Ribbon | Dreamy Whale; Dreamy Sheep | 2 |
| 4 | Stuffing + Orange Felt + Brown Felt + Cream Fleece + Ribbon | Autumn Fox | 2 |
| 4 | Stuffing + Mint Fabric + Pink Felt + Leaf Felt + Buttons | Flower Axolotl | 2 |
| 5 | Stuffing + Star Fabric + Velvet + Cloud Fluff + Dark Felt + Golden Thread | Midnight Moth | 2 |
| 5 | Stuffing + Cloud Fluff + Cream Fleece + Golden Thread + Lavender Fabric + Ribbon | Cloud Dragon | 2 |

All variants of a group have the same ingredient bill and level. Theme names indicate intended product appearance but are not mutations; a recipe using Golden Thread is not automatically Golden. Every authored option has a separate stable ID. A group cannot have two identical recipes with divergent rules. The prototype should include Classic Bear, Strawberry Bear, Strawberry Sheep, one higher slot recipe and a complex two-output batch to test all core behavior, followed by approved art.

## 05 | Physical materials and furniture markets

**Confirmed: physical market with shared rotation and personal quantities.** Provide a central plaza with a Materials Store and Furniture Store, either adjacent stalls or separate approachable shops. Players walk to shop interaction points; menu panels may be opened at those physical locations, but the marketplace is not replaced by a remote purchasing UI.

- Staples: always-purchasable basic materials; no essential entry recipe blocked by rotation. Standard starter furnishings can also be consistently available, so players can furnish a useful shop without having to wait.
- Rotating materials: small curated selection of advanced and themed ingredients changes at a shared interval. Everyone sees what is available at the same rotation; each player has their own allotment. Other players cannot buy out your stock.
- Rotating furniture: catalog items similarly shuffle into and out of the store. The same design can return later. Existing purchased furniture is never removed when stock rotates. A purchased furniture item's configured recolorability does not depend on the rotation.
- Show item name, preview, unit price, in-stock quantity, and next refresh time. Buy quantity with simple controls. Confirm total cost before purchase.
- Ownership of cash, per-player stock, item capacity and valid catalog IDs are checked on the server; each purchase is one logical operation.
- Do not sell recipe access itself, paid stock refreshes, exclusive high-value material boosts or VIP scarcity advantages in the MVP.

**Recommended rotation implementation**

Use an authoritative shared rotation ID (time-window and catalog version, e.g. a 5-minute starter material interval, with an independently tunable furniture cadence). Derive or publish the current selection consistently; store remaining personal stock keyed to player and rotation. Returning to another server during the same rotation must not reset the personal allotment. Basic staple purchases can be limited only by money and inventory. A single visible countdown per relevant store; no competing live-event countdowns.

Content curation must provide a reasonable path to at least the next few book entries; avoid huge rotations that block most progression. Test that a new player can buy all first-recipe ingredients indefinitely. No cotton farming, trade-ins, player trading, or premium refresh in the MVP. Economy balancing should consider the actual availability of themed materials.

For furniture, use previews and sensible category browsing. Common staples such as chairs and tables should be obtainable without extreme waiting; desirable rotating styles give repeat players a reason to check the shop. A piece already owned remains in inventory when stored and can be recolored or repositioned for free. Additional copies must be purchased, not created by copy/paste.

## 06 | Mutations, sales and collection displays

**Mutation rules (confirmed)**

| Variant | Appearance | Behavior |
|---|---|---|
| Normal | Original colored plushie | Standard selling value and display footprint |
| Huge | Clearly larger, normally colored version | Higher value; fit-checked display footprint |
| Shiny | Distinct gentle shimmering/iridescent treatment | Higher value, not photoreal gloss |
| Golden | Recognizable rich golden material with restrained glint | Higher value |

Each output unit receives one server-generated exclusive result, independent of other units in the batch. There are no mutation stacks, luck consumables, skill grades, recipes that guarantee mutations, or paid rolls. Even a rare mutated plushie remains the same recipe ID for collection completion. The mutation identity persists when carried, placed, stored, or offered for sale. Show a reusable reveal effect without permanently blinding the model. Avoid permanent glow that ruins face/material readability.

**Balancing starting hypotheses, not approved values:** Normal 94%, Huge 4%, Shiny 1.5%, Golden 0.5%; example sale multipliers 1.0, 2.0, 3.0, 5.0. Tune against batch size, supply cost and income telemetry. These are data fields, not hard-coded. Huge scale initially test 1.4–1.6×; no collision participation for decorations, but visual placement bounds account for actual variant size. If a stand cannot fit a Huge plushie, show a clear placement warning and provide an appropriate larger display as a normal furniture/retail option.

**Finished item ownership**

Each completed unit has a stable product identity (at minimum output ID and mutation; independent item identity where necessary for reservations/placement). A unit can be in exactly one state: inventory, retail stock, pending customer reservation, decorative placement, or sold/removed. Use stack counts for identical inventory items if helpful; use stable identities for placed/stocked instances. A transfer changes location, never creates a second copy.

- Retail stand: stock sellable units, show actual variants on physical slots, make quantity and value readable. The stocking worker only fills valid retail slots from designated sale stock.
- Decorative furniture: normal shelves, display cabinets, pedestals, doll stands, counters and plushie cabinets. Allow the player to place any produced base or mutated plushie as decor; NPCs do not purchase it from decorative placements.
- Provide an explicit “Stock to sell” vs “Keep/place as decoration” action. A player can later store a decorative plush and choose to sell it, but the transition is intentional.
- Avoid accidental mutation sales: opt-in selection for rare items, and exclude mutated stock from worker auto-stocking by default (recommended). Allow deliberate opt-in.
- Removing a decorative stand with contents must return its original contained items safely to inventory or refuse until cleared. Never destroy or replicate the contents.

No mutation-specific collection book pages required at launch. Could later track collected variants as a non-economic record, but do not imply a completed recipe requires all mutations.

## 07 | NPC customers, checkout and cash economy

**Confirmed:** Decoration is purely cosmetic. NPC traffic, purchasing rate and product price never increase because the shop has more decor, favorable colors or likes. A mismatched shop, sparse shop and elaborate shop with identical accessible retail stock and production throughput have the same economic rules.

NPCs are original upright animated animal characters. They enter via a designated shop entrance, navigate to stocked retail stands, reserve/pick one available product, proceed to a checkout queue, pay, and depart. If no valid accessible stock or checkout exists they may leave politely after a short timeout. Do not create invisible sales from blocked stock or reserve items forever. Keep sufficient entry, browsing and checkout access; clear actionable path errors are preferable to silent stalls.

Before the first worker, the player operates the checkout counter for customers. Recommended simple interaction: press/tap at the counter to finish the next waiting customer, then collect held cash. With cashier hired, checkout occurs automatically, **but earnings still accumulate in the register and the player must explicitly collect them**. Keep held cash visible, persistent, and collectible even if the player rejoins. No financial penalty or decoration bonus. A cash cap is not required initially; if ever added, reveal before reaching the cap and never silently erase earnings. Counter may be moved but accrued balance remains part of the authoritative shop state. NPC payment and later cash collection are separate transactions, not two reward grants.

**Economy**

- One soft currency: Cash ($). Existing “Stitches” name may be reserved as a cosmetic label only if the user later approves; no additional currency.
- Sources: NPC sales (main), small one-time first-discovery rewards (secondary).
- Sinks: consumable materials, furniture purchases, additional machinery, machine capacity upgrades, workers, predefined shop expansions.
- No interest, rent, salaries, rebirths, decorations-as-multipliers, quality bonuses, price haggling, wish tips or variety bonuses in the MVP.
- Fixed configurable base product price; apply only the persisted exclusive mutation multiplier. All player-facing values are derived server-side from a versioned config. Inventory resale/drop rates and retailer discounts are not necessary for launch.

**Illustrative first-batch check (tunable only):** 4 basic outputs × $10 each = $40 gross. If its complete bill costs $24, normal gross margin before optional discovery reward is $16. A small $10 first-discovery reward is additional once, not repeatable. Ensure even normal outcomes generate positive margin, and starting cash/material grant allows the first sale. Balance tier costs against real session length; cashier should be the earliest and affordable first hire, rather than the old plan's most expensive worker. A level 2 sewing machine should provide achievable progression, not force a grind.

Use a spreadsheet or simulation during balancing: expected batch revenue = yield × base price × expected mutation multiplier; margin = expected revenue − full batch material cost. Test normal-only margin, stock refresh availability, discovery reward cost, time to first cashier and time to first furniture purchase. Player should earn meaningful decoration purchases during a casual session. No speculative final price ladder in the design authority; establish one in the tested Economy config.

## 08 | Three worker roles and automation

Players hire adorable animal shop workers to automate repetitive operations rather than follow them as pets. Use the existing approved upright original bear, bunny and fox rigs with calm, short, planted steps and distinct silhouettes. NPC customers and workers share compatible animation architecture; don't use decorative static models as walkers.

| Hire order | Worker | Work |
|---|---|---|
| 1 | Cashier | Complete customer checkout automatically. Payment goes to register; owner collects cash. |
| 2 | Production worker | Combines previous crafting and sewing roles: prepare an approved known recipe bill at a workbench, transport/start it at a compatible sewing machine, and collect the completed batch into a sale output buffer. |
| 3 | Stocking worker | Carry/transfer designated product stock to valid non-full retail display slots. Does not touch displays marked decorative. |

Recommended: one-time cash hiring, no salary, hunger, skill checks, gear bonuses or per-worker levels. Species are cosmetic and do not affect efficiency. The player chooses which **already discovered output** a production worker repeats (within available ingredients and assigned/compatible machines); select the specific variant in a shared group. New discoveries remain intentional player actions, preventing AI consumption of unchosen rare ingredients. Inventory/bill checks, queue limits, machine availability and available output space apply equally to automation and manual crafting. If ingredients run out or machine/stand is inaccessible, pause and indicate why. Stop/reassign simple controls; do not introduce task graphs for players.

For multiple machines, start with one assigned production lane (a workbench and machine), then test scalable scheduling across owned compatible idle machines. One worker must not run several simultaneous physical tasks; one interaction at a time, server-owned state. If locomotion requires time, let it remain short and readable; never spawn duplicate transfers to compensate. No offline production by hired workers for MVP. A running machine job can resolve deterministically on return, but new jobs and customer sales do not occur while the player is absent.

Pathfind or use validated waypoints between stations; workers should not block player routes or customer queues. Low-poly walk/idle assets are subject to actual Studio tests. Use server-only role task scheduling and the same validated operations as manual play. Automation is optional — the player can always make products directly, subject to machine availability.

## 09 | Existing-building furnishing and social visits

The player owns a prebuilt open-plan, restaurant-like shell adapted into a toy shop. Only furnish and customize its interior/usable exterior spaces. No placing custom walls, stairs, roofs or independently designed multi-story architecture at initial release. If expansions are implemented, use authored larger shell layouts or rooms that preserve existing furniture placements safely. Clear footprint and preview before expanding; do not promise arbitrary architecture. 2–3 expansions is a content target, not a hard delivery requirement.

**Build Mode essentials**

- Move, place, rotate and store owned furniture or equipment; grid snap and predictable rotation steps initially. Surface snap for decorations on compatible surfaces. Optional rotation/snap controls can be refined by testing; no fine-scaling requirement.
- Recolor using one structural/wood color and one accent color where applicable. Both independently tintable. Neutral material details within a pattern are permitted, not an extra channel. For one-channel furniture, don't force ornamentation.
- Valid placement feedback: allowed footprint, invalid overlap, out-of-bounds, blocked doorway and incompatible shelf surfaces. Furniture, operational equipment, transfer points and decorations use their own footprint/attachment definitions.
- Place any owned crafted plushie as decoration (including mutations), then store or move it. Place on floor, shelf, tabletop or larger pedestal where fit permits.
- Shop owner alone edits or relocates the plot. Visitors cannot edit, take assets or provoke economic events. A tool that speeds placement should not create copies of owned items.
- Walls, floors, signs, rugs, lighting and interior style can be customized using unlocked decor catalog entries; architectural shell remains fixed. Shop naming, if implemented, needs platform-supported text filtering; default names are suitable for MVP.
- Build Mode does not alter customer arrival or item sale value through a score. Actual path obstruction may prevent access; preserve practical entrances, routes and service points, not artificial decoration scoring.

**Initial furniture catalog target: 50–80 items.** Prioritize usable foundational pieces before showpieces. A recommended content allocation (60 examples) is 12 seating, 10 tables/counters, 12 shelving/storage/display shapes, 10 surface treatments and rugs, 8 lighting, 8 small decorations/plants. Retail fixtures and machines are required functional assets; if counted in the 60, preserve at least several decorative stand/shelf choices. Every category has a versatile everyday baseline. Unique shapes and useful combinations count; recolors are not separate required 3D assets. No mandatory 150-item target.

**Social visit/like system**

Place 6–8 prebuilt player plots near the shared plaza. Visitors can walk in or choose a simple shop list and view real furnishings/collections. Each shop shows owner identity and total likes. A user may like another shop once (toggle/unlike supported); no self-like, repeated reward, vote spam, or cash. Persist the relationship; handle reconnecting/moving servers without duplicate increments. A weekly leaderboard or photo mode may be added later, not necessary to launch. Avoid private user-generated naming/photo/chat additions that complicate safety or moderation without benefit.

No customer-price/traffic/coziness tier, build competitions, player-to-player purchases, gifting or open trading at launch. The social appeal should come from genuinely attractive display arrangements and collectible plushies, not financial pressure to buy arbitrary decor.

## 10 | Permanent art direction and asset production

**Canonical style:** a friendly, miniature world of recognizable everyday objects, slightly exaggerated proportions, material-specific rounding, warm readable illustrative shading, and deliberate detail density. Use Animal Crossing: New Horizons as a general visual research reference; create original furniture, architecture, animal plushies and interfaces rather than copying its specific assets. The previously approved original baked-goods props may serve as decorative food only, not a gameplay system.

The separate "Build a Plushie Factory - Permanent Art Direction Addendum.md" supplies the supporting research, terminology, graph leads and technical tests. This section consolidates its governing rules; treat subordinate art guidelines as compatible only when they agree with the revised game concept.

**Asset family rules**

| Family | Required art treatment |
|---|---|
| Furniture | Real-world construction cues, sturdy proportions, controlled wood bevels, softened textile forms, subtle directional grain, readable patterns. No universal hearts/bows or generic primitive-only art. |
| Wood & wicker | Broad tonal variation and material-specific structure; simplify grain/weaving without flat uniform colors or photographic noise. |
| Fabric | Padded volume with gentle compression and contact transitions; matte velvety quality, restrained local variation. No visible decorative stitching on plushies. |
| Machinery | Friendly painted bodies with clear functional silhouettes and stable geometry. Workbench clearly suggests assembly; sewing machine clearly suggests sewing. |
| Static product plushies | Tactile defined volumes, simple faces, compact stable base, no rig, subtle shading. Avoid melted marshmallow shapes, overly angular edges, rainbow gradients and fur noise. |
| Animated workers/customers | Original approved bear, bunny, fox proportions and accessories, big head, short padded limbs; no eyebrows or paw/belly stitching, integrated muzzle. Upright walk with opposing arms/legs, ground contact and gentle secondary motion. |
| Environment | Soft light, restrained floors/walls, clean architecture, selective texture and materials so objects remain visual focal points. |

Furniture recoloring is mandatory where channels are relevant: PrimaryColor (structure/wood/wicker), AccentColor (fabric/secondary panels/matching accent details). Fixed cream/white textile pattern value and neutral functional glass/hardware are allowed, but no unrelated third color theme. Use verified tintable or segmented mesh/material strategy; same geometry across color variants. QA with light/dark wood, muted/vivid accent choices, material/texture legibility in actual Studio lighting. No permanently baked default pastel hue that prevents neutral recoloring.

**Immediate approved asset correction:** remove the armchair's stuck-on rectangular back pillow and integrate a continuous fitted padded back. Seat cushion should fill the armrest gap, contact its base and compress naturally. Retain existing pink upholstery, wood structure and approved styling, not wholesale redesign. The existing composed render is a strong style target; do not discard approved models. Clean up actual collision problems by inspecting them, not assuming Blender renders imply correct Studio results.

**LLM asset workflow**

1. Retrieve canonical game rules and permanent visual style; use real-world reference analysis and original concept silhouettes.
2. Block out recognizable geometry at approved avatar/NPC scale. Maintain structural negative space; use selectively smooth normals and moderate poly count, not needless topology.
3. Separate visual geometry, recolor channels, collision proxies, object placement bounds and functional attachment points, appropriate to the item. Ensure consistent floor-level pivot, correct axes/units and stable item identifiers.
4. Add deliberate illustrative material definition. Verify geometry-only and textured views; no excessive baked shadows, plastic-like uniform gloss, realistic scans or arbitrary noise.
5. Export and test in Roblox Studio. Inspect front/back/side/top/three-quarter, gameplay-scale previews, independent recolors, shell/floor alignment, surface placement and physical collisions.
6. For animated animals, test idle, walk, both feet contact, turn, reach where needed, animation loop continuity and actual NPC navigation. Contact-sheet renders alone are not motion validation.
7. Preserve an asset manifest with IDs, purpose, dimensions, topology/material counts, channel mapping, slots/attachments, texture assets, collision and screenshot/test references. Report actual MCP tests or access limitations honestly.

Initial geometry targets from prior guidance are heuristics (e.g., ordinary furniture about 300–1,500 triangles where enough for silhouette); do not claim these are Nintendo budgets or fixed platform limits. Use shared textures/materials, meaningful silhouettes and scale testing. Official Roblox docs govern technical requirements. See source register.

## 11 | UI, readability and interaction

Original compact interface; do not recreate another game's HUD or proprietary visual layout. Prioritize the gameplay environment rather than permanent competing buttons. Warm, readable friendly visual presentation with high-contrast labels and state cues. Mobile-first touch targets, accessible icons plus labels, keyboard and gamepad interaction where possible.

| Screen | Essential content |
|---|---|
| HUD | Cash, Book, Build, shop/market navigation as needed, small inventory access; contextual prompts; avoid all-system clutter. |
| Materials store | Location interaction, staple/rotating groups, price, personal stock, quantity, countdown, total cost. |
| Furniture store | Preview, ownership/stock, category, price, recolor channel info, buy quantity, refresh info. |
| Workbench | Ingredient requirement slots with quantities, owned inventory, known recipe shortcut, missing ingredients/machine requirement, prepare kit button. |
| Sewing machine | Individual level/capacity, job state, eligible kit, permitted output choices, fixed batch size, timer, collect and upgrade. |
| Recipe Book | Progress count, undiscovered silhouettes + exact ingredients and level, discovered model/name/value, newly revealed indicator. |
| Inventory and displays | Material stacks, kits, completed plush variants, furniture; keep/place vs retail stock, clear mutation badges. |
| Checkout | Pending queue and held cash; serve when no cashier; Collect Cash always available to owner. |
| Workers | Role, purchase cost, hired status, stop/assign where necessary, production recipe and reason paused. |
| Build | Owned furnishings, preview and rotate/move/store, wood/accent recolor, placement surface feedback. |
| Visits | Plot owner, like count, like/unlike, clear return/home route. |

Use simple contextual station panels available only when appropriate. If inputs are insufficient, show a clear reason and next action. Static menus must not block the player's view unnecessarily. Use discover and mutation animations that are brief, skippable where useful, and do not alter payouts or repeat rewards. Verify readable text against themed lighting and mobile viewport sizes. No monetization popups in the tutorial.

## 12 | Roblox implementation architecture

Use a server-authoritative, typed/data-driven architecture with clear module boundaries. All purchases, ingredient debits, recipes, output selection, timing, mutation roll, checkout, sale value, discovery reward, like and placement changes are validated server-side. The client previews and requests intent, not outcomes. The reference source documents broad game mechanics; implement original systems and UI.

**Recommended project modules**

| Location/module | Responsibility |
|---|---|
| ReplicatedStorage/Shared/Config | Materials, RecipeGroups, Outputs, Mutations, Machines, Furniture, MarketRotation, Workers, Economy, ShopShells; safe display data derived from authoritative config |
| Shared/Rules | Deterministic normalization, exact recipe lookup, slot/yield eligibility, display-fit and other pure tested helpers |
| ReplicatedStorage/Remotes | Small explicit request schemas: BuyItem, PrepareKit, StartJob, CollectBatch, UpgradeMachine, StockRetail, ServeCustomer, CollectCash, HireWorker, PlaceMoveStore, Recolor, LikeShop |
| Server/Services/DataService | Versioned player profiles, session ownership, safe save/retry, migration, test environment separation |
| PlotService & BuildService | Shell assignment, owned asset lifecycle, validated placement, move/store/recolor, functional surfaces and routing |
| MarketService & InventoryService | Rotation, personal stock, purchases, exact bill debit; inventory and ownership transitions |
| WorkbenchService & SewingService | Kit creation, eligibility, persistent jobs and output choice, completion/grant lifecycle |
| BookService | Discovery and reward ledger; same transaction as output grant |
| RetailService & CustomerService | Reservation, queue, payout held in register, collection; customer navigation |
| WorkerService | Role tasks through validated service operations; no duplicated economy logic |
| SocialService | Visit destinations and idempotent likes |
| Client controllers | Original UI, input, placement ghost, permitted preview, clear state feedback |
| Workspace | Plaza, physical Materials Store, Furniture Store, authored plot shells, original asset templates |

**State model (logical fields; not final code)**

Player profile: schemaVersion; cash; heldRegisterCash; material inventory; preparedKits; finishedPlush inventory and state; discovered output IDs/reward ledger; owned furniture/equipment IDs; placed instances with transforms, primary/accent colors and attachments; machine instances with levels; active/ready job state; retail slots; purchased workers and recipe assignments; shop shell ID; personal rotation quotas; transaction/version metadata. Store likes as durable liker/owner relationship records plus reconciled counts rather than trusting a client-submitted counter; do not require a giant unlimited map in one profile.

Each kit/batch/sale/reward operation has an idempotency key, guarded legal state transition and clear rollback or retry behavior. Preserve placement slot ownership and stable IDs. Move from inventory to kit or kit to job or job ready to claimed exactly once under normal operation; verify under save retries. Use versioned catalog IDs and preserve persisted selected output/recipe-version semantics through future balance changes. Retain paid items and finished units; migration must never silently drop them.

**Reliability and exploit prevention**

- Use supported DataStoreService operations server-side, safe session-lock/lease strategy and guarded updates, periodic saves + leave/shutdown saves with retry/backoff, explicit failure handling. Use isolated test stores. Do not promise impossible zero loss under arbitrary service outages; test crash/rejoin windows, fail safe against duplication, and surface retry state. Test migration before production deployment.
- Treat critical economy transitions as durable logical transactions in the relevant profile/ledger, not just fire-and-forget UI events. Batch saves safely; do not write every animation tick. On reconnect, restore prepared kits and active/ready jobs; deterministic persisted results or server-held seed must prevent rerolling by disconnecting. Resolve completed in-flight jobs when the owner returns; no new offline worker or sale activity.
- Validate type/length/range, finite numbers and transforms, ownership, valid IDs, proximity to physical stations, available cash/materials, slot count, recipe bill/quantity, machine state, inventory capacity, plot bounds, orientation and placement anchors. Rate-limit requests and reject replay/out-of-order operations. ProximityPrompts alone are not trust boundaries.
- Mutations determined on server before completion grant; retry with same persisted result. A product reserved for customer cannot be moved, duplicated or sold a second time. On customer timeout, release reservation safely. Pay held-register cash once on sale; cash collection transfers from held balance, never recalculates prior sales.
- Likes use unique liker/owner relation and idempotent toggle. Reject self-like and unauthorized spam, reconcile counters after failures, no cash or gameplay benefit. Visitors have read-only access to plot.
- Never accept client-set price, random result, arbitrary asset ID, owner ID, timestamps or paid reward status. Validate server-requested logic for all NPC and worker actions.
- If monetization is added, use supported receipt processing with durable idempotent grant and no client-side confirmation as proof. Do not implement monetization until core systems validated and explicitly approved.

**Collision and placement contract**

Keep visible MeshParts, physical collision, placement footprints, and placeable surfaces/interaction anchors conceptually separate. Choose justified Roblox collision fidelity or use fitted invisible primitive proxies. For compound open tables/shelves, do not seal under-table or shelf openings with a single solid box. For custom proxies disable collision on visual pieces to avoid double geometry, keep anchored, choose CanCollide/CanTouch/CanQuery and collision groups deliberately, and ensure transforms follow the model. Preserve selection raycasts separately; do not blindly disable query for visible furnishings. Non-walking decorative plushies normally non-collidable, while still pickable and footprint-validated. Render plus actual Studio collision and navigation-visualization tests are mandatory for approval.

Validate client preview on server. Require fit within plot, ownership, allowed support, local surface bounds, actual variant dimensions, item cap, finite transform and workable entry/counter access. Place child items with explicit parent/surface relationships so rotation/storage does not lose children. Customer and worker navigation uses bounded waypoint/pathfinding requests with cooldowns/timeouts; inspect Navigation mesh visualization, exercise actual walk paths and queues. Avoid invisible walls, collisions in empty openings, floating cushions, unreachable retail slots and physics pushing furniture away. Keep models stable and collision proxies aligned across recolors/rotations.

**Performance**

Use shared mesh/texture assets, controlled instance counts, streaming where tested, capped NPC and machine job counts, event-driven/scheduled work instead of per-frame path recomputation. Set actual plot/instance limits by device profiling; 6–8 plots and 50–80 catalog assets are design targets, not a claim that a specific number of placed items is safe. Profile mobile and multiple players with dense displays. Disconnect signals and tasks when plots/characters are removed. Do not enable live data-store or monetization tests against production.

## 13 | Build order, acceptance tests and release gates

Implement a playable vertical slice before content expansion. The user wants a small complete game, not feature volume. Avoid promises about dates or team throughput; Claude should estimate phases after inspecting the actual repository and tests. Use original design assets, verified current official documentation, and direct Studio testing where MCP permits.

| Phase | Deliverable | Gate |
|---|---|---|
| 1. Foundation | Config, test saves, one shop shell, two machines, one retail stand, register, basic materials and one recipe | First sale and clear cash collection on mobile/desktop; no duplicate debits/grants |
| 2. Production vertical slice | Recipe kit groups, two-choice themed recipe, levels 1–5, variable batch sizes, mutations, Book reward, physical rotation | Can select both strawberry outputs independently; 4/2 yields correct, upgrade per machine, no rerolls |
| 3. Furnishing vertical slice | Owned furniture, physical rotating store, placement and color channels, decorative plushes including Huge, likes, several plots | Real collision and navigation validation; no financial decor effects; visitors read-only |
| 4. Automation and content | Cashier, production and stocking workers in order, approved art and targeted fixes, 25–40 recipes and 50–80 furnishings when validated | Owner still collects cash; worker doesn't consume unauthorized materials or sell kept plushies; dense-scene mobile review |
| 5. Closed beta and launch | Save/load, migration, economy, multiplayer, usability, rate limiting, performance and accessible visuals | First-sale onboarding; repeated rejoin/crash/interaction tests; no critical loss/duplication, owner approves launch |

**High-risk regression matrix**

| Scenario | Expected result |
|---|---|
| 2-slot machine gets 3-slot kit | Rejected, kit remains owned |
| Upgrading one machine | Only its capacity increases by one; others unchanged |
| Same themed bill, select bear then sheep | Allowed without pattern purchase; distinct discovery; one output type per batch |
| Simple / complex kit | Exact configured batch yield and bill consumed once; 4 vs 2 where specified |
| Quit while sewing or after ready | Original job restores; same result, no duplicate claim or repeated bonus |
| Double-click collect, sell, buy or like | No duplicate products, payments or misleading count |
| First variant discovered with mutation | Base output discovered once; valid variant saved; reward paid only once |
| Store rotation/rejoin | Same shared visible selection; personal purchases not replenished until next rotation; owned furniture remains |
| Player places more beautiful decor | No changes to prices, traffic or actual production rates if access unchanged |
| Huge on small shelf | Valid placement warning, item remains owned; appropriate larger surface works |
| Worker on decorative shelves | Does not take or sell display collection; mutation sale opt-in |
| Cashier hired | Queued checkout automatic; earnings held until player's Collect Cash |
| Worker lacks inputs / display full | Pauses with explanation, no lost/material duplication |
| Furniture rotated under plushie | Attachments move consistently or placement refused; no orphan/copy |
| NPC blocked by moved furniture | Retry/alternative route or leave; releases reservation; no stuck permanent worker |
| Visitor attempts moving or selling owner item | Rejected server-side |
| Unbalanced or adversarial requests | Types, prices, quantities, proximity, paths, ownership checked; rate-limit misuse |
| Recolor dark wood and bright accent | Material readability and channel separation intact; colliders unchanged |

Use local multiple-client Studio tests and a controlled test experience with no live save overwrite. Review pathfinding, movement, generated output, collision-only debug scene, placement and cross-rejoin saves. Keep evidence (video/screenshot or test logs) and distinguish manual verification from actual automation. “Rendered successfully” is not “gameplay verified.” Stop content generation if the underlying pipeline or asset contract fails. Do not give agents work to implement all future features in one pass.

**Launch measurement (no new features implied)**

Track onboarding steps completion, time to first sale, time to first cashier, machine use, cash/material affordability, product discovery distribution, share of time spent decorating, shop visits and likes, stock accessibility, failed paths, data integrity issues, memory/frame time on mobile. Use retention metrics diagnostically; do not create artificial daily chore obligations. Gather qualitative feedback on whether shops feel personal and plushies collectible before expanding.

## 14 | Scope control, implementation decisions and research handoff

**Deferred and superseded**

| Earlier concept | Current disposition |
|---|---|
| Stuffing station/skill grades/streaks | Removed; sewing-machine timed jobs only |
| Workbench expansion slots | Superseded; individual sewing machine gains one slot/upgrade |
| Purchased pattern library/formula names | Removed; exact authored recipes and limited output choices |
| Riddle hints/secret timed recipes | Removed; all ingredients shown |
| Separate sewing/crafting workers and cotton picker | Removed; one production worker plus cashier and stocking |
| Decoration score, price/traffic boosts | Removed; social/aesthetic only |
| Full construction, multiple currencies, rebirths | Out of scope |
| VIP stock, double cash, paid lucky thread, paid paint zones | Superseded/unspecified monetization; no launch power purchases |
| Packaging/tag press, co-op build, trading, conveyor belts, events, extra layout slots | Deferred |
| Stitched icon / Perfect grade marketing | Superseded; use original appealing plushies, workshop and decoration imagery |

**Recommended defaults that were not individually specified:** one-time worker purchases, purely cosmetic worker species, no worker leveling; basic inventory grouping, prepare-kit button, explicit output selection, one active batch per machine, six-slot initial maximum (recommended level ladder), starter/sale storage separation, protected mutated auto-stocking, 2–3 authored shell expansions instead of construction, basic staples always in furniture store, shop likes one per other user with unlike, no offline sales, no building monetary bonus. These are proposed implementation defaults and should be revisited through user feedback and playtests if they create friction. The user expressly confirmed the three workers, cashier cash pickup, personal stock/shared rotations, one-time discovery cash reward, existing shell, fixed recipes with immediate choice, batch sizes recipe-dependent, individual machine upgrades, exclusive mutations, purely cosmetic decoration, and rotating furniture.

**Balancing fields deliberately not locked:** exact ingredients and output catalog beyond examples; cost and quantity per bill; starting cash; item/material inventory and plot caps; all time intervals; batch yield exceptions; purchase and machine costs; worker hire costs and behavior timings; furniture rotation interval/stock; mutation probabilities, scale and multipliers; base sale prices; discovery reward amounts; NPC cadence; camera, visual lighting, export budgets. Prototype values only, tune using test telemetry. Monetization is a future decision; prioritize optional cosmetic designs if asked, never assume inherited paid gameplay advantages. No launch date guarantee.

**Source register and authority**

- User-provided December 20 master plan (20-page PDF): historical design baseline, superseded in conflicting sections by this v2.
- Conversation decisions, December 21: user-approved changes listed above; later explicit user decisions take precedence.
- "Build a Plushie Factory - Permanent Art Direction Addendum.md": research-backed art and production guidance, including source provenance and original-design guardrails.
- Nintendo furniture production profile: https://www.nintendo.co.jp/jobs/keyword/90.html — individual object character, coherent world, design sensibility and grid-based furniture thinking.
- Nintendo CEDEC 2020 art presentation: https://cedec.cesa.or.jp/2020/session/detail/s5e83d23ea16ad.html and 4Gamer report https://www.4gamer.net/games/433/G043370/20200905003/ — symbolic representation, selective detail, object/scale cohesion and player creativity. These are sources for broad principles, not proprietary geometry or exact shader specs.
- Roblox Creator Hub: https://create.roblox.com/docs/scripting/security/client-server-boundary — server validation and client boundary.
- Roblox Creator Hub: https://create.roblox.com/docs/cloud-services/data-stores — persistent server data and test isolation.
- Roblox Creator Hub: https://create.roblox.com/docs/reference/engine/enums/CollisionFidelity — mesh collision approximation.
- Roblox Creator Hub: https://create.roblox.com/docs/characters/pathfinding — navigation and visualization.
- Roblox Creator Hub: https://create.roblox.com/docs/production/monetization/developer-products — proper receipt handling if future monetization is authorized.
- Technical source checks: 2026-12-21. Verify official current platform behavior before implementing version-sensitive code; project architecture, economics and validation procedures are recommendations, not claims sourced from Nintendo.

**Claude ingestion and development directive**

Read this v2 as the single authoritative game-design baseline. Preserve the older plan as superseded history; do not merge contradictory mechanics as additional features. Ingest the confirmed decisions, recommended implementation rules, tunable parameters, deferred features and evidence-backed art/engine sources as distinct graph record types. Link to the existing Roblox/Blender/MCP, production, texturing, rigging, UI, economy, persistence, navigation, building and collision nodes. Update affected cross-references and retrieval prompts so old stuffing station, grade system, pattern purchase, cotton field, decoration boosts, rebirths and obsolete worker ordering cannot be retrieved as current requirements. Preserve approved original art and valid prior technical knowledge. Adopt the permanent Animal Crossing-inspired principles without reproducing assets. Break the work into the phase gates and acceptance tests above. Inspect current project files and available MCP capabilities before coding or modeling. Report implementation plan, graph update summary, unverified assumptions and actual tests. Do not mass-produce assets or add unapproved features until the production, furnishing and save loops are validated. If a new explicit decision conflicts with this plan, ask or record the decision and update all affected sections rather than silently creating another parallel spec.
