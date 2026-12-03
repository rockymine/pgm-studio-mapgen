# A capture-the-wool map composed as an ordinary board

**The map is one half turned 180 degrees, 128 blocks across and 128 deep, two wools a team.** A walked valley at y
30 runs from a neck of ground at the middle to the spawn at y 42. Over its west side stands a shelf at y 50, its
front a designed wall 20 blocks high. Fire and Ice's underground is let into that wall.

**The underground holds one wool's route, and the surface the other's.** A hall 26 by 30 has a gate onto the
forecourt, and a wool lane 14 wide runs under the shelf, open to the void along its west side. A stair tower
climbs from the lane's end to wool A's room on the shelf, and wool B stands on a promontory at the east edge behind
a bay.

```
cd freeform/lib/studies/dtm-plot/scripts
PGM_STUDIO_ROOT=/home/user/rockymine/pgm-studio python map_ctw.py      # the last round and its finish; `... 1 --no-finish` for round 1
```

**The board is data and the steps are the package's.** `scripts/map_ctw.py` writes `boards/map-ctw-r<n>.json` for
each round and `boards/map-ctw.json` for the last, builds it with `pgmvox.ground.stepwise`, reads it and finishes it.
The last round's pictures and `checks.txt` are in `renders/maps/ctw/`, its finish in `renders/maps/ctw/finished/`,
the earlier rounds in `ctw-r1` to `ctw-r4`. The finish's placements are `boards/finish/map-ctw.json`. No world was
written and no textured render was made.

**It is not islands and not a hybrid.** The ground is one piece from the middle to the back edge, as players know a
board. Void does the work the CTW law gives it: on both flanks of the middle between the teams, along the lane's
west side and through its floor, and on three faces of each wool room.

## Places and routes

**The paths and the rooms were laid before any loft.** Step 2's map (`2-map.png`) is the plan: the road, the flats
of every size, the two walls and the cliff, the boxes and the spaces' gate aprons.

| place | where (this half) | what it is |
|---|---|---|
| middle | x -14..13 at z 0, y 30 | a neck of ground 28 wide; void either side of it, 28 to 40 blocks across between the teams' lands |
| forecourt | x -60..-4, z 18..57, y 30 | the largest flat, 1,926 columns, the attackers' open ground before both gates |
| great wall | foot along z 58, x -62..0 | a `wall` from 30 to 50 over 3 blocks, the shelf on its north |
| shelf | x -62..-28, z 63..121, y 50 | a flat of 1,533 columns, wool A's room in its far corner |
| ridge | x -36..-10, z 63..100 | mesh ground to 58 over the hall, between the shelf and the east cliff |
| shelf east cliff | foot along x -2, z 62..100 | a stepped `cliff`, risers 4, 4, 4, from 38 to 50 |
| back ramp | x -24..-6, z 104..123 | a tilted flat from the spawn's 42 up to the shelf's 50, the defenders' way to wool A |
| spawn | an L, x -6..28, z 100..123, y 42 | the spawn at (16, 110); wool slots at (6, 118) and (24, 118) |
| east ramp | x 44..60, z 19..51 | a tilted flat from 34 at the front to 50, 16 by 32 |
| east terrace | x 48..60, z 50..64, y 50 | the ramp's top over the bay, 6 above wool B's roof, a `wall` from the road's 35 below it |
| court | x 30..46, z 76..100, y 38 | the defended ground before wool B's neck |
| hall | x -36..-11, z 62..91, floor 30 | L-shaped, 26 by 30, 13 clear; a gate 16 wide and 10 high onto the forecourt |
| wool lane | x -62..-49, z 62..111, floor 30 falling to 16 | 14 wide and 13 clear; a gate 6 wide in the wall, a door 7 wide from the hall by an arm 13 wide, its west side open to the void for 50 blocks, an 8 by 8 hole at z 94..101 |
| stair tower | well x -60..-54, z 113..119 | a spiral 2 wide from the lane's floor at 16 to wool A's floor at 50 |
| wool A (lime) | room x -62..-52, z 112..121, floor 50 | west, back and east faces on void (a notch 16 across east of it), its door onto a neck 12 wide |
| wool B (yellow) | room x 50..61, z 86..95, floor 38 | east, south and north faces on void (the bay 18 across, the cut corner), its door onto a neck 10 wide |

