# A destroy-the-monument map with big height: valley, shelf and crag

**The map is one half turned 180 degrees, 120 blocks across and 116 deep, so the whole board is 120 by 232.** Each
team defends one monument on a shelf 20 blocks over the valley between the teams. A crag stands 20 over the shelf
behind the monument, so from the valley to the crag the ground rises 40. Two designed walls of 20 blocks join the
three levels, and a hall pre-fitted into the front wall carries a stair up to the monument's shelf.

```
cd freeform/lib/studies/dtm-plot/scripts
PGM_STUDIO_ROOT=/home/user/rockymine/pgm-studio python map_ridge.py           # the last round (6), with its finish
PGM_STUDIO_ROOT=/home/user/rockymine/pgm-studio python map_ridge.py 3 --bare  # an earlier round, no finish
```

**The board is data and the steps are the package's.** `scripts/map_ridge.py` writes `boards/map-ridge-r<n>.json`
for each round and `boards/map-ridge.json` for the last. It builds each with `pgmvox.ground.stepwise` and reads it.
The finish plan is `boards/finish/map-ridge.json`, and the finish is `pgmvox.scenery.finish`'s pieces called in
order. No world was written, `textured.py` was not run, and nothing went to the studio.

**The pictures are in `renders/maps/ridge/`.** The step maps are `1-map.png` to `9-map.png`, plus `7c-map.png` and
`7e-map.png` for the box and the spaces. `steps-map.png` colours every column by its largest step, designed faces
blue and stray ones yellow to red. The whole board in stage colours is `stage-iso-se.png` and `stage-iso-sw.png`, the
drawn half `stage-half-se.png` and `stage-half-sw.png`, and `stage-near-monument.png` is a close view.

**The sections and the x-rays are beside them.** `cutaway-north.png` runs north along x -25 through the valley, the
gate, the hall, the shelf, the crag wall and the crag. `cutaway-monument.png` runs from the middle to the monument
and up over the crag wall. `cutaway-stair.png` goes in at the gate, across the hall, up the stair and out to the
monument, and `cutaway-hall-long.png` runs along the hall. `xray-hall-se.png` and `xray-hall-sw.png` show the
hall, the stair and its house.

**The finish is under `finished/`.** It holds `iso-se.png`, `iso-sw.png` and `iso-se-bare.png`, the close views
`gate`, `gate-ne`, `monument`, `monument-se`, `village`, `crag`, `spawn`, `valley` and `forest`, the biome plan, two
finished cutaways and `paint.txt`. The earlier rounds are in `ridge-r1` to `ridge-r5`.

## The height profile

| level | y | where (this half) |
|---|---|---|
| the valley, the lowest walked ground | 23-24 | the middle and the forecourt, z 0..19, both halves: a valley 40 deep across the seam |
| the lookout | 26-28 | a small tilted shelf over the forecourt's west end |
| the shelf | 44 | behind the front wall, x -50..16, z 25..65; the monument at (0, 50) |
| the village green | 45 | an L east of the monument, over the road's slope |
| the spawn | 54 | a plateau north-east of the monument, at (16, 82) |
| the crag walk | 64 | a terrace along the crag wall's top, the way above the monument |
| the back mountains | 66-79 | crests, ridges and hills behind the crag and on the east edge |

**Both walls rise 20 within a few blocks, as read off the built ground.** The front wall stands from 24 to 44: three
blocks out from its foot the ground is at 24 and seven in at 44, and 44 of 52 stations along it differ by 18 or more
across those ten blocks. The crag wall stands from 44 to 64, 25 of its 32 stations 18 or more. Each face is lofted
across 3 blocks of run, its steps up to 8 a block. At the gate's cleft the front wall is sheer, 20 in one block.

**Three stepped cliffs join the levels where a wall is not wanted.** The south-west cliff climbs from the shelf's west
end to the crag in risers of 5, 5, 4, 4 and 2. The village bank drops from the green at 45 to the road's slope at 32
in risers of 4, 4 and 5. The spawn cliff lifts the crag's east end 10 over the spawn in risers of 4, 3 and 3.

