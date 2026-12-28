## art.furniture-collections | Furniture collections: standards, shared shapes and the collection picture
kind: artifact
topic: Our toolkit
depth: 3
parent: art.lowpoly.furnish
path: references/furniture-collections.md ; lowpoly/cozy.py ; lowpoly/sweets.py ; scripts/collection.py
sources: repo:references/furniture-collections.md
based_on: art.lowpoly.furnish, art.furniture.script, bakery.asset_quality
tags: collection, theme, cushion, gingham, cake layers, contact sheet, grey
leads: How many meshes per piece can a full shop hold on a weak phone?

The standards page says what every themed collection keeps. cozy.py holds the shared wood, cushion and cloth shapes; sweets.py adds cake layers, icing and fruit with fixed channels Berry, Glass and Cocoa. collection.py draws one collection as sheet, grey sheet or room scene. Fixed channels keep leaves, cream and glass out of the two recolourable groups; furniture.py draws them in their own colour.

## art.collection-picnic | Picnic collection, decorations, couch and bench
kind: artifact
topic: Our toolkit
depth: 3
parent: art.lowpoly.furnish
path: recipes/furn_bench.py ; recipes/furn_book_stack.py ; recipes/furn_bookcase.py ; recipes/furn_couch.py ; recipes/furn_curtains.py ; recipes/furn_display_cabinet.py ; recipes/furn_flower_vase.py ; recipes/furn_garden_lantern.py ; recipes/furn_gingham_chair.py ; recipes/furn_hamper.py ; recipes/furn_hanging_basket.py ; recipes/furn_picnic_blanket.py ; recipes/furn_plush_picture.py ; recipes/furn_potted_succulent.py ; recipes/furn_round_table.py ; recipes/furn_sewing_basket.py ; recipes/furn_side_table.py ; recipes/furn_tea_set.py ; recipes/furn_window_box.py
sources: repo:recipes/furn_bench.py
based_on: art.furniture-collections
tags: picnic, gingham, decoration, table, wall, hanging, couch, bench, curtains
leads: Which decorations do players put on tables most?

One recipe per piece. Sixteen Picnic pieces, the couch and the bench are uploaded, load in Studio and stand correctly in the shop; the curtains are not in the game data. The user approved the look of the Picnic collection on 2026-12-25; couch, bench and all prices are still proposed.

## art.collection-shortcake | Strawberry Shortcake collection
kind: artifact
topic: Our toolkit
depth: 3
parent: art.lowpoly.furnish
path: recipes/furn_berry_cushion.py ; recipes/furn_berry_pot.py ; recipes/furn_blossom_chair.py ; recipes/furn_bow_mirror.py ; recipes/furn_shortcake_cabinet.py ; recipes/furn_shortcake_sofa.py ; recipes/furn_strawberry_armchair.py ; recipes/furn_strawberry_pendant.py ; recipes/furn_strawberry_rug.py ; recipes/furn_tea_table.py ; recipes/furn_vine_shelf.py
sources: repo:recipes/furn_berry_cushion.py
based_on: art.furniture-collections
tags: strawberry, shortcake, sofa, armchair, rug, lamp, mirror
leads: Does the strawberry armchair stay readable in other colours?

Eleven pieces, exported with a clean round trip and checked in grey and six colour pairs. The user found the first sofa stripped of detail (2026-12-25): sofa, throw pillow and rug were remodelled the same day (6,480, 2,184 and 3,146 triangles; piping, buttons, swiss-roll arms, drape, whole berries; references/shortcake-sofa-old-new.jpg). The user said yes to all eleven; uploaded as one file (121788202945872, approved by moderation), filed in Studio, bought and set out in play. insert_asset turned the import towards the camera (145 degrees): undo the parts' own rotation before lining them up. Lesson: a triangle ceiling must never thin out what the user liked; raise the ceiling of a showpiece instead. After the grey check the cabinet's pillars were moved out of its two places for sale. Sample room picture: references/collection-shortcake-scene.jpg.

