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

**Round 4's land carries a wool section designed before the ground round it.** The section is a straight-walled
bedrock box with a flat roof, drawn as a floor plan and derived outward, and the land is shaped against it.
`scripts/map_hybrid_r5.py` keeps round 4's outline, edges, crests and pond, drops the cave, the boxes and the side
roads, and states the section in `PLAN`. It writes `boards/map-hybrid-r5.json`, the pictures and `checks.txt` in
`renders/maps/hybrid-r5/`, and the hand-over to the studio's build in `handover/map-hybrid-r5/`.

```
cd freeform/lib/studies/dtm-plot/scripts
python map_hybrid_r5.py [--handover <dir>] [--version <line>]
```

**The name is r5 because `map-hybrid-r4.json` is the round the author walked.** `map_hybrid.py` rewrites it
whenever it runs, so a second board under that name would be lost the next time.

**The geometry is the author's, as `maps-feedback.md` states it under "The underground wool section".** A height
is the top block a player stands on, all of it in team red's half; team blue's is the half turn.

| place | where | what it is |
|---|---|---|
| the forecourt | x -27..-14, z 9..19 | a plateau at y 14, the flight's width, 11 deep north of its head; natural ground round it |
| the attackers' flight | x -27..-14, z 20..33 | 14 wide, from 14 at its head down to 8, steps 2 deep, then the landing |
| the landing | x -27..-14, z 34..43 | y 7, inside the entry |
| the wide gap | x -13..-6, z 20..46 | void to the bottom beside the flight, open to the sky outside, into the inside void |
| the lane | x -27..-19, z 44..80 | 9 wide: y 7 to z 49, a block up every 2 rows over z 50..55, y 10 from z 56; void 3 wide on both sides |
| the defenders' flight | x -12..1, z 62..70 | 9 wide, from 17 at its head down to 11, steps 2 deep, then the crossing |
| the crossing | x -18..-13, z 62..70 | y 10 over the east void, onto the lane 11 blocks north of the room |
| the wool room | x -27..-19, z 84..92 | floor 10, 6 clear, its own bedrock box; the wool at (-23, 11, 90) |
| the door | x -27..-19, z 81..83 | the lane's width, 6 high, through the end wall |
| the west openings | x -37..-31, z 44..52 and z 62..70 | void out to the map's edge under the roof; the pillar between on a bedrock core x -37..-34, z 56..58 |
| the roof | every roofed column | bedrock at y 24, cover 25..26, the hill over it from 29 to 43; lips y 21..23 over each entry, the attackers' x -27..-6 over the flight and the wide gap, wall to wall |
| the cheek walls | x -30..-28 and x -5..-3, z 20..30; x -9..1, z 59..61 and 71..73; x 12..14, z 59..87 | structure, red in the pictures, stone in the bare step, no bedrock |
| the defenders' flat place | x 2..11, z 59..73 | a flat at 17; the wall x 12..14 ends it on the east at y 25, a block over the spawn's level |
| the ramp | x 2..11, z 74..87 | 10 wide, down from 24 at the spawn's level to 18, running north, onto the flat place, the wall beside it |
| the spawn | (22, 89), flat at 24 | moved to the south-east, beside the ramp's head |
| the monument | (22, 48), flat at 20 | moved 2 east and raised 4, so the main road climbs past it to the spawn's level |

**Only the floor is drawn, and `pgmvox.ground.stepwise.section` derives the rest.** A floor piece is a rectangle
with a height, flat or stepped, and a kind: the run and the landing are what the void follows, the crossing lies
over the void, a flight is an entry's stair. Void 3 round the inside floor, fill 2 round floor and void, bedrock 1
round the fill, each cut to where the bands end 3 past each entry's face. The end wall is the same two bands across
the run's end, and the room has a bedrock ring of its own.

**The plan names what the floor cannot.** It adds the wide gap and the two openings, holds back void across the
attackers' entry and on the edge side of their flight, and names the pillar's core and the two lips. The plan's
masks match the eighth drawn plan block for block: floor 849, void 543, fill 248, bedrock 124, roof 1,450 columns.

**The roof spans the band across the run's axis in every row, and the outline pushes its notches out.** A notch no
deeper than the wall is pushed out until no face moves, which leaves an L: x -37..-3 over z 31..49 and x -37..-10
over z 50..83. The outline stands solid up to the land the build laid over it and never under the roof's cover.

**Steps 10a to 10g lay it in the order the system derives it.** 10a the floor in the block the outline stands
for, 10b the void, 10c the bands, 10d the roof and the lips, 10e the room, 10f the flights and the ramp, cut open
to the sky outside the roof, and 10g shapes the ground outside.

**The land over and round the section is the land's own.** Crests raise a hill over the roof from its north-west
corner to the west mountain, a shoulder east of the wide gap with a foot that falls to the road as a steep bank,
land against the east face south of the defenders' flight, and ground west of the attackers' flight rising to the
north face. The mesh lays them with the rest.

**Step 10a keeps the land the mesh laid over the outline, and raises it to the roof's cover where it is lower.** A crest along z 34..35 at 31 to 35 makes the front edge a hill, and the north face's
first two rows stand 4 or 5 over the cover, so the land within 6 of the face stands at least 6 over the roof, 8 at the median.

**Step 10g stands the cheek walls.** The attackers' cheeks are x -30..-28
and x -5..-3, z 20..30, either side of the flight and the wide gap, cut from 30 at the face to 14 at the flight's
head. The defenders' are x -9..1 at z 59..61 and 71..73, cut from 27 to 17.

