# A capture-the-wool map on floating islands

**The map is one half turned 180 degrees, 80 blocks across and 73 deep, facing its copy across 16 blocks of void.**
Each team has a main island with its spawn at the back and a mountain on its east side, and two wools, each kept in
a room on a floating island of its own. A mine head is let into the mountain's west foot, and its back door opens
onto a lane through the mountain. Build zones lie over the gap and over the void between each team's pieces.

```
cd freeform/lib/studies/dtm-plot/scripts
PGM_STUDIO_ROOT=/home/user/rockymine/pgm-studio python map_isles.py      # the last round and its finish; `... 1` for round 1
```

**The board is data and the steps are the package's.** `scripts/map_isles.py` writes `boards/map-isles-r<n>.json`
for each round and `boards/map-isles.json` for the last, builds it with `pgmvox.ground.stepwise`, reads it, details
its boxes and finishes it. The last round's pictures and `checks.txt` are in `renders/maps/isles/`, its finish in
`renders/maps/isles-finished/`, the earlier rounds in `isles-r1` to `isles-r3`. No world was written and no
textured render was made.

**The half turn was chosen over a mirror because the wools then sit diagonally.** Each team's west wool faces the
other team's east wool across the gap, so neither flank is the short one for both teams.

## Places and routes

**The paths and the points of interest were laid before any loft.** Step 2's map (`2-map.png`) is the plan: the road
tree, the spawn's disc, the three boxes and their aprons, and the lane mouth's face.

| place | where (this half) | what it is |
|---|---|---|
| spawn | (-4, 57), y 40 | a flat disc of radius 5 at the back; the wool slots are (-8, 61) and (0, 61) |
| main island | x -20..21, z 8..65 | the walked level from 33 at the gap to 41 at the back, underside tapered from 8 thick at the edge |
| east mountain | x 14..21, z 30..56 | two crests to 52-54 and a cliff of 25 blocks into the void on its east side |
| west front ridge | x -20..-14, z 16..26 | a low ridge to 42 that makes the walked level a valley |
| mine head | x 7..13, z 40..48, floor 37 | a box 7 x 9 x 9 half in the mountain: front open to the west, sides half, back buried, roof open under a headframe |
| the lane | from the mine head's back door to a mouth at (17, 59), foot 40 | 21 blocks under the mountain |
| west wool island | x -37..-26, z 40..70, ground 35..41 | its room x -37..-31, z 63..69, floor 36, the west and back faces on the void, the door on its middle-facing side |
| east wool island | x 27..38, z 41..70, ground 38..44 | its room x 31..37, z 63..69, floor 39, the east and back faces on the void, the door on its middle-facing side |
| the gap | z -8..7 | 16 blocks of void, a build zone x -16..15 over it |
| the bridges | x -28..-20, z 44..48 and x 20..27, z 44..48 | build zones 5 wide from `islands.zones`, one to each wool island |

**Three roads make the road tree.** The main path winds from the land's edge at the gap (x 0, z 8) to the spawn. One
branch leaves it at z 38 east to the mine head's front door. The other leaves at z 30 west to the bridge head for
the west island.

**Each wool is reached across a bridge players build.** An attacker crosses the gap's build zone, walks the main
path and either takes the west branch to its bridge or climbs to the east bridge head on the mountain's shoulder.
The wool room's door faces the middle, onto its island's ground, three blocks of flat apron before it.

**The lane is the hidden way to the back.** From the walked level an attacker enters the mine head by its front
door, leaves by its back door and walks 21 blocks under the mountain to a mouth behind it, 11 blocks from the east
bridge head and beside the defenders' spawn.

## The rounds

| round | what changed | what it read |
|---|---|---|
| 1 | the first layout | the west wool's WL19 56, FAILS; both wool doors facing the void a block or two past them; the mine head's front door shut by 2 blocks and its back door by 9; 17 stray 4+ steps up to 11 high where the south crest ended on the walked level; the gap's facing edges differing by 35 at one place; the lane's clear height least 0 |
| 2 | the west island 8 back; both room doors moved to the middle-facing side; the passage meeting the back door square; the south crest ending higher; the west front side made the east one's image | every WL band holds, but the east wool's WL19 read 59, on the band's end; the lane's clear height read 0 over 15 of its 21 blocks; the front door still shut by 2 |
| 3 | the main underside thickened to 8 at the edge and 1.1 a block in; the lane moved in under the mountain's west half; the main path 3 west by the mine head; the east island 4 back | every gate 0 and every door open 3 deep; the lane's headroom least 4; but its rock cover least 2 at two columns |
| 4 | the passage a block lower under the mouth's face; the west front ridge; the west island 2 more back | rock over the lane least 3; every band holds with room |

