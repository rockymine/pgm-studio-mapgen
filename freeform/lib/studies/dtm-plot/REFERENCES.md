# DTM plot — what the reference maps measure

Done on 2026-12-02 for the landscape DTM board, against the author's answers at the end of `round2-feedback.md`.
Three maps were read: Alpine Mining II (the intentional one), Alpine Mining (the early counter-example) and the
author's hand-built Fire and Ice half. Sandreach was not read; there was no time left for it.

**Every number here comes off the worlds themselves, not off pictures.** `scripts/references.py` reads each world
with `tools/anvil.py` (Fire and Ice from `film/history/renders/hand-built/blocks-full.json`), reduces it to one
grid of columns and measures that grid. The full readings are `renders/references/<map>-numbers.txt`; the
pictures are `<map>-top.png` and `<map>-sections.png` beside them.

## How it was measured

| Term | Meaning here |
|---|---|
| terrain height | the highest natural block in a column (stone, dirt, grass, gravel, sand, clay, cobble, brick paths); trees, plants and buildings are left out, a deck over water counts |
| slope | the height change over 8 blocks on terrain smoothed by one block, as a ratio: 1/8 is the author's "5 over 40" |
| flat / gentle / hillside / cliff | slope ≤ 1/8 / 1/8–1/4 / 1/4–1 / over 1 (steeper than 45°) |
| fightable | flat or gentle, slope ≤ 1/4 |
| fight patch | a connected stretch of fightable ground of at least 64 columns, an 8 × 8 fight |
| path | Alpine Mining II: granite, polished granite and brick tops; Alpine Mining: gravel tops; gaps of one block closed, scraps under 15 columns dropped |
| walked route | the cheapest walk from the spawn region, stepping up 1 and down at most 4, swimming at double cost; "along paths" makes every off-path block cost double, which is how a player who follows the road walks |
| rise per 40 | the height difference between two points 40 blocks apart on a walked route, sampled every 5 blocks |
| heading change per 10 | how far a walked route turns between two points 10 blocks apart, after smoothing over 7 blocks |
| cliff | a step of 4 or more between neighbouring columns, in groups of at least 6 top columns |
| cave | a column with walkable air at least 2 high and at least 3 below the terrain, outside buildings |

**Both Alpine maps are one half turned 180°, so every count of features is two of each.** The text gives
the per-half number where that is what a designer builds; the tables give the whole map.

**The slope classes are a strict measure, and the comparison between maps matters more than the percentages.**
Minecraft terrain in one-block steps reads as hillside wherever it steps more often than every 4 blocks, so
no map here reaches a majority of flat ground. A number is worth reading against the same number on the other map.

## The three maps at a glance

| | Alpine Mining II | Alpine Mining | Fire and Ice (whole) |
|---|---|---|---|
| playable box | 93 × 478 | 93 × 513 | 150 × 286 |
| aspect | 5.1 | 5.5 | 1.9 |
| water, % of playable columns | 19 | 24 | 0 (lava and water not in the export) |
| terrain height, p10 / median / p90 / max | 11 / 27 / 39 / 63 | 12 / 27 / 36 / 48 | — |
| middle | z −18, a lake 98 long | z 72, a lake 215 long with two islands | the missing middle, 22–26 wide |
| spawn → own monuments, walked | 22–23 and 60–67 | 74–87 and 117–118 | — |
| spawn → enemy monuments, straight | 274–313 | 390–419 | — |
| spawn → enemy monuments, walked shortest / along paths | 284–330 / 315–357 | 397–439 / 429–477 | — |

![Alpine Mining II from above](renders/references/amii-top.png)

![Alpine Mining from above](renders/references/am-top.png)

## Fightable ground: where the flat is