## art.collection-treasures | Little Treasures collection, gift-only furniture
kind: artifact
topic: Our toolkit
depth: 3
parent: art.lowpoly.furnish
path: lowpoly/treasures.py ; recipes/furn_friendship_bear_armchair.py ; recipes/furn_ribbon_side_table.py ; recipes/furn_love_letter_shelf.py ; recipes/furn_strawberry_milk_lamp.py ; recipes/furn_keepsake_cabinet.py ; recipes/furn_picnic_couch.py ; recipes/furn_honeybee_ottoman.py ; recipes/furn_moonbeam_music_box.py ; recipes/furn_postcard_garland.py ; recipes/furn_cloud_nine_rug.py ; recipes/furn_flower_bicycle.py ; recipes/furn_little_treasure_chest.py
sources: repo:lowpoly/treasures.py
based_on: art.furniture-collections
tags: gift, present, bear armchair, cabinet, couch, rug, bicycle, music box, garland, chest
leads: Do the printed and stitched details of the Little Treasures stay readable at the game's camera distance?

Twelve pieces, two paintable groups each, at most five meshes, exported with a clean round trip and checked in six colour pairs and in grey (2026-12-25); not uploaded. 2,748 to 7,114 triangles; the flower bicycle is the heaviest. Kit treasures.py adds stitches that ray-cast onto the surface they are sewn to, appliques, and plump cushions. Lessons: cast stitches from just above their own surface, or they land on a canopy overhead; run wood grain there and back round a box, so that no corner shows a jump; the cabinet's two places stand at 1.23 from the middle, and both were checked to be free. Known limits: a cream accent hides stripes and gingham on cabinet and couch, the bee's face is weak on teal. Pack: exports/static/cozy_bakery/LittleTreasures.glb. Room picture: references/collection-treasures-scene.jpg.

## art.collection-prototypes | Banana Pudding and Cloud & Cotton prototypes
kind: artifact
topic: Our toolkit
depth: 3
parent: art.lowpoly.furnish
path: recipes/furn_banana_pillow.py ; recipes/furn_banana_sofa.py ; recipes/furn_cloud_sofa.py ; recipes/furn_crescent_shelf.py ; recipes/furn_puffy_table.py ; recipes/furn_rainbow.py
sources: repo:recipes/furn_banana_pillow.py
based_on: art.furniture-collections
tags: banana, cloud, rainbow, prototype
leads: Which of the two themes does the user want as a full collection?

Three prototypes each, finished and exported on 2026-12-25 with a clean round trip; not uploaded and without game data. The grey check changed three shapes: the crescent shelf read as a hut door until it got a low back and an open, tapered crescent; the puffy table's foot now reads as a cloud; the banana sofa bends rounder. Not checked in other colour pairs, and the crescent's room above large plushies was not measured.

## art.factory-model-scripts | Drawing and packing scripts for the Cozy Corner, money, travel icons and Stuffing Central
kind: artifact
topic: Our toolkit
depth: 3
parent: art.lowpoly.furnish
path: scripts/cozy_corner.py ; scripts/furniture_guests.py ; scripts/furniture_pack.py ; scripts/money.py ; scripts/stuffing.py ; scripts/travel_icons.py
sources: repo:scripts/cozy_corner.py
based_on: art.furniture.script, art.blender-queue
tags: render, export, pack, one upload, icons, guests, seats
leads: Can one packed upload hold two collections without passing the size limit?

Each runs through the Blender queue. furniture_pack.py joins finished exports into one file with meshes named <Item>-<Channel>, so a collection is one upload (used for Picnic). furniture_guests.py seats the walkers to test seats. cozy_corner.py checks, draws and exports the furniture shop, whose look the user approved on 2026-12-25; stuffing.py draws Stuffing Central with its approved crest and, with --export, writes that stall as a file of its own.

## art.worker-stool | The stool a shop worker stands on
kind: artifact
topic: Our toolkit
depth: 3
parent: art.lowpoly.furnish
path: recipes/furn_worker_stool.py ; scripts/worker_stool.py
sources: repo:recipes/furn_worker_stool.py
based_on: art.furniture.script, bakery.asset_quality
tags: stool, worker, cashier, gingham, plaid, cushion, piping, wood, recolour, build mode
leads: Do four colour groups fit the paint menu on a small phone?