**The wall beside the ramp is a cheek wall too.** It is x 12..14, z 59..87, flat at y 25: it ends the defenders'
flat place on its east, where the spawn's level drops 7 to it, and runs the ramp's whole length, a block over the
ramp's top. Of the walls along that stair it is the one the words name, the drop from the spawn's level; the
ramp's west side is the land rising to the section's east face, and has no wall a player meets.

**Step 10g then evens the ground near the outline.** Where the
land comes to a hidden face lower than its top, it is raised there as a steep, irregular cut; this run raised
none, because the hill and the land beside it meet as one. In every run of 4 or more one-block steps within 12 of
the outline, every third column takes its neighbour's height, so an even slope becomes an uneven one.

**One road is laid by the path method, and three paths are painted.** The main road runs from the gap's edge east
of the section, along the spawn's level east of the wall beside the ramp, onto the spawn's flat. The painted paths run from
it across the natural ground north of the section onto the forecourt plateau, from it onto the monument's plate, and from the spawn to
the ramp's head.

**The hand-over is the whole board after every step, version 10.** Its nineteen steps are the package's 1 to 8b, a
marks step 1b that draws the plan in wool at its heights, 10a to 10g, a marks step 11 with the spawn, the monument,
a gold line across each flight's head and a red wool on a gold block at the wool's place, and step 12, the bare ground the studio stands on. The bare ground
holds stone, water and bedrock only. Only step 11 carries those marks; the pictures of the finished ground are
drawn from 10g. Places and objectives are team red's half.

**The package's steps carry their own marks as wool.** A flat's frame points are pink, the first pass's clicks
white and yellow, the crests' points light grey and the mesh's points orange, each a block over its height.
`pgmvox.ground.stepwise.handover` writes the directory, and `scripts/handover.py` hands over any stored board.

**The readings, last run:**

| reading | value |
|---|---|
| the attackers' entry at the wall line, z 31..33 | 14 floor columns in every row; no void across it |
| the defenders' entry at the wall line, x -12..-10 | 9 floor columns in every row; no void across it |
| the attackers' flight | 14 to 7, bridges 7, rises of 1, steps 2 deep |
| the defenders' flight | 17 to 10, bridges 7, rises of 1, steps 2 deep |
| the ramp | 24 to 17, bridges 7, rises of 1, steps 2 deep |
| air under the floor's surface | 0 blocks in 1,914 floor columns, both halves |
| the roof's underside | bedrock at y 24 in all 1,450 roofed columns; at least 5 blocks of ground over it |
| clear height over the lane, 333 columns | least 13 at (-27, 10, 54), most 16 at (-19, 7, 49) |
| fill under the roof | no stone block farther than 2 from the hall's air or floor |
| the hidden faces | 0 of 80 columns a block outside the east and south faces below y 25 |
| the lip over the attackers' entry | x -27..-6, z 31..33, y 21..23: no open column across the opening, solid wall at x -28 and x -5 |
| ground over the roof within 6 of the north face | least 6 above the roof at (-29, 31), median 8, over 168 columns |
| the west edge, x -37 | 53 columns over the outline, none outside the two openings without ground over the roof's cover |
| one-block steps in a row within 12 of the outline | the longest run is 3, from (2, 31) to (5, 31) |
| the ground over the roof | least 29 at (-3, 48), most 43 at (-37, 63), median 35 |
| the forecourt plateau | x -27..-14, z 9..19, 14 by 11, every column at 14 |
| the land east of the wide gap, x -5..10, z 20..46 | least 12 at (-2, 20), median 18, most 30 |
| bedrock at y 0 with air over it; block 36 | 0 columns; 0 blocks |
| the spawn to the wool; by the attackers' entry; by the defenders' | 66; 150; 66 moves |
| the middle to the wool; by the attackers' entry; by the defenders' | 88; 88; 94 moves |
| the enemy's spawn to this wool | 180 moves, by the attackers' entry too |
| the spawn to the monument's flat; the middle to it | 39; 49 moves |
| the main road | ends at block (20, 24, 88) on the spawn's protection; 0 columns in the outline or on the two flat places |

**The walks drop at most 3 and bridge one build zone.** It is the middle third of the gap between the teams,
x -16..15, as the ruling that the middle is not all build zone has it.

**What the board does not do.** The forecourt is 11 deep, short of the flight's 14, because the land begins at
z 9 behind the gap between the teams. The hill over the roof stands up to 19 over it at the map's west edge, x -37,
a sheer face over the two openings. Nothing is dressed and no tree is placed,
which is the author's ruling for this review.

## The studio's builds of r5, r6 and r7

**Each hand-over here is built by the studio into a world under `maps/mixed/`.** `specs/map-hybrid-r5/build.cs
<board>` reads `handover/<board>/` and the board's `specs/<board>/finish.json`, and writes `maps/mixed/<board>/` with
its `map.xml` and `findings.txt`, the row of stages beside it, and the pictures. `BOARDS-BUILT.md` says what each
world turned out to be.

| board | the studio's world | its pictures |
|---|---|---|
| `map-hybrid-r5` | `maps/mixed/map-hybrid-r5/` | `specs/map-hybrid-r5/renders/` |
| `map-hybrid-r6` | `maps/mixed/map-hybrid-r6/` | `specs/map-hybrid-r6/renders/studio/` |
| `map-hybrid-r7` | `maps/mixed/map-hybrid-r7/` | `specs/map-hybrid-r7/renders/studio/` |
