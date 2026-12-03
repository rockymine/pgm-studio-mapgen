# A snowy destroy-the-monument map with a lake across the middle

**The map is one half turned 180 degrees, 94 blocks across and 118 deep, so the whole board is 94 by 236.** Each team
defends one monument on open flat ground forward of its spawn. A lake of 3,060 columns lies across the middle, cut by
a causeway 12 blocks wide that carries the main path from one team's shore to the other's. West of the path a stepped
cliff lifts a plateau and a second one a high shelf; east of it the ground falls to a low shore with a fishing hamlet.

```
cd freeform/lib/studies/dtm-plot/scripts
PGM_STUDIO_ROOT=/home/user/rockymine/pgm-studio python map_snow.py       # the last round (8), with its finish
PGM_STUDIO_ROOT=/home/user/rockymine/pgm-studio python map_snow.py 3 --bare   # an earlier round, no finish
```

**The board is data and the steps are the package's.** `scripts/map_snow.py` writes `boards/map-snow-r<n>.json` for
each round and `boards/map-snow.json` for the last, builds it with `pgmvox.ground.stepwise`, and reads it. The finish
plan is `boards/finish/map-snow.json` and the finish is `pgmvox.scenery.finish`'s pieces called in its order. No
world was written, `textured.py` was not run, and nothing went to the studio.

**The pictures are in `renders/maps/snow/`.** The step maps are `1-map.png` to `9-map.png`. The whole board in stage
colours is `stage-se.png` and `stage-sw.png`, the drawn half `half-se.png`, and two close views `near-monument.png`
and `near-causeway.png`. The finish is under `finish/`: `iso-se.png`, `iso-sw.png` and `iso-se-bare.png`, then
`hamlet`, `hamlet-sw`, `monument-nw`, `monument-sw`, `cliffs`, `causeway`, `forest` and `biomes`. The earlier rounds are
in `snow-r1` to `snow-r7`.

## Places and routes

**The paths and the points of interest were laid before any loft.** Step 2's map is the plan: the causeway as the
middle section, the road, the four flat discs, the two stepped cliffs with their tops, and the pit's rings.

| place | where (this half) | what it is |
|---|---|---|
| causeway | x -6..6, z 0..8, y 12 | the middle section; 16 columns of land across the seam rows, the lake either side |
| lake | x -45..44, z -30..29 (whole board) | two basins of radius 20 at (-26, -0.5) and (25, -0.5), a lobe of radius 8 each, water at 11 |
| hamlet green | (24, 30), y 13 | a flat disc of radius 7 on the east shore; five houses round it |
| pit | (31, 51), floor 9 | the stepped pit: risers of 4, 3 and 2 with ledges, halved on its west side so it is walked into |
| monument | (14, 64), ground 19 | a flat disc of radius 7; the monument floats 3 over it |
| stepped cliff | x -16 to -24, z 36..60 | risers of 4, 3 and 2 from 16 to the plateau at 25, bowed and turned 8 degrees |
| upper cliff | x -17 to -25, z 72..88 | risers of 4, 3 and 2 from 22 to the shelf at 31 |
| spawn | (-4, 106), y 28 | a flat disc of radius 6 at the back |

**The ground has four levels.** The lake lies at 11 and the causeway and the east shore at 12 to 13. The walked
level climbs from there to 19 at the monument and 28 at the spawn. The plateau stands at 25 and the shelf at 31 west
of the path, and the mountains reach 40 to 58 on the edges and the back.

**The mountains are crest lines with the studio's landforms fed to the mesh.** Six crests carry a ridge each, two by
the lake's ends, one behind the plateau, one over the forest and two at the back corners. Two hills are added as
points too: a flat-topped shoulder north-east of the monument and a knoll on the back west slope.

**The main path crosses the lake on land, at the causeway, and that is the decision the lake was built round.** A lake
the whole width of the middle with no land across it would make the water the only way between the teams, which the
law forbids. A narrows of 12 blocks is the board's one join on the ground, the funnel at mid. The flanks round the lake's
ends are the mountains' shoulders, a slower way over high ground.

