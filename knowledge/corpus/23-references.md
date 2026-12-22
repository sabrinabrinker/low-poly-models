# Style references chosen by the user (2026-12-21)

Packs the user gave as the look to aim for, read from their store pages
(text and preview images only, nothing downloaded). references/STYLE.md turns
them into rules. Each note ends with leads still to follow.

## ref | Style references for models, UI and effects
topic: Style references
depth: 0
parent: -
sources: user: chosen references, 2026-12-21 ; repo:references/STYLE.md
tags: references, style, stylised, low poly, cartoon, roblox packs
leads: Which visual traits do the user's reference packs share that a recipe or palette can encode?

The user chose eight model packs, three UI packs and one effects pack as the target look for games built with this toolkit. They share: chunky low-poly shapes with toy proportions, one small shared palette or gradient texture per pack, bright saturated colours, recolours and material tiers instead of new meshes, pivots set for how the item is used, and for UI and effects, native Roblox objects driven by small typed modules.

## ref.traits | Traits the model references share
topic: Style references
depth: 1
parent: ref
from_lead: Which visual traits do the user's reference packs share that a recipe or palette can encode?
sources: https://creativetrio.art/2021/04/08/stylized-low-poly-trees-pack-01/ ; https://newlua-studios.itch.io/free-stylized-food ; https://blueb0x.itch.io/blueboxs-nature-pack ; https://bloxbits.itch.io/cartoon-weapon-pack
tags: gradient palette, toy proportions, saturated colour, recolour, silhouette
leads: Does a gradient palette survive Roblox texture compression as cleanly as flat swatches?

