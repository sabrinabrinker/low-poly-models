# Furniture collections: how every one of them is built

**Status: written 2026-12-25 with the Picnic collection. The user approved the look of Picnic on 2026-12-25;
numbers marked PROPOSED are ours.** Order: `docs/orders/2026-12-25-furniture-and-atmosphere.md` in the game.
[STYLE.md](STYLE.md) and [furniture-paint.md](furniture-paint.md) stay above this page.
Pictures: [Picnic](collection-picnic.jpg), [shape only](collection-picnic-grey.jpg), [together at true size](collection-picnic-scene.jpg).

## Scale (studs; a guest is about 5 tall)

| What | Size |
|---|---|
| Seat top | 1.7; floor cushion 0.4 |
| Table top / side table / counter for goods | 2.7 / 2.3 / 1.6 |
| Place for one guest | 2.2 wide; one seat for each `seats` entry |
| Place for one plushie for sale | 2.46 wide, 2.58 high, 2.4 deep, all of it free (`Config/Retail.room`) |
| Footprint | whole or half studs; the model stays inside it, only the back touches the wall side |
| Wood | tops 0.22 to 0.30 thick, legs 0.3 to 0.5, sides 0.20, nothing under 0.12 |
| Gingham check | 0.2 on cushions, 0.24 to 0.36 on cloths and curtains, never larger |
| Small decorations | 0.8 to 1.5 wide, 0.7 to 1.9 high; footprint 1 or 1.5 |

Front is -Y in Blender, back at the wall side +Y, floor z = 0. A wall piece has its back at half its depth,
a ceiling piece hangs from its highest point.

## Shared shapes: use these before drawing your own

`lowpoly/furnish.py`: `board`, `beam` (bent timber), `turned` (legs, knobs), `cutout` (sawn sides, crowns, hearts), `cushion`, `stuffed`.
`lowpoly/cozy.py` adds:

| Helper | For |
|---|---|
| `slab(outline, h, at)`, `round_top` | tops with soft corners; a round top of planks |
| `coat`, `tone`, `spin` | painted wood; plain cloth or glaze; ceramic from the lathe |
| `woven`, `lining`, `even` | wicker in one skin with fat coils, gingham turned over the rim. Run every ring that isn't round through `even`, or the strands get different widths |
| `cord(rope=True)` | rope, handles, piping, stems, wire |
| `scallops`, `frill`, `bow` | cut trim (`k` 5 or 6: with 4 the tongues look chipped), gathered cloth, tied ribbon |
| `pad` | stuffed cushion with piping and button, seen from both sides |
| `lay(coord, tile, size)` | gingham or ticking over any size of cloth; faces stay under six checks |
| `leaf`, `blossom`, `greens` | plants. `greens(e=5, back=y)` fills a trough's corners and stops at the wall |
| `book` | upright, leaning or lying |
| `on("Leaf")` | what is made inside belongs to a fixed channel |

Cloth is one gathered skin, never spheres. Every skin is closed: back and underside exist.

## Colour and pattern

- `Primary` is the structure, `Accent` cloth, panels, glaze or flowers. A piece without wood takes paint for both (`"kinds": ["paint", "paint"]`).
- Fixed channels keep their colour: `Trim` cream, `Leaf`, `Rose`, `Honey`, `Metal`, `Lamp`, `Ink`, `Fur`. At most three on one piece, five meshes in all; each mesh is one more draw call.
- What makes the theme recognisable (a strawberry's red, its leaves, a bear's face) is a fixed channel, or a pattern on cream. It must survive any paint.
- Cream paint hides gingham and ticking, because their ground is cream. Known limit of the shared sheet; don't choose cream as a start colour for a patterned piece.
- No new texture for a collection as long as gingham, ticking, wicker, beadboard, grain and plain cloth do. A new pattern goes into the `spare` region of the sheet and has to be agreed on first.