| % of land columns, flat / gentle / hillside / cliff | Alpine Mining II | Alpine Mining |
|---|---|---|
| whole land | 12 / 20 / 57 / 12 | 7 / 16 / 59 / 18 |
| the middle (within 40 of the centre line) | 48 / 46 / 6 / 0 | 17 / 29 / 55 / 0 |
| path columns | 18 / 32 / 48 / 2 | 9 / 26 / 62 / 4 |
| more than 8 from any path | 9 / 13 / 60 / 18 | 6 / 13 / 55 / 26 |
| within 12 of the hill / A monument | 8 / 24 / 50 / 18 | 6 / 23 / 55 / 17 |
| within 12 of the river / B monument | 12 / 25 / 63 / 0 | 10 / 22 / 67 / 1 |
| within 20 of a spawn | 5 / 10 / 64 / 21 | 21 / 34 / 45 / 0 |
| fight patches (≥ 64 columns, ≤ 1/4), share of land | 29% in 28 patches, largest 1,410 | 20% in 30 patches, largest 1,028 |
| flat patches (≥ 64 columns, ≤ 1/8), share of land | 4.4%, largest 273 | 3.0%, largest 151 |

**Alpine Mining II has a third more fightable ground than Alpine Mining, and it puts it in the middle and on the
paths.** Fightable ground is 31% of its land against 23%; in the middle it is 94% against 45%. On path columns
it is 50% against 35%, and the gap between the maps closes off the paths (22% against 19%).

**The flat on Alpine Mining II is where play goes, and the rough is where it does not.** More than 8 blocks from
any path its land is 78% hillside and cliff, as rough as Alpine Mining's. The difference is entirely in the
ground that routes cross.

**Neither map's monument stands in a field of flat.** Within 12 blocks of a monument both have about a third
fightable ground. What Alpine Mining II adds is a path within 10 blocks of all four monuments; Alpine Mining has
a path within 10 of none of them.

**Alpine Mining II's spawns are dug into the hills, and Alpine Mining's sit on open plateaus.** Within 20 of an
Alpine Mining II spawn 21% of the ground is cliff and 5% flat, a spawn in a rock face. Alpine Mining's spawns
have 55% fightable ground around them and no cliff at all, the flattest ground on the map, spent where nobody
fights.

## The awkward hillside middle, in numbers

| | Alpine Mining II | Alpine Mining |
|---|---|---|
| hillside (slope > 1/4), share of land | 69% | 77% |
| of it falling across the map toward the nearer side | 10% | 50% |
| of it falling along the map | 55% | 41% |
| median height across the map, edge → centre → edge | 31 → 24 → 31 | 14 → 32 → 16 |

**Alpine Mining is a crown: its ground is highest down the centre line and falls 16–18 blocks to both sides.**
Half of all its hillside falls sideways toward the nearer edge. That is the author's "hills drop away to the
map's sides": whoever walks the length of the map walks along a ridge with a slope on either hand.

**Alpine Mining II is a trough: its centre is 6–7 lower than its edges.** Only a tenth of its hillside falls
toward the sides; most of it falls along the map, toward the lake. The river and the paths run in the low
middle, and the hills rise off the walked line to both sides, which is where the eye expects mountains.

![Alpine Mining sections](renders/references/am-sections.png)

**On Alpine Mining the attack is a 170-block ridge walk and then a 25-block drop to the lake.** The route
along paths holds y 30–38 from the spawn for 170 blocks, then falls to the water at y 10 inside 30 blocks
(rise per 40 up to 25). That fall is the one slope that is used: the water reaches furthest there, and an
attacker comes back up it from a boat or a swim.

![Alpine Mining II sections](renders/references/amii-sections.png)

**On Alpine Mining II the attack descends in stages.** From the spawn at y 30 the route falls 8, climbs 9 over
a spur, drops 20 to a shelf at y 10–11 and reaches the lake at y 8 after about 130 blocks. It climbs the far
side the same way; no 40-block stretch rises more than 21, and the median stretch rises 5.

## Paths

