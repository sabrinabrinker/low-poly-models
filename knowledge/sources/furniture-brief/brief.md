# Furniture brief, pasted by the user in chat on 2026-12-21

You are the dedicated furniture modeling agent for this Roblox project. Consult the existing GraphRAG knowledge graph, approved asset style guides, and established bakery art direction before beginning production.
Your objective is to create a cohesive, reusable library of general-purpose, customizable furniture that belongs in the same visual world as the approved baked goods and plushies.
1. Artistic direction
Create original stylized low-poly furniture with a cozy cottage-inspired aesthetic.
The furniture should feel:

* Warm, inviting and visually charming.
* Cartoonish without becoming excessively childish.
* Simplified without appearing primitive or unfinished.
* Structurally solid, with selectively softened edges.
* Handcrafted and intentionally designed.
* Cohesive with the existing pastries and plush characters.

Do not rely exclusively on primitive shapes with uniform colors. Develop intentional silhouettes, proportional exaggeration, material definition and illustrative textures.
Do not overdecorate every model. Hearts, ribbons, scallops and other ornamental features should be used selectively, rather than becoming mandatory characteristics of every furniture item.
2. Mandatory two-channel recoloring architecture
Every furniture asset must have no more than two independently customizable color channels:

* PrimaryColor: wood, wicker or primary structural material.
* AccentColor: upholstery, fabric, decorative panels and accent details.

All components belonging to the same color channel must recolor consistently.
For example, the armchair's seat cushion, back cushion, striped fabric and decorative upholstery must share the same customizable accent color.
The basket's fabric lining, gingham pattern and bow must use the same accent color.
Neutral cream or white may appear as a fixed secondary value within textile patterns. Functional materials such as transparent glass may remain neutral where necessary.
Do not introduce unrelated decorative hues or additional customizable channels.
For furniture that naturally requires only one color, do not artificially add decorations to fulfill the two-channel rule.
Build the models with clearly identifiable, independently tintable mesh regions and appropriate neutral textures or masks. Preserve material variation, wood grain, textile shading, highlights and pattern contrast when recoloring.
Do not permanently bake the default accent or wood hue into the shading textures.
Verify that recoloring works correctly in Roblox Studio, not merely in Blender.
3. Geometry
Use slightly exaggerated, sturdy proportions.
Wooden furniture should have:

* Chunky legs and structural supports.
* Clearly defined tabletops and shelves.
* Small, controlled bevels.
* Believable construction.
* Clean silhouettes and intentional negative space.

Upholstered furniture should have:

* Plump cushions.
* Softly rounded armrests.
* Gentle curvature.
* Subtle compression where cushions contact their supporting structures.
* Distinct padded volumes.

Do not globally smooth or remesh furniture until all structural definition is lost.
Do not confuse low-poly modeling with deliberately angular or crude geometry. Use additional polygons where they noticeably improve the silhouette.
4. Texturing
Follow the illustrative, hand-painted approach established by the approved baked goods.
Introduce:

* Broad tonal variation.
* Subtle material-specific shading.
* Restrained contact shadows.
* Gentle edge highlights.
* Simplified wood grain.
* Soft fabric shading.
* Clearly readable textile patterns.
* Stylized wicker depth when appropriate.

Avoid:

* Flat, completely uniform surfaces.
* Photorealistic wood or textile scans.
* Heavy procedural noise.
* Excessive baked ambient occlusion.
* Permanent directional lighting painted into textures.
* Shiny plastic-like upholstery.
* Unnecessary visible stitching.
* Overly saturated color gradients.

Use different treatments for different materials. Wood should feel like wood, fabric should feel soft, and wicker should feel woven, even when rendered using a limited color palette.
5. Initial production roster
Create the following baseline furnishing assets.
Seating:

* Dining chair
* Wooden bench
* Armchair
* Two-seat sofa
* Counter stool

Tables:

* Square dining table
* Round café table
* Rectangular dining table
* Coffee table
* Side table

Storage:

* Short shelf
* Tall bookshelf
* Wall-mounted shelf
* Storage cabinet
* Woven basket

Bakery furnishings:

* Checkout counter
* Preparation table
* Glass pastry display case
* Open product display rack
* Kitchen cabinet

These should be versatile furniture pieces, not exclusively plush-themed or bakery-themed decorations.
6. Roblox integration
Establish consistent dimensions using the project's existing character models and building system.
Ensure:

* Compatible table and chair heights.
* Usable seat dimensions.
* Consistent floor-level placement pivots.
* Wall-aligned placement for applicable assets.
* Modular dimensions compatible with the building grid.
* Simplified collision geometry.
* Clear and accessible surfaces for placing decorative objects.
* Appropriate seating and placement attachment points.
* Consistent asset naming.
* Efficient topology and texture reuse.

Treat approximately 300–1,500 triangles as a starting target for ordinary furniture, not a rigid limit. More complex upholstered or display furniture may justify additional geometry.
Preserve recolorable mesh separation rather than merging everything at the expense of customization.
7. Production workflow and validation
Before creating the entire collection, produce a pilot batch consisting of:

1. Dining chair
2. Square dining table
3. Armchair
4. Short shelf
5. Woven basket

For each asset, provide:

* Front, side, back, top and three-quarter renders.
* A neutral geometry-only render.
* A fully textured render.
* An inventory-sized preview.
* Triangle and material counts.
* Placement dimensions.
* Identification of PrimaryColor and AccentColor regions.

Additionally, demonstrate the same models using multiple combinations of wood and accent colors. Include both light and dark wood to expose potential texture-tinting problems.
Render the furniture together in a small furnished scene alongside the approved pastries and plushies to verify visual cohesion and scale.
Do not mass-produce the remaining assets until the pilot batch has been reviewed and approved.
8. Knowledge graph integration
Record successful modeling methods, reusable furniture construction patterns, recoloring architecture, texture approaches, optimization methods and validation procedures in the existing GraphRAG knowledge graph.
Distinguish confirmed project requirements from experimental artistic recommendations.
The ultimate goal is a modular, extensible furnishing system with a consistent visual identity, not a collection of individually designed assets that are difficult to customize.
