# Town villagers: shared standards

For the 15 villagers ordered on 2026-12-25. The order, in the user's words, is
`worktrees/integration/docs/orders/2026-12-25-town-villagers.md`: read all of it, it goes before this
page. Numbers marked PROPOSED are ours. Original designs only: no Animal Crossing character, outfit or name.

## The shared character style (user's correction, 2026-12-25: goes before everything else here)
Full words: `worktrees/integration/docs/orders/2026-12-25-villager-style-correction.md`. **The approved walking bear, bunny
and fox are the primary reference** (`recipes/plush_walk_bear.py`, `_rabbit`, `_fox`; pictures `references/plush-walkers.jpg`,
`plush-bear-views.jpg`). A villager looks like one of our plushies brought to life, by the same artist. **Approved by the user on
2026-12-25** as `references/villagers/style-comparison.jpg` (bear, bunny, fox, Mochi, Clover). Build every villager as Mochi and
Clover are built: `v.plush(...)` on the approved construction, `V.button_eyes`, `V.felt_nose`, `V.smile`.

Where the first order and this style differ, the style wins: black button eyes for all 15 (also Pickles and Fable, whose golden
and narrow eyes are dropped), Pickles' snout short, round and forward, Honey's cheeks a soft round head with painted cream patches, sleepy
or unimpressed told by the mouth, pose and clips.

Measured on the three, in shares of the standing height without ears (feet 0, crown about 1):
- **Eyes:** round, glossy black buttons (`plush.eye`, colour `button`), radius 0.0255 to 0.0265, one small cream highlight;
  0.121 to 0.128 from the middle, at 0.752 to 0.764. No iris, lid, lash, white or outline. Size within +-10%.
- **Nose:** small felt puff (0.03 to 0.047 half wide) at about 0.72. **Mouth:** a thin stitched line, two soft upward curves,
  about 0.09 to 0.10 wide, from 0.70 to 0.66. A muzzle is a flat cream oval swelling about 0.07 out of the face, never a snout
  that projects; fox and deer get a little more, never a beak or bill longer than its species needs.
- **Head:** one soft round former, half widths about 0.28 x 0.24 x 0.24, middle at 0.75; the cheeks are only a gentle fullness
  (0.034). No jowls, no blush discs with hard edges.
- **Body:** head sits straight on the shoulders, no neck shown; chubby arms ending in plain rounded paws, short thick legs,
  soft feet. The same body masses as the walkers, varied by the walkers' own range (`sewn.biped(build=...)`, 0.9 to 1.1).
- **Surface:** matte, one soft light over the skin, soft pastel colours of the plush palette, blocks with clean soft edges.

**Where each one differs:** ears, tail, paws, outline, fur colour, freckles, stripes and spots, clothing, embroidery, a simple
rounded hair tuft, scarf, hat, bag or glasses, and SMALL shifts of expression (eye distance and height, tilt of the head,
width of the smile, a soft faint blush). Sleepy is told by pose, clothes and clip, not by lids.

**Species anatomy (user, 2026-12-25; goes before the measured face above).** The style is a guideline, "not an identical facial
anatomy template for every species. Birds should have beaks, crocodiles should have snouts, and other animals should retain
their recognizable anatomical features in a simplified, cute form." Words: `worktrees/integration/docs/orders/2026-12-25-species-anatomy.md`.
- Birds (Waffles, Pudding): the bill or beak IS the mouth and the expression. No stitched smile under it, neither painted nor modelled.
- Pickles: a short, rounded snout that comes forward, nostrils on top, the mouth line along it; a ridged tail that shows.
- Bubbles: soft, fleshy gills with rounded branches. Fable: ears a little shorter, tips soft. Pudding: larger beak, round belly.
- Honey stays as she is. Outfits, colours and personalities stay for all.
- Every villager passes the inspection table before the user sees the final pictures: what makes this species (face, ears, tail,
  limbs, feet), is it there and right, does the grey front AND side outline name the animal, does anything belong to another species.

**Never again** (first Clover and Mochi, rejected): anime eyes with irises, heavy lids, lashes, long snouts, sculpted cheeks,
thin or human limbs, a visible neck, sharp hair locks, photographic knit or corduroy; anything like a generic mascot.

The user's five inspiration pictures teach individuality, clothing, patterns and palettes only, "not for changing our
established character proportions or facial style". Never take a character, colour scheme with markings, garment with its
pattern, or name from them or from any brand. The order's own designs already differ: keep to them.

## Set and skeleton
- Feet at z = 0, front to -Y, height without ears as the walking bear (`height=2.6`) within about 5%: the game scales every
  walking model by 1.4, so all stand alike beside the customers.
- One skeleton for all: the 17 bones of `lowpoly/rig.py`, same names and same rest pose, so that every clip and the
  game's code fit each of them. Tails, gills and long ears may add bones; nothing may depend on those.
- Shared code lives in ONE module, `lowpoly/villager.py` (owner: agent A). Everybody else imports it.
- Named from the grey outline alone: ears, tail, markings and clothes do that, not another face language.

## Clothes
- Modelled garments with thickness, standing off the body: hems, cuffs, collars, straps, plackets and buttons are
  geometry; embroidery, knit, check, corduroy, small flowers are painted, broad and simple like a drawing (few wide ribs,
  no yarn detail, no photographic texture). Real cut: a dress flares, a raincoat hangs,
  overalls have a bib and legs.
- Cloth is one gathered mesh, never pillows. No skin through cloth in any clip; take the hidden skin away.
- Weighted to the same bones as the body beneath.

## Budget (PROPOSED)
- At most 9,000 triangles a villager with clothes, 1 skinned mesh for body and clothes if possible, at most 3.
- One painted 1024 picture each (colour), nothing else. No picture with text, brand or name.
- The walkers need 2,400: the ceiling is no target. Spend on outline and garment edges. Never thin a detail that shows to win a few hundred.

## Clips
Walk and Idle at least from the shared rig; Wave, Sit, Read and Look come from shared clips. A villager's own manner
(Meringue's sketchbook, Mochi's nap, Pickles' grin) is noted in the recipe and made once the look is approved.

## Pictures for the user (before any upload)
In `references/villagers/`: `<id>-views.jpg` (front, three-quarter, side, back), `<id>-grey.jpg`, `<id>-close.jpg` (face
and clothes large), and one line-up a group, `lineup-a.jpg`, `-b`, `-c`, in colour and grey, all at one scale.

## Working together
- One Blender at a time: every start through `scripts/blender_queue.sh`. Low sample counts while trying.
- Own files only: `recipes/villager_<id>.py`, `references/villagers/<id>-*`, `exports/glb/cozy_bakery/Villager<Id>*`.
- Nothing is uploaded, committed in low-poly-models, or placed in Studio by a modelling agent.
- Ids: Clover, Mochi, Miso, Bonbon, Sprout, Waffles, Meringue, MaplePanda (shown as "Maple"; the id Maple belongs to
  the approved bear), Pebble, Pip, Bubbles, Pickles, Pudding, Honey, Fable.