| | Alpine Mining II | Alpine Mining |
|---|---|---|
| path area, share of land | 18.6% | 5.8% |
| centre-line length | about 1,370 | about 890 |
| width, median (p25 – p75, p90) | 3.5 (1.8 – 5.0, 5.3) | 1.0 (1.0 – 1.8, 3.0) |
| junctions / ends with spurs under 6 pruned | 30 / 23 | 34 / 18 |
| what a path end leads to | 22 to a building, 1 to a monument | 15 to a building, 3 to a spawn |
| share of the shortest attack walked on path | 12–20% | 0–8% |
| share of the along-paths attack walked on path | 57–67% | 32–43% |
| along-paths attack, heading change per 10 blocks, median / p75 / p90 | 21–23° / 34–37° / 44–45° | 14–17° / 29–34° / 40–50° |
| the shortest attack over the same ground, median turn per 10 | 5–9° | 0–2° |
| rise per 40 along paths, median / p75 / max | 3.6–5.0 / 8.8–9.0 / 21 | 2.9–3.0 / 6.1–7.6 / 25 |
| grade over 8 blocks along paths: ≤ 1/8 / ≤ 1/4 / > 1/2, share of length | 48–55% / 75–77% / 10% | 44–46% / 73–75% / 14% |
| total climb along paths to the enemy monument | 73–84 over 315–357 | 116–137 over 429–477 |

**A designed path is 3–5 wide.** Alpine Mining II's centre line has a median width of 3.5 and a quarter of it
is 5 or more. Alpine Mining's gravel path is one block wide over half its length, a line painted on a
slope rather than ground to walk on.

**A designed path rises about 5 per 40, and that is the author's "flat".** The median 40-block stretch of
Alpine Mining II's road rises 4.8–5.0. Half its length grades 1/8 or less over 8 blocks, three quarters 1/4
or less, and a tenth steeper than 1/2, where it climbs between shelves.

**A designed path flows: it turns about 20° every 10 blocks.** The median turn on Alpine Mining II's road is
21–23° per 10 blocks, with a quarter of turns 35° or more. The straight line a player could walk over the same
ground turns only 5–9°, so the road is 8–10% longer than the shortest walk (357 against 330).

**Every path end on both maps leads somewhere.** After short spurs are pruned, 22 of Alpine Mining II's 23 path
ends stop at a building and one at a monument. The map's broadcast tells players to follow the brick path to the
enchanting room at the back of their side.

**On Alpine Mining II the road is the way to the monument; on Alpine Mining it is not.** A player following
Alpine Mining II's paths walks 57–67% of the attack on them. On Alpine Mining the road covers a third, the
shortest walk uses almost none of it (0–8%), and no monument has a path within 10 blocks.

## Peaks, hills and cliffs

| | Alpine Mining II, per half | Alpine Mining, per half |
|---|---|---|
| peaks with prominence ≥ 5 / ≥ 10 / ≥ 20 | 5 / 3 / 1 | 3 / 1 / 1 |
| the highest peak | y 63, prominence 57; its upper half 50 × 105 | y 40, prominence 33; its upper half 93 × 175 |
| the next peaks (y, prominence, upper-half footprint) | 54, 19, 11 × 19; 45, 16, 31 × 64; 32, 8, 30 × 20; 29, 7, 9 × 8 | 18, 7, 8 × 9; 16, 5, 19 × 13 |
| cliff groups | 36 | 13 |
| cliff drop, median over groups / largest | 8 / 34 | 9 / 46 |
| cliff group length, median | 14 columns | 15 columns |

**Alpine Mining is one stretched hill per half; Alpine Mining II is a mountain and four lesser peaks.** The upper
half of Alpine Mining's main hill covers the map's full 93-block width and 175 blocks of its length, about
two-thirds of the half's land. Alpine Mining II's back mountain rises 57 above its surroundings and its upper half
is a 50 × 105 block mass in the far corner. Four separate peaks of 7–19 prominence stand along the sides.

**Alpine Mining II's peaks stand at the edges and the corners.** Four of its five peaks of prominence 5 or more
per half stand within 5 blocks of a side edge or in the back corner. The fifth, of prominence 7 and 9 × 8 blocks,
is a knoll near the centre line; the middle is otherwise left low for the river and the routes.

