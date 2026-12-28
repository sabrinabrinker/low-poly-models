# Plush toolkit (artifacts)

What was built for the plush and furniture brief of 2026-12-21. Measured
results are in the discovery notes, not here.

## art.lowpoly.plush | Shared plush look (lowpoly/plush.py)
kind: artifact
topic: Our toolkit
depth: 2
parent: art.lowpoly.prop
scope: cozy_bakery
path: lowpoly/plush.py ; games/cozy_bakery/palette_plush.json
sources: repo:lowpoly/plush.py ; repo:games/cozy_bakery/palette_plush.json
based_on: art.lowpoly.prop, art.lowpoly.tiles, art.lowpoly.food, ref.paint-light
tags: plush, stuffed animal, fleece, soft toy, button eyes, felt patch, consistency
leads: How low can a plush head's ring and side counts go before its outline stops looking stuffed?

The rule that makes every stuffed animal look like one collection, as code. puff() is a stuffed volume built from rings of latitude, so the first rings from the pole are a sewn patch (a belly, an inner ear, a face mask) with a clean edge; a ring can be a function of the angle for a patch that isn't round. limb() and capsule() are stuffed tubes, hoop() and bow() a ribbon. felt() paints matte cloth from one soft light straight above, because toys turn and a side light would turn with them, plus a darker tone near the points where panels meet. On the walking toys stitch() now draws only the mouth, and seam lines are not used (bakery.plush_canon). eye(), stitch() and dot() find the surface by ray cast, so small buttons, embroidered lines and cheeks sit on it. settle() lets a resting toy sag and round into a flat contact patch, sculpt() is one volume with a designed outline: rings run from any direction and soft bumps push out cheeks, brow, chin and muzzle, so a sewn patch is part of the same surface. seam() sinks a groove round a sewn-in panel so the patch shows by shape as well as colour, and stand() puts the pivot under the toy's middle on the plane it stands on. Colours come from the game's second palette sheet, so the approved food and furniture palette and its uploaded image never change.

## art.lowpoly.rig | One biped skeleton, its clips and its tests (lowpoly/rig.py)
kind: artifact
topic: Our toolkit
depth: 3
parent: art.lowpoly.plush
scope: cozy_bakery
path: lowpoly/rig.py
sources: repo:lowpoly/rig.py
based_on: bl.rig, bl.rig.deform, bl.rig.influences, bl.rig.roblox, rbx.rigging, art.lowpoly.plush
tags: armature, biped, walk cycle, idle, wave, cheer, gesture, inverse kinematics, foot planting, skinning, stride, clips, scarf clearance
leads: Can one KeyframeSequence made from the clip JSON play on every plush species in Studio?

