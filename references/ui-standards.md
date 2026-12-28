# Interface standards for Build a Plushie Factory

The user's permanent direction, 2026-12-22. The main HUD built from it was approved the same day.
The user then asked for the layout below, with a toolbar; it is the reference for later screens, changed only by targeted fixes. It goes before the general UI rules in STYLE.md for
this game. Graph: `bakery.ui_standards`, `bakery.ui_typography`. Code: `src/client/UI/Kit.luau`,
`src/shared/Config/UiArt.luau` in the game's folder. Pictures: [desktop](hud-desktop.jpg),
[phone](hud-phone.jpg).

## Colours (`Kit.Brand`)

| Name | Hex | Used for |
|---|---|---|
| Vanilla cream | #FFF4DF | surfaces |
| Cocoa brown | #634A3B | text, outlines |
| Sage green | #91B79B | not used in the HUD yet |
| Strawberry pink | #E8A5AE | the trail to the market |
| Honey gold | #EABF72 | the Bag's number |

Text on any of the four light colours is cocoa, never white: white on them is too faint.

## Shape and feel (user)

- Rounded silhouettes, chunky illustrated icons, subtle material texture, soft shading, readable text.
- No excess ornament, harsh colours, needless labels or strong gloss.
- Hover and press feedback stays subtle: 1.05 and 0.94 of the size, a little darker when pressed.

## Artwork (user)

- The user makes the pictures; the game uses them as they are, never a generic button instead.
- One picture per button, transparent, with its own proportions kept.
- **No text or numbers in a picture.** The game draws them live, so they can change and be translated.
- Originals: `games/cozy_bakery/ui/source/`. `scripts/ui_art.py` cuts them, removes lettering, and
  writes the game's pictures next to them. Each has one entry in `UiArt.luau`.
- Uploaded on 2026-12-22: cash, Shop, the blank button, the Book, Build and Bag icons and the item box; ids in `game.json` under `roblox.ui`.
- Until a picture is uploaded its control is a plain cream pill of the same size.
- Book and Build are the blank button with the user's icon on it, set like Shop's. Bag is the item box with its icon.
- The item box was see-through and blotchy; `ui_art.py` evens its inside to at least 78 % solid.
- Item pictures in the toolbar are small 3D stand-ins (`UI/ItemPicture`): real item artwork is still needed.

## Fredoka (user)

- Fredoka is the only typeface: HUD, menus, recipe book, bag, notifications, prompts, shop signs.
- Hierarchy comes from weight. Studio 0.751 has only the family "Fredoka One" with one cut, which
  the engine thickens from SemiBold up. So there are **two real weights**: `Kit.BODY` (Regular) and
  `Kit.TITLE` (Bold). Light and Medium look the same as Regular.
- Size and cocoa tone carry the rest of the hierarchy.
- Roblox's own prompt bubble has its own font. Prompts in Fredoka need custom bubbles: not built yet.

## HUD layout

| | Mouse or gamepad | Touch |
|---|---|---|
| Cash (number left-aligned) | bottom left corner | top left: the thumbstick owns the bottom left |
| Shop, Book, Build | middle of the left edge | the same; on phones right under the cash |
| Toolbar: five item boxes, then Bag | bottom centre; beside the cash on a very narrow window | bottom centre, between thumbstick and jump button |
| Next-step hint | top centre | between cash and buttons |

- Nothing covers the thumbstick, the jump button or Roblox's top bar.
- Design size 812 x 375, scaled 0.9 to 1.5. The smallest button is 39 pixels high, on 339 pixel high phones.
- The toolbar shows what the player carries, one box a kind: materials, kits, plushies. It replaces Roblox's backpack bar.
  Pressing a box says what it is. Holding or using an item from it is not built; from the sixth kind on, only Bag counts it.
- Messages appear above the toolbar.
- The buttons and the toolbar hide while a station panel or the build sheet is open; the cash stays readable.
- Text sizes are fixed and shrink only when they don't fit (`Kit.fitText`).

## What belongs on the HUD (user)

- Cash, Shop, Book, Build, and the toolbar with Bag. Nothing else.
- Workbench, sewing machine and checkout stay at their objects in the world.
- The market is a place. Shop shows the way there and opens the store only within reach of it.
- Each further screen waits for the user's approval of the one before.

# The interface kit: every menu after the HUD