Rounded wooden legs, a thick gingham cushion with piping; 1,274 triangles, 1.9 x 1.9 x 1.3 studs, two colour groups. Workers' feet stand at 1.30. Cream paint hid the checks, so on the stool cream is woven in a deeper tone. Uploaded as 114271119671879 and in Studio's library; the look was judged by Claude under the user's standing permission of 2026-12-25 and not yet seen in play. scripts/worker_stool.py draws the views, the eight cushion colours and a bunny standing on it.

## bakery.town_villagers | The 15 town villagers: roster, look and what friendship unlocks
kind: artifact
topic: Build a Plushie Factory
depth: 4
parent: bakery.plushie_factory
path: references/villager-standards.md
sources: repo:references/villager-standards.md
based_on: bakery.plush_canon, disc.plush-species
tags: villager, character, clothes, deer, bear cub, cat, rabbit, frog, duck, sheep, red panda, otter, mouse, axolotl, crocodile, penguin, hamster, fox, friendship, customer, roster
leads: Do clothes weighted to the shared 17 bones stay clear of the skin in every clip? | What do 15 clothed villagers cost on a phone?

The user's order of 2026-12-25. Clover deer, Mochi bear cub, Miso cat, Bonbon rabbit, Sprout frog, Waffles duck, Meringue sheep, Maple red panda, Pebble otter, Pip mouse, Bubbles axolotl, Pickles crocodile, Pudding penguin, Honey hamster, Fable fox. The user's correction of the same day rules the look: the approved walking bear, bunny and fox are the primary reference, and a villager looks like one of these plushies brought to life (small glossy black button eyes, tiny nose, simple smile, round head, chubby limbs, no neck, soft pastel, matte). Individuality comes from ears, tail, markings, clothing, embroidery, tufts and accessories, never from another facial design language. The first Clover and Mochi, with irises, lids, lashes, a long snout and sculpted cheeks, were rejected: inspiration pictures had been read as a licence to change proportions and faces. Small embroidery is painted; whatever changes the outline is modelled. The plush rules against eyebrows and stitches do not bind villagers. Full friendship makes the villager an ordinary, recurring customer of that one player: they walk in, browse, buy, pay and sit; they do not stand outside as attendants, and they never leave the town. Line-ups and close-ups are shown before any upload; Petal and the bear Maple stay until the user approves otherwise.
USER (2026-12-25, after the draft of Bubbles, Pickles, Pudding, Honey, Fable): the direction is right, but the facial style is a guideline, not one anatomy for every species. Birds have beaks and no mouth under them, crocodiles a snout and a ridged tail, axolotls fleshy rounded gills; every villager's species anatomy and outline is inspected before final approval. Outfits, colours and personalities stay.

## art.town-villager-builder | Builder for the 15 clothed town villagers
kind: artifact
topic: Our toolkit
depth: 5
parent: bakery.town_villagers
path: lowpoly/villager.py ; scripts/villager.py ; recipes/villager_clover.py ; recipes/villager_mochi.py ; recipes/villager_bonbon.py ; recipes/villager_bubbles.py ; recipes/villager_fable.py ; recipes/villager_honey.py ; recipes/villager_maplepanda.py ; recipes/villager_meringue.py ; recipes/villager_miso.py ; recipes/villager_pebble.py ; recipes/villager_pickles.py ; recipes/villager_pip.py ; recipes/villager_pudding.py ; recipes/villager_sprout.py ; recipes/villager_waffles.py
sources: repo:lowpoly/villager.py
based_on: bakery.town_villagers, bakery.plush_canon, art.blender-queue
tags: villager, builder, clothes, garment, skeleton, forms, painted picture, clover, mochi, line-up
leads: Does one 1024 picture per villager stay sharp enough in the Collection Book's close-ups?

