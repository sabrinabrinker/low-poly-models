# Furniture recolouring (two channels)

How PrimaryColor and AccentColor work in Roblox. Confirmed requirements come
from the user's furniture brief of 2026-12-21; everything called "ours" is a
recommendation.

## rbx.pbr.tintmask | TintMask tints only where alpha says so
topic: Creating assets for Roblox
depth: 4
parent: rbx.pbr.tint
sources: https://create.roblox.com/docs/en-us/art/modeling/surface-appearance.md ; https://create.roblox.com/docs/reference/engine/classes/SurfaceAppearance.md ; https://create.roblox.com/docs/reference/engine/enums/AlphaMode.md ; https://create.roblox.com/docs/reference/engine/classes/AssetService.md ; https://create.roblox.com/docs/performance-optimization/improve.md ; https://create.roblox.com/docs/en-us/studio/importer.md
tags: tintmask, alphamode, overlay, recolour, tint, surfaceappearance, alpha, editableimage, texture pack, vertex colours, replication
leads: Does a published TintMask texture keep its cream and shading after Roblox compresses it into a texture pack?

SurfaceAppearance.AlphaMode decides what the colour map's alpha means. TintMask blends the untinted texel with the texel times SurfaceAppearance.Color, so alpha 0 keeps the painted colour and alpha 1 takes the full tint; MeshPart.Color plays no part. Overlay shows MeshPart.Color through transparent pixels and tints the rest. Transparency cuts holes, and Opaque (ignore alpha) is a beta. Scripts may write Color, AlphaMode, ResampleMode and the emissive strength and tint at run time without a performance cost for tinting; the maps themselves need plugin rights or AssetService:CreateSurfaceAppearanceAsync, which accepts an EditableImage. An EditableImage doesn't replicate from server to client, so it is a test tool, not a way to ship furniture. Colour under transparent pixels must be real and not premultiplied.
Meshes with the same mesh and an identical SurfaceAppearance are drawn in one call. A mesh has one material and one UV set, so two colours need two MeshParts. When a place or model is published the engine bakes the maps into a texture pack asset of its own. The Importer lists vertex colours as supported for FBX and glTF, with a switch to ignore them per mesh.

## disc.furniture-recolor | Two-channel recolouring tested in Studio
kind: discovery
topic: Discoveries
depth: 3
parent: disc.furniture-studio
sources: observed: about 100 in-memory test parts, pixel measurements of captures and two play sessions in build experiments, engine 0.751, 2026-12-21 ; repo:knowledge/sources/furniture-brief/brief.md
based_on: rbx.pbr.tintmask, rbx.pbr.tint, art.furniture-colors, bakery.furniture
tags: primarycolor, accentcolor, tintmask, srgb, gingham, cream, wood grain, walnut, roughness, draw calls, vertex colours, texture pack, failure
leads: Do TexturePack uploads that Studio starts by itself show up as assets on the account? ;; Which roughness map keeps tinted furniture as matte as the approved pastries?

Requirements from the user: at most two channels, PrimaryColor and AccentColor, each recoloured on its own; shading, grain and pattern contrast survive; cream inside a textile may stay fixed; no hue baked into the textures; proof in Studio. Our choice: one MeshPart per channel, AlphaMode TintMask, tint in SurfaceAppearance.Color, neutral grey texture with alpha 1, cream with alpha 0, gingham half-tones with alpha 0.5.
Maths: shown = texel x (1 - alpha + alpha x tint) on the stored sRGB values. Test patches matched that within 1 of 255; mixing in linear light was off by up to 29. Wood in four tints from birch to dark walnut plus cream kept its grain, and gingham kept its cream under rose, sage, powder blue and cocoa. Alpha 0.86 under an edge highlight adds a little white, meant to help dark wood; it was not measured by itself.
Rejected: MeshPart.Color does nothing on a part with a TextureID, with or without texture alpha (from Transparency 0.02 the alpha cuts holes). SurfaceAppearance.Color on an opaque map tints the cream too. Overlay with MeshPart.Color works, but shading has to be black ink in alpha, and thin dark lines appear where cream meets it. Vertex colours multiply a TextureID texture or a bare MeshPart.Color but have no effect under TintMask.
Gloss: without a RoughnessMap the part shows a soft sheen, stronger than Plastic; a white RoughnessMap made it matte. Cost: 40 copies in 40 tints took no more draw calls than one copy (in-memory textures).
Run time: a server script that set an attribute changed the chair's wood on the client and left the other channel alone, then the reverse; a change made on the client stayed on that client. That test used meshes and a palette image the place already had, and the image did not show, only the flat tint.
Failures: Editable images are blocked in play until an experience security setting is switched on, so cream and grain were seen in Edit only. Setting a ColorMap to an asset ID in Studio makes Studio upload a texture pack by itself; three attempts in the log failed on a rate limit and none is logged as succeeding. No real pilot furniture was ready to test then; it followed on 2026-12-22 (disc.furniture-real-meshes).

## art.furniture-colors | Runtime recolouring module (studio/FurnitureColors.luau)
kind: artifact
topic: Our toolkit
depth: 2
parent: art.place-prop
path: studio/FurnitureColors.luau
sources: repo:studio/FurnitureColors.luau
based_on: rbx.pbr.tintmask, disc.furniture-recolor
tags: luau, modulescript, primarycolor, accentcolor, attributes, collectionservice, recolour, furniture, presets
leads: Do the mesh names Primary and Accent survive the upload of a two-mesh GLB?

A strict ModuleScript for the game. bind(model) reads the Color3 attributes PrimaryColor and AccentColor, writes them to SurfaceAppearance.Color of the parts of that channel, follows later changes and later parts, and returns a function that stops it; bindTagged(tag) does this for every model with a CollectionService tag. A part belongs to a channel when a word of its name is Primary or Accent; all others are left alone. A model may have one channel, and a missing attribute or one of the wrong type changes nothing. A part without a SurfaceAppearance gets the colour as its own Color. problems(model) lists wrong names, alpha modes and attribute types. Bind on the server so that everyone sees the colour, or on a client for a preview. The colour presets are our recommendation and repeat TINTS in lowpoly/furnish.py; change both together. Checked with luau-lsp in strict mode, with eleven checks in Edit, and in play on server and client; the preset values were replaced after those tests, last to match the pilot's birch, sage and rose. bindTagged's removal path was not exercised. studio/place_prop.luau creates the SurfaceAppearances and attributes this module needs (its CONFIG.tint).
