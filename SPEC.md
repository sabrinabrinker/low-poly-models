# Low-poly prop pipeline: spec

Agreed in a requirements interview on 2026-12-20.

## Goal

Let Claude make low-poly props for Roblox games in Blender quickly and
cheaply, and put them straight into the open Roblox Studio place.

## Decisions

| Question | Decision |
| --- | --- |
| Who builds the models | Claude (LLM first), through the Blender MCP |
| What "less costly" means | Fewer Claude tokens and tool calls; cheap to render in game; no paid AI mesh generators (everything procedural in Blender) |
| Model types in v1 | Static props only (no rigs, no moving parts, no modular kits yet). Extended 2026-12-21 by the user's plush brief: `cozy_bakery` also has walking plush toys, one skinned mesh on one shared biped skeleton (`lowpoly/rig.py`) |
| Coloring | One shared palette texture; each face is UV-mapped onto a color swatch |
| Palette source | A palette file per game, with named colors; the tool ships a default one |
| Build method | A small Python building-block library loaded into Blender, plus saved, seeded recipes that take parameters |
| Getting into Studio | Automatic: export GLB, upload through Open Cloud, insert, repair. The user approves each upload, because uploads are permanent assets |
| Packaging | A Claude Code plugin in this repo: a skill for the workflow, plus the library, recipes and palettes |
| Triangle budgets | By size class: small (< 4 studs) 200, medium (4–16) 800, large (> 16) 2,500. Set per game |
| Destination in Studio | Master copy in ServerStorage › LowPolyProps; one anchored copy placed in Workspace near the camera |

## Design choices made while building

- **Units:** recipes work in studs. 1 Blender unit = 1 stud.
- **One texture upload per game:** the palette image is uploaded once as an
  Image asset and its ID saved in the game's config. GLBs are exported
  *without* images, so uploads never create extra image assets; after insert
  the tool sets each MeshPart's `TextureID` to the shared palette.
- **Collision:** props get `CollisionFidelity = Hull` (Box for small props)
  and `RenderFidelity = Automatic`, to keep physics cheap.
- **Checks run before any upload:** triangle budget for the size class,
  non-manifold/loose geometry, every face painted with a palette color,
  scale applied, origin at bottom center.

## Out of scope for v1

Rigged characters and animation other than the walking plushies, multi-part models with moving pivots, modular
grid-snapped kits, and Blender UI panels.
