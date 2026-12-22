# Plush brief research: what the official pages say (2026-12-21)

Reading done for the Plushies and Furniture Production Brief. Every page in the
brief's register was opened on 2026-12-21 and its sections on meshes, rigs,
clips, textures and cost were read; the notes are in our own words. Nothing here
is a test result.

## rbx.bones.import | Bones that move no vertices are dropped on import
topic: Creating assets for Roblox
depth: 2
parent: rbx.rigging
sources: https://create.roblox.com/docs/en-us/art/modeling/specifications.md ; https://create.roblox.com/docs/en-us/resources/beyond-the-dark/custom-characters.md ; https://create.roblox.com/docs/en-us/studio/importer.md
tags: bone, root bone, unweighted, zero influence, importer, skinning, rig, armature
leads: Does an unweighted Root bone survive a Studio import, both through the Importer with Keep Zero Influence Bones on and through an Open Cloud upload, which offers no such setting?

Two official rules pull against each other. The general specifications say the root bone or joint sits at 0, 0, 0 and must carry no weights. The custom character case study says the engine does not import a joint that influences nothing. The Importer page explains both: its Keep Zero Influence Bones setting is off by default, and while it is off, bones with no weights are removed. So a rig with a deliberately unweighted Root, or with spare elbow, ear or tail bones nobody painted, can arrive with fewer bones than Blender had, and a clip that keys a missing bone has nothing to move. Turn the setting on for such rigs, or give every bone that matters some weight, and compare the bone list after import. Uploading through Open Cloud has no importer settings on its page, so what happens there is not documented.

## rbx.anim.playback | Playing clips on a rig without a Humanoid
topic: Creating assets for Roblox
depth: 2
parent: rbx.rigging
sources: https://create.roblox.com/docs/en-us/animation/using.md ; https://create.roblox.com/docs/reference/engine/classes/Animator.md ; https://create.roblox.com/docs/reference/engine/classes/Animation.md ; https://create.roblox.com/docs/reference/engine/classes/AnimationController.md ; https://create.roblox.com/docs/en-us/performance-optimization/improve.md
tags: AnimationController, Animator, AnimationTrack, replication, server, client, npc, skinned mesh, idle, walk

Put an AnimationController in the rig and an Animator inside it, load the Animation on the Animator, then play the track. AnimationController's own LoadAnimation is deprecated, though the case study's sample still uses it. Who sees it: for a rig that is not a player's character, the Animator must be created on the server and the clip loaded and started there, or it will not replicate. That is not the whole advice. The performance page says many NPCs animated from the server cost simulation and network traffic, and suggests creating the Animator on each client and animating only those nearby. So choose by need: from the server when everyone must see the same moment, on the client for background walkers. Two costs to plan for: skinned meshes that move inside a Model without a Humanoid keep being regrouped for drawing, and the page's workaround is to embed a Humanoid, at some memory cost, then profile. The Animator also skips frames for distant characters unless PreferLodEnabled is off. A clip never moves the toy through the world; that is a separate movement script.

## rbx.anim.editor | Looping and priority in Studio's Animation Editor
topic: Creating assets for Roblox
depth: 3
parent: rbx.anim.playback
sources: https://create.roblox.com/docs/en-us/animation/editor.md ; https://create.roblox.com/docs/reference/engine/enums/AnimationPriority.md ; https://create.roblox.com/docs/reference/engine/classes/AnimationTrack.md
tags: animation editor, clip editor, loop, seam, keyframe, priority, movement, idle, easing, publish

A looping clip jumps from its last keys to its first with nothing in between, so the first pose has to be copied to the end; that is why frame 31 of a one-second walk repeats frame 1. The editor works at 30 frames per second by default and poses Bones as well as MeshParts. Priorities from high to low are Action4, Action3, Action2, Action, Movement, Idle, Core, and they are settled joint by joint, so a walk set to Movement covers an idle set to Idle. Its optimiser drops middle keys that repeat a value and whole tracks that never leave the default pose. Saving keeps a KeyframeSequence in ServerStorage; only Publish to Roblox gives an id that works in a live game, and a group game must pick the group as creator. AnimationTrack.Length and AdjustSpeed are what a movement script needs to match steps to speed.