**Round 2's lane ran in the air under the island, and no check said why.** The underside is cut at the ground less
a thickness that grows from the edge, so under a mountain at the edge the rock ends high. There it ended at y 45,
and the passage at 38-40 lay below it; the cave check read a clear height of 0 and nothing more.

**Round 1's front door was shut by the main path, not by the land.** The path ran past the door a block over its
floor. Moving the path 3 west opened it, where lowering the door would have dropped the hall under the walked level.

## The readings, last round

| check | reading |
|---|---|
| steps of 2+ / 4+ | 143 / 54 |
| the 4+ steps by where they stand | box walls 45, the lane mouth's face 8, elsewhere 1, a riser of 4 at (9, 50) by the mine head's north side |
| slim strips | 4 |
| the seam | the facing edges across the 16-block gap: 9 places differ from their turned copy by 1, none by 2 |
| loft clicks | 92; inside a box 0; more than 2 outside the land 1, at (22.7, 57.9) by the back east corner |
| mine head gate | 0 of its blocks from its floor up taken by the land, 0 of 245 inside the walls solid; both doors open 3 deep, ground at the floor |
| wool room gates | west and east: 0 taken, 0 of 100 solid; each door open 3 deep, ground at the floor |
| the lane | 21 long, headroom least 4 (median 5), width 3.6-4.3, rock over the roof least 3, holes to the sky 0, steepest 1 in 2.2 |
| the islands | west 256 columns, underside 22..33, thickest 15; east 282 columns, underside 25..35, thickest 15; the main island 2,145 columns, underside 5..45 |
| WL13 spawn to its wool | west 46, east 51 (29-176): both hold |
| WL7 between a team's wools | 98 and 93 (50-227): both hold, so two wools a team |
| WL19 wool to the crossing | west 64, east 62 (at least 59): both hold |
| without the bridges | every wool unreached from its own spawn: each wool island is reached only by building |

**The readings walk every build zone bridged.** The gap's zone and both bridges with their turned images are one
`MoveRules.build` mask, a player standing in its air from y 34 to 54. The crossing WL19 measures to is the main
path at the land's edge.

## The structure and the terrain

**The mine head is planned as a box before any loft, and the land is built round it.** Its footprint is laid at its
floor with the flat areas, so no loft crosses it. The mesh meets the front at the floor, the sides from the floor at
the front to the roof at the back, and the back at the roof, where the mountain goes on rising to 52.

**Its shell is `volume.held.detail`, a stone-brick room from `scenery.forms.placed_box` with chiseled posts.** Its
open faces are then dressed by the grammar: `grammar.rules.dress` lays Foundry's edge face
(`grammar.foundry.style().faces["edge"]`) on its 17 front and side wall columns.

**The Foundry face reads as an industrial front.** At the roof it carries an upside-down nether-brick stair, then a
course of nether brick and one of coal block, the room's stone brick below, and a nether-brick plinth at the floor.
The face's barred and lit bays did not appear: a bay wants 9 blocks of air before it, and the face falls 8.

**A headframe stands on the roof, poured by `built.facade.extrude`.** It is a tower 3 x 3 of nether brick from y 46
to 52, with iron block every third course, slits of black glass and a slotted parapet. Its shaft is open down to an
iron-bar grate in the hall's roof. The doors are cut again afterwards, as `held.detail` cuts them.

**The wool rooms stand on their islands' outer corners, two faces flush with the cut edge over the void.** Each is
a `placed_box` room 7 x 7 x 6 of stone brick with a spruce floor, roof and posts, its wool on the floor's middle. The
island's mesh meets the two inner faces at the floor, and the island's rock hangs at least 8 blocks under the room's floor.

**The grammar meets the terrain at the box's faces and nowhere else.** The face's courses run down to the lowest
solid block under each column, so on the half sides they end where the mountain rises against the wall. The lane
meets the hall square at its back door, and the box's gate is the place to see whether a passage or a slope got in.

## The finish

**The finish is a mixed theme, temperate below and snowy peaks, made in memory from pgmvox's two themes.** It is the
temperate theme with the snowy theme's snow, its line at the top 7% of the land's heights (y 45 here), and the
snowy theme's high biome, Ice mountains. `finish_hybrid.finish` lays it, with the plan in
`boards/finish/map-isles.json`.

**What the finish placed, one half:** a miners' row of two houses south of the mine head on paths from its branch;
15 trees in ten copses, on the west front ridge, by the spawn and on each wool island; scree at the mountain's south
foot, a rock on the west ridge and one by the lane's mouth; 180 columns under smooth snow; and five clouds, two of
them low off the wool islands' outer sides.