STATUS 2026-12-25, evening: Pickles was exported again after the upload (sleeve in Wave) and needs a new one. The shared style is approved; all 15 are uploaded and saved in the place (Mochi, Clover, Miso, Bonbon, Sprout, Waffles, Meringue, MaplePanda, Pebble, Pip, Bubbles, Pickles, Pudding, Honey, Fable; ids in game.json, roblox.villagers). The first five walked in a playtest, Pip sat on a bench; the other ten were saved without a test, as the user asked. The paint is embedded in the GLB (byte for byte the same picture) and arrives as the mesh's TextureID, so a separate paint upload is needless. Install: rename the mesh "Plush", drop PackageLink, InitialPoses and AnimationController, and move it so the Root bone lies at the model's pivot. The villagers are exported at the walkers' own height (2.6), because the game scales every walking model by 1.4. villager.py mixes forms (functions of points, negative inside) into one skinned mesh on the walkers' skeleton and paints one picture; it holds the shared parts: bodies, limbs, tops, skirts, trousers, collars, pockets, knit and other cloth patterns, embroidery, eyes. Each villager is a recipe with its own skull, build, gait and garment. scripts/villager.py draws views, grey, close-ups, walk and line-ups, checks weights, feet and skin through cloth, and exports.

## art.villager-portraits | Portraits of the villagers for the Collection Book (work in progress)
kind: artifact
topic: Our toolkit
depth: 6
parent: art.town-villager-builder
path: scripts/villager_portraits.py
sources: repo:scripts/villager_portraits.py
based_on: art.town-villager-builder, art.blender-queue
tags: portrait, render, transparent, white outline, collection book, villager
leads: Does a thin white outline stay visible on the book's vanilla cream cards?

Draws a bust of each built villager from its own 3D model as a transparent 512 px picture with a thin white outline taken from the alpha, one framing rule for all, ears never cut. State of 2026-12-25: being written, no picture judged, nothing uploaded.

## disc.villager-from-walker | A villager built on the approved walker's own mesh keeps the family look
kind: discovery
topic: Our toolkit
depth: 6
parent: art.town-villager-builder
sources: repo:lowpoly/villager.py ; repo:recipes/villager_mochi.py
based_on: art.town-villager-builder, bakery.plush_canon
tags: villager, style, walker, bear, sleeve, armpit, weights, wave, memory, picture layout
leads: Do sleeves separated at the armpit stay clean in every clip of all body shapes?

Tried on 2026-12-25. Free forms in the proportions of inspiration pictures gave characters of another game; loading the approved bear's skull, body, ears and face (V.approved, v.plush) and changing only colour, markings, ears, tuft and clothes gave siblings at once. A wide jumper stretches like a wing from hip to wrist in Wave when its side is weighted to the arm. A collapsed piece of the picture layout once sent a build to 32 GB of memory; such pieces are now flattened and oversized ones refused.

## disc.villager-set-in-sleeve | Short sleeves built as separate pieces in a closed garment don't web in Wave
kind: discovery
topic: Our toolkit
depth: 6
parent: art.town-villager-builder
sources: repo:recipes/villager_honey.py ; repo:recipes/villager_pickles.py
based_on: disc.villager-from-walker, art.town-villager-builder
tags: villager, sleeve, armpit, set-in sleeve, wave, wrist, web, clothes
leads: Do the helpers set_in and side belong in lowpoly/villager.py for every short-sleeved villager?

Tried on 2026-12-25 on Honey and Pickles: sleeves set into a closed garment as their own pieces raise the arm without a web, and the garment's sides stay down. Fixed in Pickles the same evening (exported, the upload still has the fault): the green sliver under the raised sleeve, see disc.villager-arm-cuts-cloth. V.wrist cuts only within 0.12 of the arm's line, so a chubby hand can keep a scrap of sleeve and break the mesh; about 0.25 would prevent it (untested).

## disc.villager-arm-cuts-cloth | A garment gets holes where the arm inside it cuts the cloth away; let the arms cut nothing
kind: discovery
topic: Our toolkit
depth: 7
parent: disc.villager-set-in-sleeve
sources: repo:recipes/villager_pickles.py ; repo:recipes/villager_pudding.py
based_on: disc.villager-set-in-sleeve
tags: villager, sleeve, armpit, hole, wave, skin, clothes, hidden faces
leads: Does Honey's dress have the same holes under a raised arm as Pickles' shirt had?

Found on 2026-12-25 on Pickles. The builder removes cloth that lies more than 0.02 inside another piece, so the arm cut holes into the shirt's side and the sleeve's lining; both showed the background when the arm lifted. Keeping less skin alone (0.0005 for the arm faces, sleeve edge deep=0.012) removes the green sliver but opens the lining. The remedy: give the skin a form whose arms are never deeper than 0.019, so that they cut nothing, while its surface and the painted shading stay. Idle and Walk differ from before in fewer than 0.02 percent of the pixels. Look at a raised arm from its own side, 45 and 100 degrees round: --clip Wave shows it only from the front and from the other side.