**A cliff on Alpine Mining II is typically 8 blocks of drop and 14 columns long.** The large walls drop 13–21
and stand at the spawns and near the side edges. Their tops are reachable on foot (86–100% of top columns), but
the ground on top is mostly hillside: of the ten largest walls none has more than 31% fightable ground
behind it.

**Alpine Mining's largest cliffs are the monument hole and a mine opening.** The 28-block drop at the A
monuments is the church's hole for the monument, and the 35–46-block drops open into the mine under the spawn
mountain.

## The monuments' surroundings

| monument | y | ground ring | level area joined to it (± 2, slope ≤ 1/4) | within 16: higher by ≥ 4 / lower by ≥ 4 | path within 10 |
|---|---|---|---|---|---|
| Alpine Mining II, hill | 43 | 38 | 183–184 | 0% / 45–48% | yes |
| Alpine Mining II, river | 24 | 19–20 | 54 | 17–28% / 0–1% | yes |
| Alpine Mining, A | 32 | 28 | 100 | 5–8% / 4–6%, hole to −28 | no |
| Alpine Mining, B | 34 | 26–27 | 205–206 | 19–26% / 2% | no |

**Alpine Mining II's two monuments are two different landforms.** The hill monument stands on a level shelf of
about 180 columns with nothing higher within 16 blocks and half the surroundings 4 or more below it: a
lookout. The river monument stands on a shelf of 54 columns low by the water, with a fifth to a quarter of its
surroundings rising 4 or more above it: a hollow below hills.

**Alpine Mining's A monument is a deep hole in a church.** The terrain within 16 blocks runs from 28 below
the ring to 20 above it, and the hole is the 28. The B monument has the more generous flat (205 columns), but no
path reaches it.

## Water and how routes cross it

| | Alpine Mining II | Alpine Mining |
|---|---|---|
| largest water body | the middle lake, x −39..39, z −67..30, width median 19, p90 35 | the middle lake, full width, z −35..179, width median 11, p90 22 |
| rivers | one per half, a centre line of about 210, width median 5 (p25 3, p75 5), falling from y 26 through y 19 to the lake at y 8 in steps; two lake arms of width 9 (p90 19–21) | none |
| decks over water | 14: two lines of five stepping platforms (4 × 4 to 4 × 5, every 7–8 blocks) along the lake's edges, and 3 × 2 bridges at path crossings | 22, mostly 2–3 wide walkways between the islands |
| the along-paths attack enters water | 2 times, swims 35 blocks | 4 times, swims 44–45 blocks |

**Alpine Mining II's river runs with the routes, not across them.** It leaves the middle lake and winds about
210 blocks up the middle of each half, past the river monument, and the main roads run beside it. A route crosses
it on a 3 × 2 bridge where it must.

**The river is flow, not a separator: it is 5 wide and falls in steps.** Its median width of 5 is under the
author's minimum of 8 for a gap that separates, and it drops from y 26 to y 8 in level reaches. What separates
on this map is the lake, 19 wide at the median and 35 at p90, and its two arms of width 9.

**Alpine Mining spends 42% of its length on a lake.** The lake is 215 blocks long against Alpine Mining II's 98,
and its two islands are joined by narrow walkways. The attack enters the water four times.

## Caves and mines

| | Alpine Mining II | Alpine Mining |
|---|---|---|
| cave footprint, share of land | 20.7% | 9.3% |
| caves of ≥ 25 columns, per half | 10 | 5 |
| largest cave, per half | 1,016 columns, floor y 9 under terrain at y 33, 3,069 ores and precious blocks in its columns | 1,097 columns under the spawn mountain, floor y 9 under y 37, 1,560 |
| entrances of the largest cave | 4–5, at 14 from the river monument and 25–35 from the spawn | 1, at 43 from the spawn and 69 from the nearest monument |
| entrances nearest each monument | 14 (river), 16–17 (hill) | 8–15 (B, a 27-column cave), 35–37 (A) |
| precious blocks in the whole world | gold blocks 6,490, iron blocks 3,655, gold ore 3,578, iron ore 43,363, lapis 1,854, rails 694 | iron blocks 5,706, rails 278, iron ore 78, lapis 54 |

