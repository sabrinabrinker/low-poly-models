# House style: references and the rules taken from them

The user picked these packs as the look to aim for. They are references only:
nothing here is downloaded, copied or traced. Each section says what the pack
does well and the rule this toolkit takes from it. Read this before writing a
new recipe, a UI screen or an effect.

![Current recipes in the house style](house-style-preview.png)

*The repository's own recipes (round tree twice, pine, sword, crate, barrel,
rock, round tree with outline) with the gradient palette on, rendered in
Blender. Not from any reference pack.*

## Models

| Reference | What it shows |
|---|---|
| [Creative Trio, Stylized Low Poly Trees Pack 01](https://creativetrio.art/2021/04/08/stylized-low-poly-trees-pack-01/) | Trees as a few big soft shapes: blob, cone, mushroom and palm canopies on short tapered trunks. Bright, varied hues (greens, oranges, purples, blues) with a gradient that lightens toward the top. |
| [NewLua Studios, Free Stylized Food](https://newlua-studios.itch.io/free-stylized-food) | 20 foods on plates and bowls, low poly with a gradient palette. Every dish sits on the same white plate shape, so a whole set reads as one family. |
| [BloxBits, Arsenal cartoon weapons](https://bloxbits.itch.io/cartoon-weapon-pack) | 100 weapons and storage props, all coloured by one small palette texture. Skins (Gold, Neon, Camo...) are other palette textures, so a reskin is a texture swap. Held weapons have their grip at the origin; lids and doors pivot on their hinges; every mesh under 20k triangles. |
| [BlueBox, Nature Pack](https://blueb0x.itch.io/blueboxs-nature-pack) | Faceted trees, bushes, rocks and terrain in saturated pinks, purples and greens, one 1024 px gradient texture, and every model in 8 colours, which multiplies 130 shapes into 1,048 models. |
| [HARMASHYN, Sky Realms](https://harmashyn.itch.io/sky-realms) | Floating islands: grass tops, rock undersides, flat landings where bridges attach, one shared 2048 px texture. Big terrain pieces run 1,420 to 9,860 triangles. |
| [Left It Running, Fantasy RPG Loot](https://leftitrunning.itch.io/fantasy-rpg-loot) | 159 items built in code by Claude from bevelled blocks: one mesh, one material and one 128 x 64 palette per item, 46 to 1,500 triangles, toy proportions, grip or base origins, and an inventory icon rendered from each model with the same camera and light. Every file was re-imported and checked by script before release. |
| [Pixleygon, Pixley's Box LITE](https://pixley.itch.io/pixleys-box-lite) | Simulator-genre props: oak and pine trees, terrain pieces, gem and coin stacks, a chest, a leaderboard, a fountain, a circular region pad. Chunky, rounded, high-contrast. |
| [BloxBits, Adventure RPG starter kit](https://bloxbits.itch.io/cartoon-rpg-starter-kit) | 282 assets on one small atlas: tools in seven material tiers (wood to diamond), chests closed, open and full, a market, a mine. Each asset comes plain and with a black outline built into the mesh. Pivots on the ground in the middle, signs on their wall bracket, rails that join end to end. Glass and glowing parts are separate parts so they can be Neon or transparent. |

### Rules for props

1. **Big shapes, few of them.** A tree is a trunk and two to four canopy
   blobs, not many leaves. Silhouettes should read from 100 studs away.
   Exaggerate: wide blades, oversized guards, fat trunks (toy proportions).
2. **One palette, gradient on.** Every game uses one palette image. Turn the
   gradient on (`"style": {"gradient": 0.18}` in game.json, 0.15 to 0.3 suits
   these references): each face shades lighter toward the top of its piece,
   which reads as sunlight without baking light. Use the `_light` shade for
   pieces that sit on top (upper canopy blobs) and `_dark` for the lowest.
3. **Bright, saturated hues per game.** The references avoid muddy colours.
   A game's palette.json should pick a few strong hues and their light and
   dark shades; keep neutrals (wood, stone) warm.
4. **Variants are palettes, recipes and seeds, not new meshes.** A recolour is
   a recipe parameter (`color="leaf"` vs `"pink"`) or, for a whole game, a
   second palette with the same colour names in the same order: the swatch
   layout stays put, so a texture swap reskins every prop (the Arsenal
   skins). Material tiers (wood, stone, iron, gold, diamond) are the same
   recipe with a different `metal` colour.
5. **States are separate models from one recipe.** Chests closed, open and
   full; portals lit and off: one recipe with a `state` parameter.
6. **Pivots where the game needs them.** Ground props: bottom centre (the
   default). Held items: `p.pivot(...)` at the grip. Wall items: at the
   bracket. Doors and lids are separate parts pivoted on their hinge.
   place_prop.luau applies the pivot from the sidecar.
7. **Outlines are optional and cost double.** `"outline": 0.08` in a game's
   style adds the black cartoon outline as an inverted hull in the mesh
   (no Highlight instances, no scripts). It doubles the triangle count, so
   only use it when the game's whole look has outlines.
8. **Glass, glow and water are their own parts.** So Studio can make them
   Neon or transparent; the rest stays one SmoothPlastic mesh.
9. **Budgets.** Small props stay in the 46 to 200 triangle range the loot
   pack hits; trees and furniture a few hundred. Terrain and hero pieces
   (islands, a fountain, a market stall) need a game budget class above
   2,500 (the island references reach 9,860); add it to game.json rather
   than cutting detail that the silhouette needs.
10. **Icons come from the model.** When a game needs inventory icons, render
    them from the prop with one fixed camera, light and framing, so the icon
    matches the world item.

## UI

| Reference | What it shows |
|---|---|
| [RBLX Essentials, notifications](https://rblx-essentials.itch.io/roblox-notification-system-gui) | Toasts (title only, title + subtitle, image + title + subtitle), each with its own timer bar; server banners; chat highlights for rare events; recurring tips. Rounded cards, bold white text with a dark stroke, saturated fills (teal, purple, blue). |
| [MozertGFX, UI effects](https://mozert.itch.io/roblox-ui-effects) | Button polish as drop-in children: moving shine, static shine, sparkles, ringing, glow, bubble gloss. Sizes in Scale, not Offset. |
| [Zxgly, Cartoony UI pack](https://zxgly.itch.io/free-cartoony-roblox-ui-pack) | 13 simulator menus (inventory, store, daily rewards, spin wheel, season pass, rebirth, worlds, gifting) built from Frames, not images; buttons docked left and right of the screen; one config table drives a menu manager; panels pop open as one piece; open, close and hover sounds; gamepad support (B closes); typed strict Luau. |

### Rules for UI

1. **Native objects, not images.** Frames with UICorner, UIStroke and
   UIGradient. Images only for icons. Cheaper, sharper on every screen,
   restylable from code.
2. **The cartoony look:** big corner radius, a thick dark UIStroke on panels
   and on text (TextStrokeTransparency or a UIStroke on the label), a bold
   rounded font (Enum.Font.FredokaOne or Builder Sans Bold), a vertical
   UIGradient on fills (light top, dark bottom, the same idea as the prop
   palette), a darker "lip" frame under buttons so they look pressable.
3. **Scale everything.** Sizes and positions in Scale with a UIAspectRatio
   constraint; test on phone, tablet and console in the Device Emulator.
4. **One manager, one config.** Menus open and close through one module
   (only one menu open at a time, B or Escape closes it, selection jumps to
   the close button on gamepad). Adding a menu is one config entry.
5. **Motion:** panels pop open as one piece (a UIScale tween from 0.8 to 1
   with Back easing, about 0.2 s) and close faster than they open; buttons
   squash on press and grow slightly on hover; repeated clicks never stack
   tweens (cancel the running tween first).
6. **Polish layer:** a shine is a UIGradient whose Offset tweens across the
   button; glow is a blurred image or a second stroke whose transparency
   pulses; sparkles are small rotating images spawned and faded. Each is a
   drop-in child so any button can take it.
7. **Feedback channels by reach:** a toast for one player ("Saved!"), with a
   timer bar; a banner when everyone must act; a chat line for rare events
   others should see. Every one is driven by a game event, not by polling.
8. **Sound on open, close and hover**, quiet and short.

## Effects

| Reference | What it shows |
|---|---|
| [Ruptura Elements, Vortex FX](https://luskas-walker.itch.io/ruptura-elements-vortex-fx) (paid; reference from the page's GIFs only) | Six elemental vortices (wind, fire, lightning, poison, ice, sand) drawn with Beams spiralling up a funnel, bright cores with soft coloured glow, rings at the base and rim, falling snow or blowing grains as particles. One call plays an effect at a position with a scale and duration, grows it in and fades it out, and returns a function that stops it. A lite mode uses fewer beams on phones. Client only: the server fires a remote and each client plays it. |

### Rules for effects

1. **Visual only, on the client.** The server decides what happened and fires
   one remote; each client plays the effect. Effects never deal damage.
2. **One-line API:** `local stop = FX.play(id, position, seconds, scale, lite)`.
   Every effect grows in, holds and fades out, and `stop()` ends it early and
   cleans up every instance it made.
3. **Beams for shape, particles for detail.** Spirals, funnels and arcs are
   Beams between Attachments animated by moving the attachments or the
   texture; snow, sparks and grains are ParticleEmitters with short lives.
   LightEmission 1 and a bright core colour with a softer outer colour give
   the glow look without bloom tricks.
4. **Colour carries the element:** one hue family per element (white-teal
   wind, orange fire, violet-white lightning, green poison, pale blue ice,
   tan sand), always with a near-white core.
5. **Budget for phones.** A lite flag halves beams and particle rates;
   reuse instances from a pool rather than creating them per play.
6. **Rings ground the effect:** a flat ring at the base where it touches the
   floor, so the player sees where it is.

## How this connects to the toolkit

- `lowpoly/palette.py` and `lowpoly/prop.py` implement the gradient, the
  outline and pivots; `recipes/round_tree.py` and `recipes/sword.py` are
  written to these rules.
- The lowpoly-props skill points here before any new recipe; the
  roblox-game-dev skill points here in its polish phase for UI and effects.
- Every reference is a note in `knowledge/corpus/23-references.md`, with
  leads still open on what to test next.