The user's permanent UI standard, 2026-12-24: the plain buttons of the supplied sheets, blank, with live Fredoka on
top. The HUD above keeps its own approved artwork. Graph: `bakery.ui_kit`. Code: `UI/Skin` puts pictures on,
`UI/Kit` builds everything out of them; no menu draws its own buttons. Screens: `docs/ui/` in the game's folder.
Look approved and all 23 pictures uploaded on 2026-12-24; ids in `game.json` under `roblox.ui` as `kit-<name>`.

## The pictures (`games/cozy_bakery/ui/kit/`, cut by `scripts/ui_art.py --only kit`)

| For | Picture | Stretches |
|---|---|---|
| The main action: Prepare, Start Sewing, Stitch!, Buy | `button-green`, `button-green-pressed` | nine-slice |
| Every other action, tabs, minus and plus | `button-cream`, `button-cream-pressed` | nine-slice |
| Taking back, cancelling | `button-rose` | nine-slice |
| Any button that cannot be pressed now | `button-off` | nine-slice |
| Closing (top right), going back (top left) | `button-close`, `button-back` | never |
| A menu's surface and the machine bar | `tile` | nine-slice |
| A list entry; a tile at rest | `tile-quiet` | nine-slice |
| The chosen tile; one that cannot be chosen | `tile-chosen` with `badge-check`; `tile-off` | nine-slice; badge never |
| Titles, bubbles, messages | `pill-cream` | round ends, scaled to its height |
| A number that matters now ("2 / 2 ingredients"); a message that something did not work | `pill-honey` | the same |
| A small fact ("Batch: 4"); the next-step hint | `pill-quiet`; `pill-wide` | the same |
| Stitch check | `meter`, `meter-good`, `meter-perfect`, `meter-needle`, `dot`, `dot-done` | the two zones only |

## States

| State | Button | Tile | Movement |
|---|---|---|---|
| Normal | its picture | `tile-quiet` | none |
| Pointer over it | the same | `tile` | grows to 1.03 in 0.1 s |
| Pressed | pressed picture; one without a pressed picture is tinted darker; words 2 pixels lower | tinted darker | sinks to 0.95 in 0.1 s |
| Selected | green | `tile-chosen` and tick | short pop from 1.06 |
| Disabled | `button-off`, words 25 % fainter | `tile-off` | none, press ignored |

- The pressed area never changes its size, only the face on it. All movement stops with Roblox's reduced motion setting.
- A state is never told by colour alone: tick, words or a message come with it.

## Words

- Titles, buttons, names, numbers: `Kit.TITLE`; explanations: `Kit.BODY`. SemiBold and Bold look the same in Studio (see Fredoka above).
- Dark cocoa on cream, honey and light green; white with a 1.2 pixel dark edge on green and rose buttons.
- Sizes on the design screen: menu title 22, button 18, list name 17, tile name 12.5 bold, explanation 14.
- A button says a verb and, when money is spent, the price: "Buy $16". No picture ever holds a word.

## Size and place

- Design screen 812 x 375, scaled 0.65 to 1.5; landscape only. Everything pressable is at least 44 x 44 there and inside the safe area.
- All rims are equally thick: `Skin` draws a picture pixel as 0.27 points, whatever the control's size.
- At a machine: bar along the bottom, title at the top, close top right; the middle stays free for the machine. A list opens beside the machine, not over it, and hides the bubble.
- Away from a machine: one card in the middle, 440 wide, title top left, close top right, rows of 56 with the actions at their right end.

## The menus to come (not built; each waits for approval of the one before)

| Menu | Made of |
|---|---|
| Recipe book | card; tabs as cream buttons (green when open); plushies as tiles, an undiscovered one as a dark shape with a hint; "3 / 7" on honey |
| Furniture shop | the Build sheet as it is now, with tiles and item pictures instead of word buttons once pictures exist; price on the green button |
| Inventory (Bag) | card with tabs by kind; tiles with the count at the top right, the chosen one's facts and actions in a strip like the machine bar's |
| Worker management | card with one row a worker: picture, name, task as a quiet pill; one cream button for the task, green to hire, rose to dismiss |
| Machine upgrades | the machine bar: level now and next as quiet pills, what changes in words, green "Upgrade $…", disabled with the reason when it is too dear |

## Looking before an upload

`scripts/ui_preview.py` packs a smaller stand-in, `tools/ui_preview.luau` in the game's folder shows the screens with it in Edit.
A picture without an id shows in a playtest as a plain rounded box in its colour. After an upload write its id to
`game.json` under `roblox.ui` as `kit-<name>`, then run `tools/ui_skin_config.py`. Before any upload: graph note `bakery.upload_check`.