**The lake is open water, not ice.** The snowy theme freezes a lake whole, and an iced lake of 3,060 columns would
be a flat floor joining the teams across the whole middle. The script sets the theme's frozen surface aside and lays
ice only along the shore, 242 columns a half, so the lake still reads as a cold one.

**The monument has four approaches that differ.** From the west the road arrives across open ground, the attacker's
sight of it. From the south-east the pit is the entrance from below. From the east the forest gives cover to the
monument's 12-block keep. From the north-east the shoulder hill is the height an attacker climbs to bridge in from above.

**There are no caves, because no route asks for one.** The pit already gives the approach from below beside the
monument, and the flanks give the high way round. A tunnel would duplicate one of those approaches without adding a
fifth.

## Its size, against the studio's bands

**The depth is set by GO1 and GO4 together.** The spawn is 102 moves from the crossing and the monument 53 from its
spawn, so GO1 reads 170 over 53. Round 1's GO1 of 3.54 rose to 3.70 in round 2 as the monument moved toward the
spawn, and the board came back to 3.21 by round 4. The width of 94 is design 16's.

## The rounds

| round | what changed | steps 2+ / 4+ (stray) | water | GO4 / GO1 / GO3 | what the pictures showed |
|---|---|---|---|---|---|
| 1 | the first layout: lake of radius 14, one cliff, the pit, six crests | 459 / 47 (2) | 1,344 | 48 / 3.54 / 128 | a long valley with white knobs on the edges; the lake 6% of the board |
| 2 | lake radius 18; edges and crests up 6-10; an upper cliff and shelf | 1,044 / 88 (8) | 2,054 | 46 / 3.70 / 128 | houses in the water; a forest of 307 columns with 4 trees; cliffs as ruled boxes |
| 3 | lake radius 20; green and pit moved; cliffs bowed and turned, their tops rounded | 1,069 / 79 (25) | 2,394 | 49 / 3.47 / 128 | 25 stray 4+ where the lake met the shore mountain; hamlet paths 0 of 5; forest 638 columns, 10 trees |
| 4 | the lake-shore mountains end at the edge; the east range lower and further back | 817 / 66 (12) | 2,526 | 53 / 3.21 / 128 | hamlet paths 4 of 5; forest 837 columns, 13 trees |
| 5 | the east range lower again; the forest's box widened; the trees' roles set by the board | 825 / 66 (12) | 2,526 | 53 / 3.21 / 128 | forest 1,591 columns, 30 trees; paths 5 of 5 |
| 6 | water at 11, causeway at 12; a lobe on each lake | 955 / 67 (13) | 3,062 | 53 / 3.21 / 129 | the lake no longer two round ponds; the boathouse floor a block under the water |
| 7 | the green raised to 13 | 959 / 67 (13) | 3,038 | 53 / 3.21 / 128 | every house 2-3 over the water |
| 8 | the lake-shore mountains and their edges down 6 | 844 / 56 (2) | 3,060 | 53 / 3.21 / 128 | the shore climbs out of the water |

**Round 3's hamlet paths failed because the plan's start lay inside a house's margin.** The network keeps a block off
every footprint, so a start beside the net shed reached nothing. It moved to the green's middle.

**Round 5's thin forest was the theme's tree pair, not the ground.** 1,302 of the forest's 1,591 columns allowed a
trunk, yet 18 trees stood. The snowy theme stands the large pine as the canopy, and DR-CLAIM keeps any trunk a crown
of 7 to 11 off it, so a handful of pines claimed the whole wood.

## The readings, last round

