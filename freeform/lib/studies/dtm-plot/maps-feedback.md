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
  void gap where the DTM ground changes to the CTW section, so it reads as a switch between layouts.
- The tunnel needs void beside it to knock players into; its height at least 13. Walls keep 1-2 blocks of fill
  behind them so they can be dressed. The section must not be entered or broken into from outside: the terrain over
  it is dead ground that hides a separate part of the map. A stair down from above, as the other mixed maps and the
  author's own example map have, is an alternative.
- The middle cannot be all build zone, or the way to the wool is too direct; the author moved part of the board to
  show the rotation point. Take down many of the trees.
- If the marked spot is the spawn, the area behind it adds nothing; without it the land's shape gets more
  interesting. "How do you compress this into an algorithm? That's for you to figure out, or into steps."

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