**A mixed theme lacked five things, and the script worked round three of them.**

| what it lacked | what was done |
|---|---|
| a theme is one file of one look; no theme takes another's snow or biome | the script copies temperate and sets `snow` and `biomes.high` from snowy, in memory |
| snow lies only on the `on` blocks, and the peaks are the steep band's stone | `on` lists stone and cobblestone beside grass and dirt |
| `snow_on_crowns` takes every tree, so snowy crowns would stand in the green valley | crowns left bare |
| one tree pair for the whole board: no pines over the snow line and broadleaf under it | not worked round: spruces throughout |
| the snow line is a share of the land's heights, not a height | not worked round: the share was tuned until the line read y 45 |

## What the package lacked

**A box on an island is cut away with the island.** `ground/stepwise/build.py` raises the boxes (`boxes.rise`) and
then runs `islands.clear`, which cuts every island column above the floor, the box with it. The script replaces
`islands.clear` for its own builds with one that keeps the boxes' footprints and aprons.

**An island's mesh never meets its box.** `islands.points` drops every mesh point within 4 blocks of an island, and
the box's rim, added just before by `boxes.rim`, is among them. The script's replacement puts the rim back.

**The box gate counts from the board's floor, not the box's.** `boxes.check` reads its "held" number from
`box.floor + 1`, so on an island or over a tapered underside every block of air cut under the box reads as taken:
202, 480 and 586 here. The script adds a reading from each box's own floor, which is 0 for all three.

**`objectives.emit` gives every wool the one `wool slot`.** The script emits the objectives itself, one slot a wool
in the order of the `wool slot` places.

**The readings walk neither the gap nor the bridges between islands.** As on the hybrid, the script makes the board
whole with `core.orient.turn_world` and walks with `MoveRules(build=...)`. It needs one height range for every zone,
because `MoveRules.build` takes one.

**The cave check fails on a passage shorter than 20 blocks.** `caves.check` reads `turn10_median`, which
`checks.measures` leaves out under 20 blocks, and raises a KeyError. The lane was lengthened to 21 to get a reading.

**`caves.mouth_ways` fails when the ground in front of a mouth runs out.** It reads 6 blocks out from the mouth and
takes the highest solid block of each column; a void column has none and raises a ValueError. The main island's
back east corner was moved out 2 blocks so the mouth has ground.

**An underside follows the ground, so a mountain at an island's edge is a shell.** `surface.terrain.island_bottom`
cuts at the ground less a thickness from the edge, and nothing reads what that leaves under a mountain. Round 2's
lane ran in the air under it with no line saying so.

**`play.rules.void_bridges` lays one bridge on the shortest line and takes no say in where.** The east bridge lands
on the mountain's shoulder, 11 blocks from the lane's mouth, where a designer would have put it at the mouth.

**The finish's slope reads a cut edge against the void.** `terrain.slope_bands` calls `slope_deg` without the land
as its mask, so every column on an island's edge read 80-89 degrees: 95% of them, and 71% of the next two in,
painted as the steep band. `finish_hybrid.level_past_edges` fills the void with the nearest land's height for the
slope, which is how `slope_deg(mask=)` reads a neighbour off the land.

**The finish wants a step 8b, details no box and plants on a door's apron.** A board with no painted path has no
8b shot, so `finish_hybrid.shot_8b` takes the last shot before the markers. The box walls reach the paint as
ground, and `held.detail` writes only into air, so the script clears them first. The aprons are the box's stage,
not a flat area's, so `keep_off` lets a trunk stand on them; the plan's `no_trees` keeps them clear.

## What needs the author's eye

**The east bridge is where the package put it.** A bridge from the lane's mouth across the back east corner would
make the lane the attackers' way to the east wool; the shoulder bridge makes it a flank to the spawn instead.

**Each wool room has one door and no defence wall yet.** The law wants one narrow wall per approach; the bridge head
on each wool island, 6 blocks before the door, is the candidate.

**The walked level is short of a lower level.** Fire and Ice walks under its mountains; here the lane is the only
lower way, and a second storey would want a box at the gap's edge.

**The mine head's front is plain courses, not bays.** A hall 10 high, or its apron a block lower, would let the
Foundry face lay its barred and lit bays.

**The islands' tops are nearly flat.** An island's mesh is a rim and a top height, so each wool island is a plateau
falling 2-5 blocks; a crest or a landform on an island has nothing to hold it.

**The method carries to a small CTW layout.** Boxes and a lane planned before the lofts held on islands once the two
work-rounds kept the boxes: every gate reads 0, no loft click lies in a box, and the bands held from round 2.
