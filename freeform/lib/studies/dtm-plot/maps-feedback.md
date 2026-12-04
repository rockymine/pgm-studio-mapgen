# The author's walk of the reflection run's seven maps (3 December, 15:48-16:57)

The seven finished maps of branch `claude/dtm-reflection` were written as worlds by `scripts/to_worlds.py` and walked
on the build server in this order: design 16 finished, snow, dry, isles, hybrid, CTW, ridge. Nothing was played; the
author flew, spoke, marked and dug.

**The record.** Voice: `pgm-buildlog/voice/2026-12-03_154818/` (`transcript-full.jsonl`, 372 sentences, and
`voice-placed.txt`, each sentence with where the author stood and looked). BuildLog: `BuildServer-1.8/plugins/BuildLog/
sessions/2026-12-03_154742.jsonl` (14,748 records: 1,365 blocks placed, 1,098 broken, 59 WorldEdit edits). The edited
worlds stay as they are, as the record of what the author showed. The quotes below are the transcript's, with
Whisper's mishearings put right: "Wurrung", "war room" are *wool room*; "volume" in "where is the volume" is *wool*.

## Across every map

| ruling | the author's words / where |
|---|---|
| **Tree crowns must never touch another tree.** Every map: crowns collide, the acacias on dry worst. Isles' islands are crowded; "if anything, this island might hold one tree". | design 16 15:51, "a recurring theme throughout all of the maps… I'm not going to list this again" |
| **House roofs are broken, and the fix exists already.** Stairs rotated wrong on a two-block ridge; a single-column ridge takes slabs. "These rotated stairs are not a feature, they are a bug." "This error with the roof… was fixed once already." The isles' houses have the correct roof, so the fault depends on the heading. | design 16 15:54-15:55, snow, dry, isles 16:08, hybrid 16:31 |
| **Houses are eaten into.** Roofs and walls missing where something later (trees, terrain, a neighbour's claim) cut them; a house claimed too big an area (lime wool). Place houses whole. | design 16 15:55-15:56, snow 16:03 |
| **House foundations show bare stone**: the plate under a house is not painted. | design 16 15:56 |
| **Do not duplicate tools: the studio is one ecosystem.** The roof, the monument's bedrock platform, CTW wool room designs and interiors, edge markers and defence-wall rules all exist in the repositories already. | hybrid 16:31, isles 16:09, 16:17, CTW 16:39, 16:48 |
| **Where is the spawn?** It cannot be told on any map. | ridge 16:55, isles 16:12, hybrid 16:21, CTW 16:52 |
| **Boulders must replace every block they cover**, not fill only air; placed before the paint, they come out partly built, and some are cut (by the caves' cover?) or destroyed. | design 16 15:52-15:53 |
| **No bedrock floor is needed under a void board**; it has to be a full build zone instead, marked at the bottom along the island's outline with block 36, and the XML keeps players from digging the island away. | dry 16:05, isles 16:09, 16:18 |
| **Clouds**: one sits below the map (isles); white glass clouds, as one map has, are preferred. | isles 16:09 |
| **Grass spread** was seen; set the game rules so it does not happen. | design 16 15:51 |
| Aesthetics (the path's colouring among them) are left for later: "I want to focus on the larger shape mistakes." | design 16 15:58 |

## Design 16 finished

- The terrain is fine ("we've previously refined this particular map already").
- Tree dumps (piles of logs) sit too close to trees, and a fallen-log piece stands inside the forest, which already
  dresses that ground; it belongs out in the open. The author placed an example: logs at (-15, 30, 113) and around,
  "the trees dumps designed a bit more like this" (11 single `/blocks` edits, 16:00-16:01).
- No paint on the ground beneath the monument.
- Two cave mouths were not carved through: dirt left where the surface rule kept it (around (-11, 12, 13) and
  (38, 13, 52)). A roof of 1-2 blocks right at a mouth is fine.
- Markings: lime wool for the house claim that is too big, yellow wool at the faults.

## Snow

- Snow stands in 15-block columns: the snow fill took the trees for terrain. Everywhere along the mountain ledge and
  all the paths. Diamond blocks mark the columns.
- Snow ends in a hard edge where it attaches to nothing ((5, 32, -113)); transitions elsewhere are rough.
- One house does not fit its section ((-18, 16, -33)).
- The lake is good but freezes; frozen edges or an ice plate are welcome on a cold board.
- The terrain, snow aside, is fine. **"I quite like this land bridge between the two team sites."**

## Dry

- Minor transition faults in the shapes ((16, 15, -35), (3, 17, -60)).
- A cave stops with no exit ((-3, 17, -52)); an exit there would be wrong too, it would have to come out near the
  monument.
- The path does not lead to the monument.
- A pit appears at around (15, 15, -35), unexplained. Yellow wool marks the faults.

## Isles

- The wool rooms are not finished, and not the repository's CTW wool room design with its interior.
- A cave breaks into the open; maybe intended. **"I really enjoyed this transition of a cave into a building."**
- No clear path to the wool room, and the islands are placed badly. The author played an attacker (lapis and glass
  route): up the hill, bridge across, at the wool room. The spawn faces away from the wool, so a player cannot see it
  until it is too late; the spawn should sit where the wool room is in view, with no hill and building between.
- The first wool room moved (`//cut`, `//paste` at 16:14), so the flat run that looks like a path and the cave lead to
  it; the hill beside it then gives attackers an angle, depending on the build zone.
- The second wool room: either a void region stops the bridge inside its zone, bridging allowed only in between, or
  the lane turns 90° as the first did; as it stands it is hard to defend. That is the repository's L approach.
- **Liked: the size; a front line 32 wide "makes a lot of sense"**, about 8 v 8. The build zone should be only the
  island, with the repository's edge markers along it.

## Hybrid

- The width suits about 12 a team. Paths collide in a mess; the path has to reach the cave, not stop short. The caves
  are too low again.
- **What makes a hybrid, shown by digging** (16:21-16:33, `//set 0` and `//move` on about 25,000 blocks): the wool is
  reached by a proper entrance, not a noodly cave, "because capture the wool maps are more about structure". The
  author cut a room and a lane segment 9 wide, boxed it in like a dungeon (bedrock where it meets void), and opened a
  void gap in the outside ground on the way toward the section, so it reads as a switch between layouts. That gap
  lies outside the lane and never across the way in.
- The tunnel needs void beside it to knock players into; its height at least 13. Inside, walls keep 1-2 blocks of
  fill against the bedrock so they can be dressed. The geometry is stated in full under "The underground wool
  section" below. The section must not be entered or broken into from outside: the terrain over
  it is dead ground that hides a separate part of the map. A stair down from above, as the other mixed maps and the
  author's own example map have, is an alternative.
- The middle cannot be all build zone, or the way to the wool is too direct; the author moved part of the board to
  show the rotation point. Take down many of the trees.
- If the marked spot is the spawn, the area behind it adds nothing; without it the land's shape gets more
  interesting. "How do you compress this into an algorithm? That's for you to figure out, or into steps."

## The underground wool section: its geometry, as the author stated it on 4 December

Stated after the first stepwise hybrid board was rendered. Where a line here and a line above disagree, this governs.

- **The section is designed before the ground round it.** A straight-walled bedrock box with a flat roof, in stark
  contrast to the organic ground, and everything else resolves round it.
- **The roof is flat and never follows the terrain.** It stands 13 to 15 blocks over the lane's smoothed surface. It
  may hold one ramp.
- **The lane stands on bedrock at the world's bottom.** It is solid from its surface down. A board with a bedrock
  floor has it under its lanes too; block 36 at y 0 is for floating islands only.
- **The lane's surface is 6 to 12 blocks over the bottom.** Defenders dig a lane away down to the bedrock, so a tall
  lane is a deep pit.
- **The lane is at most 12 wide.** A wider one needs bedrock following it inside, to limit what can be dug.
- **The lane may change height once.** Flat, one change of about 3 blocks, flat again.
- **Inside the box, 1 to 2 blocks of fill lie against the bedrock and no more.** A tunnel there shows at once, and
  the lane is what limits movement.
- **Outside the box there is no such limit.** The ground may be lofted against the box as against a path, so the box
  is hidden in the terrain.
- **An entry is part of the lane and has a lane's width.** The attackers' entry is about 14 wide. A thin entry
  cannot be left once it is held.
- **Where the entry passes the wall, its whole width is floor.** The void beside the lane begins only inside the
  walled perimeter.
- **An entry stair has void beside it on at least one side.** One side may be 3 wide and the other up to 8; two
  sides of 8 look too symmetric. This is for looks and for dressing the stair and the wall as one.
- **A stair bridges at most 7 blocks of height.** A step two blocks deep is better than one, and the change should
  ease in rather than happen over the least distance.
- **The attackers' and the defenders' entries are on opposite sides.**
- **The defenders' entry lands in front of the wool room, never in it.** Defence is set up in front of the room.
- **The wool room is a room in the wall at the lane's end.** A plain rectangle about 9 across, boxed in, lower than
  the lane's hall. The lane keeps its void beside it up to the room.
- **One side of the box is open to the outside void.** A slot 20 to 30 long, or openings of 9 with pillars of 5
  between, never the whole length. The void there may reach about 10 from the lane, for sight and light.
- **A void hole may lie outside the section, by the way to it.** Never across the way in.
- **One main road is laid by the path method, and every other path is painted on the ground.** A painted path
  reaches each entrance, and the main road does not run into the box.

### The section as a system

Settled on a drawn plan of one section, draft by draft, on 4 December. The words are the generator's: an approach is
`entry · run · room`, a stair is a flight.

- **Only the floor is drawn.** A run with its heights, a room at its end, and one or more entries, each with its
  flight or none and a flat place at its outer end.
- **Each entry ends outside on a flat place the length of its flight.** Fighting happens there. It is the same kind
  of flat place a spawn or a monument stands on, kept straight.
- **Everything else is derived from the floor, outward.** Void 3 round the floor inside the hall; fill 2 round floor
  and void; bedrock 1 round the fill. A band turns once where the floor turns once.
- **The bands end 3 blocks past the hall's face along an entry, on both of its sides alike.** The rest of a flight
  is cut into the ground.
- **The attackers' flight has void beside it on the side away from the map's edge.** That gap is the wide one, about
  8, and it runs into the void inside. The side toward the edge has none, so no thin strip of ground is left.
- **A defenders' flight needs no void beside it.**
- **An opening in the edge-side wall starts on a wall corner or in line with an entry.** Its side faces carry the
  lining and the bedrock out to the map's edge.
- **The roof is flat, reaches the ends of the bands along each entry, and leaves no bay.**
- **A lip hangs over each entry.** 2 to 3 blocks down from the roof, as thick as the wall.
- **The structural outline is the roof's outline with its notches pushed out.** A few straight faces, here an L. The
  ground is shaped against it.
- **The attackers' face reads as a wall.** The ground in front of it is flat and may pull up as it nears the wall.
- **The other faces are hidden by risen ground.** A flight cut into it has a cheek wall on each side, its top cut at
  an angle from the roof's cover down to the flight's head. A cheek wall is for looks and holds no bedrock.
- **Two flights near each other do not run the same way.** A flat place lies between them, and a wall the players
  can drop ends it.
- **The spawn, the main road and the painted paths are placed after the section and reach each flat place.**
- **A void hole outside the section is a separate decision.**
- **The land over the roof is real terrain.** It is made by the steps that make the rest of the land, flats,
  crests and the mesh, with relief, and it may stand well above the roof; the roof's cover is only its least height.
- **At the north face the ground stands a block or two proud over the face's top edge.** As ground does over a cut,
  so the face does not end in a clean box edge.
- **Where the land meets a hidden face it is a steep cut or one hill.** Near vertical, or a steep cliff with some
  irregularity, or land that is high there because the land over the roof and beside it are one hill; never a
  regular terrace of one block per block.
- **The structural outline is read like a path's edge.** The land comes to it at the height it needs, by its own
  shape.
- **Land lies east of the attackers' wide gap.** It rises toward the section's north-east corner and the east face.
- **The attackers' flat place is a plateau, not a flattened field.** It is the flight's width and about its length
  north of the head, as deep as the land allows; the rest of the land north of the section undulates, and a painted
  path crosses it to the plateau.
- **West of the attackers' flight the ground rises to meet the wall, behind a cheek wall.** The cheek runs along the
  flight's west side outside the building, its top cut from the face's height down to the flight's head.
- **A cheek wall is structure, not terrain.** It has its own material, and no bedrock.
- **The wall that ends a flat place below a higher level is structure, and runs the length of the stair beside it.**
  It is 2 to 3 blocks wide, coloured as a cheek wall, and its top stands a block over the stair's top block, as a
  lip.
- **The attackers' entry has a cheek wall on each side, outside the building.** The east one stands on the wide
  gap's east edge, its top cut at an angle like the west one's.
- **The lip over the attackers' entry spans the whole opening.** It runs over the wide gap's void as well as the
  flight, and meets the walls on both sides.

## CTW

- Walls too straight and placed wrongly; one section was already better.
- **Do not design walls, roofs or floors yet.** Pillars stand where they make no sense: a pillar in each corner, the
  middle symmetric, a rim framing the roof in another material (as on the study map), something that looks
  structural, a floor pattern aligned with it. No glowstone for light; no floor pattern of dirt and cobblestone.
  Sponge marks pillars and rim.
- The ramp climbs too much; stop the floor earlier. Void gaps along the lane are essential to a mixed map.
- The defence wall in the encased lane is unnecessary: defence walls are for open-air maps, and the rules for their
  distance from the room exist. Defenders build their own wall and use crafting tables (placed as examples).
- **Liked: the dual entry to the wool room, from above and below**, though it makes defence hard. The corner defence
  is ugly; deleted so attackers go round. Two entrances too close together: one closed, holes cut so it can be
  defended. Every wall backed with bedrock, "a defined cube of gameplay": CTW is directed gameplay.
- A void gap in the middle where the teams cross and fight for supremacy.
- The second wool room is fine and defendable. The path to it (orange wool) looks like it leads there and does not:
  the author stacked the structure up (`//stack`, 16:49) to make it a higher mountain, with a bridge zone only in one
  place, so there are two entrances and the hillside, "which looks really nice", has a purpose.
- **There is no monument** although the map is called DTM/CTW. Candidates marked with gold blocks: behind the void gap
  toward the wool room at about (-44, 30, 30), or on the hill at (-23, 60, 78) if trees are cleared. Three objectives
  are enough.

## Ridge

- The flats are too flat: the section at (23, 45, -44) should be angled terrain leaning against the mountain, maybe
  draping down; the top surface too. Gold blocks mark the line.
- The whole upper section is unnecessary, even for views: put the trees close to the line and delete much of what is
  behind it. Nothing happens there; there is no second monument and no reason to go.
- The wall at the bottom is too straight here too; an unnecessary corner in the room.
- **Rooms are not L-shaped by rule.** The example map's room is L-shaped because the spawn is round the corner, to
  give distance and walking time to the objectives.

## Lessons for the next run, in order

1. The finishing order: houses and boulders whole first, then trees spaced by crown, snow from terrain only.
2. Reuse the studio's roof, house, wool room, monument platform, edge marker and defence-wall rules; write none again.
3. Spawn, objectives and the way between them decide a map before its look: a visible spawn, every path ending at an
   objective, the number of objectives a team stated.
4. Hybrid and CTW sections are structures: boxed, bedrock-backed, void-gapped lanes, rooms planned for defence.