**Wool A has two ways in, from below and from the shelf.** An attacker crosses the middle, takes the forecourt and
enters by the lane's gate or through the hall's gate and its west door. The lane falls 14 blocks north beside the
void, past the hole, to the stair, which climbs 34 into the room's floor. The other way runs up the road, across the
spawn's plateau and the back ramp onto the shelf, past the defenders' spawn.

**Wool B is reached on the surface and from above.** The road leads to the court, and the court to the neck before
the room's door. From the east terrace an attacker looks across the 18-block bay at the room's roof 6 below, which
is a bridge to build rather than a walk.

**Each wool approach has one defence wall on a seam.** Bedrock stands across the lane 5 blocks before the stair
door, 14 wide from the void side to the lane's east wall, the hole in front of it as the pit. It also stands
across each wool's neck, 10 and 12 wide with void past both ends. The package has no key for them, so they are
stamped after the readings.

## Height

**The walked levels span 20 blocks, and the 20 stand next to each other.** The valley is at 30, the shelf at 50
directly behind a face 3 blocks deep, the ridge at 58 over the hall, and the lane at 16 under the shelf at its
north end. On the east the terrace's top at 50 stands over the road at 35 behind its own 15-block wall, and over
wool B's court at 38.

**The flats differ in size and shape by design.** By columns: the forecourt 1,926, the shelf 1,533, the spawn's L
614, the east ramp 400, the back ramp 342, the court 292 and the terrace top 144. The forecourt is a broad irregular
plain, the east ramp a long tilted strip, the spawn an L and the shelf a deep plateau cut round a room.

## Against Fire and Ice's underground

| | Fire and Ice | this map |
|---|---|---|
| levels | valley 30, shelf 50, mountains to 70 | valley 30, shelf 50, ridge to 58 |
| wool lane | floor y 4-8, 12-25 wide, about 34 by 48, ceiling about 15 over the walk | floor 30 falling to 16, 14 wide, 14 by 50 with an arm 13 by 11, 13 clear |
| lane entrances | west 6 wide, and south | a gate 6 wide in the great wall; a door 7 wide from the hall |
| void | the long east side open; an 8 by 8 hole | the long west side open for 50 blocks; an 8 by 8 hole |
| hall | L-shaped, about 30 by 30, floor 23, ceiling 37; gate 27 wide, 12 high | L-shaped, 26 by 30, floor 30, 13 clear; gate 16 wide, 10 high |
| stair tower | 2 wide, y 10 to 50 | 2 wide, y 16 to 50 |

**The lane is as long and as open, but narrower and nearer the surface.** Fire and Ice's lane lies 22 blocks under
its valley on a nearly level floor and widens to 25. This lane starts at the valley's level and falls along its
length, so its gate is a door in the wall rather than a ramp down. Its widest is 14 and its clear height 13, against
Fire and Ice's 15.

**The hall's gate is the smaller part.** Fire and Ice opens its hall to the valley along 27 blocks; this one along
16, a gate in a wall rather than a missing wall.

## The rounds

| round | what changed | what it read |
|---|---|---|
| 1 | the first layout | no leak; every WL band holds; 1 stray step of 4+; but 5 loft clicks inside wool room A (the shelf ran under it), the lane's two corner columns at its gate with no cover (the wall's west taper), and the east side only 8 over the road |
| 2 | the shelf notched round the room; the wall's taper shortened; the east side raised: first a tilted terrace under one wall, then a ramp and a flat top | the tilted terrace under one wall read 4 faults up to 12 (a wall has one height); split, 0 faults, the lane's cover least 3; 14 stray steps of 4+, ten where the shelf's corner met the back ramp |
| 3 | the shelf drawn back from the ramp; its east part over the hall left to the mesh with a ridge to 64 | 6 stray steps of 4+, 0 faults, the hall's cover least 6 |
| 4 | an outline notch east of wool A's room; the lane two rows shorter, the stair and room moved with it | wool A's room on void on three faces, its door onto a neck 12 wide, a defence wall across it; the checks as round 3, wool A's WL19 144 |
| 5 | the ridge lowered to 58 and run longer | the finish's ridge 66% grass instead of a cone of bare dirt; 7 stray steps of 4+, 0 faults |

