# A destroy-the-monument and capture-the-wool hybrid

**The map is one half turned 180 degrees, 74 blocks across and 98 deep, facing its copy across 18 blocks of void with a
build zone over it.** Each team defends one monument on open flat ground forward of its spawn and one wool kept in a
room in its back west corner. The room is a box let into the west mountain, two faces on the void past the board's
edge, and its only door opens onto a cave passage. The lane to it runs on the surface from the main path to the
mountain's foot, then 51 blocks underground to the room.

```
cd freeform/lib/studies/dtm-plot/scripts
PGM_STUDIO_ROOT=/home/user/rockymine/pgm-studio python map_hybrid.py      # the last round; `... 1` for round 1
```

**The board is data and the steps are the package's.** `scripts/map_hybrid.py` writes `boards/map-hybrid-r<n>.json`
for each round and `boards/map-hybrid.json` for the last, builds it with `pgmvox.ground.stepwise`, and reads it. The
last round's pictures and `checks.txt` are in `renders/maps/hybrid/`, the earlier rounds' in `hybrid-r1` to
`hybrid-r3`. No world was written and no textured render was made.

## Places and routes

**The paths and the points of interest were laid before any loft.** Step 2's map (`2-map.png`) is the plan: the road
tree, the two flat discs, the stepped cliff and the shelf above it, the mouth's face, and the two boxes.

| place | where (this half) | what it is |
|---|---|---|
| spawn | (14, 88), y 24 | a flat disc of radius 6 at the back east; the wool slot is its west rim, (9, 89) |
| monument | (20, 48), ground 16 | a flat disc of radius 7, the monument floating 3 over it |
| wool room | x -35..-27, z 88..96, floor 24 | a box 9 x 9 x 6 in the back west corner: its back and west faces on void, front and east buried, roof under 4-8 of rock |
| hall | x 23..31, z 62..73, floor 20 | a mine head 12 x 9 x 7 let into the east ridge: back buried, sides half, roof under 4, a door 3 wide west onto the walked level |
| stepped cliff | x -16 to -22, z 53..75 | risers of 4, 3 and 2 from the walked level at 17 to a shelf at 26 |
| cave mouth | (-13, 46), foot 15 | a stepped wall face at the west mountain's foot, facing the surface lane |
| pond | (27, 34), water 12 | a small depression beside the monument's flat |
| the gap | z -9..8 | 18 blocks of void, a build zone over the whole width |

**The ground has three levels.** The walked level runs from 12 at the gap up to 20 by the hall and 24 at the spawn.
The west mountain carries the shelf at 26 and rises to 46 on the back west edge, over the room. The east ridge
stands 26 to 38 along the east edge and holds the hall in its foot.

**Three roads make the road tree.** The main path winds from the land's edge at the gap (x 0, z 9) to the spawn,
3.4 changes of side per 100 blocks. One branch leaves it at z 40 east to the monument's flat. The other leaves at
z 32 west to the cave mouth, and that branch is the lane's surface part.

**The monument has four approaches that differ.** From the south it is open ground straight off the gap, the
attackers' first sight of it. From the west the road branch arrives through the ground where a village would stand.
The pond to its south-east is an entrance from below, and the east ridge's foot behind it is the hill an attacker
climbs to bridge in from above.

**The wool is reached through the mountain.** An attacker crosses the build zone, walks the main path to z 32, takes
the branch west to the mouth and climbs the passage 10 blocks over 51 to the room's door. The defenders come down the
same main path from their spawn and into the same passage, 107 moves in all.

## Its size, against the studio's bands

**The depth is set by GO1 and GO4 together, not chosen.** GO4 wants a monument 40-90 from its own spawn and GO1 wants
the enemy spawn 3-4 times as far, so the two spawns are at least about 160 walked moves apart. Round 1's half of 81
blocks read GO4 36 with GO1 already at 3.31, so moving the monument could mend one only by breaking the other.

**At 98 deep both hold with room to spare on the wool side.** GO4 reads 44 and GO1 3.20, the lower ends of both
bands, so the board is no deeper than it needs to be. The wool's bands are met far inside: WL13 107 in a band of
29-176 and WL19 87 against at least 59.

**The width of 74 is the one-objective board's.** A board a hundred blocks or less across takes one monument a team,
and 74 leaves the walked level 40 blocks wide between the two mountains.

