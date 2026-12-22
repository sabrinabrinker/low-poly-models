# Buildings and street: standards for Build a Plushie Factory

**Status: the toy shop is approved, as a model and as it stands in Studio (user, 2026-12-22): identity, shingles, cotton-reel
chimney, storefront windows, striped awnings, warm materials, proportions. Revisions asked for in
the same message are built and marked "revised" below.** The shop stands in the place with
the real meshes since the same day (`toy-shop-studio.jpg`, `toy-shop-studio-compare.jpg`). It is
locked: targeted fixes only. It is the reference for every further building; each of those is
approved on its own, and which one comes next is the user's choice. The permanent art direction in
[STYLE.md](STYLE.md) stays above this file: principles only, original designs, no building,
sign or pattern of another game rebuilt. Benchmark: the approved furniture and plushies, seen
in the same picture. The numbers are ours, taken from the toy shop; the user's two reference
pictures (2026-12-22) set the ambition, not the measurements. Studs; an avatar is 5 to 6.

![The toy shop](toy-shop-front.jpg)

## What every building must have

1. **A name at a glance.** A pitched roof, a clear entrance and one display window, plus two or
   three landmarks from the shop's own trade. The toy shop has a button window, a cotton-reel
   chimney and a scalloped barge board like a pinked cloth edge. No roofless box, no wall of
   bare Parts, no flat facade.
2. **Structure you can follow.** Stone foot, corner posts, head beam, eaves. Whatever sticks
   out rests on a post or bracket.
3. **Finished sides and back.** Quieter than the front, never empty.

| Part | Standard |
| --- | --- |
| Proportions | One storey. Walls 11 high, roof as tall as the walls again. Entrance gable just under half the front. The two sides of the door differ: one deep, one flat |
| Roof | Slope about 36 degrees, gable steeper. Eaves 1.7 out in front, 1.5 at the ends. Real overlapping shingles about 2 wide, round ends, light lower edge, one quiet tone each; half-round ridge caps; board under every edge |
| Windows | Sill 2.7 to 3.5, top at 8 to 8.5. Casing 0.4, bars 0.17, a cross bar with small panes above. Clear glass, so the plushies behind are what you see. One window is a deep bay with a deck for display |
| Doorway | 11 wide, at least 9 high, no step, always open: folded doors against the posts |
| Trim and timber | Corner posts 1.05, door posts 1.0, beams 0.8; narrow bevel, grain along the timber as on the furniture. Painted trim is opaque with a light edge, no grain |
| Walls | Weatherboards 0.95 high that really overlap, or plaster. Pale and warm. Stone foot 1.4 |
| Awnings | Cloth stripes as geometry, about 1 wide, a little sag, round tongues, closed cheeks. One cloth per building |
| Signs (revised) | The board is the mirror of itself, sits between door beam and round window, and hangs on two battens that stand on the beam. No lettering in the model: the game writes the name, filtered, centred on an invisible face. A pavement sign has two equal upright faces and is furniture, not building |
| Curtains (revised) | Two gathered panels tied back and a scalloped valance on a wooden rod, seen from both sides, clear of the display deck |
| Inside | One open room, 34 by 28 clear, nothing on the floor. Panelling to 3, plain plaster above, broad boards with fine joints. Quieter than anything placed in it |
| Roof from inside | Everything above the walls is its own group, hidden only for a player who is inside, so the camera has room |
| Planting | Only beside the shop, in the 6 studs between it and the edge of the plot (revised: the ground in front belongs to the patio). Kerbed beds, round bushes of big folded leaves, a few flowers in the shop's colours, tufts only beside objects. Never in front of the door |
| Paths | Rounded slabs about 2 wide, flush with the shop floor, thin pale joints, low kerb. Contrast below the plushies |
| Light | Broad warm daylight, soft shadows. Lanterns glow warm and stay outside the doorway. Shade painted only under eaves, courses and joints |
| Composition | Door in the middle, one tall thing at each side (lamp, tree), low things between, open paving in front of the door. Neighbours share shapes and differ in colour |

## Colour and floors (revised)

An owner colours eight regions, each one channel of its own: Roof, Wall (outside), Inner
(inside), Panel, Timber, Accent (doors and sign), Curtain, Awning. Trim, stone, metal, plants and
the cotton reel stay as painted. The sheet carries only light and material detail in its alpha, so
any colour keeps the grain. Furniture keeps its two channels: this is another system.

Floors are separate groups, one tint each: Planks, Parquet, Checker, Carpet for the room; Pavers,
Deck, Brick, Checker for the patio, made for one column of 6 x 12 that joins the next.

## Fit with the game

- Floor 36 x 30 with its top at 0, walls 0.8 thick inside that line, doorway 11: the same as the
  greybox, so stations, placement and customers' points stay where they are.
- Eaves reach 3.8 in front and 1.7 at the sides, the window bay 1.9. Shops stand 48 apart, so
  12 lie between neighbours, half of it garden of each.
- In front: patio strip 12 deep and as wide as the shop, empty except for bought columns or flat
  lawn; then the public sidewalk, 6 deep. Room, patio and sidewalk share one flat ground at 0.
- Groups: four walls, roof, sign. The game hides, for one player only, the roof and whichever
  wall stands between them and their camera.
- Collision is a few boxes (`collision()` in the building's file), never the meshes.
- One mesh per colour and group, all on the furniture's sheet: no new texture.
- Ceiling: 20,000 triangles a mesh (Roblox's limit), 29,000 a building until a phone says otherwise.

## Review before a building counts as finished

1. `scripts/building.py -- <name> --check` prints no faults: paint, doorway, room, routes.
2. Pictures: front, corner, close with plushies in the window, street at eye height, inside
   without the roof, back; once in grey.
3. The user approves the look. Passing gameplay tests is not that approval.
4. In Studio: scale, light, camera inside, customers, placement along the walls, phone frame time.