**The checks' pictures were read every round, and the renders changed rounds 2, 3 and 5.** The stage-colour iso
showed the east side as flat as the valley in round 1. In round 2 it showed the shelf as one empty table. The
finish showed the round-4 ridge as a pile of dirt.

## The last round's readings

**The board closes, and every opening is one it means.** The sky reaches the spaces at 5 places and none is a leak:
the lane's void side (650 cells), the hole (64), the stair's top through the room's floor, the lane's gate and the
hall's gate. The doors from the lane to the hall and to the stair are inside the underground.

**Every held volume is intact.** Each box reads 0 blocks taken before the hollowing and 0 solid inside. The hall
has 7,804 cells registered and the lane 12,500, 0 of them solid at the end, and 0 of their held cells open. The
hall's cover is least 6 and the lane's least 3, against 3 wanted. Each door is open 3 deep with ground at its floor.

**The steps on the designed faces are the walls, and few are stray.** Steps of 4+ number 294 on designed faces and 7
stray, none of 6 or more. The stray steps stand where the terrace wall's south end meets the ramp (3), where the
terrace's top meets the bay's edge (1), at the ridge's end (2) and at the great wall's east end (1).

| wool (kept by red) | WL13 spawn to wool, band 29-176 | WL7 between the wools, 50-227 | WL19 wool to the crossing, at least 59 |
|---|---|---|---|
| lime, wool A | 76 | 115 | 145 |
| yellow, wool B | 52 | 122 | 104 |

**The underground is the longer way to wool A, and the shelf is the way past the spawn.** From the crossing the
stair's top is 173 moves through the hall and the lane. The walk to the wool itself reads 145, because it goes up
the back ramp across the defenders' spawn plateau. With every space shut the readings are the same, so the walk
finds the surface way shorter.

## The finish

**The theme is pgmvox's temperate, because it paints by slope and the map is made of slopes.** Its bands put grass
on the walked levels under 30 degrees and stone above 45. So the 20-block wall, the terrace wall and the cliff's
risers read as rock faces against green ground, and the height difference is visible from above. A snowy theme
would have whitened the shelf and the valley alike and flattened that.

**The dressing keeps off the routes.** A spruce forest of 17 trees covers the valley's east side between the road
and the terrace wall, on the way to wool B's court. A row of three miners' houses stands under the shelf's east
cliff, its path off the road. Copses stand on the ridge over the hall and on the shelf's middle, and scree at the
walls' feet; the forecourt stays open, the ground the gates face.

**Each half has 50 trees, 10% of its grass covered and three biomes.** They are 14 tall spruces, 35 small and a pine.
The grass is under fern, grass and flowers, and the biomes are Plains, Forest and Extreme hills.

## Paths between the halls, the hills and the wool rooms

**The author found the map short of paths joining the halls, the hilltops and the wool rooms.** The finish plan's
`paths` key now joins them, laid by `scenery.finish.lay_paths` before the paint. Each branch is found by
`routes.find` over the finished tops with no step over a block, and painted in the theme's small path set. The
board, its checks and its readings are unchanged.

| branch | length | heights | steepest step |
|---|---|---|---|
| the hall's gate, along the forecourt to the road | 54 | 29..31 | 1 |
| the lane's gate, to the hall gate's path | 33 | 30 | 0 |
| the shelf, up the back ramp to the spawn | 82 | 41..50 | 1 |
| wool A's neck, along the shelf (2 wide) | 27 | 50 | 0 |
| the ridge top over the hall (2 wide) | 30 | 50..58 | 1 |
| wool B's neck, across the court to the road | 38 | 37..39 | 1 |
| the east terrace, up the east ramp | 71 | 33..50 | 1 |