## art.plush-missing-ten | Recipes of the last plush toys: bee, turtle, whale, panda, bat, calf, dragon, moth
kind: artifact
topic: Toolkit
depth: 6
parent: bakery.plush_static
scope: cozy_bakery
sources: repo:recipes/plush_decor_whale.py
path: recipes/plush_decor_bumblebee.py ; recipes/plush_decor_turtle.py ; recipes/plush_decor_whale.py ; recipes/plush_decor_panda.py ; recipes/plush_decor_bat.py ; recipes/plush_decor_calf.py ; recipes/plush_decor_dragon.py ; recipes/plush_decor_moth.py ; recipes/_padded_wing.py
based_on: bakery.plush_static, bakery.plush_soft, disc.plush-velvet
tags: bumblebee, sprout turtle, whale, panda, bat, calf, cloud dragon, midnight moth, padded wing, stand-in, placeholder
leads: Does one padded wing builder serve bat, dragon and moth without the three looking alike?

STATUS 2026-12-25: all ten designs uploaded, in the game and seen in Studio, so 40 of 40 designs have a real model. Eight models give ten designs: whale and bat are painted twice (Bubble and Dreamy Whale, Little and Velvet Bat). Two traps: recalculating face normals can turn a whole toy inside out while the mesh check still says ok (the wing helper corrects it by the enclosed volume), and a repaint in a Blender run that did other work first can unwrap differently, so the picture no longer fits the exported mesh: export in a fresh run. A freshly uploaded picture logs "No asset content representation found" for some seconds in Studio and then shows; that message is no fault.

## art.item-pictures | Drawn pictures of furniture and kits (scripts/item_pictures.py)
kind: artifact
topic: Toolkit
depth: 7
parent: art.villager-portraits
scope: cozy_bakery
sources: repo:scripts/item_pictures.py
path: scripts/item_pictures.py
based_on: art.villager-portraits, bakery.ui_standards
tags: icon, picture, furniture, kit, white outline, transparent png, 384 pixels, tile, catalog
leads: Is a 384 pixel picture with a white outline cheaper on a phone than a ViewportFrame of the same piece?

STATUS 2026-12-25: uploaded, in the game and seen in the furniture catalog. 36 pieces in the colours they are bought in, and 26 kits, transparent with a white outline. Sixty-two pictures went up as four sheets of 4 by 4 tiles of 256 pixels (tools/item_atlas.py of the game project), so four uploads and four textures replace 62; Config/ItemImages names sheet, column and row, UI/ItemPicture cuts the tile out. Weak: the play rug has no model yet; Classic and Snow kit look alike when small.

## art.shop-details | Close-up pictures of the Cozy Corner's emblem and lamp (scripts/shop_details.py)
kind: artifact
topic: Toolkit
depth: 6
parent: art.town-villager-builder
scope: cozy_bakery
sources: repo:scripts/shop_details.py
path: scripts/shop_details.py
based_on: bakery.ui_standards
tags: cozy corner, couch emblem, roof lamp, close-up, sign
leads: Is the modeled couch on the gable readable from the middle of the main street?

STATUS 2026-12-25: The Cozy Corner is finished and exported (43,722 triangles, 84 meshes), not uploaded. Besides the emblem and the roof lamp: the right bay's top board is 0.32 high and stays under the awning, the timber under the roof follows the roof's slope where it is trimmed, so the ceiling boards show down to the eaves, and pendants, counter lamp and roof lamp share cloth_shade(), with sloped bands. Views bay, eaves and shade show those places, lamp, foot, emblem and front the rest. Pictures: references/major-update/corner-*.jpg; the former files are in references/major-update/before.

## art.keepsakes | Presents, reading book, reroll token and grass tufts (scripts/keepsakes.py)
kind: artifact
topic: Toolkit
depth: 7
parent: art.shop-details
scope: cozy_bakery
sources: repo:scripts/keepsakes.py
path: scripts/keepsakes.py ; architecture/keepsakes.py ; architecture/meadow.py
based_on: art.shop-details
tags: present, wrapping, ribbon, bow, book, token, thread spool, grass, clover, wildflower
leads: Should the present's straps tip outwards about their feet in Unwrap instead of sliding and fading?