## The rounds

| round | what changed | what it read |
|---|---|---|
| 1 | the first layout: a half 81 deep, the spawn at z 72, the monument at z 40 | GO4 36, FAILS; the pond empty (water 0); rock over the lane least 1; the passage broke out of the shelf's side 20 blocks short of the room, so WL13 read 54 by a way nobody planned; 4+ steps 73, 21 of them stray (a 10-block wall where the shelf met the mountain) |
| 2 | the half made 98 deep, the spawn at z 88, the monument at z 48; the passage routed under the shelf and the spine; the room lowered to floor 25 | every GO and WL band holds; rock over the lane least 3; still water 0; the door's ground 2 under the floor at one column; 3 stray 4+ steps where the spine's crest ended on the shelf |
| 3 | the pond moved in to (27, 34); the passage's last climb started earlier; the spine's end moved out and down; the west mountain's edges 4 higher | water 54; stray 4+ steps 2; but rock over the lane fell to least 2 and one block of passage floor shut the room's door |
| 4 | the passage a block lower past the shelf's north end, climbing its last 14 blocks at 3 in 7; the room at floor 24 | rock over the lane least 3, the door open 3 deep, every band holding |

**Round 1's pond failed silently.** The package printed water 0 and no reason. Its bowl reached the outline at x 35.8,
and the test refuses a hollow that runs off the land; finding that took the mesh map.

**Round 1's second way into the room was found by tracing the walk, not by any check.** WL13 read 54, about half the
way through the mouth, and the route ran over the shelf into the passage's open side. The cave check counts holes to the
sky, not openings in a passage's wall, so it read 0.

## The readings, last round

| check | reading |
|---|---|
| steps of 2+ / 4+ | 340 / 53 |
| the 4+ steps by where they stand | box walls 20, the stepped cliff 23, the cave mouth 4, elsewhere 2, at (-31, 74) and (-30, 77) |
| slim strips | 5 |
| the seam | the facing edges across the 18-block gap: 15 places differ from their turned copy by 1, none by 2 |
| loft clicks | 146; inside a box 0; more than 2 outside the land 0 |
| wool room gate | 0 of its blocks taken by the land, 0 of 196 inside the walls solid; roof cover least 4 (median 8, wanted 3); door to the cave open 3 deep, ground at the floor |
| hall gate | 0 taken, 0 of 350 solid; roof cover least 4 (median 4); door open 3 deep, ground at the floor |
| the cave lane | 51 long, headroom least 4 (median 5), width 3.6-4.5, rock over the roof least 3, holes to the sky 0, 5 from the board's side, steepest 1 in 2.2 |
| the monument | 3 of air under it, floats; 0 blocks within 4 of it from 3 under its bottom up |
| GO4 / GO1 / GO3 | 44 (40-90) / 3.20, 141 over 44 (3-4) / 107 (85-150): all hold |
| WL13 / WL19 | 107 (29-176) / 87 (at least 59): both hold |
| water | 54 blocks in the pond |

**The 2+ steps are the mountains', and their count rose with them.** They went from 260 to 340 when round 3 raised
the west mountain's edges by 4. 279 of them stand west of x -14, on the cliff, the shelf and the mountain; the walked level between the
two mountains carries 37 and the east ridge 24.

**The two stray 4+ steps are where the spine's crest meets the shelf's north end.** They are one riser of 4 on a
slope nobody walks, and a rock there would turn them into a feature.

**The GO and WL readings walk the build zone bridged.** Unbridged, spawn to enemy spawn is unreached, as it should be
across void. The crossing WL19 measures to is the main path at the land's edge.

## Where the dressing goes

**The dressing follows the circulation, so the routes and a margin either side stay clear.** Nothing below is placed
yet; it is where the finishing pass should put things.

**Trees belong on the east ridge's lower slopes between the pond and the hall, and on the west mountain's slope
south of the mouth.** The first is the monument's cover from the east, the attacker's early way in. The second
half-hides the mouth from the main path, and both keep 4 blocks off the monument's disc.

**Houses belong along the road branch west of the monument, and two or three by the spawn.** The first group is the
approach "through" and wants its street on the branch, not across it. A house is not allowed within 4 of the
monument's ground.

