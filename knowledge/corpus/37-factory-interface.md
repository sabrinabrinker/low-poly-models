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
tags: png, transparent, crop, lettering, artwork, button, numpy
leads: Can it find the buttons on a sheet by itself when the user sends several at once?

Cuts the supplied sheet into single pictures at half size with clean transparent edges, removes the painted word, and makes the blank button by mirroring the plain half of the Shop button. Runs with Blender's Python without starting Blender. Output: hud-cash (873 x 199), hud-shop and hud-blank (525 x 195), the icons hud-icon-book, -build and -bag, and hud-slot (151 x 272), whose uneven glass is raised to 78 % solid.
