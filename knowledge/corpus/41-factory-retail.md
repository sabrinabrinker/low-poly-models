# Checkout, display shelf and furniture paint of Build a Plushie Factory

The user's order of 2026-12-24 for the two starter shop pieces and for one way to paint every piece
of furniture. The full text of the rules is references/furniture-paint.md; in the game's plan it is
section 09B, pictures in docs/retail in the game's folder.

## bakery.furniture_paint | One way to paint every piece of furniture
topic: Plushie Factory art direction
depth: 4
parent: bakery.plushie_factory
scope: cozy_bakery
sources: user:message, starter checkout, shelf and furniture paint, 2026-12-24 ; user:message, "ignore the playtest, i approve", 2026-12-24 ; repo:references/furniture-paint.md ; repo:src/shared/Rules/Paint.luau in the game's folder
based_on: bakery.furniture_brief, disc.furniture-recolor, bakery.asset_quality, bakery.ui_standards, bakery.ui_kit
tags: paint, recolour, recolor, colour, color, palette, swatch, wood finish, accent, upholstery, primary, colour id, stable id, preview, confirm, cancel, build mode, toolbar, move, rotate, store, furniture, customization, standard, save, visitor
leads: Do the darkest wood and the palest paint keep their seams on a phone screen in daylight? ;; Should a player be able to give a whole room one pair of colours in one press? ;; Can the shop's own wall and trim colours use the same list of ids?

USER, permanent: every piece of furniture, present and future, is painted the same way. Selecting it in Build Mode shows Move, Rotate, Paint, Store; Paint opens a small palette while the piece stays in view; colours show on the piece at once, Cancel or Done; wood finishes and painted or upholstered accents are separate groups; textures, patterns and shading stay; saved as stable colour ids, never as free colours; free; visitors see it; phone and desktop.
APPROVED by the user on 2026-12-24, together with checkout and shelf.
How: at most two groups, one mesh for each colour channel on neutral sheets, tinted. 8 wood finishes, 12 paints, one list in Config/Paints. Never rename, reuse or remove an id; tune its hex instead. The parts that take colour carry an attribute, and one painter colours only those, for the server's shop and the owner's preview alike, so goods lying on a piece are never tinted.
Old saves held RRGGBB values: each becomes the nearest colour of its own kind once.
OPEN: approved before the playtest was finished. Toolbar, palette, preview, moving a station with customers inside, a visitor's view and the phone layout have not been seen running.

## bakery.shop_furniture | Starter checkout and starter display shelf
topic: Plushie Factory game design
depth: 6
parent: bakery.factory_customers
scope: cozy_bakery
sources: user:message, starter checkout, shelf and furniture paint, 2026-12-24 ; user:message, "ignore the playtest, i approve", 2026-12-24 ; experiment: one playtest, one client, desktop Studio, 2026-12-24
based_on: bakery.factory_customers, bakery.register_cash, bakery.held_plushies, bakery.world_prompts, bakery.furniture_paint
tags: checkout, register, cash register, counter, drawer, till, tray, coins, notes, display, shelf, retail stand, four slots, huge, stock from hand, cashier, customer, queue
answers: Should shelf slots be sized from the largest plush in the set, or each plush be scaled to fit a fixed slot? ;; PL7: Which stud sizes let every decorative plush, horns and ears included, fit its shelf slot?
leads: Which upgrade makes the shelf larger, more places on one piece or a second shelf? ;; What shows from the customer's side that a cashier works here?

USER: a compact rounded retro register on a matching wooden counter with chunky keys, small display, animated drawer and a tray for real cash and coin models; only the exact amount not collected yet above the money, beside the own prompt; no register menu; proper places for customer and cashier. A two-tier wooden shelf with four places for real plushies with variants and mutations, Huge ones without touching anything; stocked straight from the hand; a bought plushie leaves the shelf.
APPROVED by the user on 2026-12-24.
Values: counter 6.4 by 2.6 studs, shelf 5.6 by 3; a place holds 2.46 by 2.58 by 2.4, so all thirteen approved toys fit at Huge size (1.5) without shrinking. Places are sized from the largest toy; the game shrinks only a later design that would be larger than its place. The stand had six places before; plushies on places five and six of an old save go back to the owner.
A sale: toy on the cushion, key at 0.1 s, drawer out 0.8 studs by 0.4 s, money leaves the customer at 0.42 s, drawer shut at 1.5 s, "Thank you!", toy back in the arms.
Seen in play: six plushies stocked by hand, two of them Huge, four sales, $86 shown and collected once, no script errors.
OPEN: twice in the first minute a customer was held up and set down at its goal; the lines they walk are free on all eight plots, so the cause is unknown.

## art.retail.models | Checkout, register, money and shelf (architecture/retail.py)
kind: artifact
topic: Toolkit
depth: 8
parent: art.machinery.models
scope: cozy_bakery
sources: repo:architecture/retail.py ; repo:scripts/retail.py
path: architecture/retail.py ; scripts/retail.py ; references/furniture-paint.md ; references/retail-pair.jpg ; references/retail-colors.jpg ; references/retail-grey.jpg ; references/retail-closeups.jpg
based_on: art.machinery.models, bakery.shop_furniture, bakery.furniture_paint, bakery.asset_quality, disc.shape-vs-paint
tags: checkout, cash register, counter, shelf, coin, banknote, drawer, key, timber, accent, blender, headless, export, sidecar, spots
leads: Can the workers' station and the furniture market's counter be built from the same joinery functions?

Seven pieces in one file: Checkout (9,470 triangles), Drawer (1,418), Key (156), CashCoin (186), CashNote (66), CashStack (162), Shelf (4,552); 26 meshes, one for each colour channel, on the shared furniture sheet, no new picture. SPOT holds every place the game needs, ROOM what a shelf place holds; the export writes both into the sidecar, and the game's tools/retail_config.py makes Config/Retail from it, so no place is typed twice.
Run through scripts/blender_queue.sh: --what checkout,shelf,pair,money --state empty|sale|full|huge --view ... --grey, --colors (eight pairs of colours), --check (floating pieces, budgets, footprints, the largest toys at Huge size, free way of drawer and key), --export.
Uploaded on 2026-12-24 under the user's standing permission after the check in bakery.upload_check: asset 88967778135703, approved by moderation; places in Studio agree with the sidecar with a difference of 0.

## disc.studio-line-patches | Sending only changed lines to Studio, guarded by hashes
topic: Toolkit
depth: 3
parent: art.push
scope: general
sources: experiment: 44 scripts patched in Studio 0.751 through execute_luau, every hash right, 2026-12-24
based_on: art.push
tags: push, patch, line patch, hash, FNV, drift, execute_luau, payload, ModuleScript, Archivable, require, clone, Edit
leads: Should push.py write line patches by itself when a file is mostly unchanged?

push.py sends whole files; with other sessions' files among them the payload was 332 KB, too much for one call. A temporary module in ServerStorage took {line, lines to delete, new text} with the script's hash before and after, and wrote nothing when either was wrong. Small calls carried all 44 scripts, and scripts of other sessions stayed as they were.
The helper must have Archivable on: with it off, Clone returns nil and require fails with "invalid argument(s)". Take it out afterwards.
Where Studio held a version no commit has, hashes of its single lines showed which lines differ.
