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
