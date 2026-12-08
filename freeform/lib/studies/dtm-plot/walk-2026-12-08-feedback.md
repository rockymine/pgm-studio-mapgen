# The author's walk of eight studio-built worlds (8-9 December, 23:26-00:46)

The worlds installed on the build server from `claude/terrain-generation-experiments-d7hrln` and `claude/hybrid-map`
were walked in this order: map-hybrid-r5, map-snow-r8, placed_moor, map-bowl-ctw, map-hybrid-r6, map-hybrid-r7,
placed_moor_fells, observer_showcase. Nothing was played. The author flew, spoke, marked and dug.

**The record.** Voice: `BuildLog/sessions/2026-12-08_232425/` (`transcript-full.jsonl`, 403 sentences, and
`voice-paired.txt`, each sentence with where the author stood and looked). BuildLog: `2026-12-08_232425.jsonl` beside
it (1,289 blocks placed, 1,035 broken, 173 WorldEdit edits). The edited worlds stay as they are, as the record of what
the author showed.

**Whisper's mishearings are put right below**: "wall room" is *wool room*, "stone break" is *stone brick*, "PJM Vox"
is *pgmvox*, "capture the wall" is *capture the wool*, and "addressing" is *dressing*.

| world | what the author changed |
|---|---|
| map-hybrid-r5 | 502 placed, 365 broken; the whole board moved with `//move` |
| map-snow-r8 | 354 placed, 245 broken |
| placed_moor | 238 placed, 178 broken |
| map-bowl-ctw | 194 placed, 243 broken; three `//fill`s and a `/repl` of wool |
| placed_moor_fells | one smooth, undone ("now it's back to what it was") |

## Across every map

| ruling | the author's words / where |
|---|---|
| **The base shapes are good; what breaks them is small-scale artefacts.** Single blocks, one-block holes, one-block indents, thin ridges of one block standing on their own, spurs ("a foot or a leg coming out", "spaghetti noodle"), sharp triangles against a line. One-block holes are worst because a running player gets stuck in them. | hybrid-r5 23:38-23:43, snow 00:09-00:12, bowl 23:25-00:30 |
| **Straight lines read as made.** A crest or edge that runs too long in one direction, or a perfect staircase of equal steps, looks unnatural. Steps of differing length are "not as bad"; offset the lines "so that their edges do not end up parallel all the time" and add smaller steps. | hybrid-r5 23:34, 23:43; snow 00:03-00:05, 00:08; placed_moor 00:17, 00:19 |
| **The goal is a Goldilocks zone** between noisy, unwalkable ground and ground that is "too geometric or too regular". Good: plateaus of varying width, layered as steps, each wide enough to stand and fight on, which can be sprint-jumped along "without any erratic movements". | placed_moor 00:20, snow 00:13-00:14 |
| **Structure is not ground and must not be textured as ground.** Walls, ramps and inset rooms of a built structure took the ground paint. "This wall right here should be red as a wall and nothing else." A ramp in a transition area may go either way; one at a structure should keep its own material. | hybrid-r5 23:28-23:32 |
| **The dressing is mis-layered.** Floor material where snow belongs; stone laid on top of dirt everywhere on snow ("dirt below snow is fine, but not stone below dirt"); stone and stone brick mixed and running through above. | hybrid-r5 23:32, snow 23:56-23:57, hybrid-r6 00:38 |
| **The board must line up with the build zone.** A flat front line says "build anywhere", so players bridge where the zone ends and fall into the void. The author moved all of map-hybrid-r5 by 2, 16 and 18 blocks so one edge meets the zone, then pulled an edge out with `//stack` so the front line reads. hybrid-r6 and r7 need the same. | hybrid-r5 23:50-23:54, r6 00:39, r7 00:43 |
| **Mark the build zone's edge the way the composer does, with redstone lines**, visible from the edge, not while walking. Underground too, at the positions the author marked. | hybrid-r5 23:27, 23:33 |
| **A stray bedrock block / platform near 0,0** appears on several boards, unexplained. | hybrid-r5 23:51, bowl 00:36, placed_moor 00:22 (a small observer platform) |
| **Trees: every kind the library has is placed on one map**, materials mixed in one tree where others use two, crowns colliding, an acacia inside a boulder. | hybrid-r6 00:40, hybrid-r7 00:42 |
| **Boulders grow into lanes and block paths.** | hybrid-r7 00:41 |
| **Water still updates and freezes; set the map's rules so it does not.** | snow 00:09 |
| Texturing is left for later: "texturing is ass, but shaping is more important right now." | snow 00:03 |