## rbx.anim.path | How a Blender clip can reach Studio, and which steps have a tool
topic: Creating assets for Roblox
depth: 3
parent: rbx.anim.playback
from_lead: PL4: Which Blender and Studio tools can really author, export, import and play a custom rig's clip?
sources: observed: tool names and descriptions listed in this session, 2026-12-21 (read, not run) ; https://create.roblox.com/docs/en-us/art/modeling/specifications.md ; https://create.roblox.com/docs/en-us/art/modeling/export-requirements.md ; https://create.roblox.com/docs/en-us/resources/beyond-the-dark/custom-characters.md ; https://create.roblox.com/docs/en-us/cloud/guides/usage-assets.md ; https://create.roblox.com/docs/reference/engine/classes/AnimationClipProvider.md
based_on: rbx.mcp.tools, disc.mcp-inventory, asset.export
tags: animation export, fbx, KeyframeSequence, RegisterAnimationClip, open cloud, import from fbx animation, walk clip, mcp
leads: Can a KeyframeSequence built in Luau and registered with RegisterAnimationClip play on a custom bone rig in Studio before anything is published?

Blender side: the MCP has no animation tool, only Python, which is enough to pose, key and export. A mesh export holds one animation track, so write one file per clip; for FBX turn Bake Animation on and Add Leaf Bones off. Studio side: generate_animation makes R15 clips or upgrades R6 ones, and generate_animation_from_video uploads a film for processing, so neither suits a custom skeleton; a toy first rigged as R15 by Avatar Setup could use them (rbx.avatar-setup, disc.plush-avatar-setup). No tool drives the Importer window or the Clip Editor's Import From FBX Animation; those are clicks for a person. Two scripted routes are documented. Open Cloud takes a rigged model as .fbx, .gltf or .glb, but an Animation only as .rbxm or .rbxmx saved by Studio, not as FBX. And Luau can build a KeyframeSequence, which AnimationClipProvider:RegisterAnimationClip turns into a temporary id that works only inside Studio, good for a test before publishing. video_capture can film the playtest to judge motion. Status: a list of routes, none tried.

## rbx.anim.case | How Roblox rigged its own custom creature
topic: Creating assets for Roblox
depth: 2
parent: rbx.rigging
sources: https://create.roblox.com/docs/en-us/resources/beyond-the-dark/custom-characters.md
tags: custom character, case study, neutral pose, joints, secondary motion, names, 30 fps

One team's habits from the Beyond the Dark demo, not engine rules. Model in a neutral pose, because a limb modelled already bent stretches when it bends the other way. Use as few joints as possible and spend them where the movement is; their creature's whole body has one. Bones and meshes all need different names, also from each other. No transforms on the mesh before binding, and no scale on the skeleton. At most four influences per vertex. Animate at 30 frames per second or more, on the same character that will be used, and export the animation as its own FBX; at a rate other than 30 Studio may warn that keys fall between its frames. Lagging limbs, moving a little after the body, are what made it look alive. Delete the AnimSaves folder afterwards. Its limit of 10,000 triangles per mesh is stricter than the 20,000 in the current specifications.

## bl.actions | Blender Actions: frame range and the Cyclic flag
topic: Blender rigging
depth: 1
parent: bl.rig
sources: https://docs.blender.org/manual/en/5.1/animation/actions.html ; https://docs.blender.org/manual/en/latest/animation/actions.html
tags: action, slot, f-curve, manual frame range, cyclic, loop, walk cycle, export range

An Action holds one piece of animation, such as a walk or an idle, apart from the object it moves, so one file can keep several and export each on its own. Inside it, data sits in slots, and an object needs both an action and a slot; scripts also meet layers and strips. The Manual Frame Range says which frames count; it does not change playback, but exporters may use it. Cyclic Animation says the range is meant to loop, and expects the range to include the repeated first pose at the end. It does not make the action loop by itself. So a walk keyed on 1 to 31 with 31 equal to 1 is the intended form, and the exported file still has to be checked. The 5.1 page named in the brief and the 5.3 page agree on this.