| Collection | Start colours | Patterns, marks |
|---|---|---|
| Picnic | honey wood, sage, dusty pink; cream, a little butter | gingham, ticking, wicker, scallops, small hearts |
| Strawberry Shortcake (PROPOSED) | whitewash, dusty pink, berry; leaf fixed | seeds and blossoms as shapes, scallops, bows |
| Banana Pudding (PROPOSED) | birch, butter, cream | curves, broad stripes, no gingham |
| Cloud & Cotton (PROPOSED) | whitewash, sky, lavender, pale pink | full, tufted cloth, soft lobes in one skin |

`lowpoly/sweets.py` goes on from `cozy.py` for the later collections: `cake` and `icing` (layers in one skin, cream
that runs over an edge), `dollop`, `piping`, `strawberry`, `ribbon`, `banana` (five ridges with n=15), `puff` (a cloud
of lobes in one skin), `roll` (tufted border); fixed channels `Berry`, `Glass`, `Cocoa`. Pictures:
[Shortcake](collection-shortcake.jpg), [its room](collection-shortcake-scene.jpg), prototypes of
[Banana Pudding](collection-banana.jpg) and [Cloud & Cotton](collection-cloud.jpg). A place for sale is measured
with rays, not by eye: slim pillars and round corners reach into it easily.

## Statement and quiet pieces

About one in four shows the theme with its whole shape (a strawberry chair); half carry one mark (scallops, a
bow, a pattern); the rest only share wood and colours. Never more than two marks on one quiet piece. Each
collection has its own silhouettes: Picnic has arched crowns, waved sides, turned legs; the next one must
not be Picnic with another cloth. Pieces of all collections mix, so sizes and seat heights never change.

## Triangles

Ceilings in `cozy.BUDGET`: seating 3000, tables 2200, display 3200, storage 2600, lighting 2000, plants 3000,
cloth 2800, small decorations 1500. Typical is 1500 to 2700, small ones 500 to 1500. Save first on what
nobody sees (cores, undersides), then on segments of thin cords; never on the outline of a large round shape.

## Data, names, zones

- Recipe `recipes/furn_<piece>.py`, export `Furn<Piece>_1.glb` and `.json`; meshes are named after their channel.
- Game: `tools/furniture/<Collection>.json`; ids are for ever. A piece with the id of a stand-in takes its place.
- `k.done(footprint, collision, wall, surfaces)`: two to five boxes. Arms and backs reach the floor (anything up to 1.9 high is a stair).
- **Surfaces** are zones for small decorations: only level, really free wood or cloth, 0.1 inside the edge, with the free height, or None when open above. Not on books, under a teapot or on wicker lids. Seats carry the name `Seat`.
- **Places for sale** are `slots`, not surfaces: from the pivot, on top of the mat, two at least 2.46 apart. Mark them in the model with a mat and an attachment `Slot<n>`. No surface where a slot is.
- Attachments: `SeatAnchor`, `Slot`, `Light` (inside the glass), `WallBack`, `CeilingHook`.

## Floors, curtains and walls

These belong to the building and are not placed like furniture. Picnic's **checkered floor**: tiles of 2 x 2
studs laid square to the walls, cream `#FCF5E6` and sage `#B9D2B4` (the paler sage keeps furniture in front),
matte, a joint line of 0.05 a little darker than the cream, tone varying by 3 % from tile to tile; the second
colour is the paintable one. The **curtain** (`furn_curtains`) fits a window up to 4 wide.

## Check list, before anybody else sees it

1. `scripts/furniture.py --what views,grey --only ...`: no problems reported, nothing floating, nothing inside out.
2. Grey picture: can the piece be named by its shape alone? Anything that is still a box, a ball or a tube?
3. Every side: back finished, underside closed, cloth not poking through cloth, leaves not in the wall.
4. `--what colors`: all six pairs, the darkest and the lightest too; seams, boards and scallops still seen.
5. `scripts/collection.py`: beside the others at true size, on its table, with a guest.
6. `--what export`: round trip "same". Data, generator, `tools/check_all.sh`.
7. In Studio, by the coordinator: light of day and night, collision, seats, places for sale.
