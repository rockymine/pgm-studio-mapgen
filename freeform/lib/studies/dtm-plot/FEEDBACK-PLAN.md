# The author's walk, sorted: themes, what exists, and the order to tackle them

Sources: the walk (`maps-feedback.md`, transcript `pgm-buildlog/voice/2026-12-03_154818/voice-placed.txt`), the
author's summary afterwards, and an inventory of both repositories made for this plan (paths below; `studio/` is
pgm-studio `origin/main`).

**Superseded in its order and its means by the architecture the author settled the same evening**:
`ARCHITECTURE.html` beside this file (published at https://claude.ai/artifact/Qwq36SUDHmQj5TiGdNuVMD). There, every
rule and game piece lives once, in the studio's C#; the stepwise ground moves into the studio as a second ground
source; pgmvox's copies are deleted rather than wired. The themes and the walk's faults below still stand as the list
of what must come out right.

## The verdict that orders everything

**None of the seven maps could be finished.** No map writes a map.xml. The boards with wool rooms have no wool
monument to place the wool on. The map called DTM/CTW has no monument anyone could find. No spawn can be told on any
map. A map that cannot be played cannot be judged on its gameplay, so being finishable comes before every other theme.

**The end goal is automatic checks that flag a fault before the author walks the map.** Every ruling below names the
check that would have caught it. The rule for the work: a fix lands together with its check, so the same fault cannot
come back silently.

## The decision before the order: one system, not two

**The author's ruling: there must be one aligned set of rules, and pgmvox has grown into a second copy of the
system.** A bug fixed in one copy comes back from the other; the roof is the case in point. pgmvox earned its place,
since terrain and general capability improved greatly through it, but it has no middleman to the studio, and building
a map and writing its XML happen in both.

**The studio already decided this once, and the stepwise run went against it.** `pgm-studio/docs/pgmvox-port.md` (15
October) makes pgmvox the laboratory. A capability moves to the studio's C# once two boards have used it, and has one
implementation afterwards, guarded by a parity test. In the other direction, what the studio already does better
pgmvox takes from it: "the stamps (goal markers, build-zone outline, defence wall, wool-room loot, kit pairing), the
gates and the map.xml codec". The seven maps used pgmvox's own copies of these, or none.

**The middleman is the studio's engine, not its web page.** The C# projects under the page (`PgmStudio.Domain`,
`Pgm`, `Minecraft`, `Geom`) hold the voxel world, the stamps, the rules, the gates and the codec. pgmvox already
calls into them for one thing: every world is written through the studio's Anvil writer by `data/write_world.cs`, a
`dotnet run` script. The same bridge can carry the rest.

**Proposed split, for the author to decide.**

| belongs to | what | why |
|---|---|---|
| the studio's engine, once | every rule and every game piece: map.xml, teams, spawn, monument and its platform, wool room and wool monument, defence walls, build zone and its marks, houses and roofs, claims (trees, houses), and the checks (gates, `LayoutRules`, walk) | these must agree between every board and every tool; a second copy is the technical debt the author named |
| pgmvox, as the laboratory | what the studio cannot say yet: the stepwise lofted ground, finishing experiments, new landforms | prototyped on real boards, moved by the port protocol once proven |
| the bridge | a board handed from pgmvox to the engine: the built ground as a volume plus the places and objectives as intent; the engine stamps, writes the XML, runs the gates and the walk, and refuses what fails | one way through for every board, so a check exists once and runs everywhere |

**What has to be found out first.** Whether the studio's `WorldBuilder` stamps and gates can run on a volume that did
not come from its own plan, and what intent document they would need. That decides whether the bridge is a small
script like `write_world.cs` or work in the studio.