**Alpine Mining II's caves are a network with doors at the monuments.** A fifth of the land has a cave under it,
the largest cave has four or five entrances, and the nearest entrance to every monument is 14–17 blocks away.
This is the author's account measured: the exits were chosen first, near the monuments, and the system was built
between them.

**Alpine Mining's main mine is a dead end behind the spawn.** Its one entrance is 43 from the spawn and 69 from
the nearest monument, so it is a place to fetch iron, not a way anywhere. The small caves near the B monuments
are 27 columns each.

## Where buildings meet the terrain

| | Alpine Mining II | Alpine Mining |
|---|---|---|
| buildings of ≥ 12 columns | 84 | 38 |
| terrain range under the footprint, median | 4 | 11 |
| terrain range in the ring 1–4 outside, median | 7 | 9 |
| ring above / below the footprint's median terrain | +4 / −3 | +4 / −1 |
| buildings with terrain ≥ 3 above the footprint on some side | 74% | 89% |
| buildings on a level footprint (range ≤ 1) | 12% | 0% |

**Alpine Mining II's buildings are cut into the slope.** The ground under a footprint varies by 4 while the
ground around it varies by 7, rising 4 on the uphill side and falling 3 on the downhill side. Three quarters
of its buildings have a bank of 3 or more against one wall.

**Alpine Mining's buildings sit on the slope without changing it.** The ground under a footprint varies by 11,
more than the ground around it. The building is set down over the hillside, and the hill carries on underneath.

## Fire and Ice: the author's hand-built half

![Fire and Ice from above](renders/references/fni-top.png)

| colour (meaning) | columns | flat / gentle / hillside / > 1, % | median slope | height y, median (range) |
|---|---|---|---|---|
| light blue (mountain) | 2,211 | 1 / 13 / 47 / 39 | 0.75 | 58 (25–78) |
| yellow (flatter ground) | 2,057 | 8 / 12 / 52 / 28 | 0.66 | 43 (24–61) |
| light grey below y 40 (floor) | 4,294 | 13 / 26 / 43 / 17 | 0.30 | 22 (13–30) |
| lime / green (retaining wall) | 607 | 0 / 0 / 13 / 87 | 1.62 | 31 (16–42) |
| purple (pit and ramp) | 252 | 5 / 6 / 64 / 26 | 0.60 | 18 (16–22) |

**The author's half is a valley floor between a mountain and walls.** The grey floor at y 22 is the only
ground with a real share of fightable slope (39%); its largest fightable stretch is 1,155 columns. The
mountain rises to y 78 with 74 of prominence behind the bunker. Retaining walls are 87% steeper than 45°,
with steps of 5 at the median and 10 at most.

**The bunker is buried on its back and open at its front.** Its footprint is 2,519 columns under a roof at y 59.
The ground touching its north side stands at y 50 at the median (up to 67), so the back mountain covers three
quarters of its height. On the valley side the touching ground is at y 22, level with the ground floor at
y 23.

**The pit ahead of the core is 6 deep and opens into the valley by a ramp that rises 1 in 2.** The purple floor
lies at y 16 for 8 blocks under the core (x 32–39), then climbs one block every two blocks for 12 blocks to y 22.
It meets the valley floor at exactly y 22 with no step, so the structure's pit becomes the landscape's ground.

**The wool lane rises out of the ground at 1 in 2 and surfaces flush.** Its floor runs at y 4–6 under cover for
about 45 blocks, then climbs from y 5 to y 15 over 20 blocks (z 24 to 44) along its open side. It runs level at
y 15 to the corner at z 53, where the ground outside stands at y 15–16.

![Fire and Ice sections](renders/references/fni-sections.png)

## What makes Alpine Mining II intentional and Alpine Mining not