**Rock belongs at the cave mouth, at the cliff's foot and on the mountain faces.** A boulder half-hides the mouth, a
scree at the foot reads the cliff as broken ground, and bare stone goes on the west mountain's steep faces and the
crest stages. The shelf takes a few rocks too, where the two stray 4-steps are.

## What the package lacked

**`objectives.world` makes a board whole only when it has a middle.** A gap board has none, so it returns the drawn
half alone and `emit` gives no symmetry: no blue team, nothing for GO1 or GO3. The script makes the half-turn image
itself (`core.orient.turn_world`) and hands `emit` the board with `middle` set.

**`objectives.readings` walks without the build zone and takes its crossing only from a `middle` place.** Across a
gap every reading between the teams is unreached. The script walks with `read.walk.MoveRules(build=...)` over
`built.build_zone.areas`, at the heights of the land's edge, and gives the crossing as the main path's first column.

**A basin refused for running off the land says nothing.** `water` reads 0 and the reason is not printed; the
refusal should name the basin and where its hollow ran out.

**The cave check does not see a passage open in its side.** It counts holes to the sky; a passage that runs out of a
slope's face is a second way in that only a walk finds.

**The 4+ step count mixes the designed with the stray.** Box walls, cliff risers and a mouth's face are 4+ by design.
The script groups them (`steps4`), and the package's own line could carry that split.

**A stepped cliff is seven flat areas written by hand.** The script's `cliff()` writes them from a foot line, a base
and the risers; a `cliff` kind among the flats would make it one entry.

**A box with faces on void stands on a column of box stage down to the floor.** Under the wool room that is a sheer
face of 20 blocks in the box's colour, where the mountain's rock or a tapered underside belongs.

## What needs the author's eye

**The wool room has one way in, and it is a 51-block tunnel.** That is the room at the end of a spur that the law
calls defensible and one queue. A second approach is the obvious next decision: a door on the void face onto a build
area, or a way down from the shelf.

**Where the defence wall stands is not decided.** The law wants one narrow bedrock wall per approach on an interface
nothing runs past. The passage's last straight before the room, or the mouth, are the two candidates.

**The defenders reach their own wool through the attackers' tunnel.** From the spawn it is 107 moves by the same
mouth, so the two routes collide along the whole lane. A short way from the spawn over the back of the mountain
would change that.

**The monument is about halfway between the gap and the spawn.** It is forward of the spawn and of the wool, as the
law has a core and a wool, but the bands place it at the lower end of GO4 and GO1. Whether that is forward enough is
the author's call.

**The hall is a structure without a job yet.** It shows how a box meets a ridge, door on the walked level and roof
under cover. It could hold a second way onto the east ridge, or the spawn-side defenders' armoury.

**The underside of the room on the void is a sheer wall in the stage colours.** How a room standing over void at a
mountain corner should look from across the gap is a finishing question.

**The method does carry to a smaller CTW layout.** Planning the boxes and the lane before the lofts held on this
board: every box gate reads 0, no loft click lies in a box, and the lane met its door on the fourth round. A board
built only for the wool would not need the depth that GO1 and GO4 force here.

## Rebuilt after the junction fix

**The road-tree junction fix changed this board's first pass, and every band still holds.** The board lofts
the first pass on each side of a branch separately now, so the land beside the main road at the branch to
the wool lane no longer rises across it. Steps of 2+ fell from 340 to 338, GO1 went from 3.18 (140 over 44)
to 3.20 (141 over 44), and WL13 from 109 to 107; the numbers above are the rebuilt board's.

## Finished

**The hybrid is finished in the temperate theme, and its own checks read as before.** `scripts/finish_hybrid.py`
builds `boards/map-hybrid.json` afresh, finishes a copy of step 8b with the plan in `boards/finish/map-hybrid.json`,
and appends the board's checks and readings to `renders/maps/hybrid-finished/finish.txt`. They match
`renders/maps/hybrid/checks.txt` line for line from the cave cover on.

**Temperate was chosen because the dressing notes ask for its pieces.** A herders' hamlet on paths, spruce copses as
cover and grey scree are what it carries. The board's heights run from 12 to 46, so snowy peaks would whiten only
the west mountain, and a dry theme thins its trees to 0.7, where the trees here are the monument's cover.

**What the finish placed, one half:**

