# Interface of Build a Plushie Factory

The user's interface direction of 2026-12-22, the main HUD built from it, and what was learned.

## bakery.ui_standards | Interface standards: palette, artwork and HUD
topic: Plushie Factory art direction
depth: 4
parent: bakery.plushie_factory
scope: cozy_bakery
sources: user:message and supplied artwork, 2026-12-22 ; repo:references/ui-standards.md
based_on: bakery.plushie_factory, bakery.factory_interface, bakery.factory_market
tags: ui, hud, toolbar, hotbar, item box, interface, palette, vanilla cream, cocoa brown, sage green, strawberry pink, honey gold, button, icon, artwork, cash counter, shop, book, build, bag, inventory, mobile, safe area, hover, press
leads: Should pressing a toolbar item put it in the hand, and what would holding it do? ;; Which item pictures does the toolbar need first? ;; Do players on small phones hit buttons 39 pixels high without mistakes? ;; Should the existing station panels move from their darker green, rose and honey to the five brand colours?

USER: the palette is vanilla cream #FFF4DF, cocoa brown #634A3B, sage green #91B79B, strawberry pink #E8A5AE and honey gold #EABF72. Rounded silhouettes, chunky illustrated icons, subtle texture, soft shading, readable type; no excess ornament, harsh colours, needless labels or strong gloss.
USER: the user supplies interface artwork. Each button is cut out singly with its transparency and proportions, is never replaced by a generic button, and carries no text: words and numbers are drawn live.
USER: the HUD holds cash, Shop (the physical market), Book, Build and Bag. Workbench, sewing machine and checkout stay at their objects. The Bag closes the toolbar. Roblox's own controls and the view of the world stay free.
STATUS: the user approved the main HUD on 2026-12-22, then asked the same day for the present layout and a toolbar with their icons, and had it saved in the place.
USER: cash in the bottom left corner with its number left-aligned; Shop, Book and Build in the middle of the left side; the tutorial hint stays; players get their own toolbar.
USER: one screen at a time; the next waits for approval. Further buildings are paused while the interface is made.
CHOICE: cocoa text on every light brand colour; on touch the cash is top left, because the thumbstick owns the bottom left, with the buttons right under it on phones; the toolbar has five item boxes and Bag; buttons and toolbar hide while a panel is open.
CHOICE: Shop lays a strawberry trail to the market and opens the store only within its reach, so nobody can shop from afar.

## bakery.ui_typography | Fredoka is the game's only typeface
topic: Plushie Factory art direction
depth: 5
parent: bakery.ui_standards
scope: cozy_bakery
sources: user:message, 2026-12-22 ; repo:references/ui-standards.md
based_on: bakery.ui_standards, disc.fredoka-weights
tags: fredoka, font, typography, typeface, weight, bold, regular, text, sign, prompt, notification
leads: Will Roblox add the variable Fredoka family, with real Light to SemiBold cuts? ;; Do custom proximity prompts in Fredoka keep gamepad and touch behaviour?

USER: Fredoka for HUD, menus, recipe books, inventory, notifications, interaction prompts and shop signs; weights make the hierarchy; text is separate from artwork and drawn by Roblox.
STATUS: used in the HUD, all panels, toasts, hints, the build sheet and the shop sign. Roblox's own prompt bubbles still use its font; custom ones wait for approval.

## disc.fredoka-weights | Studio has one Fredoka with two weights that differ
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: experiment: Studio 0.751, 2026-12-22
based_on: bakery.ui_standards
tags: fredoka, FredokaOne, FontWeight, FontFace, font family, creator store, bold

Only `rbxasset://fonts/families/FredokaOne.json` exists, with one Regular face. Regular, Light and Medium draw the same; SemiBold and heavier are thickened by the engine and take the same width. A Creator Store search for font families found no Fredoka, while the control search "nunito" found one. Text is readable from size 16.

## disc.ui-text-scale | UIScale does not scale the limits of UITextSizeConstraint
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: experiment: Studio 0.751, 2026-12-22
based_on: disc.toy-shop-in-studio, disc.fredoka-weights
tags: UIScale, TextScaled, UITextSizeConstraint, TextSize, hud, text too small

With a UIScale of 1.5, TextScaled text under a UITextSizeConstraint stayed at the unscaled maximum and looked too small. A fixed TextSize does scale. The HUD computes it with GetTextSize and shrinks it only when the text is too wide (`Kit.fitText`).