Five of the eight packs colour everything from one small texture, and three name a gradient palette (the food pack's "gradient style", BlueBox's 1024 px gradient texture, the tree pack's top-lit canopies). Shapes are few and big: blob, cone and mushroom canopies on short tapered trunks, oversized guards on weapons, plates shared by every dish. Colours are saturated, often non-natural (pink and purple trees). Variety comes from colour: BlueBox turns 130 shapes into 1,048 models with 8 colours each. These are what the toolkit encodes: the game style's gradient, recipe colour parameters, and seeds.

## ref.arsenal | Palette skins, grips and hinges (BloxBits Arsenal)
topic: Style references
depth: 1
parent: ref
sources: https://bloxbits.itch.io/cartoon-weapon-pack
tags: palette skins, texture swap, grip pivot, hinges, weapons, roblox
leads: Does changing a MeshPart's TextureID to another palette reskin a prop in Studio with no other change?

A 100-asset weapon and storage pack coloured by one small palette texture; its seven skins (Blossom, Camo, Desert, Gold, Neon, Rusty, Tactical) are other palette textures, so a reskin is a texture swap. Hand-held weapons point forward with the grip at the origin, ready to weld to a hand; lids and doors are separate and a Studio setup script puts their pivots on the hinges and anchors everything, which says pivots don't arrive from the file. Sized at 4.5 studs per metre, every mesh under the 20,000-triangle limit.

## ref.adventure | Material tiers, states and built-in outlines (BloxBits Adventure)
topic: Style references
depth: 1
parent: ref
sources: https://bloxbits.itch.io/cartoon-rpg-starter-kit
tags: material tiers, states, outline, inverted hull, atlas, pivots
leads: How does an outline built into the mesh compare in cost with a Highlight instance in Roblox?

282 assets on one atlas texture: tools in seven materials (wood, stone, iron, gold, crystal, jade, diamond), chests closed, open and full, portals lit and off. Every asset comes plain and with a black cartoon outline built into the mesh, needing no script or Highlight. Pivots sit on the ground in the middle, shop signs on their wall bracket, rails join end to end. Glass, glowing crystals and the portal swirl are separate parts so they can be made Neon or transparent. About 1.4 million triangles across 282 assets (about 5,000 each on average, outlines included).

## ref.skyrealms | Terrain-sized pieces (HARMASHYN Sky Realms)
topic: Style references
depth: 1
parent: ref
sources: https://harmashyn.itch.io/sky-realms
tags: floating islands, terrain, triangle budget, shared texture, bridges
leads: What triangle budget should large terrain pieces get so they still run on phones?

Ten floating-island models (grass tops, rock undersides, waterfall, crystals, a rope bridge, portal, arch) on one 2,048 px texture, 1,420 to 9,860 triangles each, 45,492 in total. Flat landings are left where bridges attach, so pieces compose. These are well above this toolkit's 2,500-triangle large class, so terrain and hero pieces need their own budget class per game.

## ref.loot | Code-built props with matching icons (Left It Running)
topic: Style references
depth: 1
parent: ref
sources: https://leftitrunning.itch.io/fantasy-rpg-loot
tags: code-built, claude, bevelled blocks, icons, validation, palette
leads: Can inventory icons be rendered from each prop through the Blender MCP with one fixed camera and light?

159 RPG items built entirely in Python by Claude: bevelled blocks placed in Blender, one mesh, one material and one 128 x 64 shared palette per item, 46 to about 1,500 triangles, real-world sizes with toy proportions, held items with their origin at the grip and everything else at the base. Each item's inventory icon is rendered from its own model with the same camera, light and framing, so the world item matches the icon. Before release every file was re-imported and checked by script in a clean Blender and a headless Godot. This is the same approach as this toolkit, shipped: it shows the method produces sellable assets.

## ref.simulator | The simulator-genre kit (Pixley's Box LITE)
topic: Style references
depth: 1
parent: ref
sources: https://pixley.itch.io/pixleys-box-lite
tags: simulator, props, coins, gems, leaderboard, region pad
leads: Which props make up the visual kit of a Roblox simulator game?

A free sample of a Roblox prop pack aimed at simulator games: oak and pine trees, terrain pieces, grass, ferns, mushrooms, rocks, fences, a crate, coin and gem stacks, a leaderboard, a chest, a fountain and a circular region pad. Chunky, rounded and high in contrast, so they read on small phone screens.

## ref.ui | Cartoony Roblox UI (notifications, button effects, menus)
topic: Style references
depth: 1
parent: ref
sources: https://rblx-essentials.itch.io/roblox-notification-system-gui ; https://mozert.itch.io/roblox-ui-effects ; https://zxgly.itch.io/free-cartoony-roblox-ui-pack
tags: ui, toasts, menus, uistroke, uigradient, tween, gamepad
leads: How are moving-shine button effects built from a UIGradient in Roblox? ;; How should a menu manager handle gamepad selection and closing in Roblox? ;; Which API posts a system highlight message into Roblox chat?

Three reference packs. Notifications: toasts in three layouts (title, title with subtitle, image with both), each with its own timer bar, server-wide banners, chat highlights for rare events and recurring tips. Button effects: moving and static shine, sparkles, ringing, glow and bubble gloss as drop-in children, sized in Scale. Menus: 13 simulator menus built from Frames rather than images, buttons docked at the screen sides, one config table driving a strict-typed menu manager, panels that pop open as one piece, open, close and hover sounds, and gamepad support (B closes, selection jumps to the close button).

## ref.fx | Beam-drawn elemental effects (Ruptura Vortex FX)
topic: Style references
depth: 1
parent: ref
sources: https://luskas-walker.itch.io/ruptura-elements-vortex-fx
tags: vfx, beams, particles, client effects, mobile, vortex
leads: How are spiralling Beam effects animated in Roblox, and what do Beams cost on phones?

Six elemental vortices drawn with Beams spiralling up a funnel, with bright near-white cores, coloured glow, rings at the base and rim, and particles for snow or sand. One call plays an effect at a position with a scale and duration, grows it in and fades it out, and returns a function that stops it. A lite mode uses fewer beams for phones. The effects are visual only and run on the client: the server fires a remote and each client plays them.

## art.style | House style guide (references/STYLE.md)
kind: artifact
topic: Our toolkit
depth: 1
parent: art
path: references/STYLE.md ; references/house-style-preview.png ; references/bakery-test-views.png
sources: repo:references/STYLE.md
based_on: ref.traits, ref.arsenal, ref.adventure, ref.skyrealms, ref.loot, ref.simulator, ref.ui, ref.fx, ref.bakery
tags: style guide, references, props, ui, effects, rules
leads: Do props built to the style guide look consistent next to each other in a Studio scene?

For Build a Plushie Factory its permanent art direction comes first, and buildings follow bakery.architecture. The rules this toolkit takes from the references: big chunky shapes, one gradient palette per game, recolours, tiers and states as recipe parameters, pivots for how props are used, optional built-in outlines, glass and glow as separate parts, a bigger budget class for terrain, icons rendered from models; native-Frame UI with one menu manager, scale sizing and pop-open tweens; client-only effects with a one-line play call that returns a stop function. The lowpoly-props skill reads it before new recipes; the roblox-game-dev polish phase reads it for UI and effects. Its cozy bakery section maps the user's bakery guide onto the toolkit (two asset languages, smooth curves, avatar-relative proportions, category budgets, rubric review) and records the bakery set with its renders: after the user's redesign brief, chunky cottage furniture with gingham textiles and richly painted tarts (the first pass is kept as v1 images), then a pastry stylization pass: puffy crimped crusts, broad painted bakes, sculpted fillings and plump fruit (the speckled pass is kept as v2).

## art.recipes.style | Style-guide recipes (round tree, sword)
kind: artifact
topic: Our toolkit
depth: 2
parent: art.recipes
path: recipes/round_tree.py ; recipes/sword.py
sources: repo:recipes/round_tree.py ; repo:recipes/sword.py
based_on: ref.traits, ref.arsenal, ref.loot
tags: recipes, round tree, sword, grip pivot, toy proportions
leads: How do stylised tree packs vary canopy shapes (blob, cone, mushroom, palm) as parameters of one recipe?

The first recipes written to the style guide. round_tree: a tapered six-sided trunk under one big flattened icosphere blob and smaller blobs around and above it, lighter shades on top; 260 triangles at 8.4 studs tall. sword: a flattened four-sided diamond blade, oversized bevelled guard, six-sided grip and round pommel with its pivot at the middle of the grip; 102 triangles at 4.6 studs. Both passed the checks in Blender 5.3 on 2026-12-21.

## disc.gradient-outline | Gradient palette and inverted-hull outline in Blender
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: observed: recipes rebuilt with style gradient 0.18 and an outline of 0.12 studs, rendered in Blender 5.3 EEVEE, 2026-12-21
tags: gradient, outline, inverted hull, backface culling, render test
leads: Does the inverted-hull outline render as an outline in Roblox, which culls back faces on single-sided MeshParts?

With the default game's style gradient at 0.18, every recipe rebuilt and passed its checks, and trunks, crates and barrels showed a visible light-top, dark-bottom shade from one 256 px palette image. Triangle counts didn't change; only UVs moved off swatch centres into a band with 4 px flat ends. A 0.12-stud inverted-hull outline on the round tree doubled it from 260 to 520 triangles and rendered as a dark outline with lines where canopy blobs overlap, relying on back-face culling, which the palette material already turns on. Not yet checked in Studio.

## ref.ui.shine | Moving shine on buttons with UIGradient
topic: Style references
depth: 2
parent: ref.ui
from_lead: How are moving-shine button effects built from a UIGradient in Roblox?
sources: https://create.roblox.com/docs/reference/engine/classes/UIGradient.md
tags: uigradient, shine, offset, tween, button polish

A UIGradient tints its parent GuiObject along a ColorSequence and TransparencySequence, placed by Offset (a fraction of the parent's size: (1, 0) shifts it one width right), Rotation, Scale and TileMode. Roblox's reference warns that rebuilding Color or Transparency often is expensive and recommends setting them once and animating Offset or Rotation instead. A shine is therefore a narrow bright band in a gradient's transparency (a child frame over the button, or a UIStroke's gradient), rotated about 20 degrees, whose Offset is tweened from (-1, 0) to (1, 0) every few seconds; glow pulses a stroke's Transparency.

## ref.ui.gamepad | Gamepad selection in a menu manager
topic: Style references
depth: 2
parent: ref.ui
from_lead: How should a menu manager handle gamepad selection and closing in Roblox?
sources: https://create.roblox.com/docs/reference/engine/classes/GuiService.md
tags: gamepad, guiservice, selectedobject, menus, console

GuiService.SelectedObject is the GuiObject gamepad navigation is on; setting it moves the selection, and GuiService:Select(parent) picks the selectable, visible, on-screen descendant with the smallest SelectionOrder. A menu manager opening a panel calls Select on the panel (giving the close button the lowest SelectionOrder puts selection there, as the reference does), clears SelectedObject when the last menu closes, and binds the B button (ButtonB) to close the open menu. GuiService:IsTenFootInterface() tells whether the console layout is in use.

## ref.ui.chat | System highlight messages in chat
topic: Style references
depth: 2
parent: ref.ui
from_lead: Which API posts a system highlight message into Roblox chat?
sources: https://create.roblox.com/docs/reference/engine/classes/TextChannel.md
tags: textchatservice, textchannel, displaysystemmessage, notifications, chat

TextChannel:DisplaySystemMessage(text, metadata) shows a system message in chat, only on the client that calls it (a LocalScript or a client-context Script), only to that user, and without automatic filtering or localisation. So a server-wide "rare hatch" highlight is a server event fired to all clients, each calling DisplaySystemMessage with text the game built itself; any player-written text in it must be filtered on the server first. Rich text tags colour the rarity word, as the reference does.

## ref.fx.beams | Animating Beams and what they cost
topic: Style references
depth: 2
parent: ref.fx
from_lead: How are spiralling Beam effects animated in Roblox, and what do Beams cost on phones?
sources: https://create.roblox.com/docs/reference/engine/classes/Beam.md ; https://create.roblox.com/docs/performance-optimization/improve.md
tags: beam, segments, texturespeed, curvesize, vfx performance
leads: How many Beams and segments can a phone draw before frame time suffers in a Studio benchmark?

A Beam draws a textured strip between two Attachments, curved by CurveSize0 and CurveSize1 and built from Segments straight pieces (default 10; colour and transparency sequences need at least keypoints minus one segments to show). The texture scrolls by TextureSpeed (or SetTextureOffset), FaceCamera keeps it visible from any angle, and LightEmission blends it additively for glow. A spiral is several curved Beams between attachments that rotate around a vertical axis, with Width0 and Width1 widening toward the top. Roblox's performance guide says particles and textures don't batch well and that changing ParticleEmitter properties can hurt performance badly; Roblox publishes no Beam cost, so a lite mode (fewer Beams, fewer segments) is the safe default for phones until measured.

## ref.outline-cost | Built-in outlines versus Highlight
topic: Style references
depth: 2
parent: ref.adventure
from_lead: How does an outline built into the mesh compare in cost with a Highlight instance in Roblox?
sources: https://create.roblox.com/docs/reference/engine/classes/Highlight.md ; observed: round_tree outline test in Blender, 2026-12-21
tags: highlight, outline, inverted hull, limits, triangles

Highlight draws an outline and fill around a model, but Roblox shows at most 255 Highlight instances on a client and silently ignores the rest, and a disabled one still holds a slot; it suits a few selected or important objects, not every prop in a world. A built-in inverted-hull outline has no count limit and no script, but doubles the mesh's triangles (260 to 520 on the round tree) and is always on. So: built-in outlines for a whole outlined art style, Highlight for interaction feedback.

## ref.icons | Rendering icons from props in Blender
topic: Style references
depth: 2
parent: ref.loot
from_lead: Can inventory icons be rendered from each prop through the Blender MCP with one fixed camera and light?
sources: observed: LP_PreviewCam orthographic camera and LP_PreviewSun rendered through the Blender MCP's render tool, 2026-12-21
tags: icons, render, orthographic camera, blender mcp, inventory
leads: What camera angle, framing and outline make a prop icon read at 64 px?

Yes in principle: an orthographic camera and a sun light created by script, a solid background and EEVEE rendered the whole recipe line-up to a PNG through the Blender MCP in one call. An icon pass would frame each prop by its bounding box, render with a transparent film, and save 512 px PNGs, which upload_image could then turn into image assets (each upload needs the user's approval). Not yet built.
