# A dry square destroy-the-monument board, two monuments a team

**The map is one half turned 180 degrees, 144 blocks across and 72 deep, so the whole board is a square of 144
with 18 blocks of void across its middle and a build zone over the whole width.** Each team's spawn stands in its
back east corner, so the two spawns sit on the square's diagonal. Each team defends two monuments that are
different objectives: one on a mesa top at the back, one in a dry wash forward by the gap. The ground is red
badlands with stepped clay cliffs, finished in the dry theme with acacias, olives, dead bush and a waystation.

```
cd freeform/lib/studies/dtm-plot/scripts
PGM_STUDIO_ROOT=/home/user/rockymine/pgm-studio python map_dry.py      # the last round, finished; `... 1` for round 1
PGM_STUDIO_ROOT=/home/user/rockymine/pgm-studio python map_dry.py 3 --no-finish
```

**The board is data and the steps are the package's.** `scripts/map_dry.py` writes `boards/map-dry-r<n>.json` for
each round, `boards/map-dry.json` and `boards/finish/map-dry.json` for the last, builds the board with
`pgmvox.ground.stepwise`, reads it, and finishes it with `pgmvox.scenery.finish` in `themes/dry.json`. The last
round's pictures, `checks.txt` and `paint.txt` are in `renders/maps/dry/`, the earlier rounds' in `dry-r1` to
`dry-r5`. No world was written and `textured.py` was not run.

## Why this shape

**The half turn was chosen because on a square it puts the spawns on the diagonal, the longest line the board
has.** GO1 wants the enemy spawn 3 to 4 times as far from a monument as its own spawn, and GO4 wants its own spawn
40 to 90 away. Spawn to enemy spawn must therefore walk at least about 160. Corner to corner of a 144 square, over
the bridge, the walk reads 172. A mirror puts both spawns at one x, and the same distance would need a board about
175 deep.

**The size answers the one-objective rule.** A board a hundred blocks or less across takes one monument a team;
this one is 144 each way, and its two monuments are not close together. They stand 44 walked moves apart down
and 58 up, in GO2's band of 35 to 65, at different heights (26 and 13), in different ground, reached by different
ways. Neither shares an approach with the other but the main path.

**The diagonal gives each team's wash monument a quiet corner across the gap.** Across the void from our wash
stands the enemy's own far corner, empty ground a long way from their spawn. The enemy reaches it by walking the
length of their front, so GO3 still reads 101 and 112.

## Places and routes

**The roads and the places were laid before any loft.** Step 2's map (`2-map.png`) is the plan: the road tree,
the four discs, the canyon's and the wash's beds, the stepped cliffs, the two stepped buttes and the pit.

| place | where (this half) | what it is |
|---|---|---|
| spawn | (57, 62), y 26 | a disc of radius 6 on the spawn plateau, the back east corner |
| mesa monument | (12, 60), ground 26 | a disc of radius 6.5 on the mesa's top, the monument floating 3 over it |
| wash monument | (45, 20), ground 13 | a disc of radius 6.5 at the head of the dry wash, a block over the gap's edge |
| the mesa | x -3..34, z 43..71, top 26 | its south and west faces a stepped cliff from 17: risers of 4, 3 and 2 with ledges of 1.6 |
| the canyon | x -14..-4, z 9..62 | a bed rising 12 to 18, between the mesa's cliff and the west table's cliff of 5, 4 and 3 to 27 |
| the old working | mouth (-5, 52) foot 17, shaft (1, 65) | a cave from the canyon's east foot under the mesa's rim to a shaft 12 from the mesa monument |
| the west table | (-50, 54), top 33 | a butte landform fed to the mesh, 28 x 18 across, the acacia wood on its slopes |
| the outpost | (28, 23), y 14 | the waystation's yard where the road from the crossing meets the wash: four houses |
| the wash | (50, 9) to (46, 13) | a bed 10 wide from the gap's edge up to the wash monument's disc |
| east butte | (64, 21), top 23 | stepped rings of 4, 3 and 2, 19 from the wash monument |
| the pit | (61, 33), floor 8 | a stepped dry pit, rings of 4, 3 and 2 out to radius 8 |
| plateau rim | z 46..52, x 56..71 | the spawn plateau's south edge, a stepped cliff of 4, 4 and 2 from 16 |
| lookout butte | (-46, 24), top 22 | stepped rings of 4, 3 and 2 in the front west, the staging ground facing the enemy's wash |
| hoodoo | (-27, 17), top 24 | a spire landform by the canyon's mouth |

**Three roads make the road tree.** The main path runs from the land's edge at the gap's centre through the
outpost and switches up to the spawn plateau. One branch leaves it at (25, 31) and runs east down the outpost's
street to the wash monument. The other leaves at (32, 35) and climbs behind the mesa's cliff onto its top.
Two painted paths go into the canyon and from the street down to the pit.

