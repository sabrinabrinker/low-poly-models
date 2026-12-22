# Reading notes for the art direction addendum

Every source below was opened on 2026-12-21. Findings are paraphrased. The talk reports
AC-S3, AX1, AX2 and AX3 were written independently of one another; AC-S4 translates AC-S1
and AC-S5 builds on AC-S3, so neither counts as a second witness.

## Sources

- AC-S1 (primary): Nintendo job site: furniture designer's article, https://www.nintendo.co.jp/jobs/keyword/90.html. Primary. Undated page by the game's furniture lead.
- AC-S2 (primary (listing only)): CEDEC 2020 session listing, https://cedec.cesa.or.jp/2020/session/detail/s5e83d23ea16ad.html. Primary, but only a listing: speakers, title, abstract.
- AC-S3 (secondary): 4Gamer report of the CEDEC 2020 talk, https://www.4gamer.net/games/433/G043370/20200905003/. Secondary, detailed.
- AC-S4 (secondary): Nintendo Everything: translation of the furniture article, https://nintendoeverything.com/animal-crossing-new-horizons-dev-on-how-the-furniture-was-made/. Translation of AC-S1, so not an independent source.
- AC-S5 (secondary): VGC summary of the CEDEC talk, https://www.videogameschronicle.com/news/animal-crossings-developers-say-the-series-must-continue-to-evolve/. Secondary, built on the 4Gamer report.
- AC-S6 (primary): Nintendo: decorating tips, https://play.nintendo.com/news-tips/tips-tricks/animal-crossing-new-horizons-discover-tips/. Player-facing tips. Nothing about production.
- AC-S8 (primary (engine documentation)): Roblox docs: CollisionFidelity and mesh collisions, https://create.roblox.com/docs/workspace/collisions.md. Primary for engine behaviour.
- AC-S9 (primary (engine documentation)): Roblox docs: pathfinding, https://create.roblox.com/docs/characters/pathfinding.md. Primary for engine behaviour.
- AC-S10 (primary (engine documentation)): Roblox docs: BasePart, https://create.roblox.com/docs/reference/engine/classes/BasePart.md. Primary for engine behaviour.
- AX1 (secondary): Famitsu report of the CEDEC 2020 talk, https://www.famitsu.com/news/202009/05205296.html. Secondary, independent of 4Gamer.
- AX2 (secondary): Denfaminico Gamer report of the CEDEC 2020 talk, https://news.denfaminicogamer.jp/kikakuthetower/200905b. Secondary, independent of 4Gamer.
- AX3 (secondary): GAME Watch report of the CEDEC 2020 talk, https://game.watch.impress.co.jp/docs/news/1275222.html. Secondary, independent of 4Gamer.
- AX4 (secondary): Houzz: how to choose the right sofa back, https://www.houzz.com/magazine/sofa-secrets-how-to-choose-the-right-sofa-back-stsetivw-vs~74354788. A buying guide; it does not describe how a back is built.

## Findings

- [AC-S1, AC-S4] The furniture lead writes that each piece keeps its own personality while fitting the world, and that plain realism was not the goal.
- [AC-S1] Outside studios got a written art guideline and specifications with many pictures, modelled from real objects on their desks, and still needed group discussions and regular reviews of finished pieces, because documents alone could not cover everything.
- [AC-S2] The 2020 talk was titled around symbolic design that widens the imagination. The art concept for the first HD entry was rebuilt after going through the history of the series.
- [AC-S3, AX1, AX2, AX3] Symbolic design means catching what makes a thing itself, keeping only what its role in the game needs, and leaving a gap for the player's imagination.
- [AC-S3, AX1, AX2, AX3] Too much information makes the player passive and too little is tiring. High resolution tempts artists to keep too much, and the team kept asking whether the screen said too much.
- [AC-S3, AX1, AX3] The electric fan: real fans were studied, then guard, swivel and the dented button were kept, the stand was lengthened to suit the character, and the blades became the face through colour and a sticker because the guard caught the eye first.
- [AC-S3, AC-S5, AX1, AX2, AX3] Detail follows the role in play. Fish and insects are drawn closer to life because players collect and show them; grass, flowers and trees are simpler because many copies stand side by side; the player character sits between.
- [AC-S3, AX1, AX2, AX3] Large things drop parts (fewer railings, simpler doors) and small things keep a convincing structure, so that a pool and a cup look like one set.
- [AC-S3, AX1, AX3] One model with other textures can belong to very different rooms: a washbasin in several home styles, a whiteboard for an office, a team or the police. Variants were planned piece by piece.
- [AC-S1, AC-S3] Furniture turns all the way round in the game, so backs and sides are modelled too; and players use pieces in ways nobody planned, so designers should imagine how it will be played with.
- [AC-S1, AC-S3, AX1, AX2, AX3] Rooms sit on an invisible square grid. The two-tile bed, matched to the character, was the first size reference, and each piece that came out right became a reference for the next. Small things take one tile, the largest nine, and height stops at four.
- [AC-S8] Collision shapes rank Box, Hull, Default, PreciseConvexDecomposition from cheapest to dearest. A Hull wraps the whole mesh, so it suits things without notable hollows.
- [AC-S10] CanQuery only takes effect while CanCollide is off; spatial queries never return a part whose CanQuery is false.
- [AC-S9] A path is computed for an agent radius of 2 and a height of 5 studs unless you set others, and a part marked as a pathfinding modifier must have CanCollide off.
- [AC-S3, AX1] Walls and floors may run from symbolic to realistic, but their brightness and grain are set so that they carry the furniture and characters in front of them.
- [AX1, AX3] Modelled grass over the ground pattern hid the weeds players should pick, so the ground became a pattern with real blades only beside objects.

## What the sources do not say

- Nothing about textures, shine, roughness, shaders, texture sizes, triangle counts, lighting or collision.
- Only Famitsu (AX1) and 4Gamer (AC-S3) mention walls and floors.
- Only Famitsu describes corners: old right-angled outlines were redrawn with softer corners and varied line weight.
- No formal approval process appears in the talk reports; the furniture article (AC-S1) describes the reviews.
- Correction to the addendum's register: AC-S7 (Nintendo's web series for beginners) is written by editors of a
  games site for players, so it only shows that players can customise items. It is not evidence for production.
- AC-S6 is likewise advice for players.
- AX4 says an attached back looks neat and keeps its shape while loose pillows look casual. It does not explain
  how a back is built or how a seat meets the arms. That part of the armchair rule is the user's and ours.