## Places and routes

**The paths, the places, the walls and the spaces were laid before any loft.** Step 2's map is the plan: the road,
the six flats, the two walls, the three cliffs, the hall's gate apron and the stair house's footprint.

| flat | size | shape |
|---|---|---|
| forecourt | 821 columns, about 60 by 18 | a long irregular strip at the front wall's foot, the hall's gate on it |
| shelf | 1,657 columns, about 52 by 40 | a wedge between the front wall's lip and the crag wall's foot |
| crag walk | 334 columns, 6.5 wide and about 50 long | a terrace following the crag wall's top |
| village green | 434 columns | an L: a front arm 19 by 12 along the shelf's edge, an east arm 10 by 24 |
| lookout | 75 columns | a small quadrilateral falling 0.3 a block to the east |
| spawn | 462 columns | a hexagon at 54 under the spawn cliff |

**The hall is set into the front wall, an L 26 by 24 with a clear height of 13 over its floor at 24.** Its gate is 14
wide and 10 high, cut through the wall's face as a cleft onto the forecourt. Its arm turns west under the shelf. At
its east end a door opens into a stair well, 7 by 7, whose flight is 2 wide and climbs 20 to the stair house.

**The stair house stands on the shelf just behind the front wall's lip, 15 blocks from the monument.** It is a held
box of 11 by 10, its door facing north toward the monument, and the stair opens through its floor. The rock over
the hall's roof is 5 at least, 6 at the median.

**The road climbs the east side from the middle to the spawn.** It runs out to the east edge to pass the village
bank, rises 29 over about 110 blocks, and ends on the spawn plateau. The quarrymen's hamlet stands on the green over
it, and the green's houses are 22 to 30 from the monument.

**Two caves have their mouths in the walls.** The cave `under` leaves a mouth in the front wall west of the hall, on
the valley at 24, and climbs 20 in 37 blocks to a shaft on the shelf's west end. The cave `climb` leaves a mouth at
the crag wall's foot on the shelf and climbs 22 in 35 blocks to a shaft behind the crag walk. Both mouths read
walkable, the rock over the roofs is 10 and 7 at least, and neither has a hole to the sky.

**The monument floats 3 over the open shelf, with four approaches that differ.** From around, an attacker crosses
the open shelf from the road's side or from the front wall's lip. From below, the hall's gate and stair come up 21
moves from it. From above, the crag walk stands 20 over the shelf and 22 off the monument, the wall's foot 17 off,
where an attacker bridges down. Through, the hamlet's houses and paths give cover to within 22 of it.

## Its size, against the studio's bands

**The depth is set by GO3 and GO1 together, and the hall's stair is what makes them hold.** In the last round GO4
reads 46, GO1 3.70 (170 over 46) and GO3 143, all inside their bands. The crossing reaches the monument in 101 moves
by the stair and in 116 with the stair shut, and with it shut GO3 reads 164 and fails. Shutting either cave changes
neither reading, so the caves are flank routes and not the short way.

**The crag is the slow high flank.** An attacker from the crossing reaches the crag walk in 193 moves, by the cave
under to the shelf and the cave climb to the crag. The defenders reach it from their spawn in 69.

## The rounds

