# The author's walk of eight studio-built worlds (8-9 December, 23:26-00:46)

The worlds installed on the build server from `claude/terrain-generation-experiments-d7hrln` and `claude/hybrid-map`
were walked in this order: map-hybrid-r5, map-snow-r8, placed_moor, map-bowl-ctw, map-hybrid-r6, map-hybrid-r7,
placed_moor_fells, observer_showcase. Nothing was played. The author flew, spoke, marked and dug.

**The record.** Voice: `BuildLog/sessions/2026-12-08_232425/` (`transcript-full.jsonl`, 403 sentences, and
`voice-paired.txt`, each sentence with where the author stood and looked). BuildLog: `2026-12-08_232425.jsonl` beside
it (1,289 blocks placed, 1,035 broken, 173 WorldEdit edits). The edited worlds stay as they are, as the record of what
the author showed.

**The edits are the worst offenders, not a sample.** On each board the author touched the ground that did the most to
make it bad, and saw smaller offenders only once those were fixed. On map-bowl-ctw that is nearly everything the author
objected to, so its untouched ground reads as accepted, apart from the second wool room and the entry passage into the
enclosure (x -16..22, z 108..162), which came too many. On map-snow-r8 the surface was edited and the outside talked
about; reshaping it for the mountain peaks was too much.

**Whisper's mishearings are put right below**: "wall room" is *wool room*, "stone break" is *stone brick*, "PJM Vox"
is *pgmvox*, "capture the wall" is *capture the wool*, and "addressing" is *dressing*.

| world | what the author changed |
|---|---|
| map-hybrid-r5 | 502 placed, 365 broken; each half moved 18 blocks with `//move`, and a row stacked into the gap |
| map-snow-r8 | 354 placed, 245 broken |
| placed_moor | 238 placed, 178 broken |
| map-bowl-ctw | 194 placed, 243 broken; three `//fill`s, two cuts, and a `/repl` of wool |
| placed_moor_fells | its drawn half cleared with four `//s 0`, one undone and redone ("now it's back to what it was") |

## Across every map

| ruling | the author's words / where |
|---|---|
| **The base shapes are good; what breaks them is small-scale artefacts.** Single blocks, one-block holes, one-block indents, thin ridges of one block standing on their own, spurs ("a foot or a leg coming out", "spaghetti noodle"), sharp triangles against a line. One-block holes are worst because a running player gets stuck in them. | hybrid-r5 23:38-23:43, snow 00:09-00:12, bowl 23:25-00:30 |
| **Straight lines read as made.** A crest or edge that runs too long in one direction, or a perfect staircase of equal steps, looks unnatural. Steps of differing length are "not as bad"; offset the lines "so that their edges do not end up parallel all the time" and add smaller steps. | hybrid-r5 23:34, 23:43; snow 00:03-00:05, 00:08; placed_moor 00:17, 00:19 |
| **The goal is a Goldilocks zone** between noisy, unwalkable ground and ground that is "too geometric or too regular". Good: plateaus of varying width, layered as steps, each wide enough to stand and fight on, which can be sprint-jumped along "without any erratic movements". | placed_moor 00:20, snow 00:13-00:14 |
| **Structure is not ground and must not be textured as ground.** Walls, ramps and inset rooms of a built structure took the ground paint. "This wall right here should be red as a wall and nothing else." A ramp in a transition area may go either way; one at a structure should keep its own material. | hybrid-r5 23:28-23:32 |
| **The dressing is mis-layered.** Floor material where snow belongs; stone laid on top of dirt everywhere on snow ("dirt below snow is fine, but not stone below dirt"); stone and stone brick mixed and running through above. | hybrid-r5 23:32, snow 23:56-23:57, hybrid-r6 00:38 |
| **The board must line up with the build zone.** A flat front line says "build anywhere", so players bridge where the zone ends and fall into the void. On map-hybrid-r5 the north half (z 9..96) moved 18 blocks in -x and the south half (z -97..-10) 18 in +x; a `//move 16` was undone. `//stack 4` then copied the row at z 9 into z 5..8, so the gap is 14, not 18. hybrid-r6 and r7 need the same. | hybrid-r5 23:50-23:54, r6 00:39, r7 00:43 |
| **Mark the build zone's edge the way the composer does, with redstone lines**, visible from the edge, not while walking. Underground too, at the positions the author marked. | hybrid-r5 23:27, 23:33 |
| **A stray 2x2 bedrock near 0,0 is the server's, not the board's.** No stored world holds it; the server adds it on load, at (-1..0, 0, -1..0) on map-hybrid-r5 and (-17..-16, 0, -17..-16) on placed_moor and map-bowl-ctw. | hybrid-r5 23:51, bowl 00:36, placed_moor 00:22 |
| **Trees: every kind the library has is placed on one map**, materials mixed in one tree where others use two, crowns colliding, an acacia inside a boulder. | hybrid-r6 00:40, hybrid-r7 00:42 |
| **Boulders grow into lanes and block paths.** | hybrid-r7 00:41 |
| **Water still updates and freezes; set the map's rules so it does not.** | snow 00:09 |
| Texturing is left for later: "texturing is ass, but shaping is more important right now." | snow 00:03 |
| **Fill colours carry no meaning**: "randomly switching the blocks… only the placement has meaning." | snow 00:04 |