One small skeleton for every walking plush: an unweighted Root on the ground, Body, Head, two ears, upper and lower arms, thigh, shin and foot per leg, a tail, and Charm for whatever hangs from the neck (17 bones; the teddy's scarf, the rabbit's bow and the fox's neckerchief hang on Charm). Every bone points straight up with no roll, so a rest pose is only positions and a clip's rotations mean the same on every species. A clip states where each foot is (planted, rolling over the toe, lifted) and a two-bone solver finds hip, knee and ankle; a planted foot travels back at one steady speed, which is the speed the game must move the toy at. All three walk with the same toddle() and differ only in their GAITS entry, the bear's numbers being the reference; optional entries set how slowly ears and tail follow (ear_hz, tail_hz), a folded ear's own size and speed (flop) and the ears' late hop in Cheer (perk); GESTURES adds Wave and Cheer as clips of their own that start and end on Idle's first pose, and trailing() makes ears, tail, elbows and Charm follow by springs that still loop exactly. check_skin() tests whether the toy is one closed skin and how its edges stretch in EXTREMES; check_rig() tests influences, weight sums and the rest pose; proportions() measures the brief's nine body ratios; check_clip() plays the clip and measures the loop seam, foot slide against the ground, sinking and how deep the mitts go into the body, any limb running into another part of the skin, any place where the scarf's ends enter the skin or its loop enters an arm, the hardest change of speed (jolt), and for a walk also balance over the standing sole, bob, knee snap and the jerk at the loop point. export() writes GLB and FBX for the bound toy and per clip, and the clips as JSON.

## art.plush.walkers | Walking plush recipes: teddy, rabbit, fox
kind: artifact
topic: Our toolkit
depth: 3
parent: art.lowpoly.plush
scope: cozy_bakery
path: recipes/plush_walk_bear.py ; recipes/plush_walk_rabbit.py ; recipes/plush_walk_fox.py
sources: repo:recipes/plush_walk_bear.py ; repo:recipes/plush_walk_rabbit.py ; repo:recipes/plush_walk_fox.py
based_on: art.lowpoly.plush, art.lowpoly.rig, rbx.rigging
tags: teddy bear, rabbit, bunny, fox, walking plush, npc, companion, recipes
leads: What makes a new species readable at thumbnail size when it shares the bear's body and gait?

Original prototypes for the user's upright walking toys: a cinnamon teddy with a cream muzzle and tummy and a sage ribbon; an oat rabbit with rose ear linings, one flopped ear, a cotton tail and a lilac bow; a rust fox with an ivory lower face, dark paws dyed softly into the limbs, a full tail and a periwinkle neckerchief. Modelled in units of standing height with the ground point between the feet as origin. The user found the first versions too simple and mechanical (bakery.plush_refine). The bear has since been rebuilt twice: resculpted (bakery.plush_refine), then remade as one continuous sewn skin without eyebrows (bakery.plush_body, art.lowpoly.sewn), with a sage scarf and its own toddle. After a last polish it is the canonical walking plush (bakery.plush_canon, disc.plush-canon). The rabbit and fox were then rebuilt as one skin each on the same construction, with their own skull, ears, tail, build and gait accent; their first versions, made of overlapping pieces, are gone (disc.plush-species has values and rejected tries), and refined on the user's species rules (bakery.plush_species). The user approved all three on 2026-12-21 and locked their look.

## art.plush.decor | Shelf plush recipes: narwhal, penguin, sleeping cat
kind: artifact
topic: Our toolkit
depth: 3
parent: art.lowpoly.plush
scope: cozy_bakery
path: recipes/plush_decor_narwhal.py ; recipes/plush_decor_penguin.py ; recipes/plush_decor_cat.py ; references/plush-decor-views.jpg ; references/plush-decor-grey.jpg ; references/plush-decor-shape-paint.jpg ; references/plush-decor-room.jpg ; games/cozy_bakery/room_decor.json ; games/cozy_bakery/paint/
sources: repo:recipes/plush_decor_narwhal.py ; repo:recipes/plush_decor_penguin.py ; repo:recipes/plush_decor_cat.py
based_on: art.lowpoly.plush, art.lowpoly.pod, art.lowpoly.velvet, bakery.plush_static, perf.variety, disc.bakery-slots
tags: narwhal, penguin, sleeping cat, shelf plush, static prop, decoration, recipes
leads: How many different shelf plushies does a display need before repeats stop being noticed?

APPROVED by the user on 2026-12-24 and locked, uploaded, for sale in the game. Original static toys for shelves, tables and cushions, fifth version (art.lowpoly.pod for shape, art.lowpoly.velvet for paint, disc.plush-velvet). Narwhal: a compact rounded body on its tummy, padded flippers swept back, a softly wound horn with a slight backward curve, a short thick tail with two rounded flukes, 1,956 triangles. Penguin: a chubby upright body with paddle wings, padded feet and a nub of a tail, 1,740. Sleeping cat: a rounded back with a haunch, a clearly separate head, and a thick tail curled from the rump to under the chin, 1,692. Each is one skin; only eyes, beak or nose, mouth and closed lids are separate. Belly, face heart, tabby bands, muzzle and blush are painted into one 512 picture per toy. No skeleton, no clips, one material, pivot at the bottom centre. Waits for the user's review. The cat takes a `lash` colour for its closed eyes, for dark fur; the default is the approved one.

## art.build-plush | Walking plush build and test (scripts/build_plush.py)
kind: artifact
topic: Our toolkit
depth: 4
parent: art.lowpoly.rig
path: scripts/build_plush.py
sources: repo:scripts/build_plush.py
based_on: art.lowpoly.rig, art.build-prop, blmcp.cli, gd.gates
tags: headless blender, rig, animation, export, validation, walk sheet
leads: Which joint extremes does a walking toy really reach in game, beyond its own clips?

`blender -b --python scripts/build_plush.py -- plush_walk_bear --game cozy_bakery --export` builds a walking plush, adds the shared skeleton, makes its clips (Walk, Idle, Wave and Cheer), runs the mesh, rig and clip tests, prints one JSON line per test and exits 1 if any fails or the script itself crashes (disc.blender-exit). With --export it also writes the bound toy, its clips and an editable .blend. --plain saves only the neutral mesh for Studio's Avatar Setup. --verify imports the exported GLB and FBX files into an empty scene and compares bones, weights, size, clip length and posed points with the source, for every clip in the .blend; a clip without a file, or a file without a clip, fails. --sheet draws eight frames of the walk from the front and side; --poses draws the toy at rest, at three moments of the walk, in the middle of each gesture and in four joint extremes, each from the front, three-quarter and side, to look for gaps and pinched cloth. Its skin test fails a one-skin toy with open edges, faces through each other at rest, a weight jump or a wide band of doubled edges. --stroll writes frames of the toy crossing a marked floor under a still side camera, with a peg where each near foot lands; it needs its own run, because it lays a floor and a light. --around writes one clip (--clip Wave) on the spot from the front, three-quarter, side and back in each frame. Both frame the toy by its full height, ears included.

## art.contact-sheet | Six-view contact sheet (scripts/contact_sheet.py)
kind: artifact
topic: Our toolkit
depth: 2
parent: art.build-prop
path: scripts/contact_sheet.py
sources: repo:scripts/contact_sheet.py
based_on: blmcp.visual, art.build-prop, art.style-check
tags: contact sheet, turnaround, thumbnail, greyscale, silhouette, review
leads: Can a vision model name a prop from its grey 64 px thumbnail reliably enough to gate style reviews?

Draws several recipes in one render, one row each at one scale and one light: front, three-quarter, side, back, top and a 64 px thumbnail. Every view is a turned copy of the model in front of one camera, so a whole set costs one render of a few seconds. --grey drops the colour, to test whether the shape alone says what the thing is, and is the geometry-only half of every review (disc.shape-vs-paint). Rows stand at different depths: when they shared one, a toy cast its shadow on the one below, which looked like a dark dent in the model.

## art.room-scene | Room staging and clash list (scripts/room_scene.py)
kind: artifact
topic: Our toolkit
depth: 2
parent: art.build-prop
path: scripts/room_scene.py ; games/cozy_bakery/room.json
sources: repo:scripts/room_scene.py
based_on: art.build-prop, art.contact-sheet, disc.bakery-slots
tags: staging, room, slots, collision check, set review, layout
leads: Can the same layout file place the uploaded masters in Studio, so the review room and the game room match?

Reads a small layout file (recipe, seed, position or another item's named slot, turn, optional clip frame) and stages the set in one bakery room, one picture per camera. It prints each item's size and triangles and every pair of items whose surfaces cut into each other, so a slot that is too small shows up as a fact and not as a matter of taste.

## art.bakery.plush-furniture | Plush-corner furniture recipes: shelf, armchair, tea table, toy basket
kind: artifact
topic: Our toolkit
depth: 3
parent: art.bakery
scope: cozy_bakery
path: recipes/bakery_plush_shelf.py ; recipes/bakery_armchair.py ; recipes/bakery_tea_table.py ; recipes/bakery_toy_basket.py
sources: repo:recipes/bakery_plush_shelf.py ; repo:recipes/bakery_armchair.py ; repo:recipes/bakery_tea_table.py ; repo:recipes/bakery_toy_basket.py
based_on: art.bakery, art.lowpoly.prop, art.lowpoly.tiles, bakery.furniture, bakery.fabric, bakery.wood, disc.bakery-slots
tags: display shelf, armchair, tea table, toy basket, upholstery, slots, storage, recipes
leads: Should shelf slots be sized from the largest plush in the set, or each plush be scaled to fit a fixed slot?

The first furniture made to go with the plush toys, in the approved cottage chair and table's language: honey wood, ivory turned feet and scalloped edging, heart cut-outs, broad gingham and stripes. A two-by-two open display shelf, an upholstered armchair with a SeatAnchor, a small round pedestal tea table, and an open woven toy basket with a gingham liner whose pad sits high enough for a toy's face to show. Each has named slots on a real surface (cubby floors, tabletop, basket pad), so plushies and pastries are placed by name. Prototypes for review: the user has not approved them.

## disc.plush-walk | A walk solved from the feet keeps planted feet still
kind: discovery
topic: Discoveries
depth: 3
parent: disc.plush-review
scope: cozy_bakery
sources: experiment: scripts/build_plush.py on bear, rabbit and fox, three loops each, Blender 5.3, 2026-12-21 ; repo:lowpoly/rig.py
based_on: art.lowpoly.rig, bakery.plush_gait, bakery.plush_shape, art.plush.walkers
answers: PL2: Do a walking plush's planted feet stay put over three loops at the matched travel speed?
tags: foot sliding, foot plant, stride, travel speed, walk loop, knee bend, short legs, animation test
leads: Do planted feet still look planted in Studio when the server moves the toy and the client interpolates it?

Tested in Blender, not in Studio. Moved over the ground at each clip's own speed for three loops, a flat sole drifted at most 0.0001 studs and a rolling one at most 0.0002 studs a frame; the first and last keys match exactly, no sole sank, and no mitt entered the body. The speeds to move the toy at (height 2.6 studs) are bear 0.535, rabbit 0.673 and fox 0.746 studs per second, with walks of 1.133, 0.933 and 0.9 seconds. Speed and playback rate must change together or the feet slide. Two faults needed real fixes, not looser limits. The bear's resting mitts were 0.072 studs inside its tummy, so the arms were bowed outwards. Plush legs are so short that a normal step bent the knee up to 128 degrees; shorter steps, a lower lift and some hip twist made it read as a toddle. A knee bent to about 80 degrees still folds visibly.

## disc.plush-clip-reuse | One skeleton and one walk fit bear, rabbit and fox
kind: discovery
topic: Discoveries
depth: 3
parent: disc.plush-review
scope: cozy_bakery
sources: experiment: the bear's Walk and Idle played on the rabbit and fox rigs, Blender 5.3, 2026-12-21 ; repo:lowpoly/rig.py
based_on: art.lowpoly.rig, bakery.plush_rig, art.plush.walkers, bl.actions
answers: PL3: Does one skeleton with one set of clips fit bear, rabbit and fox without retargeting?
tags: shared rig, retargeting, clip reuse, species, ear bones, tail bone, compatibility
leads: How far can a new species' leg length differ before the shared walk needs its own version?

Yes, in Blender. The three rigs have the same 16 upright bones and only the ear and tail positions differ, so the bear's Walk and Idle pass every test on the rabbit and fox. The price is small: the longer feet (rabbit 1.14 times, fox 1.08 times the bear's) raise the slide while rolling over the toe from 0.0001 to about 0.0035 studs a frame, and the rabbit's sole dips 0.005 studs. Each species still has its own walk, for character rather than need. Body movement is keyed in studs, so a toy of another height needs its clip scaled. No Studio test yet.

## disc.action-slot | An Action from another rig can silently not play
kind: discovery
topic: Discoveries
depth: 4
parent: disc.plush-clip-reuse
sources: experiment: the bear's Action assigned to the rabbit's armature by script, Blender 5.3, 2026-12-21
based_on: bl.actions, art.lowpoly.rig
tags: blender, action slot, animation_data, script, silent failure, clip reuse
leads: Should every clip test first assert that the pose changes between two frames, so a clip that never played cannot pass?

In Blender 5 an Action holds slots, one per animated thing, and assigning an Action by script only picks a slot whose name matches the object. Given the bear's Action, the rabbit's rig stood still with no error: the Idle test even passed, because a toy that never moves has no slide and no seam. The clue was a bob and foot lift of exactly 0. Naming the slot after the target object, or setting animation_data.action_slot, made it play. A test that measures motion must also check that there is motion.

## disc.plush-review | The first plush set in Blender: readable, but the user found it too simple
kind: discovery
topic: Discoveries
depth: 2
parent: disc.bakery-test
scope: cozy_bakery
path: references/plush-views.jpg ; references/plush-walk-cycle.jpg ; references/plush-furniture-views.jpg ; references/plush-room.jpg ; games/cozy_bakery/room.json
sources: experiment: contact sheets in colour and grey and one staged room, 2026-12-21 ; repo:references/plush-room.jpg
based_on: bakery.plush, bakery.plush_set, art.contact-sheet, art.room-scene, art.plush.walkers, art.plush.decor, art.bakery.plush-furniture
answers: PL9: Can all six first plushies be told apart in a small grayscale thumbnail?
tags: style review, plush, furniture, thumbnail, greyscale, contact sheet, room, prototype
leads: Does the user approve this plush and furniture look, and what would they change before more species are made?

Six plushies and four furniture pieces, staged with six baked goods and the approved chair and table: 20 items (two toys twice), 23,210 triangles, no two items cutting into each other. Triangles: bear 1,900, rabbit 2,052, fox 2,000, narwhal 974, penguin 942, cat 1,096, shelf 1,240, armchair 1,198, tea table 1,086, basket 1,176. In grey 64 px thumbnails, judged by Claude, all six can be told apart by outline: round ears, long ears, pointed ears with a tail, horn, egg with flippers, loaf with ears. The penguin is the weakest, because its face panel is mostly colour. All walkers fall inside the brief's nine body ratios. The user then judged the plushies too simplistic and mechanically animated (bakery.plush_refine), so the pictures of this first set are a counterexample for walking toys, not a template. The shelf toys and the furniture were not judged one by one and are still not approved. Only the plain teddy was imported into Studio (disc.plush-avatar-setup).

## disc.plush-slots | Slot sizes that fit the plush set, and two that did not
kind: discovery
topic: Discoveries
depth: 3
parent: disc.plush-review
scope: cozy_bakery
sources: experiment: ray casts round every slot, then real toys and pastries placed on them, 2026-12-21 ; repo:recipes/bakery_plush_shelf.py ; repo:recipes/bakery_tea_table.py ; repo:recipes/bakery_toy_basket.py
based_on: bakery.plush_shelf, bakery.toy_basket, bakery.tea_table, disc.bakery-slots, art.bakery.plush-furniture
answers: PL7: Which stud sizes let every decorative plush, horns and ears included, fit its shelf slot?
tags: slots, shelf, plush display shelf, plush shelf, cubby, toy basket, tea table, round tea table, narwhal, penguin, sleeping cat, fit, clearance, attachment, ray cast
leads: How big a slot does a walking plush need when it sits or stands on furniture in the game?

A cubby 1.95 wide, 1.75 high and 1.7 deep holds every decorative plush: narwhal 1.73 x 1.59 x 1.33 (horn included), penguin 1.59 x 1.29 x 1.15, cat 1.59 x 1.42 x 0.90 studs (width, depth, height; fifth versions). Placed by their pivots in all four cubbies, on the shelf's top, the armchair's cushion, the tea table and in the basket, none cut into anything. Two first drafts failed only once real items were placed. The tea table at 2.9 studs wide let three pastries cut into each other; at 3.2 studs, with slots 0.84 from the middle, pastries up to 1.4 across stay apart. The basket's pad lay about 1.1 studs below the rim and hid the toys; raised 0.43, a penguin's face looks over the edge, while the low sleeping cat still shows only its back. Measure slots with the real items, not with free space alone.

## disc.one-blender | Parallel Blender renders took down an 8 GB Mac
kind: discovery
topic: Discoveries
depth: 2
parent: disc.studio-bakery
sources: observed: screen session crashed during four parallel Blender renders plus subagents' Blender jobs, load average 78, 2026-12-21 ; experiment: the same kinds of jobs run one at a time with nice -n 15 on the same machine
based_on: blmcp.cli, art.build-prop, llm.budget
tags: protocol, headless blender, memory, parallel, subagents, crash, laptop, render queue
leads: Should the build scripts take a shared lock so a second Blender waits instead of starting?

Protocol: on this user's laptop (8 GB of memory) run one background Blender at a time, counting every subagent's jobs together, with `nice -n 15`. Four parallel renders of a 150-frame video at 960 x 480, on top of other agents' builds, crashed the window server and lost two agents' progress. Run one after another, the same work was quick: two 1,600 px pictures of a 20-item room in about 13 seconds, a contact sheet in a few seconds, 18 export checks in under a minute. Ask before rendering video, and give several subagents Blender work only one after another.

## disc.plush-avatar-setup | Avatar Setup rigged the teddy cleanly, and Roblox's stock walk works on it
kind: discovery
topic: Discoveries
depth: 3
parent: disc.plush-review
scope: cozy_bakery
path: references/plush-teddy-studio-walk.jpg
sources: experiment: auto_setup_avatar (Development, front fixed to -Z) on the plain teddy in build experiments, then a server playtest with stock animations 16562332340 (walk) and 16562317918 (idle), 2026-12-21 ; repo:references/plush-teddy-studio-walk.jpg
based_on: rbx.avatar-setup, art.build-plush, art.plush.walkers, disc.plush-walk, rbx.anim.playback
answers: Does Avatar Setup rig the walking teddy cleanly, with no neck, short limbs and overlapping closed parts, and does a standard R15 walk look right on it? ;; Does running Avatar Setup from the MCP save new assets to the account, or only place a model in the open place?
tags: avatar setup, R15, automatic rigging, stock animation, walk, idle, npc, teddy bear, foot sliding, WalkSpeed, asset count
leads: Do the rabbit's long ears and the fox's tail survive Avatar Setup as cleanly as the teddy did? ;; What moves a small NPC steadily below about 1.5 studs per second, where Humanoid WalkSpeed falls short?

The plain teddy (1,900 triangles, 22 separate closed pieces, no neck, no mouth) became a complete R15 character on the first try, although the specifications warn against such bodies. Colours, size and face were kept, and eight frozen moments of the stock walk showed no tears or holes. The cost: 15 body meshes, 15 cage meshes and one texture, all new asset ids besides the uploaded model, and 2,638 triangles, because the body is cut into 15 capped parts. The stock walk is a brisk 0.625 second loop that fits a speed of 1.205 studs per second. Humanoid movement was unreliable when slow: WalkSpeed 1.2 gave 0.3 to 0.7, while 1.7 and 3 were exact. Setting the track's speed each frame to real speed divided by 1.205 kept a flat foot within 0.01 studs at the median and 0.08 at worst; a fixed rate slid up to 0.3. The supplied AnimateScript is a LocalScript, so an NPC needs its own server script. Ears and tail do not move by themselves.

## bakery.plush_refine | The user's plush refinement brief: sculpted, not assembled
kind: research
topic: Plush and companion furniture
depth: 5
parent: bakery.plush_walk
scope: cozy_bakery
sources: user:refinement brief pasted in chat, 2026-12-21
based_on: bakery.plush_look, bakery.plush_gait, bakery.plush_shape, disc.plush-review
tags: plush, refinement, user feedback, acceptance criteria, sculpt, toddle, walking plush, bear, rabbit, fox
answers: Does the user approve this plush and furniture look, and what would they change before more species are made?

The user's verdict on the first plushies: recognisable, but too simplistic and mechanically animated. These are requirements for every walking plush. Model: each species has its own head silhouette, cheeks, muzzle, ear shape, torso proportions and paw shape; belly and face markings are part of the surface, not stuck-on shapes; eyes modestly larger and better placed; a little embroidery or felt (withdrawn for walking toys by bakery.plush_canon: no visible stitching); broad illustrative shading, matte cloth, rounded volumes, an original accessory per species where it fits; low triangle count without losing the outline. Walk: planted feet, weight transfer, slight knee compression, short strides, relaxed opposing arms, controlled head and torso, delayed motion in ears, tail and accessory. Not allowed: robotic synchronisation, excessive bouncing, marching, foot sliding, a visible loop jump. Each species gets a subtle personality on one compatible rig. Order: finish and show the bear first (neutral views, walk sheet, side view moving over the ground), then the others. Larger eyes replace the first brief's 0.04-0.07 of head width; the check now allows 0.10, which is Claude's reading of "modestly".

## disc.plush-toddle | What turned the mechanical walk into a toddle
kind: discovery
topic: Discoveries
depth: 4
parent: disc.plush-walk
scope: cozy_bakery
path: references/plush-bear-walk-cycle.jpg ; references/plush-bear-stroll.gif ; lowpoly/rig.py
sources: experiment: scripts/build_plush.py on the bear, Blender 5.3, 2026-12-21 ; repo:lowpoly/rig.py
based_on: bakery.plush_refine, art.lowpoly.rig, art.build-plush, disc.plush-clip-reuse
tags: walk cycle, toddle, weight transfer, balance, secondary motion, overlap, spring, knee, loop seam, validation, animation test
leads: Do the bear's ear, tail and scarf springs still read at the size a player sees them? ;; Can the toddle be transferred to the R15 rig that Avatar Setup makes, where ears, tail and scarf have no joints?

Measured in Blender on the bear, not in Studio. Weight: the pelvis moves over the standing foot and lingers there, and the feet have a real flat sole (an early draft touched the ground at a single point). In the worst one-footed frame the middle of the toy is now 0.021 H outside the sole's edge. Parts turn round on different frames: body turn 2, arms 4, scarf 6, tail 10, body shift 12, elbow 13 (of 36). Follow-through comes from a damped spring solved per harmonic, so it loops exactly. Limits now enforced by check_clip for every walk: middle of the toy under 0.05 H outside the standing sole, bob 1-3% of H, knee change of speed at most 20 degrees a frame, restart no harder than 1.05 times the rest of the loop. The one-skin bear gives 0.021, 1.7%, 15 and 0.72, with no slide. A steep push-off (14 degrees) creased the short boot of a leg, so it is now 8, with a slightly lower lift. Less crouch looked tempting, but a pelvis 0.0025 H higher let the leg run out and the knee snapped by 30 degrees while every older check still passed. The clip's slide and seam also pass on the rabbit and fox. Moving speed was 0.461 studs per second at 2.6 studs tall. The user then asked for shorter, lower steps and a quieter head; the current numbers are in disc.plush-canon.

## disc.plush-sculpt | One sculpted head beats a ball with parts, and look at the back of it
kind: discovery
topic: Discoveries
depth: 3
parent: disc.plush-review
scope: cozy_bakery
path: lowpoly/plush.py ; recipes/plush_walk_bear.py
sources: experiment: contact sheets in colour and grey of the resculpted bear, 2026-12-21 ; repo:lowpoly/plush.py
based_on: bakery.plush_refine, art.lowpoly.plush, art.contact-sheet, art.plush.walkers
tags: sculpt, head, muzzle, cheeks, silhouette, plush, bear, triangles, back view
leads: Which head outlines would tell a rabbit and a fox from the bear with the ears hidden?

The bear's head is one surface of 14 rings with bumps for muzzle, low cheeks, chin, brow and eye hollows; the cream muzzle is its first rings in another colour, so nothing is stuck on. The head form carried over into the one-skin bear (disc.plush-one-skin), which replaced the separate body and dropped the stitched eyebrows; the whole toy is 2,390 triangles of a 2,500 ceiling, so another species must save elsewhere before it adds detail. Its muzzle is 0.42 of the head's width, above the first brief's proposed 0.20-0.35; the user kept that width and asked only for less depth, so the check now allows 0.42. A dent in the back of the head survived several front-view rounds: the bump formula took the point exactly opposite the muzzle as being at it. Players mostly see a walking companion from behind, so check the back in every round.

## art.gif | PNG frames to GIF without extra tools (scripts/gif.swift)
kind: artifact
topic: Our toolkit
depth: 5
parent: art.build-plush
path: scripts/gif.swift
sources: repo:scripts/gif.swift
based_on: art.build-plush
tags: gif, animation preview, frames, macos, swift, video
leads: Would an MP4 made with macOS's own video tools be smaller and smoother than the GIF?

`swift scripts/gif.swift <frames folder> <out.gif> [longest side]` joins numbered PNG frames into a looping GIF that plays at 30 frames per second, using only what macOS ships. GIF time counts in hundredths of a second, so frames last 3, 3 and 4 hundredths in turn. A 108-frame walk at 600 pixels wide is about 2 MB. Made for the --stroll frames of the walking plushies, because this Mac has no ffmpeg or Pillow.

## bl.mesh.organic | Joining limbs to a body: blending, controlled retopology and weights
kind: research
topic: Blender rigging
depth: 1
parent: bl.rig
sources: Blender manual: Remeshing (voxel remesh, QuadriFlow) ; https://iquilezles.org/articles/smin ; https://create.roblox.com/docs/art/modeling/rigging ; https://create.roblox.com/docs/resources/beyond-the-dark/custom-characters ; https://www.tech-artists.org/t/feedback-on-edgeflow-before-i-jump-in-to-rigging/10511 ; https://www.tripo3d.ai/blog/collect/tips-for-creating-topology-for-low-poly-game-characters-vwnumirfcea
based_on: bl.rig.deform, bl.rig.influences, bl.decimate, bl.mesh
tags: smooth minimum, metaball, boolean, voxel remesh, quadriflow, retopology, edge loops, skin weights, shoulder, hip, neck, organic
leads: Would a data transfer of weights from a hand-made low skin to a new species' skin keep its joint loops clean? ;; How many loops does a low-poly plush elbow or knee need before more stop showing at game distance?

Ways to turn separate volumes into one body, and what each costs. Joining or a boolean leaves a hard crease and arbitrary triangles at the joint. A voxel remesh gives one surface but an even density everywhere, and it discards UVs, weights and colours. QuadriFlow makes quads, but where its loops run depends on a seed, so a loop at the elbow cannot be promised. Subdivision hides the faults and spends the triangle budget. The alternative is to separate form from topology: describe each part as a distance field, mix neighbours with a polynomial smooth minimum (its k is the width of the blended band; the result depends on the order of mixing), and lay a designed quad net on that surface. For bending, practitioners put extra closed loops at shoulder, hip, neck, elbow and knee so the joint does not collapse; no source found gives a standard loop count or weight falloff, so those must be measured. Roblox allows at most four bone influences per vertex and wants the model in a neutral pose.

## bakery.plush_body | The user's body brief: one lovingly sewn, squeezable stuffed animal
kind: research
topic: Plush and companion furniture
depth: 6
parent: bakery.plush_refine
scope: cozy_bakery
sources: user:cohesive body brief pasted in chat, 2026-12-21
based_on: bakery.plush_refine, bakery.plush_look, bakery.plush_shape, art.plush.walkers
tags: plush, bear, walking plush, user feedback, acceptance criteria, anatomy, continuous surface, eyebrows, belly panel, neck, shoulders, hips, feet, one skin
leads: Does the user approve the one-skin teddy, so the rabbit, fox and shelf plushies can get the same body? ;; Should shelf plushies also be one continuous skin, although they never bend?

The user's correction of the resculpted bear: its body still looked like an assembly of disconnected primitives. Requirements. Keep the teddy's identity, colours, scarf and overall proportions. No eyebrows at all. Shoulders blend into the torso, thighs into the hips, and each foot is an extension of its leg, never a shoe-shaped object; no abrupt change of thickness between connected parts. The belly marking is a flush fabric panel following the torso, not a protruding sphere. The neck must look right without the scarf hiding it. Use mesh blending, controlled retopology and gradual skin weights, with enough joint topology to bend cleanly; do not just join intersecting meshes or subdivide heavily; stay low-poly and cartoony and keep the biped rig where practical. Subtle seams are fine (later withdrawn: bakery.plush_canon asks for no seam lines), visible intersections and detached-looking limbs are not. Approve nothing before looking at neutral and extreme walking poses from the front, side and three-quarter view. The user stated this for the bear; Claude takes it as the standard for later walking plushies too.

## art.lowpoly.sewn | One continuous stuffed body (lowpoly/sewn.py)
kind: artifact
topic: Our toolkit
depth: 4
parent: art.lowpoly.rig
scope: cozy_bakery
path: lowpoly/sewn.py
sources: repo:lowpoly/sewn.py
based_on: bl.mesh.organic, bakery.plush_body, art.lowpoly.plush, art.lowpoly.rig, bl.bmesh
tags: one skin, distance field, smooth minimum, fillet, quad net, edge loops, retopology, skin weights, shoulder, hip, neck, foot, belly panel
leads: Can the fox's full tail and the rabbit's long ears grow from the same net without breaking the triangle ceiling?

Builds a biped plush as a single closed mesh from ear to sole, in four steps. Form: distance fields for trunk, arm, thigh and foot, mixed with a smooth minimum so joints are fillets. Net: a hand-designed quad net in which the trunk's tube opens into loops of 10 (arms), 12 (legs), 16 (neck and tummy) and 8 (ears, tail) edges, and each limb continues its loop, so closed loops ring every joint. Fit: the net is evened out and pressed back onto the form, each vertex blending only with the parts it belongs to; ease() then rounds the armpits, seat and neck corner by plain averaging. Skin: weights are laid along the limbs and spread over the net's own edges, with extra rounds in the folds, then cut to four per vertex. biped(skull, rings, ears, tail, patch, long) returns the net, sew() makes the faces with tummy, muzzle, ear linings and soles as cloth panels of the same surface, round_off() gives a panel a smooth outline by adding one vertex on each edge where it meets other cloth, and weights() lets a separate piece bend with the cloth under it (the teddy no longer needs it). Another species supplies its own skull, face panels, ears and tail, a build (how thick chest, hips, belly, arm and leg are against the teddy's), the length of its feet, size of its paws, and where the ear leaves the head (ear_at). blade() with leaf() makes a long or pointed ear with a flush lining; brush() makes a round or full tail with a tip of another cloth, with twelve sides where it is thick. After the fit, no vertex of one leg may cross the middle, and sew() turns the skin right side out from its signed volume, because Blender's own outside test failed on a folded ear.

## disc.plush-one-skin | A designed net on a blended form made the teddy one stuffed animal
kind: discovery
topic: Discoveries
depth: 4
parent: disc.plush-sculpt
scope: cozy_bakery
path: references/plush-bear-views.jpg ; references/plush-bear-no-scarf.jpg ; references/plush-bear-poses.jpg ; lowpoly/sewn.py
sources: experiment: scripts/build_plush.py --poses, --export and --verify on the bear, Blender 5.3, 2026-12-21 ; repo:lowpoly/sewn.py ; repo:lowpoly/rig.py
based_on: bakery.plush_body, bl.mesh.organic, art.lowpoly.sewn, art.build-plush, disc.plush-toddle
tags: one skin, continuous body, shoulder, armpit, hip, crotch, neck, stretch, weight step, self-intersection, pose test, plush, bear
leads: Does Avatar Setup cut a one-skin toy into 15 parts as cleanly as it did the many-piece teddy, or does the closed skin show seams at the joints? ;; Do the one-skin teddy's normals and four-weight skin look the same after import into Studio?

The bear went from many overlapping closed pieces to one skin of 910 faces with no open edge and no face through another at rest; eyes, nose, smile and scarf stay separate. The toy was 2,426 triangles, below the 2,500 of the piecewise bear, and is 2,390 since its stitches were removed. The shared 17-bone rig and its walk still pass, all six exports match, and no limb runs into another part in any walk frame. What went wrong on the way: rows of vertices spaced evenly along an arm or ear bury themselves in the body on the inside of the bend, so rows must fan out from where the surface leaves the body; a wider blend at the neck raised a bump on the shoulder, while averaging the corner's own vertices removed the shelf; an arm close to the tummy webs to it unless each vertex knows which parts it may blend with. Measured in extremes (thigh 60, knee 80, arm 85 degrees): the largest weight change along an edge is 0.47, and under 0.6% of edges more than double. Those are short edges deep in the armpits, seat and instep that open like a gusset, up to 4.3 times. The limits in check_skin (0.6, 1%) were set from this bear by looking at the renders, not from a published standard. Not clean: with arms raised 75 degrees and the head tilted, one mitt goes into the cheek, a pose no clip uses. Seen in Blender only. The user took its render as the approved baseline for the final polish (disc.plush-canon).

## bakery.plush_canon | The user's style lock: this teddy is the reference for every walking plush
kind: research
topic: Plush and companion furniture
depth: 7
parent: bakery.plush_body
scope: cozy_bakery
sources: user:final refinement and style lock brief pasted in chat, 2026-12-21
based_on: bakery.plush_body, bakery.plush_refine, bakery.plush_look, bakery.plush_gait, art.plush.walkers
answers: Does the user approve the one-skin teddy, so the rabbit, fox and shelf plushies can get the same body?
tags: plush, bear, teddy, walking plush, canonical, style lock, reference, user feedback, acceptance criteria, muzzle, stitching, belly panel, ear lining, walk cycle, wave, cheer, species silhouette, rabbit, fox
leads: Which outline, ears, tail and gait accent should the rabbit and the fox get on the teddy's construction, so neither reads as a recoloured bear?

The user took the one-skin teddy as the approved baseline, asked for one last controlled polish, and made the result the visual, anatomical, rigging and animation reference for the whole walking collection. Keep: oversized rounded head, chubby torso, distinct padded arms and legs, compact paws, mint scarf, warm palette, small dark button eyes, no eyebrows. Remove all visible stitching: the belly cross, paw marks and seam lines, with nothing put in their place. Muzzle: shallow, softly rounded, growing out of the cheeks, cream with a small brown nose and simple mouth, judged from the side and three-quarter view. Ear linings and belly have smooth outlines that follow the surface. Blend only where parts meet; do not smooth the body into a generic humanoid. Shading stays matte and illustrative: no fur, noise or gloss. Walk: a short-legged upright toddle with short steps, relaxed opposing arms, slight knee give, real weight transfer, a stable head and restrained scarf motion; no marching, kicking, big bounce, robotic timing or foot sliding. Waving and raising both arms are separate clips, never part of the walk. Any change that makes it less cute or alters its identity is rejected. Future animals get their own species silhouettes on this construction; recolouring the bear is not enough. Priorities: charm, one plush construction, animation quality, Roblox performance.

## disc.plush-canon | The canonical teddy in numbers, and what was tried and rejected
kind: discovery
topic: Discoveries
depth: 5
parent: disc.plush-one-skin
scope: cozy_bakery
path: references/plush-bear-views.jpg ; references/plush-bear-no-scarf.jpg ; references/plush-bear-poses.jpg ; references/plush-bear-walk-cycle.jpg ; references/plush-bear-walk.gif ; references/plush-bear-stroll.gif ; references/plush-bear-gestures.gif ; games/cozy_bakery/style.json
sources: experiment: before and after renders, scripts/build_plush.py --poses, --around, --stroll, --export and --verify, scripts/style_check.py, Blender 5.3, 2026-12-21 ; repo:recipes/plush_walk_bear.py ; repo:lowpoly/rig.py ; repo:lowpoly/sewn.py
based_on: bakery.plush_canon, disc.plush-one-skin, disc.plush-toddle, disc.plush-sculpt, art.lowpoly.sewn, art.lowpoly.rig, art.build-plush, art.style-check
tags: canonical teddy, reference values, rejected approaches, muzzle depth, panel outline, walk parameters, stride, foot lift, head stability, wave, cheer, scarf clearance, plush, bear, rabbit, fox
leads: Do Wave and Cheer blend cleanly out of Idle and back when Studio plays them? ;; Should the shelf plushies lose their stitched marks too, now that the walking collection has none?

Compared with the approved baseline the outline from the front is the same (overlap 0.998; side 0.949, only the shallower muzzle), colours moved by 0.01, size is unchanged and the toy is 2,390 triangles. The muzzle bump went from 0.082 to 0.066 of the height and from a steep to a soft falloff; panel outlines got one curved vertex per edge. Walk, before and after: step 0.132 to 0.108 H, foot lift 0.025 to 0.017 H, thigh swing 34 to 28 degrees, arms 30 to 24, scarf 14 to 8, head turn against the ground 5.8 to 3.3; bob 1.4% of H, balance 0.018 H, no slide of a standing foot, 34 frames, 0.393 studs per second. Two new clips, Wave (78 frames) and Cheer (72), start and end on Idle's first pose. All four clips have no limb in the body and no scarf in the skin or arms, and all ten exports match. The new scarf test found a real fault: raising both arms swells the chest into the scarf's ends, so in Cheer the ends swing 8 to 11 degrees outwards. The export check had a fixed list of two clips and would have missed the new ones; it now reads the clips from the file. Rejected: eyebrows; stitches and drawn seams; a steep, projecting muzzle, and one so flat (0.056) that the face lost its snout; piecewise bodies and voxel remesh; a wide neck blend (bumps the shoulders); easing the ear base (mushroom ear); a wide hole under the ear (flattens the head); arms raised past about 60 degrees with a tilted head (mitt in the cheek). Known and left: a faint crease on the head under each ear, there in the baseline too. Seen in Blender only, not in Studio.

## disc.vgroup-loop | Copying vertex groups onto an object that shares the mesh never ends
kind: discovery
topic: Discoveries
depth: 3
parent: disc.plush-review
sources: experiment: scripts/build_plush.py --around, first draft, stopped after two minutes and sampled, Blender 5.3, 2026-12-21 ; repo:scripts/build_plush.py
based_on: art.build-plush, blmcp.cli
tags: blender, vertex groups, shared mesh, linked duplicate, endless loop, hang, script, turntable
leads: Which other per-object lists in Blender really live on the shared mesh data and grow while a script loops over them?

Group names belong to the mesh, not to the object. A script that made a linked copy of a rigged toy and ran `for g in toy.vertex_groups: copy.vertex_groups.new(name=g.name)` added each new group to the very list it was reading, so it ran at full processor load without an error and without drawing a frame. A linked copy already has the groups, so add none. To show one pose from several sides at once, freeze the posed mesh into still copies per frame, as --poses, --stroll and --around do: 34 frames with four views took 8 seconds.

## bakery.plush_species | The user's species rules: what makes the rabbit a rabbit and the fox a fox
kind: research
topic: Plush and companion furniture
depth: 8
parent: bakery.plush_canon
scope: cozy_bakery
sources: user:species refinement brief pasted in chat, 2026-12-21
based_on: bakery.plush_canon, disc.plush-canon, art.plush.walkers, bakery.plush_gait
tags: plush, rabbit, fox, species rules, silhouette, grayscale, ears, cheeks, hind paws, cotton tail, bow, muzzle, brush tail, paw markings, gloves, boots, bandana, secondary motion, user feedback, acceptance criteria
leads: Which one or two shapes would carry the next species in a grey outline, seen from the front?

After seeing the first one-skin rabbit and fox the user asked for a refinement of each, not a redesign. Rabbit: ears slightly thicker and rounder with softer tips, subtly fuller cheeks, slightly larger padded hind paws; keep the uneven ears, lavender bow, cream colouring and cotton tail; ears move gently and late in the walk. Fox: soften the angular head outline and the ear tips; a more natural muzzle that is part of the cheeks; a fuller, rounder, organically curved tail; dark paw markings that belong to the limb and never look like separate gloves or boots; keep it clearly a fox, with its blue bandana. For the collection: shared visual rules, but no identical body proportions forced on every animal; each species must be nameable from its grey silhouette alone; each gets subtle secondary animation of its own, while feet keep natural contact, steps stay short and the walk stays a gentle upright toddle. Still ruled out: stitching, eyebrows, realistic fur, more accessories, needless geometry. Check the bending in neutral, walking, waving and reaching poses, and keep the charm that is there.

## disc.plush-species | Rabbit and fox in numbers: values, motion and what was rejected
kind: discovery
topic: Discoveries
depth: 9
parent: bakery.plush_species
scope: cozy_bakery
path: references/plush-rabbit-views.jpg ; references/plush-rabbit-poses.jpg ; references/plush-rabbit-walk.gif ; references/plush-rabbit-stroll.gif ; references/plush-rabbit-cheer.gif ; references/plush-fox-views.jpg ; references/plush-fox-poses.jpg ; references/plush-fox-walk.gif ; references/plush-fox-stroll.gif ; references/plush-fox-wave.gif ; references/plush-walkers.jpg ; references/plush-walkers-grey.jpg ; references/plush-walkers-outline.jpg
sources: experiment: before and after renders, scripts/build_plush.py --poses, --sheet, --around, --stroll, --export and --verify, scripts/style_check.py, scripts/contact_sheet.py --grey and measured outlines of bear, rabbit and fox, Blender 5.3, 2026-12-21 ; repo:recipes/plush_walk_rabbit.py ; repo:recipes/plush_walk_fox.py ; repo:lowpoly/sewn.py ; repo:lowpoly/rig.py
based_on: bakery.plush_species, bakery.plush_canon, disc.plush-canon, art.plush.walkers, art.lowpoly.sewn, art.lowpoly.rig, disc.plush-clip-reuse, art.contact-sheet, disc.plush-dye
answers: Which outline, ears, tail and gait accent should the rabbit and the fox get on the teddy's construction, so neither reads as a recoloured bear? ;; Can the fox's full tail and the rabbit's long ears grow from the same net without breaking the triangle ceiling? ;; What makes a new species readable at thumbnail size when it shares the bear's body and gait?
tags: plush, rabbit, fox, species silhouette, long ears, brush tail, cotton tail, hind paws, cheeks, muzzle, neckerchief, bow, gait accent, delayed ears, tail sweep, rejected approaches, approved, locked, one skin, outline overlap
leads: Does the user approve the look of the refined rabbit and fox, so their style baselines can be locked? ;; Which parts of a new species can be set by numbers alone, and which always need a look at the render?

Status: refined once on the user's brief, then approved by the user on 2026-12-21 and locked: the style check now holds their baselines. Tested in Blender, not in Studio. Both are one closed skin on the shared 17 bones; rabbit 2,480 and fox 2,496 triangles of 2,500, so there is no room left without saving elsewhere. H is the standing height.
Rabbit, before to after: ear half width 0.076 to 0.083 H and half thickness 0.043 to 0.056 H, with one more row so the tip is round; ear hollow filled at root and tip (it creased there); cheek swell 0.040 to 0.051 H; hind paw length 1.16 to 1.24 and width 1 to 1.07 times the teddy's. Fox: cheek points 0.050 H on a narrow spread to 0.034 H on a wide one; muzzle bump lower, so a small dip shows between eyes and snout; ivory panel rises over the cheeks; ears 0.232 to 0.256 H tall with round tips; tail radius 0.112 to 0.134 H, twelve sides instead of eight, two more rows, slight curl to one side; chest 0.92, hips 0.88, belly 0.92 of the teddy's.
Motion on the shared toddle: rabbit 30 frames, step 0.112 H, foot lift 0.022 H, bob 1.9%; its ears nod about 7 degrees, 0.15 s after the body, the folded one 25% more and 0.18 s after; they also hop late in Cheer. Fox 31 frames, step 0.118 H, bob 1.4%, body turn 6.5 degrees; the tail sweeps 11 degrees each way, 0.3 s behind the hips; ears nearly still. All four clips pass for both: no foot slide, nothing cuts into the body, all ten exports of each match. The teddy is unchanged.
Outlines, share of common area: front bear and rabbit 0.75, rabbit and fox 0.75, bear and fox 0.90; side 0.85, 0.73, 0.73. From the front only the ears tell fox from bear, from the side the tail and snout do.
Rejected on the way: gloves and stockings with a hard edge (user) and brown on the feet alone (both read as clothing); a tail curled far to one side (fills the gap at the neck, reads as a lump from the front); an ear cut straight across its end; a skin turned inside out by the folded ear; an ivory panel reaching far under the chin (its rows ran through each other at the neck); a bow and a bandana lying tight on the chest (the walk pushes the chest through them).

## disc.plush-dye | Soft colour changes on one skin: a tile that fades one cloth into another
kind: discovery
topic: Discoveries
depth: 5
parent: art.lowpoly.sewn
scope: cozy_bakery
path: lowpoly/palette.py ; lowpoly/plush.py ; games/cozy_bakery/palette_plush.json
sources: experiment: fox paws and ear tips with a hard panel edge and with the fade tile, Blender 5.3, 2026-12-21 ; repo:lowpoly/palette.py ; repo:lowpoly/plush.py ; repo:recipes/plush_walk_fox.py
based_on: art.lowpoly.sewn, art.lowpoly.plush, perf.palette, disc.bakery-materials
tags: palette, gradient, fade, dye, dip dye, paw markings, gloves, boots, texture tile, uv, shared texture, plush, fox
leads: Does the fade between two cloths survive Roblox's texture compression, or does it show bands? ;; Would a fade also suit the ivory end of the fox's tail and the shelf toys' markings?

A dark paw painted as its own panel ends in a line round the limb, and a line round a limb reads as a glove, sock or boot whatever its height. The palette now has a pattern kind "fade": one direction is the shade, as on a ramp, the other runs from the first cloth to the second, and both ends match the plain ramps, so the join to neighbouring faces is invisible. plush.felt(..., across=fn) says how far along the fade each vertex is; the fox uses height for hind paws and ears and the distance along the forearm for front paws, over about 0.12 H. It costs no triangles, no extra texture and no new material. Limits: the fade is only as smooth as the vertices are dense, so spread it over three or more rows. It took the last free tile in the bottom half of the plush sheet; every other pixel is unchanged, but the plush palette must be uploaded again before the fox is used in Studio, because an older upload has an empty tile there. First try, rejected: one rule for arms and legs, which painted a dark line across the hips.

## disc.blender-exit | A crashed Blender script still reports success
kind: discovery
topic: Discoveries
depth: 5
parent: art.build-plush
path: scripts/build_plush.py
sources: experiment: scripts/build_plush.py --stroll crashed on a removed constant and returned exit status 0, Blender 5.3.1, 2026-12-21 ; repo:scripts/build_plush.py
based_on: art.build-plush, blmcp.cli, gd.gates, disc.one-blender
tags: headless blender, exit status, silent failure, traceback, automation, gate, script, queue
leads: Do build_prop.py, contact_sheet.py, room_scene.py and style_check.py also need to fail loudly when they crash?

`blender -b --python x.py` prints a Python traceback and then ends with exit status 0, so a chain of commands that only looks at the status goes on as if the picture had been made. It was noticed because the folder of frames was empty. build_plush.py now catches the error, prints it and exits 1 (tested with a recipe that does not exist). For other scripts, put `--python-exit-code 1` before `--python`, and check that the output file is new. A related slip on the same day: a comparison sheet was started while a preview chain in the background was still rendering, so two Blenders overlapped for a moment. Start each one through a small wrapper that waits until no other headless Blender runs; a note alone did not prevent it.

## bakery.plush_static | The user's static plush brief: squishy collectibles with one dominant body
kind: research
topic: Plush and companion furniture
depth: 5
parent: bakery.plush_decor
scope: cozy_bakery
sources: user:approval of the walking trio and static plush brief in chat, 2026-12-21
based_on: bakery.plush_decor, bakery.plush_canon, bakery.plush_species, bakery.plush_look, bakery.plush_shelf
answers: Does the user approve the look of the refined rabbit and fox, so their style baselines can be locked?
tags: static plush, decorative plush, shelf plush, collectible, squishy, loaf, bean, narwhal, penguin, sleeping cat, axolotl, frog, seal, duck, piglet, hedgehog, static versus animated, acceptance criteria, triangle budget, pivot
leads: Does the user confirm the narwhal, penguin and sleeping cat as the style, so the axolotl, frog, seal, duck, piglet and hedgehog can be built? ;; Which palette and body shape suit each of the six remaining animals, so that no two share an outline?

The user approved the walking bear, rabbit and fox, locked their look and opened a second category. Static plushies are miniature collectible stuffed toys: exaggerated squishy proportions, a rounded bean or loaf outline, tiny button eyes, hardly any expression, soft matte shading, clean colour regions that belong to the species. Shared with the walkers: no eyebrows, no visible stitching, no face patch that sticks out or sits apart, no realistic fur. Different from the walkers: one dominant padded volume with small grown-in parts where needed, never a humanoid body or four full limbs; no rig, no clips, no NPC behaviour. Volume comes from geometry, markings from texture or material regions. Each animal has its own outline, palette (pastel or warm natural) and body shape; one sphere with different attachments is ruled out. Technical: about 300 to 1,000 triangles at first, then 800 to 1,500 as the target (bakery.plush_balance); few materials; a stable pivot at the bottom centre; must sit naturally on shelves, tables, cushions and display furniture.
The nine: narwhal, penguin, sleeping cat, axolotl, frog, seal, duck, piglet, hedgehog. The first three are calibration prototypes; the user found their second version too sterile (bakery.plush_charm) and the third melted (bakery.plush_balance). They are shown from front, side, top, three-quarter and as thumbnails; the other six wait until the user confirms the style.

## art.lowpoly.pod | One padded body for shelf plushies (lowpoly/pod.py)
kind: artifact
topic: Our toolkit
depth: 4
parent: art.plush.decor
scope: cozy_bakery
path: lowpoly/pod.py
sources: repo:lowpoly/pod.py
based_on: art.lowpoly.sewn, art.lowpoly.plush, bakery.plush_static, bl.bmesh
tags: static plush, one skin, star-shaped body, ray cast, distance field, grow, collar, padded, appendage, dome, rounded tip, face, eyes, contact patch, library
leads: Can the net be thinned where neither outline nor shading needs it, without going back to angular edges?

Builds a static toy as one closed mesh without bones, shape only. Pod(form, centre, pole, rings, sides): the form is a distance field of eggs and tubes, and each vertex is where a ray from the centre leaves it, so the net stays regular. rest() gives a flat contact patch. grow() carries the rim of a block of cells along a path as ear, wing, flipper, foot, tail or horn, with a narrow collar at its root so it stays a distinct padded part; a block of 3 x 3 cells gives twelve sides, which look round. pad() turns three or four hand-set points into an even path with a domed, stuffed tip. end() carries the open end of the body on as a tail; tip=None sews a flat end front to back, for a fluke. Face sets button eyes with two small lights, drawn mouths and lids and a small nose or beak. sew() copies the skin into the Prop; velvet.Look then paints it. Earlier tools that cut colour panels, stripes and blush into the net (mark, band, finer) are gone: paint no longer needs vertices.

## disc.plush-pod | Second version of the static plushies: clean volumes that became the structural baseline
kind: discovery
topic: Discoveries
depth: 5
parent: art.lowpoly.pod
scope: cozy_bakery
path: lowpoly/pod.py
sources: experiment: contact sheets in colour and grey, close-ups, a furniture scene and a mesh check of contact patch, pivot, pieces and crossings, Blender 5.3, 2026-12-21 ; repo:lowpoly/pod.py ; repo:recipes/plush_decor_narwhal.py ; repo:recipes/plush_decor_penguin.py ; repo:recipes/plush_decor_cat.py
based_on: bakery.plush_static, art.lowpoly.pod, art.plush.decor, disc.plush-one-skin, disc.plush-slots, art.room-scene, art.contact-sheet
tags: static plush, shelf plush, technique, shading, collar, contact patch, pivot, stripes, tail, narwhal, penguin, sleeping cat, structural baseline, sterile face, static versus animated
leads: Do the soft gradients round the grown parts look the same in Studio, or does its import change the normals?

The user judged this version too sterile, generic and understated (bakery.plush_charm), then, after a melted third version, named it the structural baseline again (bakery.plush_balance): its clear volumes and clean outlines are right, its plain face, thin limbs and grey-blue penguin were not. What it taught still holds for shape. A static toy needs about 40% of a walker's triangles (870 to 994 against 2,390 to 2,496), because no joint needs loops and the body is one row system. Worked: 18 to 20 sides round the body; a wide low mass with the head melting into it; eyes low and far apart; parts short and thick, close to the body; markings large enough to read at 64 pixels. The three outlines differ by plan and not only by attachments: teardrop with an upturned tail, pear on a wide seat, curled roll. All three can be told apart in the grey thumbnails (Claude's judgement).
Failed first: a part grown straight out of the net left dents across the next large cells, because their corner normals tilt with the part; a collar ring about 1.4 times the opening plus evening out the cells round it fixed that. Evening out after each part shifted the cells the next part looked for and twisted a toe, so it runs once, after the last one. Stripes narrower than a cell fell between the vertices or ran together, so stripes are pairs of rings. A form that only touches the floor rests on a point; sunk 0.05 of its size into the floor it gets a real patch, while snapping low vertices flat made spikes on flippers and toes. Fluke ends closed to one point became a cup with prongs from the side; they need a last thin row. Two small cream paws under the cat's chin read as teeth or a bow tie, so the tail goes there instead. Long thin flippers read as aeroplane wings.
The cat's tail presses a little into its side on purpose. Never uploaded.

## bakery.plush_charm | The user's charm brief: collectible squishy toys, not minimalist animal icons
kind: research
topic: Plush and companion furniture
depth: 6
parent: bakery.plush_static
scope: cozy_bakery
sources: user:charm brief for the static plushies pasted in chat, 2026-12-21
based_on: bakery.plush_static, bakery.plush_canon, bakery.plush_look, ref.bakery.cartoon
tags: static plush, decorative plush, shelf plush, shelf, narwhal, penguin, sleeping cat, axolotl, frog, seal, duck, piglet, hedgehog, charm, sterile, generic, squishy, cheeks, asymmetry, pastel gradient, blush, expressive face, collectible, tabby, curled cat, plump flippers, rounded feet, user feedback, acceptance criteria, triangle budget
leads: Which single feature makes players want to collect one of these toys?

The user rejected the second narwhal, penguin and cat as too sterile, generic and visually understated, and asked for much more charm, softness and collectible appeal within the static rules. Wanted: exaggerated squishy proportions, fuller cheeks, plumper bodies, soft rounded limbs, an outline that belongs to the species; subtle asymmetry; gentle pastel gradients; restrained blush; simple but expressive faces; broad illustrative shading. Not wanted: uniform primitive shapes with small parts attached mechanically, minimalist icons, realistic fur, noisy textures, many accessories. Narwhal: wider and squishier, plump flippers, softer tail. Penguin: shorter and chubbier, fuller cheeks, rounded feet. Cat: truly curled up, tail in a natural curve, puffy cheeks, organic tabby marks. Kept: no eyebrows, no stitches, matte cartoon cloth, static, no rig. Use geometry where it shows softness or character and colour change everywhere else. Visual appeal comes before a low triangle count. Read it together with bakery.plush_balance: the first answer to this brief went too far.

## disc.plush-charm | Third version of the static plushies: melted and overdone; only the face and blush survive
kind: discovery
topic: Discoveries
depth: 6
parent: disc.plush-pod
scope: cozy_bakery
path: references/plush-decor-compare.jpg
sources: experiment: seven render rounds in colour and grey and a furniture scene, Blender 5.3, 2026-12-21 ; user:static plush balance brief pasted in chat, 2026-12-21
based_on: bakery.plush_charm, art.lowpoly.pod, art.plush.decor, disc.plush-pod, disc.plush-dye, disc.plush-slots
tags: static plush, counterexample, melted, amorphous, overcorrection, gradient, overexposed, tuft, voxel, rejected approaches, face, blush
leads: How can Claude tell before showing a toy that a requested change has gone too far?

The user judged this third version a strong overcorrection (bakery.plush_balance): melted, amorphous, with too many gradients and overexposed highlights. Its body is a counterexample; its small face and blush were kept.
What it was: cheeks, limbs and tail melted into one field with wide fillets, the surface taken from a voxel grid and thinned, the head tipped 5 to 13 degrees, every body dyed from one pastel into a second, a curl of down on the penguin, 2,370 to 2,810 triangles. Claude had judged it charming; the user did not, so soft and squishy must not be read as melted.
Why it read as melted, in Claude's analysis: fillets of 0.05 to 0.2 of the body erased the line between parts; an irregular thinned mesh gave lumpy outlines; the dye changed colour where no part changed; the light ran up to near white.
Worth keeping from it: button eyes with two small lights, a small drawn smile, blush on the cheek, a cat whose chin rests on its tail with no gap inside the curl, blunt stripe ends, and flippers as thick as they are long.

## bakery.plush_balance | The user's balance brief: sculpted padded volumes, neither sterile primitives nor melted blobs
kind: research
topic: Plush and companion furniture
depth: 7
parent: bakery.plush_charm
scope: cozy_bakery
sources: user:static plush balance brief pasted in chat, 2026-12-21
based_on: bakery.plush_charm, bakery.plush_static, bakery.plush_canon, bakery.plush_look
tags: static plush, decorative plush, shelf plush, shelf, narwhal, penguin, sleeping cat, axolotl, frog, seal, duck, piglet, hedgehog, balance, structural baseline, padded volumes, local blending, distinct appendages, solid pastel, restrained blush, overcorrection, triangle budget, user feedback, acceptance criteria
leads: Does the user confirm the fourth narwhal, penguin and sleeping cat as the style for the other six animals? ;; What pose and one species feature suit each of the six remaining animals?

The user found the charm revision a significant overcorrection and made the version before it the structural baseline. Wanted: intentionally sculpted, clearly defined padded volumes, controlled rounding, blending only where parts meet; distinct limbs, recognizable animal proportions, clean outlines. Narwhal: compact rounded body, small padded flippers, a tail in proportion. Penguin: chubby and upright, wings and feet with a shape of their own. Cat: head, body and curled tail each recognizable, never one mass. Kept from the charm version: small expressive faces and subtle blush. Reduced: gradients, colour changes, overexposed highlights. Colour: mostly solid pastels with restrained tonal variation, in line with the approved animated plushies. Ruled out: rainbow gradients, exaggerated features, random tufts, heavy subdivision, melted geometry, stitches, eyebrows, rig. Budget: about 800 to 1,500 triangles, more only where the outline truly needs it. Method: compare versions side by side and keep the strongest traits of each; do not redesign everything again.

## disc.plush-balance | Clean volumes plus a small face: how the fourth static plushies were merged from two versions
kind: discovery
topic: Discoveries
depth: 7
parent: disc.plush-charm
scope: cozy_bakery
path: references/plush-decor-compare.jpg
sources: experiment: six render rounds, a three-version comparison, a furniture scene and a mesh check, Blender 5.3, 2026-12-21 ; repo:lowpoly/pod.py ; repo:recipes/plush_decor_narwhal.py ; repo:recipes/plush_decor_penguin.py ; repo:recipes/plush_decor_cat.py
based_on: bakery.plush_balance, art.lowpoly.pod, art.plush.decor, disc.plush-pod, disc.plush-charm, disc.plush-slots
tags: static plush, shelf plush, technique, structural baseline, padded, grown limbs, blush, solid colour, face, round feet, narwhal, penguin, sleeping cat, rejected approaches, pending review
leads: Which part of an approved shape should be frozen before its cloth is reworked?

From the second version: the regular net with grown parts, flush panels, bands and proportions. From the third: button eyes with two lights, drawn smiles and lids, cheek blush, the cat's chin on its tail and no gap inside the curl. New: a pair of soft cheeks in each head, blended over only 0.06; limbs about 1.5 times as wide as thick, ending in a rounded tip; a shorter, thicker narwhal tail; clearer dusk blue for the penguin; a haunch on the cat.
Values that worked: blend 0.03 to 0.07 between parts that must stay readable, 0.16 to 0.2 only inside one volume (head into body of the penguin, body into tail of the narwhal); light range low 0.22 to 0.33, span 0.4, as on the animated toys; blush at three quarters strength within 0.08 to 0.095 of the body length; 20 to 24 sides round the body and 8 round a limb.
Failed on the way: limbs with six sides look cut from wood; feet whose lowest vertex hangs in the air end in a point, so sink them and let the floor flatten them; refining the net after a panel is cut leaves bright nicks at its edge, so refine first; a drawn lid over coarse cells breaks where it dips under the skin; brow stripes on the cat broke up below about 0.04 width and were left out; 22 sides put no vertex on the penguin's middle and flattened the peak of its heart face, 24 did.
The cat's tail is pressed against body and chin on purpose, so skins overlap there, out of sight; the penguin's wings fold slightly into themselves at the armpit. The user took these models as the geometry baseline and asked for rounder edges and richer cloth (bakery.plush_soft); disc.plush-velvet has the result, and its painted markings replaced the cut panels described here.

## bakery.plush_soft | The user's softness brief: rounder edges, hand-painted velvet, shape and paint judged apart
kind: research
topic: Plush and companion furniture
depth: 8
parent: bakery.plush_balance
scope: cozy_bakery
sources: repo:knowledge/sources/plush-soft-brief/brief.md ; user:static plush softness brief in chat, 2026-12-21
based_on: bakery.plush_balance, bakery.plush_static, bakery.plush_canon, bakery.plush_look
tags: static plush, decorative plush, shelf plush, narwhal, penguin, sleeping cat, axolotl, frog, seal, duck, piglet, hedgehog, soft geometry, rounded silhouette, velvet, short pile, hand-painted, contact shading, warm and cool, tabby, user feedback, acceptance criteria
leads: Does the user confirm the fifth narwhal, penguin and sleeping cat as the style for the other six animals? ;; Should the approved walking plushies get the same painted cloth, or stay as they were approved?
answers: Should the shelf plushies lose their stitched marks too, now that the walking collection has none?

The fourth versions became the geometry baseline: refine, don't redesign, don't go back to melted shapes. Shape: controlled rounding of angular outline edges (penguin body, wings, feet; narwhal flippers and horn; cat face and tail) by local smoothing, chosen extra geometry and gradual curves, never by blending the whole mesh; every padded volume stays recognizable. Paint: the cloth was too flat and uniform. Wanted: a hand-painted, fabric-inspired treatment with broad tonal variation inside each region, slight warm and cool shifts, soft contact shade round joined volumes, restrained blush, gentle lights that stress roundness, the feel of matte velvet or short pile; any texture very faint and low-frequency. Ruled out: real fur, stitches, noisy pores, rainbow gradients, glossy reflections. Species: round distinct feet and wings on the penguin; a softened, slightly curved horn and recognizable flippers on the narwhal; organically curved tabby bands, a clear curled tail and a resting head on the cat. Match the approved walkers and the painting of the approved pastries. Static, unrigged, reasonably light. Every showing has a geometry-only and a textured render, so that shape and material problems are judged independently; the user asked to record that distinction (disc.shape-vs-paint).

## art.lowpoly.velvet | Hand-painted cloth: one small picture per toy, painted from its shape (lowpoly/velvet.py)
kind: artifact
topic: Our toolkit
depth: 5
parent: art.lowpoly.pod
path: lowpoly/velvet.py ; games/cozy_bakery/paint/ ; games/cozy_bakery/palette_decor.json
sources: repo:lowpoly/velvet.py ; experiment: baking three toys in about a second each, Blender 5.3, 2026-12-21
based_on: art.lowpoly.pod, art.lowpoly.plush, art.lowpoly.prop, bakery.plush_soft
tags: painted texture, bake, velvet, plush cloth, unwrap, uv, contact shading, ambient occlusion, tone variation, warm, cool, nap, blush, stripe, marking, numpy, 512, library
leads: Can several toys share one 1024 picture without losing sharpness on the face? ;; Does the painted cloth keep its soft edges after Roblox compresses a 512 picture?

Look(p, parts) is made after the last piece and before scaling; Prop.finish then unwraps the finished mesh and colours every texel from where it lies on the toy, in numpy, without a render. cloth(part, ramp, where) lays a solid cloth, its painted edge a few texels soft; stripe() paints a tapering band along a curve; glow() adds broad light or shade; blush() a soft cheek. The colour of a texel is a five-stop ramp whose dark end leans cool or rosy and whose light end leans warm, read by light from straight above, minus contact shade (40 short rays per corner and edge middle, joined by a quadratic), plus cloudy tone about a quarter of the body wide and a faint brushed nap. Eyes, nose and mouth keep the ramp they were made with. The unwrap is repeated with flatter islands until no texel is shared by two places. The picture is 512 x 512, about 140 kB as PNG, saved as games/<game>/paint/<Prop>.png and named in the export sidecar under `texture`; in Studio it goes on the MeshPart in place of the palette sheet.
Since 2026-12-24 it also prints small motifs on the cloth: gingham, flower, berry, bow and lavender sprig, each set by a point or an area on the skin (art.plush.decor-colors).

## disc.plush-velvet | Rounder outlines and painted velvet: how the fifth static plushies were made
kind: discovery
topic: Discoveries
depth: 8
parent: disc.plush-balance
scope: cozy_bakery
path: references/plush-decor-shape-paint.jpg ; references/plush-decor-compare.jpg ; references/plush-decor-views.jpg ; references/plush-decor-grey.jpg ; references/plush-decor-room.jpg
sources: experiment: six render rounds with and without paint, a mesh check and a furniture scene, Blender 5.3, 2026-12-21 ; repo:recipes/plush_decor_narwhal.py ; repo:recipes/plush_decor_penguin.py ; repo:recipes/plush_decor_cat.py
based_on: bakery.plush_soft, art.lowpoly.velvet, art.lowpoly.pod, art.plush.decor, disc.plush-balance, disc.plush-dye
tags: static plush, technique, rounded silhouette, dome, twelve sides, painted texture, velvet, contact shading, tabby, horn, flipper, wings, feet, rejected approaches, approved, locked
leads: How few sides round the body keep the outline soft at the distance players see a shelf from?

What made the edges soft: 28 columns round the body instead of 20 to 24, and twelve instead of eight round each limb, on the same forms; limb outlines drawn as a curve through a few points and closed with a dome of two or three rows, about 0.6 to 0.95 of the limb's half width high. Cutting no colour panels into the net any more pays for part of it: 1,326 to 1,956, 1,334 to 1,740 and 1,328 to 1,692 triangles. The budget was raised to 2,200 for that reason; it is Claude's number, not the user's.
What made it cloth: tone that changes over a quarter of the body, not over single faces; contact shade under wings, feet, horn and chin; shadows that change hue as well as value; markings with a soft painted edge. The flippers read as flippers once they swept back instead of straight out.
Failed on the way: an unwrap whose islands fold over themselves paints speckles of one part onto another, so count shared texels and unwrap flatter; a flat fluke closed to one middle point gets a pit in each lobe, so sew it front to back; eyes and beak in the contact-shade rays give lopsided smudges, so leave them out; an ear path that narrows too fast ends in a knob; a stripe running into the neck fold frays, so end it before the fold; three almost parallel back stripes still look ruled, so vary bow, length and start.
A dark spot on the penguin's crown in earlier previews was the shadow of the toy in the row above, not a fault of the model; preview rows now stand at different depths. The cat's tail presses into body and chin and the penguin's wings touch the body at the armpit; both overlaps are out of sight. Approved by the user on 2026-12-24; uploaded and seen in Studio on the stand, in customers' arms, on the machine and in the menus.

## disc.shape-vs-paint | Judge shape and paint apart: a geometry-only render beside every textured one
kind: discovery
topic: Discoveries
depth: 9
parent: disc.plush-velvet
path: references/plush-decor-shape-paint.jpg ; scripts/contact_sheet.py
sources: repo:knowledge/sources/plush-soft-brief/brief.md ; repo:knowledge/sources/furniture-brief/brief.md ; experiment: the same toys grey and painted under one light, 2026-12-21
based_on: bakery.plush_soft, art.contact-sheet, art.lowpoly.velvet
tags: review protocol, geometry problem, texture problem, geometry-only render, grey render, textured render, diagnosis, silhouette, shading, material, texture, quality check, every asset
leads: Can a script tell a shape fault from a paint fault by comparing the grey and the painted render?

A user requirement for plushies and furniture alike: show each asset twice, same view, same light, once as a plain grey mesh and once with its texture, and decide for each fault which side it belongs to. Fix it only there.
Shape faults (a geometry problem), visible in grey: an angular or lumpy outline, a limb that merges with the body, a pinched or blunt tip, a pit, a floating or crossing part, wrong proportions. They need vertices, a better curve or a different radius; paint cannot hide them.
Paint faults (a texture problem), visible only with the texture: flat uniform cloth, blurred or frayed marking edges, speckles, a seam, too much blush, shadows of the wrong hue, blown-out lights. They need a change in the paint or the unwrap; more triangles don't help.
Preview faults, visible in both but not in the model: a shadow cast by the neighbour, a light that is too strong. Render the asset alone before changing anything.
Before the split, each colour change moved vertices and each shape change moved colours, so every round of feedback risked both. With paint made from the finished shape, one can be frozen while the other is reworked.

## art.blender-queue | One headless Blender at a time, for every agent (scripts/blender_queue.sh)
kind: artifact
topic: Our toolkit
depth: 2
parent: art.build-prop
path: scripts/blender_queue.sh
sources: repo:scripts/blender_queue.sh ; experiment: three callers at once, highest number of Blenders alive 1, exit codes passed on, a dead owner's lock cleared, 2026-12-21
based_on: art.build-prop, blmcp.cli, disc.one-blender
tags: queue, lock, headless blender, background, memory, 8 gb, parallel agents, subagents, crash, protocol
leads: Should the queue also wait while free memory is low, not only while another Blender runs?

Parallel renders once crashed the user's 8 GB laptop, and the user wants several agents but only one Blender. Every agent therefore starts Blender through this script: it takes a lock directory, waits its turn (540 s, then exit code 3), runs at low priority and passes Blender's exit code on. A lock whose owner has died is moved away. The person's own open Blender window doesn't count and is left alone. The first version looked for a running Blender by searching all command lines and deadlocked on the shell of its own caller, because that text contained the words it searched for: match the start of the command, the program itself, not text anywhere in it.

## art.plush.decor-six | Shelf plush recipes, second set: axolotl, frog, seal, duck, piglet, hedgehog
kind: artifact
topic: Our toolkit
depth: 4
parent: art.plush.decor
scope: cozy_bakery
path: recipes/plush_decor_axolotl.py ; recipes/plush_decor_frog.py ; recipes/plush_decor_seal.py ; recipes/plush_decor_duck.py ; recipes/plush_decor_piglet.py ; recipes/plush_decor_hedgehog.py ; references/plush-decor-six-shape-paint.jpg ; references/plush-decor-six-views.jpg
sources: user:approval of the six in chat, 2026-12-24 ; repo:recipes/plush_decor_axolotl.py ; repo:recipes/plush_decor_frog.py ; repo:recipes/plush_decor_seal.py ; repo:recipes/plush_decor_duck.py ; repo:recipes/plush_decor_piglet.py ; repo:recipes/plush_decor_hedgehog.py
based_on: art.plush.decor, art.lowpoly.pod, art.lowpoly.velvet, bakery.plush_static, bakery.plush_soft, bakery.plush_balance, disc.plush-velvet
answers: What pose and one species feature suit each of the six remaining animals? ;; Which palette and body shape suit each of the six remaining animals, so that no two share an outline?
tags: axolotl, frog, seal, duck, piglet, hedgehog, shelf plush, static prop, recipes, blossom, mint, snow, lemon, plum
leads: Which cloths and painted marks suit Garden Frog, Picnic Duck, Shortcake Piglet and Flower Hedgehog on the approved meshes? ;; How long do the plushies' pictures stay dark on a phone that sees them for the first time, and is loading them ahead worth the memory?

APPROVED by the user on 2026-12-24 and locked (baselines in style.json); uploaded the same day (ids in game.json) and for sale in the game at 0.9 of their size. Six original static toys in the style of the approved penguin, narwhal and cat; each has its own body plan. Axolotl: broad flat head on the floor, three rounded gill plumes a side, tail curled to one side, 1,940 triangles. Frog: wide squat body, eye bumps that carry the eyes, four short feet, painted throat and back spots, 1,692. Seal pup: chest and head lifted, back slimming down to two hind flippers, 1,632. Duck: boat-shaped body, round head, folded wings, turned-up tail, padded bill, 1,768. Piglet: barrel on its tummy, folded ears, padded snout, stubby trotters, curled tail, 1,806. Hedgehog: half-oval coat of soft overlapping scales instead of spikes, pale tapering face, 1,494. All fit the 1.95 x 1.75 x 1.6 stud shelf opening. Five cloths were added to palette_decor.json: blossom (axolotl and piglet), mint, snow, lemon and plum; that makes 15 of at most 16 ramps. The builds take their cloths as parameters (skin, coat, down, light and so on), so Garden Frog, Picnic Duck, Shortcake Piglet and Flower Hedgehog can be painted on the same mesh with scripts/plush_decor_colors.py.

## art.plush.decor-sheep | Shelf plush recipe: the woolly sheep
kind: artifact
topic: Our toolkit
depth: 4
parent: art.plush.decor
scope: cozy_bakery
path: recipes/plush_decor_sheep.py ; references/plush-decor-sheep-shape-paint.jpg ; references/plush-decor-three-sheep.jpg
sources: user:request for and approval of the sheep plush in chat, 2026-12-24 ; repo:recipes/plush_decor_sheep.py
based_on: art.plush.decor, art.lowpoly.pod, art.lowpoly.velvet, art.plush.decor-six
tags: sheep, lamb, wool, puffs, shelf plush, static prop, recipe, snow, cream
leads: Which further designs could the sheep mesh carry?

APPROVED by the user on 2026-12-24 and locked (baseline in style.json); the model is uploaded (id in game.json), its plain white picture is not, because no design uses it. A round sheep resting on its tummy: snow wool, a smooth cream face under a woolly crown, ears hanging out to the sides, four stubby feet, a round tail. 1,974 triangles, 1.22 x 1.64 x 1.08 studs, one skin; it needs no new cloth.
The wool is not made of balls. The one skin swells into three rows of eight soft pads round the body, every other row half a pad on, and the paint puts a light shade in the hollows. Learned: four narrow rows read as a beehive or a caterpillar, three wide rows with pads about as long as wide read as wool. Each pad needs four columns and four rings of the net. Valleys must be round (a power above 1 on the sine), because sharp ones show as torn triangles.
APPROVED by the user on 2026-12-24, uploaded and in the game: three designs on the approved mesh. Ribbon Lamb: vanilla wool, white face, red ribbon in the groove behind the head and a bow on the crown. Strawberry Sheep: pink wool with a strawberry on every other puff. Lavender Sheep: lilac wool with lavender sprigs and a violet ribbon. The recipe takes ribbon, bow, berries and sprigs; Look.bow and Look.sprig are new in lowpoly/velvet.py; lilac, violet and vanilla are painted cloths in palette_decor.json. Learned: put each print on the middle of a puff, and the one for the front view on the smooth slope of the crown (41 degrees from the face), not on its top. A print needs wool two steps lighter than itself: violet buds vanished on plum and read on lilac.

## art.shape-paint | Grey and painted side by side (scripts/shape_paint.py)
kind: artifact
topic: Our toolkit
depth: 3
parent: art.contact-sheet
path: scripts/shape_paint.py
sources: repo:scripts/shape_paint.py
based_on: art.contact-sheet, disc.shape-vs-paint
tags: review, geometry-only render, grey render, textured render, comparison, labels, plush
leads: Should the furniture and building reviews use the same grey-above-painted sheet?

One command for the review the user asked for (disc.shape-vs-paint): each recipe is a column, and every chosen view (front, three-quarter, side, back, top, back-quarter) takes two rows, plain grey above and painted below, at one scale under the light of every plush picture. --max breaks the columns into blocks, --labels writes names above them. New toys go next to approved ones in the same render, so the comparison is fair.

## disc.plush-six | What six more static plushies taught about growing parts out of a padded body
kind: discovery
topic: Discoveries
depth: 9
parent: disc.plush-velvet
scope: cozy_bakery
path: references/plush-decor-six-shape-paint.jpg ; references/plush-decor-six-views.jpg
sources: experiment: eleven render rounds of six recipes, grey and painted, with the approved three rebuilt and compared by scripts/style_check.py, Blender 5.3, 2026-12-24 ; repo:recipes/plush_decor_hedgehog.py ; repo:recipes/plush_decor_piglet.py
based_on: art.plush.decor-six, art.lowpoly.pod, art.lowpoly.velvet, disc.plush-velvet
tags: static plush, technique, pole, collar, cells, scales, hedgehog, quills, chest, rejected approaches
leads: Can pod.grow choose its block of cells from the size of the seat, so that no recipe has to?

Rules found: (1) A part cannot grow out of the net's pole. The piglet's snout sat right on it and tore; tilt the pole to the forehead instead. (2) The block of cells must be about as large as the part's seat plus collar. A block much wider or taller than the seat leaves long stretched cells that show as a dent or a painted crease under a snout or bill. (3) A part on the middle line needs an even number of columns, or it sits half a column off. (4) Feet need body behind them: under an overhanging chin their root lands deep below the head and folds, so give the form a chest there. (5) Scales without spikes: let the form swell in rows that drop off at a lobed edge, |sin|, every other row half a lobe on, and put three rings of the net exactly at the drop and between; a plain cosine edge reads as knitted waves. A last small row of scales ends in a star on the rump, so stop earlier and leave it round. (6) Plumes and ears need a leaf outline, fullest in the middle; even tubes read as fingers. (7) A white toy needs the darker part of its ramp (low 0.16), or it loses its form in the light.
Adding cloths to the decor palette left the approved toys alone: all six approved plushies are the same in style_check, and the three painted pictures came out byte for byte as before.