| round | what changed | stray 2+ / 4+ (faults 6+) | designed 4+ | GO4 / GO1 / GO3 | what the readings and pictures showed |
|---|---|---|---|---|---|
| 1 | the first layout: front wall, hall and stair, shelf, crag wall and walk, the L, the lookout, two caves | 386 / 43 (1) | 514 | 57 / 3.07 / 172 | GO3 over 150; a pillar 6 high left in front of the gate; the green 10-13 over the road |
| 2 | everything 6 toward the middle, the monument forward; the road east; the village bank; apron 5 deep | 379 / 46 (6) | 574 | 61 / 2.79 / 158 | the routes read: 111 moves to the monument by the stair, 118 without; the spawn's walk 61 |
| 3 | the stair at the hall's east end beside the gate; the front wall run on under the green; the spawn forward | 270 / 31 (0) | 660 | 57 / 2.88 / 144 | GO3 holds; GO1 under 3, the spawn's walk round the crag wall's end |
| 4 | the crag wall ends at x 6, the spawn at (16, 82); the wall's start off the cliff; the bank shorter | 258 / 17 (0) | 608 | 46 / 3.70 / 143 | every band holds; strays at the crag's end over the spawn and the cliff's corner |
| 5 | the spawn cliff (4, 3, 3); the south-west cliff inside the board; the finish | 196 / 14 (1) | 637 | 46 / 3.70 / 143 | a pine on the stair house's roof, snow in pillars by the trunks, a cloud over the far wall |
| 6 | the cliff's ends at full height; the cave 3 in from the edge; apron 6 deep; the finish's fixes | 183 / 3 (0) | 649 | 46 / 3.70 / 143 | the 3 strays are 2 columns by the lookout and 2 by the road's band, each a step of 4 |

**Round 2's numbers were what moved the stair.** The walk by the stair was 7 moves shorter than by the road, but it
began 63 moves from the crossing at the back of the hall's arm. At the hall's east end, beside the gate, it begins
at 51, and the climb to the monument fell by 15.

**Round 3's GO1 failed on the defenders' walk, not the attackers'.** The spawn at (26, 84) reached its monument in
57 round the crag wall's north-east end. Ending that wall at x 6 and standing the spawn at (16, 82) brought it to 46.

## The readings, last round

| check | reading |
|---|---|
| steps of 2+ / 4+ | 1,343 / 656, of them on designed faces 1,156 / 649 |
| stray steps | 2+ 183, 4+ 3, faults of 6+ 0; band rises over 20 none |
| slim strips | 14 |
| the seam | 19 places differ from their turned copy by 1, none by 2; the road goes on across at all 6 columns |
| the walls | front 24 to 44, 44 of 52 stations 18+ across 10 blocks; crag 44 to 64, 25 of 32 |
| the hall | 484 columns, 6,452 cells registered, 0 solid at the end; 2,368 held, 0 open; cover least 5 |
| the gate | open; its apron at the floor |
| the stair | 20 up from 24 to 44, 632 cells registered and 0 solid; it opens into the stair house |
| the stair house | 0 of its blocks taken by the land, 0 of 288 solid inside; its door open 3 deep |
| closure | the sky meets the spaces at 2 places, the gate and the stair's head; 0 LEAK |
| the caves | under: 37 long, least cover 10, no hole; climb: 35 long, least cover 7, no hole; both mouths walkable |
| the monument | 3 of air under it; 0 blocks within 4 from 3 under its bottom up; ground within 6 at 44 |
| GO4 / GO1 / GO3 | 46 (40-90) / 3.70, 170 over 46 (3-4) / 143 (85-150): all hold, both teams |
| landforms | 322 mesh points added, up to 7 over the mesh: two ridges and three hills |

**The finish, one half.** The theme is temperate, with the snowy theme's smooth snow laid above y 67. The trees
number 64: 28 in a spruce forest of 1,863 columns over the crag (one per 40), 18 on its fringe, 17 in six copses
and a lone pine on a knoll. The hamlet's five houses stand level at 45 and its paths reach all five doors. Cover
takes 12% of the eligible grass, and no trunk, crown or house stands within 7 of the monument.

**The theme is temperate with a snow cap, because the heights span 56 blocks.** The valley and the shelf are pasture
and village ground, and grass and stone read them right. The crag and the back mountains rise to 79, and they read
as height only if their top changes too. Snow above 67 lies on 184 columns a half, only on the peaks and the crag's
back, and the biomes are Plains, Forest and Extreme hills.

## Paths, a plaza, boulders and the clouds

**The author asked for more painted paths, a way on the surface that leads to the monument, a plaza round it, a
path into the tunnel and boulders.** All of it is in the finish plan (`paths`, `rocks`, `clouds.clear`) and is laid
by `scenery.finish.lay_paths` and stepwise's `place_rocks` on the finish's copy of the board. The board, its checks
and its readings are unchanged.