**The miners' houses keep the hamlet's own paths, which leave the road at their start.** A branch from there would
have been 0 blocks long, so the plan has none.

**A path never paints over a house, a keep or a wall.** The finish's provenance holds the wool rooms' keeps (237
columns), the hall's, the lane's and the stair's gates and doors (43), the defence walls on the surface (24), the
houses (105), the rocks (90) and the trunks (38). No path-coloured block lies on any of them, on a house's eaves or
anywhere in a keep's footprint. The lane's defence wall stands under the shelf, so the shelf's ground over it stays
the terrain's.

**The hamlet's paths had been laid on the eaves.** `built.build.hamlet` paved at the heightmap, which over a
roof's overhang is the roof, and the path's blocks lay on the eave's edge. It now paves the sited ground and keeps
off every column a house's walls or roof hold, but for the two rows under the eave before its door.

**The route record holds both kinds of route in one graph.** It has the road, the seven branches and the hamlet's
three paths on the surface. Underground it has the hall's walk line from its gate to the lane's door, the lane's
from its gate up the line its floor climbs to the stair, and the stair from its foot into wool A's keep, each
linked to the routes it opens into.

**No trunk stands nearer a path than 3 and no rock nearer than 2.** The clouds already stood more than 20 over the
ridge's 58, and `clouds.clear` keeps them there.

## The interiors and the wool rooms

**The author's words were that the wool rooms are still just boxes, and the walls inside the underground are bare.**
Stripes along the walls were the suggestion. Both are now built by `pgmvox.volume.dress` in the finish, in styles
from `pgmvox/data/interiors.json`, named by the finish plan's `buildings` and `interiors` keys.

**Both wool rooms are keeps, because a wool room is the fortified store of a mining valley.** Each stands on a
mossy-cobble plinth, with diorite quoins, mossy-brick pilasters every 4, an andesite string course and slit windows
in its wool's glass. A crenellated parapet with corner turrets crowns it, and its door is framed in diorite.
Everything lies inside the room's footprint, which it claims as a Structure column in the finish's provenance
before the paths are found, so the paths to wool A's and wool B's necks end at the keeps' walls.

**The rooms no longer stand on columns to the floor.** Each box carries `under` (`taper` 3 and 1.1, `reach` 7), so
the rock under it ends where an island's underside would, eased into the land within 7 blocks. Room B sits on a
tapering knob over the bay. Under room A the stair tower keeps its rock, and its outside is dressed in stone brick
banded in diorite every 6 blocks, so the keep reads as standing on its tower.

**The hall is a great hall, the lane a worked mine, the stair a lit tower.** The hall has two andesite courses, a
diorite-over-granite stripe at its sixth and seventh, a cornice, granite-seamed plates and pilasters with lamps. The
lane has a mossy plinth, a spruce wale and beam, spruce posts with lamps and a checker of cobble and coarse dirt.
The stair's well is banded and its core lit every 5 blocks.

**The readings did not move.** The checks are line for line as before, plus one line, `box undersides: 7499 blocks
cut`. The closure still reads 5 openings and 0 leaks, the gates and the doors stay open, and the WL numbers are the
same.

## What the package lacked

| where | gap | what the script did |
|---|---|---|
| `ground/stepwise/mesh.py` `edge_points` | fails with no crests (`IndexError` on an empty array) | rounds 1 and 2 carry a stub crest far past the board |
| no key | no defence wall | `defence_walls()` stamps bedrock on the read world after the readings, so the WL numbers do not see them |
| `ground/shaped.py` `wall` | one `high` for the whole face, so it cannot run beside a tilted flat | the east terrace split into a tilted ramp and a flat top, the wall only along the top |
| `ground/stepwise/boxes.py` | a box with faces on void stands on the box's stage to the floor | fixed in the package: the opt-in `under` key, set on both rooms (see the interiors below) |
| `scenery/finish.py` `keep_off` | no trunk on any flat area, so a plateau carries no wood | the shelf's middle (377 columns) taken off the flats mask before the dressing |
| `scenery/finish.py` `paint` | bedrock at y 0 on every column, closing the void's floor and the lane's hole | taken out on the 3,600 columns the board leaves open |
| finish | the spaces are not detailed: the hall and the lane are the theme's fill, no floor, light or trim | fixed in the package: `volume.dress`, called by the plan's `interiors` |
| `ground/stepwise/objectives.py` readings | no measure of a route's narrowest cut (the funnel) and no notion of a spawn an attacker cannot cross | the cuts (6, 7, 10, 12, 16, 18) read off the plan by hand |
| `scripts/feature_boards_c.py` `shape_lines` | a face's steepest step counts the step to the void at the outline (45, 42) | read the step map instead |