| piece | where | what came out |
|---|---|---|
| houses by the branch | south of the road branch west of the monument, and one west of the main path | byre, inn and cottage, floors 15-18; the inn, nearest, stands about 5 blocks off the monument's flat |
| houses by the spawn | a lodge up the slope west of it, a store on its east side | floors 26 and 27, paths to both |
| paths | `routes.network` from each hamlet's start | 5 of 5 branches, 337 columns paved |
| trees | copses on the east ridge's foot, the west slope south of the mouth, behind the hall and the spawn | 27 trees in ten copses and one on the knoll |
| rocks | a boulder and a slab at the cave mouth, five scree stones at the stepped cliff's foot, two on the shelf | 9 rocks, laid by stepwise's own `place_rocks` on the finish's copy |
| boxes | the wool room and the hall | built by `volume.held.detail`, the lime wool on the room's floor |
| cover, biomes, clouds | the theme's | 8.1% of the open grass covered, 99 flowers in 7 fields, four cumulus |

**The east ridge holds copses, not a forest.** `trees.forest_area` keeps only pieces of 120 columns under 42
degrees, and the ridge's foot outside the monument's keep has about 50. Three copses stand there instead, on the
monument's east side as its cover.

**The shelf's second rock moved 4 blocks off the stray 4-step it was meant for.** The rocks keep 2 apart, and the
first shelf rock stood within 2 of it, so it was stepped away to (-27, 82).

**Four things needed work-rounds in the script.** `scenery.finish.dress` sites one hamlet, so the script's own
`dress` sites several. The box walls reach the paint as ground and `held.detail` writes only into air, so they are
cleared first. `rocks.place_rocks` fails when a rock lays no blocks, which a rock on a path does, and when it lays
only one rock. The slope at a cut edge reads against the void, so every edge column painted as stone until
`level_past_edges` gave the void its nearest land's height.

**Pictures:** `iso-se.png` and `iso-sw.png` the whole board with the biome tint, `iso-se-bare.png` without cover
and clouds, and close views of the branch hamlet, the spawn, the cave mouth, the hall and the wool room.

## The wool section as a structure (`map-hybrid-r5`)

**Round 4's land carries a wool section built as a structure, not a cave.** The author's walk of round 4 faulted
the noodle cave to the wool, the roads that collided or stopped short, and the trees. `scripts/map_hybrid_r5.py`
keeps round 4's outline, edges, main road, flats and pond, drops the cave, the boxes and the hall's path, and
gives the section to the stepwise build as one held space. It writes `boards/map-hybrid-r5.json`, the pictures and
`checks.txt` in `renders/maps/hybrid-r5/`, and the hand-over to the studio's build in `handover/map-hybrid-r5/`.

```
cd freeform/lib/studies/dtm-plot/scripts
PGM_STUDIO_ROOT=/home/user/pgm-studio python map_hybrid_r5.py [--handover <dir>] [--version <line>]
```

**The name is r5 because `map-hybrid-r4.json` is the round the author walked.** `map_hybrid.py` rewrites it
whenever it runs, so a second board under that name would be lost the next time.