**The mesa monument is reached four ways that differ.** Through: the ramp road, the attackers' front door and the
defenders' way down. Above: the west table's cliff top at 27 faces the mesa across the canyon, a bridge of about 25
blocks. Below: the old working, 25 blocks of passage from the canyon to a shaft 12 from the monument; the walk
from its mouth to the monument reads 39. A climb: the south cliff from the open plain in front, 9 blocks of risers
an attacker builds up.

**The wash monument is reached four ways that differ.** Along the wash: up the bed from the gap's edge, the way an
attacker comes in from a bridge. Through: the outpost's street and yard from the west, house by house. Above: the
east butte stands 10 over the wash, 19 away, a ledge to bridge in from. Below: the pit to the north east, its floor
at 8, an entrance to tunnel up under the monument from.

**The defenders' walks are short and the attackers' long.** From the crossing at the gap's centre, the walk reads
47 to the wash monument and 65 to the mesa monument. The defenders come 47 down from their spawn to the wash and 45
across the plateau and the ramp to the mesa.

## The rounds

| round | what changed | what it read |
|---|---|---|
| 1 | the first layout | every band held: GO4 45 / 49, GO1 3.22 / 3.12, GO2 47 / 62, GO3 105 / 121; the facing edges across the gap differed by up to 4 (23 places by 2+); 11 stray 4+ steps by the ramp and the spawn's disc |
| 2 | the west edge down to 12, the wash's mouth to 12, a low rise on the front plain; the old working added | the cave read clean (rock over its roof least 4, no hole to the sky); bands as round 1; the facing edges worse, worst 5 |
| 3 | knolls at 12 and 13 along the land's first rows; the east butte off the gap's edge; the pit made smaller and set by the wash; the ramp leaves the main path higher | facing edges worst 2 (4 by 2+); stray 4+ steps 4; but GO4 of the wash monument 39, FAILS |
| 4 | the spawn 2 back; the ramp a band of its own, 3 out and level | every band holds, stray 4+ steps 0, facing edges worst 1; but three readings at the ends of their bands: GO4 40, GO1 4.00, GO2 65 |
| 5 | a stepped rim on the spawn plateau's south edge; the mesa monument 2 east | GO4 41, GO1 3.85, GO2 63; the rim's foot at 18 stood over the ground at 16 along its length, its 4+ steps 17 more than its design |
| 6 | the wash monument 4 west and 3 south with the wash, the street and the outpost; the ramp from the outpost's top; the rim's foot at 16 and 5 east of the road | every band inside: GO4 45 / 47, GO1 3.29 / 3.26, GO2 44 / 58, GO3 101 / 112; stray 4+ steps 0 |

**Round 1 already held every band, because the size was worked out from the bands before the first build.** The
rounds after it fixed what the seam, the step counts and the pictures showed, and then brought three readings in
from the ends of their bands.

**Round 5's rim did not lengthen the walk down from the spawn, and could not.** The walk drops off any edge, so a
cliff only lengthens the climb. The wash monument had to move away from the spawn instead.

**Round 3's seam fix is the gap board's mesh, not the land.** The gap's side carries no edge points, so the mesh
there leaned on the turned half's buttes across the void and lifted the edge to 17 and 18 in places. Knolls at 12
along the first rows hold it.

## The readings, last round