| check | reading |
|---|---|
| steps of 2+ / 4+ | 844 / 56 |
| the 4+ steps by where they stand | the stepped cliffs 32, the pit 18, elsewhere 2: (-7, 2), the causeway's bank into the lake, and (-1, 113) behind the spawn |
| slim strips | 9 |
| the seam | 8 places differ from their turned copy by 1, 1 by 2; the road goes on across at all 6 columns |
| the road | turn per 10 blocks median 25.9 (p75 29.1), changes side 3.6 per 100; Alpine Mining II 24.4, 2.5 |
| landforms | 206 mesh points added, up to 7 over the mesh |
| water | 3,060 columns in two bodies of 1,530, x -45..44, z -30..29; the main path's line at least 6.3 from it |
| water as a route | spawn to the enemy spawn 212 swimming allowed, 212 with every wet column cut out: the water joins nobody |
| the monument | 3 of air under it, floats; 0 blocks within 4 of it from 3 under its bottom up |
| GO4 / GO1 / GO3 | 53 (40-90) / 3.21, 170 over 53 (3-4) / 128 (85-150): all hold, both teams |

**The 2+ steps are the mountains'.** They rose to 1,069 when round 2 raised the crests and fell to 844 once the
lake-shore mountains and the east range came down.

**The finish, one half.** The trees number 43: 28 in a forest of 1,589 columns (one per 57), 11 in copses, 3 on the
shore and one on the knoll. Ground cover takes 14% of the eligible grass, and the hamlet's paths reach all five doors (89 columns).

**The snow, the biomes and the sky, one half.** Snow covers 4,009 columns above y 14 and 1,724 layers lie on
crowns. The biomes are Cold taiga 4,708, Frozen river 2,080, Ice plains 1,985 and Ice mountains
2,319, and five cumulus clouds hang over the long edges.

## What the package lacked

**A lake across the seam needs each basin listed with its turned copy.** The mesh keeps only the drawn half's points
and turns them, so a basin off the centre is half a bowl unless its image is a basin too. Two basins also take
different stretch and turn from `mesh.basin_points` (by their index), so a lake and its image are not the same shape.
The script lists all four basins; a basin key that turned itself would be one entry.

**A basin whose hollow is merged with a larger one's says nothing.** The lobes' own hollows run past 2.2 of their
radii and are refused. The main basin fills them, so the water is right, but no line says which basin gave the water.

**The snowy theme freezes the whole lake, and a plan cannot open it.** `water_surface` belongs to the theme. The
script copies the theme with `water_surface` set to None and lays shore ice itself after `dress`, which meant calling
`finish`'s pieces one by one instead of `finish()`. A plan key for open water with an ice rim would replace that.

**The snowy theme's tree pair cannot make a dense forest.** A large pine (crowns to 11) as the canopy leaves room for
one tree per 88 columns. The script overrides the roles in its copy of the theme: tall spruce as the canopy, tiny
spruce in the gaps, the large pine in copses and on the knoll. A plan-level `trees` key, or a second snowy theme,
is the package's way to say it.

**No check reads a house against the water.** The hamlet sites a house at the median ground under it, so a house on a
lake's bowl can sit under the lake's level. The script prints each floor over the water; the hamlet's report should.

**Trees stand on no flat area, so a plateau laid as a flat cannot carry a wood.** `finish.keep_off` keeps every
trunk 3 off a flat area, so round 4 moved the two copses planned on the plateau to the slopes round it.

## What needs the author's eye

**Whether the lake is large enough.** It is 3,060 columns, 14% of the board, the whole width of the middle less the
causeway, and 60 blocks deep across the seam. The finished pictures show it as two lakes either side of a green
causeway more than as one water.

**Whether the causeway is the right join.** At 12 blocks it is the single ground join and the mid funnel. A narrower
one is a harder choke; a second join over a flank would split it.

**The hamlet is tight.** Five houses stand within 20 blocks on a green of radius 7, and a shore tree stands between
two of them.

**The cliffs read as stepped rock under snow in the iso view.** Whether a 4-3-2 cliff reads as one under smooth snow
is a question for the textured render on the author's machine.

**The flanks round the lake are mountain shoulders at 22 to 30.** They are the slow high way between the teams and
they carry no path; whether they want one is undecided.