## disc.ui-art-preview | Showing interface pictures in Studio before uploading them
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: experiment: Studio 0.751, 2026-12-22
based_on: disc.studio-open-file, disc.playtest-traps
tags: EditableImage, preview, upload, SerializationService, EncodingService, device simulator, screen_capture, ActualResolution
leads: Can the same route preview textures for props before their upload?

A playtest in a local place can draw a picture from memory: CreateEditableImage, WritePixelsBuffer, then Content.fromObject on an ImageLabel. The real shop was copied from the cloud place with SerializationService and Base64, without an upload. StudioDeviceSimulatorService with ActualResolution gives full-size captures from a small window; the setting outlasts the session, so set FitToWindow again before StopSimulationAsync.

## disc.factory-hud | The main HUD tested on twelve screens
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: experiment: playtests in a local place, Studio 0.751, 2026-12-22 ; repo:.roblox/discoveries.md in the game's folder
based_on: bakery.ui_standards, bakery.ui_typography, disc.factory-first-sale, disc.ui-text-scale
tags: hud, test, iphone, ipad, samsung, desktop, overlap, jump button, cash, bag, trail
leads: Does the HUD hold up on a real phone and with a gamepad?

Five phones, two tablets, three desktop sizes, a laptop and VGA: no overlap between cash, buttons, hint, thumbstick and jump button, and nothing outside the screen. A first sale showed $30, $6 and $46 on the cash and 8, 1, 0, 4, 0 on the Bag at the right steps. $1,234,567 fits. All four buttons answered clicks on emulated desktop and phone. No script errors.

Fixed on the way: phone panels covered the cash, so they now open to the right of it; on an iPhone 13 they then cover part of the jump button while open. A honey trail was hard to see on the cream plaza; strawberry is clear.

The three pictures were uploaded on 2026-12-22 and load in the real place, where all four buttons, a purchase and the phone layout were tried again without script errors. Build counts the sidewalk in front of the shop as home.

Not tested: a real phone, a gamepad, saving and rejoining.

## disc.hud-toolbar | The rearranged HUD and its toolbar tested
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: experiment: playtests in a local and the cloud place, Studio 0.751, 2026-12-22 ; repo:.roblox/discoveries.md in the game's folder
based_on: disc.factory-hud, bakery.ui_standards, disc.playtest-traps
tags: toolbar, hotbar, backpack, CoreGui, thumbstick, notch, safe area, user_mouse_input, ViewportFrame, touch
leads: Does the toolbar disturb the thumbstick on a real phone, where the first boxes lie inside its touch area?

The same twelve screens have no overlap between cash, buttons, toolbar, hint, thumbstick and jump button. Materials, a kit and plushies filled the boxes with the right counts, and all seven uploaded pictures loaded in the cloud place without script errors.

Test trap: on emulated phones with a notch, user_mouse_input with an instance path lands too far left by the safe inset (47 pixels on an iPhone 13). Wide buttons still get hit, narrow ones look broken. Add the inset by giving x and y, or test on a phone without a notch; both showed the toolbar working.

Not tested: a real phone, a gamepad.

## art.ui.script | Interface artwork cutter (scripts/ui_art.py)
kind: artifact
topic: Toolkit
depth: 5
parent: bakery.ui_standards
scope: cozy_bakery
sources: repo:scripts/ui_art.py
path: scripts/ui_art.py ; references/ui-standards.md ; references/hud-desktop.jpg ; references/hud-phone.jpg
based_on: bakery.ui_standards
tags: png, transparent, crop, lettering, artwork, button, numpy, sprite sheet, nine-slice, kit.json
leads: Can it find the buttons on a sheet by itself when the user sends several at once?

Cuts the supplied sheet into single pictures at half size with clean transparent edges, removes the painted word, and makes the blank button by mirroring the plain half of the Shop button. Runs with Blender's Python without starting Blender. With --only kit it cuts the 23 pictures of the interface kit in full size and writes their nine-slice lines to ui/kit/kit.json. Since 2026-12-24 it dyes the meter's zones: yellow for Good, green for Perfect. Always run it with --only kit, since a narrower choice writes a kit.json without the other pictures. Output of the HUD: hud-cash (873 x 199), hud-shop and hud-blank (525 x 195), the icons hud-icon-book, -build and -bag, and hud-slot (151 x 272), whose uneven glass is raised to 78 % solid.