| check | reading |
|---|---|
| steps of 2+ / 4+ | 847 / 194 |
| the 4+ steps by where they stand | designed faces 179 (the stepped cliffs, the buttes' and the pit's rings, the discs' rims), landform cliffs 7, elsewhere 0 |
| slim strips | 11 |
| the seam | the facing edges across the 18-block gap: 8 places differ from their turned copy by 1, none by 2 |
| the old working | 25 long, headroom least 4, width 3.6-4.3, rock over the roof least 4, holes to the sky 0, steepest 1 in 2.2 |
| mesa monument | 3 of air under it, floats; 0 blocks within 4 of it; no trunk, crown or house within 11 of its centre |
| wash monument | 3 of air under it, floats; 0 blocks within 4 of it; two columns at 10 and 11 from its centre hold a house's edge and a crown |
| GO4 / GO1 / GO2 / GO3, mesa | 45 (40-90) / 3.29, 148 over 45 (3-4) / 44 (35-65) / 101 (85-150): all hold |
| GO4 / GO1 / GO2 / GO3, wash | 47 / 3.26, 153 over 47 / 58 / 112: all hold |
| spawn to the enemy spawn | 172 over the bridged build zone; unbridged it is unreached, as it should be |

**The 2+ steps are the designed faces' and the badlands'.** They rose from 820 to 847 with the plateau's rim, and
most stand on the stepped cliffs' ledges, which are 1.6 wide by design.

**The GO readings walk the build zone bridged.** The zone covers x -72..71 over the gap, at the land's edge heights
of 11 to 13.

## How the cliffs were got

**Every cliff a player meets is laid as flat areas, and the landform buttes soften as the brief warned.** The
west table, a butte landform of radius 14 by 9 with a cliff of 2, reads a steepest step of 4 and only 30 columns of
3 or more. Its small sister of radius 4.5 reads 3. Fed as points every 2 blocks, a cliff becomes triangles across
the spacing, so it comes out as a slope of 2 to 4 a block.

**So the faces are stepped cliffs written as flat areas, as the hybrid's cliff was.** `stepped()` lays a foot
strip, then a riser 0.35 deep and a ledge 1.6 wide for each rise, along any foot line, the rows' ends lowered so the
cliff rounds off into the slope. `butte_rings()` is the stepped pit turned outside in. The landforms stay for what
points do well: the table's broad top, the rolling front, the hoodoo.

## The finish

**The finish is the dry theme as it stands, on a plan written for this board.** Red sand, orange clay and red
sandstone with savanna grass inset under 24 degrees, coarse dirt and hardened clay to 40, banded clay above;
terracotta beds in every cut face. `paint.txt` holds the counts: 21 trees a half (5 acacias, 16 olives), 10 in a
thin wood on the west table's slopes, 10.7% of the eligible ground under dead bush and grass, Savanna and Mesa
biomes, four clouds.

**The waystation has a reason to be where it is.** It stands on the yard where the road from the crossing meets the
wash: a cistern house and a trader's on the gap side of the yard, a stable on its west, and a watch house above the
street looking down the wash. Its paths join all four doors to the yard.

## What the package lacked

**`objectives.emit` emits the place `monument` only.** `flats.markers` stands every `monument …` place, but the
second becomes no objective. The script adds it as a `Destroyable` and lets `Objectives.add` fan it to the turned
half.

**A gap board has no enemy half and no bridged walk, as the hybrid found.** The script reuses the hybrid's
`whole_world` (`core.orient.turn_world`) and `bridged_rules` (`read.walk.MoveRules(build=...)`).

**The mesh fails on a board with no crests.** `mesh.edge_points` (`ground/stepwise/mesh.py:81`) indexes the crest
points as a 2-D array, and `crest_points([])` is 1-D. The script gives a stub crest past the back west corner at
the edge's height.

**A branch road's first pass is staged as the path.** `board.stage_of` reads `"road" in n or "path" in n and
"first pass" not in n`, and the lofts along a branch are named `the first pass, road 2, east 1`. The finish then
paves a branch's side lofts as road. The script gives those blocks back to the first pass's stage before the
finish and the pictures (2,775 blocks on the last round).

**The finish keeps trees off `monument` only and has no monuments to draw.** `finish.keep_off` reads one place,
the plan's `marker` stands one column, and the finish takes shot 8b, before the markers. The script wraps
`finish.keep_off` and `finish.dress` at run time, without editing either, to keep trunks off both monuments and
stand both in the pictures.

**A gap's side has no edge points in the mesh.** The land's first rows lean on the turned half's points across the
void; the script holds them with knolls. An `edges.front` along the gap would be one entry.

**A stepped cliff along a line, a stepped butte and a ribbon bed are written by the script.** `stepped()`,
`butte_rings()`, `pit_rings()` and `ribbon()` each turn a line or a centre into flat areas. A `cliff` kind and a
`rings` kind among the flats would make each one entry.

## What needs the author's eye

**The houses are timber-framed, not adobe.** The dry theme's `house` is white plaster between dark oak posts under
a dark oak gable. In the pictures they read as dark-roofed cottages; a flat-roofed sandstone and terracotta style
would read as a desert outpost, and `built.build.house` has no flat roof to give it.

**The board is large.** 144 by 144 with 18 of void is what the bands ask for two monuments on the diagonal. Whether
the front west, the staging ground facing the enemy's wash, wants more in it than the lookout butte and the hoodoo
is a composition decision.

**The west table's wood is thin.** The theme's density of 0.7 and DR-CLAIM put 10 trees on 903 columns. That reads
as savanna, which suits dry ground, but the table's slopes may want a copse or two more.

**The copse at the foot of the mesa's south cliff hides the cliff's lower risers.** It is cover for the climb, a
tree an attacker can climb for height, and it is also the one place a stepped face is lost in the pictures.

**The pit's rim is 12 from the wash monument.** It is meant as the entrance from below; whether that is near enough
to tunnel from is a play question the walk cannot answer.
