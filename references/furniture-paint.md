# Furniture paint: how every piece takes its colours

**Status: ordered by the user on 2026-12-24 as the permanent customization standard for all furniture,
and approved the same day together with the checkout and the display shelf. The user approved without
waiting for the rest of the playtest, so the toolbar and palette have not been seen running in Studio
yet (list at the end).** It holds for the workbench, the sewing machine, the checkout, the display
shelf, the furniture library and every later piece. [STYLE.md](STYLE.md) and the six asset rules stay
above this file. Graph: `bakery.furniture_paint`, `art.retail.models`. Pictures:
[eight colour pairs](retail-colors.jpg), [the pair](retail-pair.jpg), [shape only](retail-grey.jpg),
[close-ups](retail-closeups.jpg).

## What the user asked for

- In Build Mode, selecting a piece shows a compact toolbar: Move, Rotate, Paint, Store.
- Paint opens a small, attractive palette and keeps the piece clearly visible; approved interface art, Fredoka.
- Separate material groups for wood finishes and for painted or upholstered accents, where appropriate.
- Cosy colours: cream, sage, mint, dusty pink, butter yellow, lavender, sky blue, terracotta, neutral wood finishes.
- Colours are previewed on the piece itself; the player confirms or cancels.
- Textures, patterns, shading and material details stay.
- Saved for good, as stable colour ids and never as arbitrary colours. Basic recolouring is free.
- Visitors see the same colours. Phone and desktop.

## Making a model that can be painted

1. **At most two groups.** `primary` is the structure (wood, wicker), `accent` the painted panels and
   the cloth. A piece with one material has one group; never add ornament only to have a second.
2. **One mesh for each colour channel,** named `<Piece>_<Channel>` (`Checkout_Timber`,
   `Checkout_Accent`). Timber and Accent take the player's colours. Every other channel (trim, metal,
   coin, glass, honey-coloured knobs) keeps its own and is never painted by the game.
3. **Neutral sheets.** Grain, weave, checks, soft shading and wear lie in the shared furniture sheet in
   light neutral tones, the colour comes from the tint (SurfaceAppearance TintMask). No player colour is
   ever baked into a picture. A new piece needs no new sheet.
4. **Patterns belong to the group.** Gingham is the accent colour on cream, so it follows by itself.
5. **It must read in the darkest and in the lightest colour.** Before showing a model, render it in at
   least these pairs: honey and sage, whitewash and dusty pink, walnut and butter, cherry and cream.
   Seams, boards and scallops must still be seen (`scripts/retail.py -- --what pair --colors`).
6. **Colour never touches** geometry, size, collision, footprint or prices.

## Data

- `Config/Paints` is the only list of colours: id, name, hex and kind (`wood` or `paint`).
  **Never rename, reuse or remove an id.** To tune a colour, change its hex: every shop follows.
- `Config/Furniture` and `Config/Equipment` say for each piece which groups it has, what kind each
  takes, what the palette calls it (Wood, Paint, Cushion) and which colours it comes in.
- The save holds `primary` and `accent` as ids, for furniture and for stations. An old `RRGGBB` value
  becomes the nearest colour of its kind once, when the save is brought up to version 4
  (`Paint.from`); an unknown id is drawn in honey and never breaks the piece.
- `Rules/Paint` is pure and tested: groups, defaults, what is allowed, conversion.

| Wood finishes | Paint and cloth |
|---|---|
| Whitewash, Birch, Honey, Oak, Cherry, Chestnut, Walnut, Driftwood | Cream, Sage, Mint, Dusty pink, Strawberry pink, Butter yellow, Lavender, Sky blue, Peach, Terracotta, Berry, Teal, Periwinkle, Cocoa |

`strawberryPink` #EB8F9D and `peach` #F3B48F came on 2026-12-25 with the worker's stool (PROPOSED hexes). On
checked cloth cream has too little contrast with the cream ground: the stool weaves it deeper, #E6C99A
(`Config/Stool.weave`), while the palette and the save still say Cream.

## In the game

- **One painter.** Each part that takes colour carries the attribute `Paint` with its group.
  `Shared/Paintwork` colours those parts and nothing else, for the server's shop and for the preview.
  Goods, plushies and money lying on a piece have no such attribute, so they are never tinted.
- **The server decides.** `PaintFurniture(id, primary, accent?)` checks owner, piece, groups and kind,
  saves the ids and colours the real piece, so every visitor sees it. No price, no currency.
- **Preview is the player's own.** Choosing a colour tints the piece on that screen only. Done sends it
  once, Cancel or leaving Build Mode puts the saved colours back.
- **Palette.** Small sheet with a tab for each group, rounded 44-pixel swatches with a tick on the
  current one, the colour's name, Cancel and Done; the sheet moves aside when the piece stands
  behind it.
- **Stations** can be moved, turned and painted like furniture but not stored, because the shop needs
  one of each; the button says so. Customers, queue, cashier and money follow the station.

## Adding a piece, step by step

1. Model it with its channels, check it in the four colour pairs, show grey beside textured.
2. Name its groups in `Config/Furniture` (generated by `tools/furniture_config.py`) or `Config/Equipment`.
3. Set the attribute `Paint` on its parts where it is built (`FurnitureModel`, `MachineBuilder`).
4. Run the offline tests: they fail for a piece without groups, with an unknown id or with a colour of
   the wrong kind as its default.

## Not seen yet

Built, pushed and covered by the offline tests, but not yet seen in a running game: the toolbar and the
palette, preview, Cancel and Done, moving and turning a station with customers in the shop, colours on a
second player's screen, and the phone layout. Rejoining needs data store access in Studio.