## art.ui.workers-icon | The Workers button's icon (hud-icon-workers)
kind: artifact
topic: Toolkit
depth: 6
parent: art.ui.script
scope: cozy_bakery
sources: repo:games/cozy_bakery/ui/source/hud-icon-workers.svg
path: games/cozy_bakery/ui/source/hud-icon-workers.svg ; games/cozy_bakery/ui/hud-icon-workers.png
based_on: bakery.ui_standards, art.ui.script
tags: icon, svg, vector, bear, apron, cap, workers, HUD, NSImage, transparent png
leads: Can further icons in the style of the supplied ones be drawn as SVG instead of asking the user for artwork?

A bear with cap and sage apron, drawn as an SVG with the colours, brown rim and soft shading of the user's book and hammer icons, and turned into a transparent 240 px PNG with a ten-line Swift script (NSImage reads SVG; no program to install). On 2026-12-25, at the user's yes, the Workers button took the Shop button's place on the HUD, since Home and Market at the top already lead there; it opens the team card from anywhere. A longer word gets its own text box in Config/UiArt (19 points instead of 24).

## bakery.ui_kit | The interface kit: buttons, tiles, pills and the stitching meter
topic: Plushie Factory art direction
depth: 5
parent: bakery.ui_standards
scope: cozy_bakery
sources: user:message and sprite sheets, 2026-12-24 ; repo:references/ui-standards.md
based_on: bakery.ui_standards, bakery.ui_typography, bakery.machinery_interaction
tags: button, sprite sheet, nine-slice, SliceCenter, normal, pressed, selected, disabled, tile, pill, badge, stitching meter, target zone, needle marker, recipe book, furniture shop, inventory, worker management, machine upgrades, menu, panel, workbench, sewing machine
leads: Which menu comes first after the crafting screens: recipe book, inventory or machine upgrades? ;; Do the item pictures in tiles need the user's own artwork, or do the small 3D stand-ins stay? ;; Does green for both the main action and the chosen tab confuse players?

USER: the simpler, blank buttons are the permanent standard for every menu: recipe book, furniture shop, inventory, worker management and machine upgrades follow it. Live Fredoka Bold over them, nothing baked in; nine-slice keeps corners and rims; normal, pressed, selected and disabled states; subtle press and selection movement; meter, target zones and needle are separate pictures that move independently; compact, so the machine stays visible; works on desktop, tablet and phone.
STATUS: 23 pictures cut and in use in the workbench, sewing machine, stitch check, recipe list, market and display stands, Build sheet, hint and messages. Approved by the user and uploaded on 2026-12-24, all 23 passed moderation and equal the originals; the ids stand in game.json under roblox.ui as kit-<name>. A picture without an id shows as a plain rounded box in its colour.
CHOICE: green does the main thing, cream everything else, rose takes back or closes, grey-green cannot be pressed. A chosen tab turns green, a chosen tile gets a tick as well, so no state hangs on colour alone.
CHOICE: every rim is equally thick, whatever the control's size: one picture pixel is 0.27 points. Pressable areas are at least 44 by 44 and never change size; only the face on them moves.
CHOICE: of the two button sheets the one with the deeper green is used, because white words read better on it; the designs are the same.
The approved HUD keeps its own artwork. Which picture serves what, sizes, and a plan for each coming menu: references/ui-standards.md.

## art.ui.preview | Interface pictures in Studio without an upload (scripts/ui_preview.py)
kind: artifact
topic: Toolkit
depth: 6
parent: bakery.ui_kit
scope: cozy_bakery
sources: repo:scripts/ui_preview.py
path: scripts/ui_preview.py ; games/cozy_bakery/ui/kit/kit.json ; references/ui-standards.md
based_on: bakery.ui_kit, disc.ui-art-preview, art.ui.script
tags: EditableImage, stand-in, preview, before upload, ModuleScript, attributes, zstd, palette, Archivable
leads: Can one script carry prop textures into Edit the same way, before their upload?

Packs all kit pictures into one script for Studio: smaller, 20 colours each, the stretching middle as two columns, every piece checked on arrival. The game's tools/ui_preview.luau then runs the real client screens on a copy of the machines in Edit, with an invented player view: open, press, hold a state, stitch, change the view, stop. ui_art.py --only kit cuts the pictures and writes kit.json with their nine-slice lines; the game's tools/ui_skin_config.py turns that and the upload ids into Config/UiSkin.