| place | where (team red's half) | what it is |
|---|---|---|
| the spawn | (14, 88), stands at 25 | round 4's flat, sees the monument; the main road now ends on it at block (11, 88) |
| the monument | (20, 48), flat at 16 | round 4's flat; the east road ends on its plate at block (18, 48) |
| the road to the stair down | (2, 24) to (-15, 23) | leaves the main road; its edge meets the stair's head row |
| the stair down | x -19..-11, z 25..30 | 9 wide, open to the sky, from 16 down to a landing at the floor, 11 |
| the gate | x -19..-11, z 31..35 | the cut through the south wall, 6 high |
| the void gap | x -30..-11, z 36..39 | void to the bottom of the world across the whole first arm, 4 long |
| the lane's first leg | x -27..-11, z 40..48 | 9 wide, west from over the gap to the corner; void north of it, the gap south |
| the lane's second leg | x -27..-19, z 49..76 | 9 wide, north from the corner to the room; void 3 wide on both sides |
| the wool room | x -30..-16, z 77..91 | 15 by 15 on the floor, block 10; the lane's mouth on its south, a gate on its east |
| the second gate and stair | x -15..-11 and -10..4, z 86..90 | 5 wide, up 14 to the ground below the spawn |
| the bedrock box | 3 rings round the L-shaped inside | fill, fill, bedrock; two rings of cover outside them |

**The section's inside is one held space, and the package carves it.** The space is an L at floor 10 with clear
height 13, cover 2 and a wall of 5 rings: the first arm x -30..-11, z 36..51, and the second x -30..-16, z 36..91.
Step 6 holds its footprint solid and the mesh covers it; step 7e carves it with its two gates and four `hole`
openings, which are the gap and the voids beside the lane. Steps 10a to 10d are the board script's own.

**Step 10a gives the section its height from the ground over it.** The roof follows the ground two blocks under
it and never comes lower than 24, so the inside is 14 to 23 clear over the lane. The ground over the inside and
the wall is cut or raised to exactly two over the roof, and the two outer rings to a block over the bedrock.

**Step 10b floats the lane and the room.** Their floor is four blocks of stone with air under it, and every floor
column has one block 36 at y 0. PGM keeps only the block 36 at y 0, and that mark is what makes a column ground for
its void filter, so players may build and break in the lane and the room. The gap and the voids get no mark.

**Step 10c cuts the two stairs and step 10d lays the bedrock.** The stair down climbs a block a row from the
landing until it meets the ground; the second climbs east the same way. The wall's middle ring is bedrock from
y 1 to the roof bar the gate cuts, and the roof is bedrock over the inside and the two fill rings.

**The hand-over is the whole board after every step.** Its fifteen steps are the package's 1 to 7e, a marks step
1b after the first that draws the section's places in wool at their heights, 10a to 10d, a marks step 11 with the
spawn, the monument and a gold line at each stair's head, and step 12, the bare ground the studio stands on:
stone, water, bedrock and block 36, hollow where the section is. Places and objectives are team red's half.

**The package's steps carry their own marks as wool.** A flat's frame points are pink, the first pass's clicks
white and yellow, the crests' points light grey and the mesh's points orange, each a block over its height.
`pgmvox.ground.stepwise.handover` writes the directory, and `scripts/handover.py` hands over any stored board.

**The readings, last run:**

| reading | value |
|---|---|
| the lane's clear height, 405 floor columns | least 14, median 16, most 23; wanted 13 |
| under the lane and the room, 630 floor columns | block 36 at y 0, air 1..6, stone 7..10 in every one; no block 36 above y 0 |
| the first leg's floor width, 8 rows | 9 in every row; 48 of 48 side columns void |
| the second leg's floor width, 28 rows | 9 in every row; 168 of 168 side columns void |
| the void gap | air from y 0 across its whole width |
| air from the sky and the board's sides, both gates shut | reaches 0 of 46,830 air blocks inside the two sections |
| the same with the gates open | reaches all 46,830 |
| the bedrock ring, the roof | every one of 172 wall columns bedrock from 1 to its roof; every roof column bedrock |
| cover over the bedrock roof | 2 blocks at all 1,412 columns |
| bedrock at y 0 with air over it | 0 columns |
| spawn to the monument's flat | 37 moves |
| spawn to the wool room, by the second stair; by the lane alone | 35; 120 |
| the enemy's spawn to this wool room | 171, by the lane alone too |
| the crossing to the wool room; to the monument | 81; 42 |
| where the roads end | the main road at block (11, 88), on the spawn's protection; road 2 at (18, 48), on the monument's plate; road 3's edge on the stair's head row |

**The walks drop at most 3 and bridge two build zones.** One is the middle third of the gap between the teams,
x -16..15; the other is the void gap at the floor's height, which a player has to bridge.

**What the board does not do.** The section's dead ground reads as a flat-topped block with straight sheer edges
where round 4 had its stepped cliff and shelf. The room's ceiling follows the west mountain up to 37, because the
cover rule keeps the roof two under the ground. The spawn does not see the stair down, which is the other team's
way in, and its line to the road's end at the gap grazes 3 blocks of ground near (5, 17, 37). Nothing is dressed and no tree is placed, which is the author's ruling for this review.

**Decisions the author's words left open.** The void gap is a full cut 4 long, so it is bridged rather than jumped,
and the objectives name it a build zone. The voids beside the lane are 3 wide. The room's second gate is on its
east face, about 14 blocks from the lane's mouth, and its stair leads the defenders up beside their spawn. The
build zone over the gap between the teams covers its middle third only, by the ruling that the middle is not all
build zone.