**One policy to revisit.** The port document says no phase adds a playtest check ("the author's review catches these
faults"). The author now asks for checks that flag faults before the review. Where checks are added, they are added
once, in the studio.

**What pgmvox does with its own copies.** Each copy of a studio concept is deleted, or kept only as the reference a
parity test reads, and its README names where the studio's lives. Known copies, from this walk: `play/rules.Map`,
`Build`, `mark_ground`, `objectives.build_marker`, `built/build` roofs and houses, `scenery/trees.claims`,
`map_ctw.defence_walls`, `volume/dress` room styles.

## The themes

| # | theme | what the author saw | maps |
|---|---|---|---|
| A | **Not finishable** | no XML, no wool monument, no monument, no visible spawn | all |
| B | **Rebuilt instead of reused** | build-zone marking, bedrock floor, spawn, monument platform, wool room, defence walls, roofs, clouds | all |
| C | **Bugs solved once already** | roof stairs by heading, houses cut and colliding, crowns touching | all |
| D | **New bugs** | snow columns on trees, snow edges, boulders filling only air and cut by cave cover, cave mouths left uncarved, a cave with no exit, a stray pit, unpainted foundations and monument ground, grass spread | 16, snow, dry |
| E | **Gameplay: routes and objectives** | paths that end short of the cave or the monument, spawns that face away from the wool, hill and building blocking sightlines, too many ways into a room, objectives without purpose, sections nobody visits | isles, hybrid, CTW, ridge, dry |
| F | **CTW structure** | lanes not built as lanes, rooms not boxed, walls not backed with bedrock, defence walls in encased lanes, entrances too close together, no void gaps | CTW, hybrid, isles |
| G | **Hybrid: two modes in one map** | "what makes this hybrid?"; the author dug the method into the hybrid map | hybrid, CTW |
| H | **Interiors and symmetry ("OCC")** | glowstone, a coarse dirt and cobble checker floor, pillars where nothing needs carrying, asymmetric middles, walls too straight | CTW, ridge, hybrid |
| I | **Terrain and look** | flats too flat against a mountain, unused upper ground, path colours, tree dumps; terrain otherwise fine | ridge, 16 |

## What exists for each, and where the maps went wrong

| theme | exists already | what the maps used | conflict |
|---|---|---|---|
| A, B: XML, build zone | pgmvox `play/rules.Map.xml` (rules.py:710), `Build` with void filter and `maxbuildheight` (:212), `mark_ground` lays block 36 (:326), `objectives.build_marker` ports the studio's outline marker (objectives.py:809); studio ST5, G6 | `finish.paint` lays bedrock at y0 under every column (finish.py:149); `to_worlds.py` writes no XML | yes |
| A, B: spawn | studio `SpawnStructureStamper` (pad, shell, open door, wool seats), SP1-SP10 (rules.md:105: faces the enemy, at the back of its lane) | a 5×5 colour pad, dropped by the finish; `Spawn(yaw=180)` hard-coded | yes |
| A, B: monument | studio ST6 bedrock plate 3 under the goal and a defence chest (`StructureStamper.StampPlatform`), ST7 sky marker, GO1-GO4; pgmvox `Destroyable` float and ground checks | a 1×3 obsidian column; no plate, no chest | partly |
| A, B, F: wool room | studio `WoolStructureStamper` (pad, entrance line, shell, corner chests), `MonumentStamper` (the wool monument), WL1-WL21, ST9/ST10; pgmvox `Wool`, `wool_rooms` | "keep" and "gatehouse" boxes dressed from `data/interiors.json` | yes |
| F: defence walls | studio ST4 (2 thick, level top, chests), ST8 (about 15 before the entrance, across a 10-20 mouth), model.md §5.14, approaches.md:112 | `map_ctw.defence_walls`: 1 thick, following the ground, inside an encased lane | yes |
| F, G: lanes | studio composer (`Composer`, `WoolBoxEmitter`, `SpawnBoxEmitter`, `ShapeCatalog`; forms I, L, Z, U, donut…); pgmvox `plan/approach.py` | hand-drawn spaces | yes |
| C: roofs | studio commits 47ddca63, 279b52bb; pgmvox `built/build._stair_top` ports both | the port probes world axes in a turned frame, a likely cause of "it depends on the heading" (not verified) | bug in the port |
| C: house claims | studio DR-HO: the claim is the stamped extent with its eaves plus a ring of one; 3 apart in a street; DR-CUT | `hamlet()` levels each site without looking at earlier houses; the claim book is the studio's `GroundClaims`, pgmvox keeps none | yes |
| C: tree crowns | studio DR-CLAIM and pgmvox `trees.claims`: apart by the larger crown, measured as discs | the same, which lets one tree's blocks overwrite another's | the author's rule is on blocks, not discs: no block of a tree overlaps or touches another tree's by a face; a diagonal touch is fine; trees may group, but each must read as its own tree |
| B: clouds | white stained glass clouds in `boards/hollowcrown/scripts/dressing.py:221` and three other boards | wool in all three themes | yes |
| D: grass spread | pgmvox `play/logic.Gamerules` (logic.py:394) | no XML, so no gamerules | unused |
| H: interiors | studio room styles (structures.md §7, floor rings §7.2, HS15) | `interiors.json`: glowstone in every style, a cobble and coarse dirt checker, pillars every 6-8 | yes; no written rule against glowstone or the checker anywhere yet |

## The proposed order

**1. Make the maps finishable, from what exists (themes A and B).** This is wiring, not invention, and it is what
every later check stands on. It is done through the bridge, by the studio's stamps, codec and gates; pgmvox's
copies (`rules.Map` and the rest) serve only until the bridge carries them, and are then retired.

- Emit map.xml: teams, spawns, objectives, build zone, gamerules with grass spread off.
- Drop the bedrock floor. Mark the ground with block 36 and the outline with `build_marker`.
- Stamp the monument's ST6 plate and the wool monument on every objective.
- Make the spawn visible as the studio's spawn structure. Write its yaw toward the enemy, not 180.
- **Checks:** the XML parses and names every objective; every wool has a monument; every objective has a platform; the
  spawn exists, faces the enemy and sees its objective's approach; no bedrock lies under void.

**2. Fix what was solved once already, by reusing the fix (theme C, the B leftovers).**

- Roof stairs under rotation: compare the port with `HouseStamper.StairTop` under a 90° turn.
- Houses claim by DR-HO, all houses placed before anything else may claim, never cut.
- Trees claim their whole block outline (trunk and leaves), not a disc: no block of one tree on or face-beside a
  block of another; diagonal contact allowed. A change to the studio's DR-CLAIM, made there.
- White glass clouds from hollowcrown's recipe.
- Strike glowstone and the checker floor from `interiors.json`.
- **Checks:** no block of a house is missing against its stamp; no tree's blocks overlap or face-touch another's; no glowstone in a map; no
  floor checker of dirt-like blocks.

**3. Fix the new bugs (theme D).**

- Snow lands on terrain only, never on trees, and fades instead of ending in a wall.
- Boulders replace every block they cover; nothing later cuts them (cave cover, paint).
- Cave mouths are carved through.
- Every cave has an exit where it belongs.
- Foundations and monument ground are painted.
- **Checks:** no snow column taller than 2; every boulder whole against its record; every cave mouth open to the air;
  every cave reaches two exits; no bare stone at the surface under a house or a monument.

**4. Gameplay: routes and objectives (theme E).** The structure of routes exists already (the studio's walk,
`LayoutRules`, GO and WL; pgmvox `plan/graph`, `plan/approach`, `read/walk`); the work is to run it on these boards
through the bridge, not to write it. What a spawn can actually *see* is the new part.

- Every path ends at an objective, a cave or a spawn.
- The spawn sees the way to its objectives.
- The number of objectives per team is stated.
- Ground nobody has a reason to visit is cut.
- **Checks:** a walk from each spawn reaches every objective; path ends lie on a place; a sightline from the spawn;
  GO1-GO4 and WL from the studio's `LayoutRules`.

**5. CTW structure and the hybrid method (themes F and G).** This is the largest part and needs 1 and 4 under it.
**It is a way of thinking, not a template.** Followed literally, every board would come out alike; the stepwise
lofted boards showed that an ordered process can still give boards that feel like no copy of each other, because
each step reads what the steps before it made. The choices stay free at every stage: which approach form, where the
box sits, what goes hollow, which side opens, what is cut. The author's method, coarse to fine:

1. Place the monument, the spawn and the wool room.
2. Box round them.
3. Plan the path.
4. Where two modes meet, take the approaches from the composer as boxed sections (the L approach, the donut…).
5. Decide late what becomes hollow or underground. The box is the provenance: room and approach already have a lane's
   shape.
6. Give the lane void gaps on both sides, and an open side to the air, so an observer can see the two modes combined.
7. Box in rooms and lanes behind bedrock, a defined cube of gameplay, with 1-2 blocks of fill behind each wall so it
   can be dressed.
8. Cut away routes so movement narrows the closer players come to the wool room.

The rules that come with it:

- Defence walls only on open-air approaches, by ST4 and ST8.
- No two entrances close together.
- A tunnel at least 13 high.
- The middle not entirely build zone.
- **Checks:** every wall of a lane or room backed with bedrock; void beside every lane; the number of ways into each
  room; distance between entrances; a room's approach matches a composer form.

**6. Interiors and symmetry (theme H), after the structure stands.** The author asked for no walls, roofs or floors
to be designed yet. Write down the rules now, apply them when interiors return:

- Pillars at corners.
- A symmetric middle.
- A rim framing the roof in another material.
- A floor pattern aligned with it.
- No glowstone.
- No dirt and cobble checker.

**7. Terrain and look (theme I), last.**

- Flats against a mountain lean into it.
- Path colouring.
- Tree dumps out in the open, shaped like the author's example on design 16.

## Why this order

Steps 1-3 are mostly alignment with code that exists, cheap and certain, and without them no map can be played or
checked. Step 4 needs a playable map to measure. Step 5 is new design and needs both the playable base and the route
checks. Steps 6-7 are look, which the author set aside: "I want to focus on the larger shape mistakes."