## map-hybrid-r5

- Placement of the build-zone marking: "kind of right here, just like how the composer does it with the redstone lines".
- The author's own diagnosis of the artefacts: "the nature of the points and lines that got picked… creates such a spur
  which just reads as noise." A stair area at (14, 22, 57) "feels unnatural", with a gap.
- The markers: lapis marks an artefact, and a lapis diagonal the 1:1 ramp wanted, at (-30..-28, 19..28) and (-5..-3,
  18..28), and again at (-9..-5, 59..61) and x 71..73. Red wool at y 1-2 marks the underground lines, along x -29 (z
  44..79) and x -17..-12 (z 21..61). Red clay at (-27..-19, 18, 81) is the wall that "should be red as a wall".
- A marked section should follow a line, with the room inset. The wool-room wall at (-27..-19, 11..17, 81..83) comes
  one block forward: `//move 2`, `//move 2`, then `//move 1` back.
- The main attacker approach is "just too tall": make one diagonal ramp, a perfect diagonal here ("the best angle we
  can do here"), and the same on the far side.
- A plateau corner should come down to connect to the path and the other flats. Two-block cliffs elsewhere are fine.
- **Underground bedrock wall:** where it would go is shown; three blocks tall was too high. Lower, it still does not
  block the lane but gives a foundation for a defence.
- **The defence chest's order was never touched**: items stood in one row. The author arranged them symmetrically
  (two pickaxes as the axis, dark oak around them) in the chest at (22, 21, 48), which stands at about (4, 21, 48)
  after the move. Read the chest contents from the world.
- The monument is very close to spawn; kept for now.
- The build zone in the middle only: the lane in front of the walls is "a bit slim at nine blocks"; the gap is 18.

## map-snow-r8

- Better than the pgmvox version: the bowl "definitely looks more realistic", but its side is not angled, a steep cliff
  with no transition. A bump in the middle reads as a rock, not a hill, which is fine.
- **The wall behind the spawn is too thin.** Spawn should sit in a gap between a left and a right hill. The author
  removed it, 541 blocks over (-1..-9, 29..47, 113..117), at 00:02:40.
- Praise: "this ledge follows a nice angle, looks good from the side" at (-44, 40, 51). The author's own freehand curve
  at (29..38, 50..59) "still looks symmetric… okay".
- The pgmvox bowl has "multiple rings". The east cliffs near spawn give a steeper angle of attack and could take a tree
  or a structure. A question about the map's edge was not understood and is still open.
- **The west edge has about five peaks that are not shown**; one line already does better. The edge continuation is too
  linear; the east edge is one straight line and must be split, which also fixes a pit.
- The north half: "spaghetti noodle", ultra-long sharp triangle, legs and pointers ("another rectangle pushed against
  something"). Fill or remove.
- **The south run from the monument to the middle is good**: stepped plateaus of varying width with no artefacts.
  "The base is good and the base doesn't need much of a change. So fine-tuning is going to be difficult."
- The front is navigable and the plateau positions are good, possible places for trees or houses. The edges need more
  definition: more crests around them, "actually thinking about silhouettes of mountains".

## placed_moor (capture the wool)

- A ten-block hole that a player gets stuck in: fill it or enlarge it a lot. The author enlarged it, about 25 columns
  lowered at (13..16, 67..71), then lowered 80 cells at (2..11, 62..73) to y 8 after "one straight line, one diagonal
  line". The hole is the spawn-apron loft's own course 6 at (14..16, 67), (15..16, 69) and (16, 71), with mesh and road
  at 7 around it.
- "This three block thing is immediately obvious" at nw-knoll (-12, 9, 25), filled at (-16..-12, 24..28) and (-7,
  27..31).
- The lowest area between two crests is a curved "boomerang"; a four-long, one-deep line of grass; single blocks.
- A 12-wide straight line in natural ground.
- The ground in front of the orange wool's two chests is a triangle: not good.
- North-west: a big area split by a ramp off the northern crest, a perfect ramp of two-block-wide steps,
  "completely unacceptable" for natural terrain. The author pulled it out and removed a long tongue on the hill top,
  leaving "a large plateau, a thinner plateau. It just looks nicer now."
- The small platform is the server's bedrock; the box of bedrock and ladders at (-2..1, 22..26, -4..3) is an observer
  spawn. The big rectangle that is not terrain is `mid-stone-0-9`, a 24x24 slab at (-12..12, -12..12), height 9.
- "I really don't know if I'm delivering enough data to tell a story about terrain."

## map-bowl-ctw

- The first try at combining the composer with enclosure. The vertical drop where nothing lines up is already
  documented.
- **The spawn faces north, where there is nothing; it must face west.** It would have to be moved and rotated.
- "This is a base terrain that is way too noisy": count the single blocks first, then one-blocks against something,
  then indents, spurs, pipes, triangles. The author fixed many of them; "much better than it was before".
- **The bowl around the spawn is too large for its size** and the bowl effect is no good. A staircase must become a
  lofted side hill. The same bowl needs fixing at the wool room. The author cut it back, 4,979 blocks over (32..61,
  0..23, 80..88) at 00:31:23, and cut 362 blocks at (-3..9, 14..20, 89..99) at 00:35:02.
- Three holes filled with `//fill`: at (37, 16, 93), (17, 14, 84) and (8, 13, 73). "These three steps a bit close."
- Accepted: "one block at the corners from that transition — it's fine". Praise: "this whole section is fine" at (-5,
  14, 89), "nothing to complain about" at (-14, 18, 104).
- A white-marked piece, near (24, 15, 80), feels disconnected from the hillside: integrate it or remove it. Another piece is pulled out too
  far, on the main approach to the walls.
- The middle island is the composer's, untouched. "The terrain has some identity to it." Whether the author's edits
  can be expressed as parameters is open.

## map-hybrid-r6 and map-hybrid-r7

- r6: the dressing again (stone and stone brick mixed, running through above); "texturing is diabolical" was taken
  back at once ("not so much"); "this map has character"; a strange build, a 10-tall column at (-28, 33..42, 82), the
  author could not explain ("is this pgmvox, not the studio?"). "Otherwise, I like the
  underground layout."
- r7: boulders grow into the lane and one fully blocks a path; an acacia sits in a boulder; a small void gap; the wool
  room's stone brick may or may not be intended. "The layouts of the hybrid maps: good."
- Both need the build-zone alignment fix from r5.

## placed_moor_fells

- "You can use the terrain to just bypass the lane. You don't do that on a capture the wool map." The map does not have
  enough space for it. The author cleared the drawn half with `//s 0` at 00:43:56-00:45:06: (-17, 0, 26)-(-47, 33, 66),
  18,437 blocks; (20, 0, 77)-(49, 37, 126), 23,247 blocks after a first try of 6,415 was undone; (19, 0, 97)-(9, 32,
  130), 3,989 blocks. "Back to what it was" is Placed Moor's footprint. "Wrong position" was said at (24, 3, 77).

## observer_showcase

- Signs can use colour or bold sections.
- A lamp stands exactly where players stand: not good.
- "The spawns do have character", but the walk was about the terrain.

## Where the terrain artefacts come from

**The walked boards rebuild exactly, so a cause can be tested by changing one thing.** map-bowl-ctw, map-hybrid-r5
and placed_moor rebuild from their stored layouts on pgm-studio `49372a4` with 0 of 16,576, 12,390 and 7,066 columns
different from their build records. map-snow-r8 rebuilds exactly only on `2b03b32c`, the studio as it stood when the
board was built, from the layout committed with its world in `d9a000fb`. Two commits of 5 December, `ec732fd7` and
`0386467a`, change 1,180 of its columns.

**A variant is judged against the author's own edits.** For each hand-edited column the question is whether the
variant builds a height nearer the author's or further from it. Beside that, three counts over the walked half: one-block
features (peaks, pits, juts, indents), cells on a straight terrace edge of 8 or more, and cells in a staircase of three
or more equal treads, the last two as shares of all terrace-edge cells.

**One-block noise comes from road sides, because every station draws its own setback and rise.** `SideLoft.Frames`
walks a road in stations 3 to 5 blocks apart and draws each station's setback and whole-block rise independently of the
last. A side stating rise 0-2 stands 0, 2, 0 on neighbouring frames, and the loft between them is a sawtooth of steps,
juts and spurs.

**Holding each side at the middle of its ranges builds the author's own edit.** It keeps every station in place, so it
isolates the draws. On map-bowl-ctw it moves 42% of the edited columns toward the author's height and 0.3% away, and
one-block features on the walked half fall from 63 to 17. On placed_moor it is 20% and 0%, on map-hybrid-r5 21% and 4%.
Holding the snow road's rise at 0 gives 24% and 0.4%.

**A held side trades the noise for straight lines.** It is a parallel offset of the road, so straight edges on
map-bowl-ctw rise from 0.12 to 0.21 of terrace edges. A side whose setback and rise drift along the road, each station
at most a fifth of the range from the last, sits between: 31% toward and 5% away on map-bowl-ctw. On map-snow-r8 the
drift moved more away than toward, because its cliffs are sides and changed with it.

| board | variant | one-block | straight | stairs | edits toward | away |
|---|---|---|---|---|---|---|
| map-bowl-ctw | as built | 63 | 0.12 | 0.19 | | |
| map-bowl-ctw | sides held | 17 | 0.21 | 0.14 | 42% | 0.3% |
| map-bowl-ctw | sides drifting | 48 | 0.16 | 0.22 | 31% | 5% |
| map-bowl-ctw | no sides | 24 | 0.20 | 0.27 | 35% | 8% |
| placed_moor | sides held | 10 (15) | 0.16 (0.10) | 0.04 (0.09) | 20% | 0% |
| placed_moor | no sides | 12 | 0.13 | 0.10 | 51% | 0% |
| map-hybrid-r5 | sides held | 83 (82) | 0.19 (0.20) | 0.25 (0.25) | 21% | 4% |
| map-hybrid-r5 | no sides | 84 | 0.18 | 0.26 | 10% | 30% |
| map-snow-r8 | rise held at 0 | 532 (574) | 0.09 (0.07) | 0.29 (0.28) | 24% | 0.4% |
| map-snow-r8 | today's code | 566 | 0.08 | 0.29 | 13% | 0% |

Numbers in brackets are the board as built. On map-hybrid-r5 a road with no sides contradicts 30% of the edits: there the
author built ground up beside the road, which is what a side does.

**Crests are the other one-block source.** A crest is a band one or two blocks wide, so its ends and bends stand alone.
On map-bowl-ctw 38% of crest columns lie within a block of an edit, against 15% for the board. Removing crests cuts small
features but moves 32% of placed_moor's edits away, so the crests are wanted and their ends are not.

**Straight lines and even staircases come from the mesh's flat triangles.** `ShapeMesh` fills each triangle of the
stated and rim points with a plane before rounding, and a rounded plane is a staircase of treads 1 ÷ slope long between
straight edges. The ease toward a blur cannot change that, since a blurred plane is the same plane. The mesh holds 86% of
map-bowl-ctw's straight-edge cells and 95% of its staircase cells, 88% and 91% on placed_moor, 88% and 98% on
map-snow-r8.

**map-snow-r8 shows the mesh bare.** With its eleven modifiers removed, the share of terrace edges in equal staircases
rises from 0.28 to 0.51 and straight edges from 0.07 to 0.13, while one-block features fall from 574 to 166. The noise
and ridge masks hide the mesh's regularity by breaking it into one-block noise.

**Terrace-scale variation in the mesh was tested and half works.** A patched studio added smooth value noise to the mesh
before rounding, 12-20 blocks per wave and 0.8-2.5 blocks deep, faded out near held ground. On placed_moor staircases
fell from 0.087 to 0.031 with 16% of edits toward and none away. On map-bowl-ctw staircases fell from 0.19 to 0.14 and
straight edges from 0.12 to 0.09, 11% toward and none away. It did little on map-hybrid-r5 and was mixed on map-snow-r8.

**Lofts are not the problem on placed_moor.** Lofts hold 23% of the walked half and 11% of their columns lie within a
block of an edit, half the board's rate. Building it with no lofts raises straight edges from 0.10 to 0.17 and staircases
from 0.09 to 0.18. The 12-wide line at x -28, z 74-79 is in the orange-apron loft and is the exception.

**On map-snow-r8 the edits were single pits and one-wide ridges.** 43% of pits lie within a block of an edit, eleven
times the board's rate, and 29% of one-wide ridges. Removing `rough` alone moves 9% of edits toward and none away;
removing the ridges and the lake touches almost none.

**What the author is likely to call bad is a single block apart or a long straight line.** On map-bowl-ctw, where
untouched ground is accepted, a spur tip lies within a block of an edit 4.7 times as often as the board, an indent 4.1
times, a one-to-two wide finger 3.5 times. On placed_moor a straight edge is 4.0 times and a terrace two wide or less
3.8 times. Terraces seven wide or more, ground under slope 0.3, level places, slabs and enclosures run at the board's
rate or below.

**Regularity alone passes.** The praised snow ledge at (-44, 40, 51) is 45% equal treads with curving edges, and
map-hybrid-r5's uneven staircases lie near an edit at a fifth of the board's rate. What fails is a run that is equal and
straight at once, as the perfect ramp on placed_moor was.

## Paint and layers, traced

**Snow is missing wherever an enclosure claims the column.** The export lays snow only where a column's provenance pass is
`Ground` (`WorldBuilder.cs:602`), and it claims every cell of a made layer's surface as `Made` even where the top is the
land's own grass. On map-hybrid-r5, 764 columns at y 36 or above have no snow, in rectangles over the underground
enclosure, while all 358 ground-claimed columns at that height have it. (-23, 36, 58) is one: grass, the enclosure's
floor under it.

**The surface took the floor material where the enclosure's floor reaches it.** On 280 columns at x -27..-14 and 13..26,
z 34..43 and -44..-35, map-hybrid-r5's ground layer is painted with the enclosure's `lining` theme, so the top is polished
andesite, as at (-23, 35, 41). Those columns are claimed `Made` too and take no snow either.

**Structure walls read as ground because the lining's wall is one band thick.** map-hybrid-r5's `lining` theme states its
wall as team clay at y 18, one block, then hands over to stone. The passage's walls from the floor at y 8 to the roof's
bedrock at y 24 are stone, the same as the ground's fill, as at (-5, 17, 25). The red clay the author laid at (-27..-19,
18, 81) replaced stone.

**Stone lies over dirt on map-snow-r8 because the slope switch chooses only the top block.** `snowfield`'s surface is one
top block, two of dirt, then stone; under 40° the top is snow or packed ice and from 40° stone, cobble or andesite. Every
spot the author named is 55-56°: (31, 58) is stone at y 12 over dirt at y 10-11, and (-19, 48), (-18, 44) and (-30, 29)
are the same. Letting slope choose the whole stack is the fix.

**The r6 and r7 trees and boulders come from the board script, not the studio's export.** `specs/map-hybrid-r5/build.cs`
on `claude/hybrid-map` cycles eight tree styles round-robin on a 6-block lattice jittered by up to 2, so two props can
stand 2 apart. Every third point is a boulder, one style size 6, and props keep only 4 blocks off a road's centreline.

**Water freezes on map-snow-r8 because its biome is Cold Taiga.** The biome is 30, which forms ice in 1.8; the map states
no `block-physics` rule, which the corpus uses 76 times, and `level.dat` sets only daylight, mobs and weather
(`LevelDatWriter.cs:23`). Whether `block-physics` also stops ice forming is a question for PGM's source.