**Ten branches join the places a player walks to, each found by `routes.find` with no step over a block.** They
are painted three wide (two on the lookout and to the climbing cave's shaft) in the theme's small path set, and
none changes a height. Branches join the road or the paths laid before them, so the shelf's paths meet at the
plaza and the valley's at the road.

| branch | length | heights | steepest step |
|---|---|---|---|
| the road to the monument, from the road's arrival on the shelf along the green | 55 | 44..51 | 1 |
| the hamlet, from the green's corner | 21 | 44..45 | 1 |
| the stair house's door to the plaza | 9 | 44 | 0 |
| the cave climb's mouth on the shelf | 28 | 44 | 0 |
| the cave under's shaft on the shelf | 16 | 44 | 0 |
| the hall's gate, on the valley | 39 | 23..25 | 1 |
| the cave under's mouth, on the valley | 32 | 24 | 0 |
| the lookout | 13 | 24..27 | 1 |
| the crag walk, round the spawn cliff's north end | 78 | 53..65 | 1 |
| the crag walk to the climbing cave's shaft | 44 | 64..66 | 1 |

**The plaza is 256 columns of worn ground round the monument, an irregular outline and not a disc.** It holds the
shelf's open ground within a block of the monument's 44 inside a radius of 9 bent by four harmonics, painted dirt
and coarse dirt half and half. Within 4 of the monument 0 of 48 columns changed height. The column under the
monument is the destroyable's and stays grass.

**Twelve rocks stand as twelve footprints, 2 to 5 blocks apart.** A big flat rock lies on the forecourt west of the
gate, three rounded ones stand in a cluster on the valley, two flank the cave under's mouth and one the cave climb's.
Scree lies at both walls' feet, and two rounded rocks stand on the crag and on the hill east of the spawn. No rock
is nearer a path than 2, and no trunk nearer than 3.

**The clouds stand 20 over the highest ground.** The peaks reach 79, so every base is at y 99 or over; the lowest
was at 92, the cloud the author found low. The finish's volume is 124 high so the clouds fit.

**The three records read clean.** The provenance holds 1 destroyable, 104 columns of the stair house, 22 of the
hall's gate and the stair, 194 of houses, 257 of boulders and 68 trunks. No path-coloured block lies on a column a
structure or prop holds, none on a house's eaves and none anywhere in the gatehouse's footprint. No trunk stands
nearer a path than 3 and no rock nearer than 2.

**The route record holds the surface and the underground in one graph.** On the surface it has the road, the ten
branches and the hamlet's five paths. Underground it has the hall's walk line from its gate to the stair, the stair
from its foot to the stair house, and both caves' courses, each linked to the route it opens into.

**The crag walk's path is a walkable way up from the road's end, 78 blocks round the spawn cliff's north end.** No
step on it is over a block. It is the defenders' side of the crag; the attackers' way up stays the two caves.

## The interiors and the stair house

**The hall, the stair and the stair house are built places now, by `pgmvox.volume.dress` in the finish.** The styles
are in `pgmvox/data/interiors.json`, named by the finish plan's `buildings` and `interiors` keys
(`finish_plan()` in the script). Nothing in the board changed, so the checks and readings are as they were.

**The stair house is a gatehouse, because it stands free on the shelf as the head of a stair.** It has a
polished-andesite plinth, diorite and andesite quoins, andesite pilasters every 5 and a granite string course.
Paired windows sit between the pilasters, a stone roof steps in a block a course under a slab cap, and the door is
framed in diorite. The quarrymen's hamlet beside it is timber and plaster, so cut stone marks it as the works'.

**The hall is a great hall and the stair a lit tower.** The hall has two andesite courses at its foot, a stripe of
diorite over granite at the sixth and seventh, a cornice, a floor of andesite plates seamed in granite inside a
diorite border, and pilasters every 7 with a lamp. Glowstone is set in its ceiling every 6. The stair's well is
banded in diorite every 6 blocks and its core carries a lamp every 5.

**Every piece claims its columns before the paths are found, and the stair's head stays open.** The stair house
claims its footprint as a Structure column under its own name in the finish's provenance, and the hall its gate's
columns. The path from the stair house's door to the plaza ends at its wall, and the building leaves the stair's
cells in its floor alone, so the stair needs no `open_in` afterwards (0 cells opened again).

| file | what it shows |
|---|---|
| `renders/maps/ridge/finished/open-hall-sw.png`, `open-hall-ne.png` | the hall cut level under its ceiling |
| `renders/maps/ridge/finished/xray-hall-se.png` | the dressed hall, the stair tower and the stair house without the ground |
| `renders/maps/ridge/finished/stair-house-ne.png`, `stair-house-sw.png` | the gatehouse from two corners |
| `renders/maps/ridge/finished/cutaway-hall-wall.png` | along the hall's west arm, a block in from its wall |

## What the package lacked

**A stair cannot come out onto open ground at its top.** `volume/held.py`'s `HeldSpace.aprons` reads a gate's floor
with `floor_at`, which for a stair is its bottom. A gate at the stair's top would lay its apron 20 below the shelf.
The board brings the stair up into a held box, the stair house, through its floor instead.

**A gate in a designed wall has to cut the wall with its apron, by depth.** The space knows nothing of the wall's
face, so a 4-deep apron left the face's first row as a pillar 6 high in front of the gate. A 5-deep one left a lump
of 2. The board gives the apron a depth of 6, the wall's run and lip, by hand.

**A wall's foot is one height.** A road climbing along a wall's foot, the ramp the board first wanted up onto the
shelf, needs a wall whose low side rises along it. The board climbs the east slope instead and stands the green on
a stepped bank.

**The finish details no box.** `scenery.finish` paints the stair house as ground, and `keep_off` keeps trunks off
flat areas but not off a box. The knoll's lone pine chose the house's roof as the most prominent open knoll. The
script builds the box with `finish_hybrid.boxes` (now `volume.dress.building`, which keeps the stair's head open),
and wraps `keep_off` to keep trunks 3 off every box.

**A theme cannot borrow another's snow, and the smoothing reads crowns as ground.** `finish.snow` takes the line as a
share of heights, and `terrain.smooth_snow` smooths over the tops of every column, leaves included. Beside a trunk it
stood snow in pillars up to the canopy. The script calls `smooth_snow` itself, off 2 round every tree and at most a
block deep, with its line at y 67.

**A theme's snow `on` is block ids after loading, and a name matches nothing.** Round 5's first finish laid 0
columns of snow because the script gave `on` as names. Nothing says so; the count is the only sign.

**No reading says which way a walk went.** GO1 and GO3 give moves and no route. The script's `routes` shuts the
stair and each cave in turn and walks again, which is how the stair was found to be the short way.

**A wall or cliff line cannot run past the board's edge to keep its full height there.** Its clicks outside the
land are counted by the box gate's `mesh_outside` line. The front wall's line starts at x -61 and tapers in its first
ten blocks, and 4 clicks of the south-west cliff still lie past the land.

## What needs the author's eye

**Whether the crag is reachable enough for an attacker.** It takes 193 moves from the crossing by two caves, against
69 from the defenders' spawn. A bridge from the shelf is the other way up. A stair or ramp from the shelf would make
the approach from above an attacker's.

**The crag wall's north-east end stands as a thin fin of rock over the village.** The wall tapers to 0.3 of its rise
and the ground either side of its end is lower, so the end reads as a needle in `finished/village.png`.

**The hall's west arm is a dead end.** It is dressed now, but it is 26 by 24 and 13 high and its arm leads nowhere
under the shelf. A second way out of the arm, to the cave under, would make it a junction rather than a corridor to
the stair.

**The stair is Fire and Ice's 2-wide spiral, so the way from below is a single file.** It is the route that makes GO3
hold, and its width sets how many can come up at once.

**The valley is open grass with the road across it.** It is the contested middle and 40 deep between the walls.
Whether it wants a feature, a pond or a ridge of boulders, is a composition question.

**The look is grey stone walls over green, and the textured render decides it.** The theme's ground family is the
temperate one, not warm; the snow cap is small at 184 columns a half.