## disc.ui-kit-in-studio | Traps when game screens are shown in Edit
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: experiment: Studio 0.751, 2026-12-24 ; repo:.roblox/discoveries.md in the game's folder
based_on: art.ui.preview, disc.ui-art-preview, disc.machinery-close-up
tags: EditableImage, playtest, security setting, StarterGui, CoreGui, screen_capture, ProximityPromptService, Archivable, camera focus, GuiInset, user_mouse_input, SliceCenter, tap
leads: Does an EditableImage work in a playtest of a local place because it has no experience settings?

In a playtest of the published experience a script may not make an EditableImage without a security setting; in Edit it may. The earlier playtest route worked in a local place.
Screens in StarterGui show in a capture in Edit, those in CoreGui do not. Archivable = false keeps them out of saves and playtests.
Game scripts run in Edit change real service properties: the Build sheet switched ProximityPromptService.Enabled off, which would have been saved and left the game without prompts. Note such values first and put them back.
In Edit, set the camera's Focus together with its CFrame.
Mouse positions sent to a playtest count from below Roblox's top bar: a point read from a picture must lose the bar's 58 pixels in height, or the click falls beside a low button and looks like a broken one. A log of UserInputService and the button's own events tells the two apart.
A nine-slice middle of two columns shows a band where they differ; the original does not.

## bakery.upload_check | What an upload must pass before it goes to Roblox
topic: Plushie Factory art direction
depth: 4
parent: bakery.plushie_factory
scope: cozy_bakery
sources: user:message, 2026-12-24 ; https://about.roblox.com/community-standards ; https://en.help.roblox.com/hc/en-us/articles/52986395990932
based_on: bakery.plushie_factory, bakery.ui_kit
tags: upload, permission, terms of use, community standards, moderation, intellectual property, rights, metadata, permanent asset, approval
leads: Which kinds of our pictures does moderation reject by mistake, and how long does an appeal take?

USER: standing permission to upload without asking each time, only if the upload complies with Roblox's Terms. Saving or publishing the place, settings, permissions and approval of a new look are still asked for.
Terms (read 2026-12-24, European version): the uploader has the right to the content, it is lawful, follows the Community Standards and contains nobody else's intellectual property without permission.
Check every file by eye before it goes up: own or licensed work; no brand, logo or known character; nothing from the Standards' lists (violence, sexual or romantic content, politics, real events, scams, advertising, profanity); no link, code or invitation off Roblox; no name, face or e-mail; no hidden metadata; each file once. In doubt ask instead of uploading.
Afterwards: moderation state Approved, same size and colours as the original, id and hash in game.json.

## disc.ui-kit-upload | Uploading many pictures and loading them in time
kind: discovery
topic: Discoveries
depth: 1
parent: disc
sources: experiment: Studio 0.751, 2026-12-24 ; repo:.roblox/discoveries.md in the game's folder
based_on: bakery.ui_kit, bakery.upload_check, disc.ui-kit-in-studio
tags: upload_image, batch, http server, open_cloud_invoke, PreloadAsync, ContentProvider, GetAssetFetchStatus, EditableImage, compare, moderation
leads: Does PreloadAsync take bare ids of sounds and meshes, or do those fail too?

The Studio tool upload_image takes many pictures in one call, so the user confirms once. It wants http addresses: a small server on this computer only (127.0.0.1) that offers just those files, stopped afterwards. It makes real Image assets with the original pixels, but names them "Assistant_<number>"; open_cloud_invoke lets you choose names, one file a call.
ContentProvider:PreloadAsync reported Failure for the bare id string of every picture and loaded nothing; with ImageLabels that carry the ids all 23 were there three seconds after the start, before any menu was opened. The callback tells, the call itself raises no error.
CreateEditableImageAsync in Edit reads an uploaded picture back: compare size, two colours and the mean transparency with the file.

## disc.ui-gradient-stroke | A UIGradient also colours the outline of its label
topic: Discoveries
depth: 2
parent: disc.ui-text-scale
scope: general
sources: experiment: seven labels side by side in Studio's Edit view, 2026-12-25
based_on: disc.ui-text-scale
tags: UIGradient, UIStroke, UIScale, TextLabel, outline, lettering, Perfect, blob
leads: Does the same happen to a UIStroke on a Frame's border?

A UIGradient in a TextLabel tints the label's UIStroke as well: a cream outline under a green gradient turned green, and "Perfect" was one blob. Put the outline on a second label below, without the gradient.
UIScale is not to blame: at 0.4 and 1.6 the stroke grew and shrank with the text, with StrokeSizingMode left alone and with ScaledSize.