## bakery.plush_audit | What the sources say about the plush brief's claims
topic: Plush and companion furniture
depth: 4
parent: bakery.plush
scope: cozy_bakery
sources: repo:knowledge/sources/plush-brief/supplement.md ; https://create.roblox.com/docs/en-us/art/modeling/specifications.md ; https://create.roblox.com/docs/en-us/art/modeling/skin-a-simple-mesh.md ; https://create.roblox.com/docs/en-us/art/modeling/rig-a-simple-mesh.md ; https://create.roblox.com/docs/en-us/art/modeling/texture-specifications.md ; https://create.roblox.com/docs/en-us/performance-optimization/improve.md
based_on: rbx.bones.import, rbx.anim.playback, rbx.anim.editor, rbx.anim.path, rbx.anim.case, bl.actions, asset.texres
tags: plush, source check, verified, brief, provenance

All ten official entries in the brief's register (R1 to R9 and B1) were opened on 2026-12-21 and the parts the brief relies on were read. Nothing in the brief is contradicted outright. Supported as written: the bone and weight rules, AnimationController with an Animator, starting shared clips on the server, loop and priority settings, one UV set inside 0-1, and Blender's range and Cyclic flag being intent only. Too short: an unweighted Root is right, but the Importer removes it unless told to keep such bones; the 30 frames per second in the case study is a minimum; the server advice has an exception for crowds; mesh reuse is described for identical meshes, with a separate warning about moving skinned ones. Not from any page, so proposals only: the body ratios, triangle targets, roughness values, gait frames, skeleton layout and species list. The two step-by-step rigging guides use Blender 3.0, rely on Automatic Weights or whole-limb assignment, and give no influence limit; that limit is on the specifications page. The three reference screenshots were not available, so nothing here was checked against them.

## rbx.avatar-setup | Avatar Setup rigs a model inside Studio, and what it expects of the body
topic: Creating assets for Roblox
depth: 2
parent: rbx.rigging
scope: cozy_bakery
sources: user, 2026-12-21 (prefers Roblox's automatic rigging and animation over Blender's) ; https://create.roblox.com/docs/en-us/avatar-setup.md ; https://create.roblox.com/docs/en-us/avatar-setup/auto-setup-requirements.md ; observed: Studio MCP tool descriptions of auto_setup_avatar and generate_animation and the rbx-generate-animation skill, 2026-12-21 (read, not run)
based_on: rbx.mcp.tools, rbx.anim.path, bakery.plush_rig, bakery.plush_shape, disc.plush-walk
tags: avatar setup, auto setup, automatic rigging, R15, NPC, development avatar, generate_animation, walk, idle, plush, user preference
leads: Does Avatar Setup rig the walking teddy cleanly, with no neck, short limbs and overlapping closed parts, and does a standard R15 walk look right on it? ;; Does running Avatar Setup from the MCP save new assets to the account, or only place a model in the open place?

The user's suggestion is to make bones and clips in Roblox instead of Blender. The tool auto_setup_avatar takes a static Model already in Workspace and places an R15 copy beside it in about 3 to 5 minutes; the Development type is meant for characters used only inside a game, and a separate option builds a rig that is not humanoid. An R15 result could use Roblox's stock walk and idle, or clips from generate_animation, which makes R15 motion from a sentence. Called from outside Studio, generate_animation publishes a new Animation asset every time, so ask first and don't regenerate casually. The specifications want a body with a distinct neck, realistic limb proportions, one contiguous mesh, an A or T pose and separate eyes and mouth parts; bodies without a neck or with out-of-proportion limbs are listed as likely to disappoint. The plush toys miss several of these on purpose. The teddy was tested first and came out well anyway (disc.plush-avatar-setup); rabbit and fox are untested, and the checked Blender rig stayed as the fallback. For the canonical teddy it is now the main route, because R15 has no joints for ears, tail or scarf (disc.plush-decisions).