## map-hybrid-r5

- Placement of the build-zone marking: "kind of right here, just like how the composer does it with the redstone lines".
- A marked section should follow a line, with the room inset. A wall comes one block forward.
- The main attacker approach is "just too tall": make one diagonal ramp, a perfect diagonal here ("the best angle we
  can do here"), and the same on the far side.
- A plateau corner should come down to connect to the path and the other flats. Two-block cliffs elsewhere are fine.
- **Underground bedrock wall:** where it would go is shown; three blocks tall was too high. Lower, it still does not
  block the lane but gives a foundation for a defence.
- **The defence chest's order was never touched**: items stood in one row. The author arranged them symmetrically
  (two pickaxes as the axis, dark oak around them) in the chest at (22, 21, 48). Read the chest contents from the world.
- The monument is very close to spawn; kept for now.
- The build zone in the middle only: the lane in front of the walls is "a bit slim at nine blocks"; the gap is 18.

## map-snow-r8

- Better than the pgmvox version: the bowl "definitely looks more realistic", but its side is not angled, a steep cliff
  with no transition. A bump in the middle reads as a rock, not a hill, which is fine.
- **The wall behind the spawn is too thin.** Spawn should sit in a gap between a left and a right hill.
- **The west edge has about five peaks that are not shown**; one line already does better. The edge continuation is too
  linear; the east edge is one straight line and must be split, which also fixes a pit.
- The north half: "spaghetti noodle", ultra-long sharp triangle, legs and pointers ("another rectangle pushed against
  something"). Fill or remove.
- **The south run from the monument to the middle is good**: stepped plateaus of varying width with no artefacts.
  "The base is good and the base doesn't need much of a change. So fine-tuning is going to be difficult."
- The front is navigable and the plateau positions are good, possible places for trees or houses. The edges need more
  definition: more crests around them, "actually thinking about silhouettes of mountains".

## placed_moor (capture the wool)

- A ten-block hole that a player gets stuck in: fill it or enlarge it a lot.
- The lowest area between two crests is a curved "boomerang"; a four-long, one-deep line of grass; single blocks.
- A 12-wide straight line in natural ground.
- The ground in front of the orange wool's two chests is a triangle: not good.
- North-west: a big area split by a ramp off the northern crest, a perfect ramp of two-block-wide steps,
  "completely unacceptable" for natural terrain. The author pulled it out and removed a long tongue on the hill top,
  leaving "a large plateau, a thinner plateau. It just looks nicer now."
- A small observer platform and one big rectangle near the spawn that is not terrain.

## map-bowl-ctw

- The first try at combining the composer with enclosure. The vertical drop where nothing lines up is already
  documented.
- **The spawn faces north, where there is nothing; it must face west.** It would have to be moved and rotated.
- "This is a base terrain that is way too noisy": count the single blocks first, then one-blocks against something,
  then indents, spurs, pipes, triangles. The author fixed many of them; "much better than it was before".
- **The bowl around the spawn is too large for its size** and the bowl effect is no good. A staircase must become a
  lofted side hill. The same bowl needs fixing at the wool room.
- A white-marked piece feels disconnected from the hillside: integrate it or remove it. Another piece is pulled out too
  far, on the main approach to the walls.
- The middle island is the composer's, untouched. "The terrain has some identity to it." Whether the author's edits
  can be expressed as parameters is open.

## map-hybrid-r6 and map-hybrid-r7

- r6: the dressing again (stone and stone brick mixed, running through above); "this map has character"; a strange
  build near (-28, 33, 80) the author could not explain ("is this pgmvox, not the studio?"). "Otherwise, I like the
  underground layout."
- r7: boulders grow into the lane and one fully blocks a path; an acacia sits in a boulder; a small void gap; the wool
  room's stone brick may or may not be intended. "The layouts of the hybrid maps: good."
- Both need the build-zone alignment fix from r5.

## placed_moor_fells

- "You can use the terrain to just bypass the lane. You don't do that on a capture the wool map." The map does not have
  enough space for it. A smoothing try was undone.

## observer_showcase

- Signs can use colour or bold sections.
- A lamp stands exactly where players stand: not good.
- "The spawns do have character", but the walk was about the terrain.