STATUS 2026-12-25: judged from all sides and exported, not uploaded: Present.glb 1,202 triangles, ReadingBook.glb 452, RerollToken.glb 1,760, MeadowGrass.glb 1,112 (tuft 210, edge 210, clover 300, weeds 392). The present opens in parts: box, lid, bow, tag and four straps, named Ribbon_Ribbon_<Front, Back, PlusX, MinusX> so that the game's PresentBuilder takes each as a Ribbon; the sidecar gives the foot each strap tips about (82 degrees). Nothing reaches below the floor. Seven wrappings, a picture of 512 each on the same mesh, stay sharp. The book's star is on the front cover, which the reader's left paw holds; --what held shows it in the paws of the approved bear in the game's reading pose (paws 1.10 apart, book leaning 28 degrees). The token has one reel right through the card. The grass edge is four unlike clumps leaning forward; --what lawn shows all four pieces on the approved ground.

## art.worker-outfits | Clothes for the workers, worn over an approved plushie (lowpoly/outfit.py, scripts/outfits.py)
kind: artifact
topic: Toolkit
depth: 8
parent: disc.villager-arm-cuts-cloth
scope: cozy_bakery
sources: repo:lowpoly/outfit.py ; repo:scripts/outfits.py
path: lowpoly/outfit.py ; scripts/outfits.py ; recipes/outfit_bananacardigan.py ; recipes/outfit_bananahat.py ; recipes/outfit_dreamyscarf.py ; recipes/outfit_dreamysweater.py ; recipes/outfit_fluffycape.py ; recipes/outfit_fluffyvest.py ; recipes/outfit_picnicapron.py ; recipes/outfit_picnicoveralls.py ; recipes/outfit_strawberryberet.py ; recipes/outfit_strawberrydress.py ; recipes/outfit_woodlandacorncap.py ; recipes/outfit_woodlandsmock.py
based_on: art.town-villager-builder, disc.villager-arm-cuts-cloth
tags: worker, outfit, apron, overalls, dress, cardigan, vest, cape, sweater, scarf, smock, beret, hat, rabbit, gusset, armpit
answers: Does Honey's dress have the same holes under a raised arm as Pickles' shirt had?
leads: Does an outfit made on the rabbit fit the bear and the fox when only the wearer in lowpoly/outfit.py changes?

STATUS 2026-12-25: twelve pieces for the pink rabbit exported as <model>_Rabbit.glb, not uploaded, not tried in Studio. Each is one mesh with one 1024 picture, weighted like the nearest skin of the approved walker, which stays unchanged beneath; garments have about 2,800 to 3,100 triangles, hats and scarf about 1,250. scripts/outfits.py --sheet shows front, side, back, Wave and the arm over the register keys; --check counts wearer faces that come through. Learned: a gusset, a patch of cloth on the armpit's own skin, hides the fur between sleeve and side when an arm lifts. A form whose slope is above about 1.9 tears the net, so ears are smooth tubes, not distances to a mesh. A mesh step of 0.0052 tore the acorn cap at full quality; 0.0073 did not. Honey's dress had no hole, but the underside of her cuff was torn when she waved, visible only from the raised arm's own side (45 and 100 degrees); Pickles' remedy fixed it.

## art.collection-petal | Botanical Bloom: petal armchair and petal side table
kind: artifact
topic: Our toolkit
depth: 3
parent: art.lowpoly.furnish
path: recipes/furn_petal_armchair.py ; recipes/furn_petal_side_table.py
sources: repo:recipes/furn_petal_armchair.py
based_on: art.furniture-collections
tags: petal, peony, scallop, armchair, side table, greenhouse, expansion bible
leads: none

First two pieces of the expansion bible (FH-B01 and its table), rendered 2026-12-27; the look waits for the user, nothing uploaded. Petals that overlap by about a third, 0.27 studs thick, read as one stuffed wrap; thin ones with gaps read as leaves. A timber foot needs two more closing rings at its end, or the end cap shows as a dark hexagon.