| | Alpine Mining II | Alpine Mining |
|---|---|---|
| shape across the map | trough, centre 6–7 below the edges | crown, centre 16–18 above the edges |
| hillside falling toward the sides | 10% | 50% |
| fightable ground in the middle | 94% | 45% |
| path width, median | 3.5 | 1.0 |
| attack walked on path, along the road | 57–67% | 32–43% |
| monuments with a path within 10 | 4 of 4 | 0 of 4 |
| peaks of prominence ≥ 5, per half | 5, at the edges and the back | 3, one hill covering two-thirds of the half |
| cave footprint / nearest entrance to a monument | 21% / 14–17 | 9% / 8–37 |
| building footprints on level ground (range under footprint) | 4 | 11 |

**The first contrast is the shape: Alpine Mining II is a valley the routes run down, Alpine Mining a ridge they
run along.** Every other difference follows from it. The valley gives the middle its flat and lets the
mountains stand where they do not block.

**The second is the road: 3–5 wide, about 5 per 40, about 20° every 10 blocks, and to every monument.** Alpine
Mining's one-block gravel line reaches no monument and covers a third of the attack.

**The third is the peaks: five shaped peaks per half at the edges against one stretched hill.** Alpine Mining's
hill has a prominence of 33 and spreads its upper half over the whole width; Alpine Mining II's mountain has
57 and keeps it in a corner.

**The fourth is the caves: a network with exits near the monuments against one mine behind the spawn.**
Alpine Mining II has twice the cave footprint and puts an entrance 14–17 blocks from every monument.

**The fifth is how buildings sit: cut into the slope against set down over it.** Alpine Mining II grades the
ground under a building to a range of 4 and lets the bank rise against one wall. Alpine Mining leaves 11 under
the footprint.

## What this means for a board of about 64 × 130

**Scale the numbers that are about a player, and keep the shares.** Path width, grade, turning, cliff drop and
gap width are about a player's body and carry over unchanged. The distances do not: Alpine Mining II's half is
93 × 240, so a 64 × 130 board is about a third of its area per half.

| quantity | Alpine Mining II measures | for the board |
|---|---|---|
| main path width | median 3.5, quarter ≥ 5 | 3–5, wider where routes meet |
| path grade | median 5 per 40; half the length ≤ 1/8 over 8 blocks, a tenth over 1/2 | about 5 per 40, steeper only in short climbs between shelves |
| path turning | 21–23° per 10 blocks median, p90 45°; road 8–10% longer than the straight walk | about 20° per 10 blocks, no straight stretch of more than 20 |
| path ends | every end at a building, a monument or a point of interest | the same |
| fightable ground | 31% of land; 94% of the middle; 50% of path columns | the middle and the paths fightable, the rough off them |
| monument | a path within 10; one on a shelf of about 180 columns, one on a shelf of 54 below hills | a road arriving within 10, a level shelf of 50–180 columns |
| cliffs | drop median 8, walls 13–21, length about 14 | drops of 6–10, one wall of 15–20 beside a route |
| water | river median 5, stepped, crossed on 3 × 2 bridges; lake median 19, arms 9 | a stream of 3–5 for flow; 8 or more only where it is meant to separate |
| caves | a fifth of the land; entrances 14–17 from each monument | at least one cave with an exit within 15–20 of a monument |
| spawn | dug into a rock face, 21% cliff within 20 | a camp or a cave in a wall, not the flattest ground on the board |
| buildings | ground under the footprint within 4, a bank of 3–4 against the uphill wall | cut into the slope, never perched on it |
| structure meeting landscape (Fire and Ice) | pit ramp 1 in 2 to the floor height exactly; lane rising 10 over 20 to the ground height exactly | a structural edge meets the terrain at the terrain's own height, with no step |

## Caveats

- The route search lets a player step down at most 4. Alpine Mining's kit carries a bucket, so its real drops are
  freer than this walk allows.
- The Alpine Mining II lake can be crossed on its stepping platforms. The route search swims because the platforms
  stand 3 apart over water.
- Fire and Ice has no water, lava, doors or torches in its export, and it has no spawns, so it has no walked routes.
- Path blocks were picked from the top-block census and checked on a picture. Alpine Mining II's granite path has a
  speckled edge, and closing it adds about half a block to its measured width.