## What needs the author's eye

**Whether the underground should be the shorter way.** The walk takes the back ramp across the spawn's plateau to
wool A in 145 moves, and the lane in 173. If spawn ground is barred to attackers, the lane is the only ground route
and the numbers are right as they stand. If not, the back ramp wants moving away from the spawn.

**Whether the hall earns its size.** It is 26 by 30 and joins the lane by one door 7 wide, so it is a forecourt
under a roof more than a room with a purpose. Fire and Ice's hall was the spawn's hall; here nothing but the lane
starts from it.

**The void edges away from the rooms.** The rooms now taper, but every other cut edge still stands straight to the
bottom of the world, so 7 blocks off each room the ground meets a sheer face again. A board-wide underside would
have to clear the lane's floor at 16 on the same edge.

**Whether wool B's terrace is a threat or a balcony.** From the terrace's top an attacker is 12 over the room's
floor and 18 across the bay, a bridge in plain view. Whether that is the approach from above the law wants is a
judgement on the bay's width.

## Renders

| file | what it shows |
|---|---|
| `renders/maps/ctw/<step>-map.png` | each step's height-line map, `2-map.png` the plan |
| `renders/maps/ctw/steps-map.png` | every column by its largest step, designed faces blue, stray yellow to red |
| `renders/maps/ctw/iso-se.png`, `iso-sw.png`, `half-se.png`, `half-nw.png` | the whole board and the drawn half in stage colours |
| `renders/maps/ctw/xray-sw.png`, `xray-ne.png`, `xray-se.png` | the hall, the lane, the stair and wool A's room without the ground |
| `renders/maps/ctw/cutaway-hall-lane.png`, `cutaway-lane-gate.png`, `cutaway-across.png`, `cutaway-woolB.png` | along the hall and the lane to the stair, along the lane from its gate, across the lane at the hole, along wool B's approach |
| `renders/maps/ctw/near-wall-ne.png`, `near-lane-sw.png`, `near-woolB-ne.png`, `near-woolB-nw.png` | the great wall and its gates, the lane's void side, wool B's promontory |
| `renders/maps/ctw/finished/iso-se.png`, `iso-sw.png`, `iso-se-bare.png` | the finished board, with and without cover and clouds |
| `renders/maps/ctw/finished/hall-gate.png`, `lane-void.png`, `wool-A.png`, `wool-B.png`, `wool-B-nw.png`, `spawn.png`, `forest.png` | finished close views |
| `renders/maps/ctw/finished/cutaway-*.png` | the finished underground and wool B's approach in section; `cutaway-hall-wall`, `cutaway-lane-wall` and `cutaway-woolA` are the dressed walls and wool A's keep on its tower |
| `renders/maps/ctw/finished/open-hall-sw.png`, `open-hall-ne.png` | the hall cut level under its ceiling: the floor plates, the stripes, the pilasters, the lane's door |
| `renders/maps/ctw/finished/open-lane-sw.png`, `open-lane-north-sw.png`, `open-lane-arm-nw.png` | the lane through its void side, its north end and its arm, dressed as a mine |
| `renders/maps/ctw/finished/xray-sw.png`, `xray-ne.png` | the finished underground without its ground |
| `renders/maps/ctw/finished/wool-A.png`, `wool-A-sw.png`, `wool-B.png`, `wool-B-nw.png` | both keeps, each from two corners |
