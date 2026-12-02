# The night study: paths, lofts, rivers and caves against Alpine Mining II

Made unattended on branch `claude/dtm-landscape-study`, following `../NIGHT-BRIEF.md` and the author's rulings in
`../night-feedback.md`. Placeholders only: terrain, path, water, markers. Every number comes from `../scripts/night_*.py`;
the full readings are in `renders/*.txt`, and `index.html` is this text with the pictures inlined.

**The passes run newest first: the ninth (plateaus spanned as fabric), the eighth (a tilted road, plateaus planned first), the seventh (a road in sections, few clicks), the sixth (a curving road, frames along it), the fifth (the creases, the edge, the first Alpine Mining), the fourth (triangles for
the clicks), the third (terraforming by design), the second (after the author's rulings), then the first night, each superseded where a later one says so.**

## Checked against the plugin's code afterwards (2026-12-03)

**Two of the night's readings of Arceon were not the plugin.** Both were checked in the decompiled code of Arceon
0.3.1 (`Math3D.calcPoints`, `IcoSphere`, `RockBrush`) after the passes were done.

**The loft does not space a frame's clicks evenly by length.** `calcPoints(points, M, smooth)` returns a frame that
already has M points (the most any frame has) exactly as clicked. Any other frame is sampled at M even steps of its
spline's parameter, one unit per pair of clicks: every click is kept where a sample lands on it, and each gap between
two clicks gets the same share of samples however long it is. With `-p` the same is done along straight segments.
`pgmvox.ground.arceon.loft` now does this by default; `resample="even"`, the night's reading, is kept to reproduce
the passes.

**The loft lab rerun with the plugin's resampling** (`breaks-*-every4`, the same frames, Alpine Mining II's north bank):

| clicks a frame | error mean, even / plugin | within 1 | wall at the road | grooves |
|---|---|---|---|---|
| 2 | 1.64 / 1.64 | 56% / 56% | 10% / 10% | 19% / 19% |
| 3 | 2.01 / 2.14 | 58% / 55% | 12% / **38%** | 22% / 26% |
| 5 | 1.04 / 1.25 | 80% / 74% | 35% / 44% | 22% / 25% |
| 8 | 0.65 / 0.88 | 89% / 84% | 42% / 42% | 22% / 24% |
| 5, counts mismatched | 0.97 / 1.24 | 82% / 75% | 41% / 38% | 25% / 27% |

**The night's loft numbers were about a fifth of a block too good, and its explanation for three clicks was wrong.**
Three clicks are still worse than two, but not because the middle click moves to the frame's halfway point: the
plugin keeps it. The short first gap, road edge to the next click, gets as many samples as the long gap out to the
board's edge, so the ground rises steeply off the road and the wall along it triples. Readings from the passes that
rest on even spacing, the cliffs above all, should be rerun before they are relied on.

**The boulder's size was taken twice too large.** In `IcoSphere` the twelve base points lie 1.18 from the centre,
each scaled by a random 0.75 to 1.25, and refining pushes each new point out by at most 1 / (2 + iterations²) of its
neighbours' mean. `RockBrush` scales them by size / 2. So a boulder's radius is about 0.6 × size, at most about 0.8
× size: size 3 is a radius of about 1.8, a boulder 4 to 5 blocks wide.

**The night took 1.2 × size, 7 wide, to match the author's 7-wide band** (`radius=2.4` in `night_board.py` from
version 3, and in `night_experiments.py`). The band is wider than one boulder because each click lands where the
player looks, which wanders as the player flies. pgmvox's `boulder` follows the code at its default `radius=1.2`. Its
boulders are smooth where the plugin's are lumpy.

## The ninth pass: plateaus spanned as fabric

**Design 5's plateaus were walked round, not spanned.** A disc of chords with their ends on a circle, or a half moon
of two arcs, comes out as one flat plane with a rim. The author's way is a piece of fabric: a few frames of two or
three clicks each, near parallel but not straight, lofted one to the next, each click at its own height.

![The author's sketch: four frames of 2, 3, 3 and 2 clicks, spanned into one piece](inputs/fabric-sketch.jpg)

**Design 6 spans each plateau from four frames of 2, 3, 3 and 2 clicks, ten in all.** Straight frames at one height
would give a flat plane; the bends and the heights shape it. The spawn tilts a block down toward the bay. The village
rises 2 blocks to its back with a soft bulge in the middle. The monument's middle frames bend toward the road in plan,
and it too rises 2 to its back (`../scripts/night_design6.py`, `renders/design6-readings.txt`).

**A plateau's corners are taken as the road's edge is.** Each frame's two ends, eight corners, are the first frame of
a loft round the plateau, the skirt: the outline, then a loop a third of the way out a little above the rim, then a
loop 6 to 10 blocks out on the land as it would be lofted without the plateau, stopping short of the road. The land's
own lofts leave the plateau and its skirt out, so they meet the skirt's outer loop at its heights.

| plateau | design 5, walked round | design 6, spanned | heights on it | the ground round it within 1 of its edge, 5 → 6 | a wall of 4+ round it, 5 → 6 |
|---|---|---|---|---|---|
| spawn | a disc of chords | 2/3/3/2 clicks | 10..12 | 68% → 62% | 15% → 21% |
| village | three discs | 2/3/3/2 clicks | 28..30 | 50% → **89%** | 14% → **0%** |
| monument | an arc in plan, two frames | 2/3/3/2 clicks, bent in plan | 31..33 | 58% → **83%** | 21% → **2%** |

**The skirt seats a plateau where easing the land's clicks could not.** In design 5 a click 12 blocks off was eased
toward the plateau's height, but the land between it and the rim was the land's own loft. In design 6 the land's last
blocks before the plateau belong to a loft that starts on the plateau's corners. The village and the monument now meet
the land level on most of their rims, with no wall behind.

**The spawn is the exception.** It sits beside the road at the low end, and its skirt stops short of the road, so the
ground between them is the road's bed and the bay: a fifth of its rim is still a step of 4 or more.

**The board loses design 5's creases.** Straight creases fall from 10.2 to 6.5 per 1,000 columns, design 4's level
again, with the relief's coherence at 0.15 and 12% of the land reading flat. The 11 steps the reading counts on the
monument's plateau are the monument block itself.

**The author's half moon is a profile, not an outline.** Seen from the side the frames are spanned across, one line
high, the next a little lower, the next lower again, they draw the fabric's angle, and that angle can curve: a half
moon in section. Design 5 read it as an arc in plan and ran the loft along it, which left holes in the middle; design
6's bent frames read it the same way.

**A village wants a larger fabric, or several.** One shelf for each house, farm or field, or one large fabric with its
own variations, a cliff among them, the land lofted round it across or along as the place calls for. The along lofts
beside the road are the same thing at a larger size, and lofts stack when they are laid in order.

![Design 6: the three plateaus spanned as fabric, each in a skirt from its corners](renders/design-6.png)

![The village and spawn fabrics from above: their ten clicks (white), the frames (pink), the skirts' three loops (green)](renders/design6-fabric-frames.png)

![The monument's fabric under the peak, from the south-east](renders/design6-monument.png)

![Design 6 close: the village shelf and the spawn by the road, from the south-west](renders/design6-village.png)

## The eighth pass: a tilted road, and plateaus planned before the land

**Design 5 is design 4 with its road tilted across its width and three places planned first:** a spawn, a village
and a monument, each on a plateau lofted before the land, the land lofted round them (`../scripts/night_design5.py`,
`renders/design5-readings.txt`).

**The tilted road is lofted, not stamped.** Arceon's road tool lays every slice level, so the road is a loft of two
frames, its two edges, clicked every 2 blocks with the east edge higher than the west by the tilt. It is path two
blocks thick on a bed of terrain. The tilt follows the land the road passes: down toward the bay at the low end, into
the bends on the climb, down toward the shallow bay at the high end, at most 0.3 a block across.

**Across its width the road now steps a block on 70% of its length,** where design 4's was level on 99%. The land
beside it hardly changes: the longest wall and the flat share move by a block or a few percent.

**A plateau is a loft of a flat shape on a tilted plane.** The spawn is a disc of radius 7, lofted from chords 2.5
to 3.5 blocks apart with their ends on the circle, tilted 1 in 12 down toward the bay. The village is three discs
on one plane, a bean on the shoulder of the hill in the road's bulge. The monument stands on a half moon, its inner
and outer arcs the loft's two frames, opening toward the road in the bay under the peak.

**The land is lofted round the plateaus.** The section lofts leave their columns out, as a mask keeps a laid road,
and every land click within 12 blocks of a plateau is eased toward the plateau's height, all of it at the rim and
none at 12. A fade round each plateau, from its rim out 5 to 11 blocks, seats it.

**A plateau's height has to come from the land plan, not be guessed.** At the heights first chosen, the village and
the monument sat in pits: the ground round them stood 4 or more above their edge on 84% and 79% of their rims. Read
off the land as lofted without them, so that the land over each outline lies as much above it as below, the village
rose from 21 to 28 and the monument from 28 to 35.

| design 5's plateaus | columns | tilt, built (planned) | off its plane, sd | the ground round it within 1 of its edge | a wall of 4+ round it |
|---|---|---|---|---|---|
| spawn, a disc | 167 | 5.7 degrees (4.6) | 0.36 | 68% | 15% |
| village, three discs | 476 | 3.7 degrees (3.8) | 0.28 | 50% | 14% |
| monument, a half moon | 243 | 3.7 degrees (2.9) | 0.64 | 58% | 21% |

**The half moon has 11 steps of 2 inside it:** two arcs lofted 8 blocks apart carry the plane less evenly than chords
do. The plateau's loft also misses columns inside its outline, which are set on its plane afterwards.

| | relief coherence | straight creases per 1,000 columns | land that reads flat, slope 1 in 7 or less | road tilted a block |
|---|---|---|---|---|
| Alpine Mining II's bare ground | 0.17 | 3.5 | 15% | — |
| design 4 | 0.13 | 6.3 | 10% | 1% |
| design 5, the road tilted | 0.14 | 6.6 | 10% | 70% |
| design 5, with the plateaus | 0.16 | 10.2 | 13% | 70% |

**The plateaus add flat ground, and creases with it.** The share of the land that reads flat rises from 10% to 13%,
toward Alpine Mining II's 15%. The plateaus' rims and the eased clicks round them are new straight breaks, 10.2 per
1,000 columns against 6.6.

![Design 5: the road tilted; the spawn disc by the low end, the village shelf on the hill west, the monument's half moon under the peak](renders/design-5.png)

![The village's three discs and the spawn, close, from the south-west](renders/design5-village.png)

![The monument's half moon in the bay under the peak, a shelf with the slope behind it](renders/design5-monument.png)

![The road tilting on the climb, close, from the south-west](renders/design5-road.png)

![The lofts as fire, the fades round the plateaus in pink](renders/design-5-frames.png)

**Look:** `design5-monument.png`. Should a plateau cut into a slope keep a wall behind it, or should the fade round it
also lower the ground above?

## The seventh pass: a road with a changing grade, in sections, few clicks away from it

**Design 3's along lofts had too many clicks: 55 to 57 on every frame, the outer ones following every bend of the
road.** The land beside it came out as the road's shape repeated outwards, a wall of 4 or more beside the road for 99
blocks on one side and 96 on the other, everything ending at about one height. Where neighbouring clicks crowded
together, the frames folded into W-shaped gullies.

**Design 4 keeps the clicks on the road and drops them everywhere else.** The road's edge is still clicked every 3
to 5 blocks, 17 or 18 clicks a section, because it marks the road. The frames beyond it have 4 to 6 clicks each, so
they do not follow the road: each sets one form (`../scripts/night_design4.py`, `renders/design4-readings.txt`).

**The road's grade changes: shallow, steep, shallow.** It runs nearly flat for 52 blocks (y 12 to 13), climbs 12
blocks over the next 52, and is shallow again to the end. The board is cut into three sections at the grade's
changes, and each is lofted its own way on each side.

| section | road | method | east | west |
|---|---|---|---|---|
| z 0..52 | nearly flat | along | a bay that drops 2-3 below the road, near flat | a hill in the road's bulge |
| z 52..104 | climbing 12 | across, square to the road at the road, then out to the board's edge on a wobbling heading, 4-5 clicks | rising to the edge | rising to the edge |
| z 104..159 | shallow | along | a cliff for about 15 blocks, easing into a hill | a shallow bay under a peak on the board's edge |

**The sections join on shared boundary lines.** At each section end a line runs from the road's edge to the board's
edge with one click per frame, and every loft on either side starts or ends on it, so there is no seam.

| | relief coherence (streaks) | straight creases per 1,000 columns | longest wall of 4+ beside the road, east / west | road edge reading flat, east / west | road edge with the ground dropping 2+ below, east / west |
|---|---|---|---|---|---|
| Alpine Mining II | 0.17 | 3.5 | — | — | — |
| design 3, across | 0.71 | 10.8 | 3 / 16 | 14% / 15% | 0% / 0% |
| design 3, along | 0.50 | 8.0 | **99 / 96** | 8% / 16% | 0% / 1% |
| design 4 | **0.13** | 6.3 | **19 / 29** | **55% / 34%** | 2% / 1% |

**Fewer clicks away from the road take the walls and the streaks away together.** The longest wall beside the road
falls from 99 blocks to 29, and the relief's coherence from 0.50 to 0.13, under Alpine Mining II's own. The ground
beside the road reads flat along half the east side and a third of the west, against a tenth on design 3.

**The road's height in this table is read off the road itself,** a block in from its edge. A first reading took it a
block too high, which had the flat ground at a quarter of the edge and the ground dropping below the road along a
third of the east side; read off the road, the dropped bay lies level with it.

**The board's edges are no longer one height:** the east edge ranges over 18 blocks, the west over 16, against 11 on
design 3's east edge.

**The first build left a strip of the board bare.** The first boundary line started a couple of blocks inside the
board, so 137 columns west of the road at z 0 to 3 were never lofted. The 30-block drop at that strip alone read as a
39-block crease and held the coherence at 0.48. Laying the first and last boundaries on the board's ends leaves 4.

![Design 4: the road shallow, steep, shallow; along at the ends, across in the middle](renders/design-4.png)

![The lofts as fire: along (orange east, blue west), across (red east, green west), few clicks off the road](renders/design-4-frames.png)

![The high end from the south-east: the short cliff and the hill east, the shallow bay west](renders/design4-high.png)

![The low end from the south-west: the dropped bay east, the hill in the bulge west](renders/design4-low.png)

## The sixth pass: a curving road, both sides lofted, and frames along the road

**Design 3 puts a road through the middle of the board that curves the way Alpine Mining II's does, and lofts both
sides of it.** The road bends six times over 160 blocks, between x -20 and 22, so the land on each side is a row of
bays. The two board edges carry the peaks, two on each, placed apart from each other's and from the other edge's.
A spawn pad is levelled beside the road's low end and a monument stands on a pad near its high end, both placeholders
(`../scripts/night_design3.py`, `renders/design3-readings.txt`).

**Two ways of lofting the same road, the same board and the same edge heights.** Across, the way every board here
has been lofted: each frame from the road's edge out to the board's edge, one every 3 to 6 blocks, about 50 frames to
a side. Along, the second way the author describes: four frames to a side, each running the road's whole length.

**The along frames, in order out from the road.** The first is the road's edge, clicked every 3 to 5 blocks. The
second runs 2 to 3 blocks out and 5 to 7 above the road, a cliff along it, but at each turn whose outside is this
side it moves in 12 to 17 blocks and drops to 1 or 2 above the road: a bay. The third is the cliff's top, 6 to 10
beyond the second and held near one height. The last is the board's edge.

| design 3, the whole board | relief coherence (streaks) | straight creases per 1,000 columns | grooves | road edge with a cliff, east / west | road edges flush / wall |
|---|---|---|---|---|---|
| Alpine Mining II's bare ground | 0.17 | 3.5 | 30% | — | 64% / 5% |
| across, about 50 frames a side | **0.71**, along x | 10.8 | 20% | 52% / 60% | 64% / 5% |
| along, four frames a side | 0.50 | 8.0 | 15% | **83% / 79%** | 19% / 62% |

**Across frames on a curving road make streaks.** Every frame runs square to the board's edge, wherever the road is,
so the slopes are combed in one direction: coherence 0.71, the long tears down the mountainsides in the picture. The
author named this risk: lofting from one edge out to the border and back accidentally produces gullies and streaks.

**Along frames make a cliff that runs with the road, and bays at its turns.** Four-fifths of the road's edge has
ground 4 or more above it within 4 blocks, against about half with frames across. The streaks are fewer, coherence
0.50, but not gone: the rails running out from the road to the board's edge still draw lines across the slope.

**A frame along the road must keep away from the board's edge.** The first along loft left a straight crease 146
blocks long, 3 in from the west edge. The edge frame sat half a block inside the board, so the edge column was never
filled. Set on the edge, and with the second and third frames kept within 0.4 and 0.75 of the room to the edge, the
crease goes and the west edge band reads straight on only 14% of its rows.

**The bigger lesson is the author's comparison of the two maps.** Alpine Mining II's road curves a lot, so it has
many bays, and each bay is filled by a loft of its own. The stretch beside design 2's straight road was much bigger
and still came out with a similar look, filled by a few large lofts and the mountains stacked on them. A curving road
gives the lofts their places; a straight one leaves the designer to make them.

![Design 3 lofted across the road: the slopes combed in one direction](renders/design-3-across.png)

![Design 3 lofted along the road: a cliff running with it, bays at its turns](renders/design-3-along.png)

![Along, close on the middle bends from the south-west](renders/design3-along-close.png)

![The along lofts as fire: east (orange), west (blue)](renders/design-3-along-frames.png)

**Look:** `design-3-along.png`. Is the cliff along the road the one you mean, and are the bays at the turns deep
enough to read as bays?

## The fifth pass: the creases beside the mountain, its edge, and the first Alpine Mining in triangles

**The first crease was the apron's own, and it came from two places.** A straight slope break is found by blurring the
ground over 1.5 blocks, keeping the columns whose curvature is in the top 8%, thinning them to lines and keeping the
straight runs of 15 blocks or more (`night_read.creases`, `../scripts/night_crease.py`). Alpine Mining II's bare ground
has 3.5 blocks of such runs per 1,000 columns. The ridge alone has 9.8; with the apron that dropped frames, 6.9, its
longest a 25-block run where the loft bridged a 91-degree gap.

**Keeping every frame left a 24-block crease where the inner click changed rule.** On the high flank it sat a share
of the way up, on the low ends 2 blocks in from the foot, and the loft drew the switch as a straight line. One rule
round the whole mountain, the inner click 4 blocks in from the foot everywhere, with the ring's rails closed smoothly
through the seam, leaves 2.2 per 1,000 columns, under Alpine Mining II's.

![The ridge with its apron: the slope's breaks in blue, the straight runs in red](renders/crease-ridge-apron.png)

**The second crease is the one the author sees on the same side: the flank running straight along the board's edge.**
Read across the band within 20 blocks of an edge, row by row square to it, the steepest place on each row after a
1-block blur. Where it stays within a block of the row before, row after row, the break runs parallel to the edge
(`../scripts/night_edge_band.py`, `renders/edge-band-readings.txt`).

**Beside it, how alike the rows are:** the median correlation between each row's profile and the one 8 rows on, both
less their straight-line rise. Near 1 is one shape repeated along the edge.

| the band along an edge | longest straight run, rows | flank in runs of 12+ | rows alike |
|---|---|---|---|
| Alpine Mining II, west edge | 25 | 23% | 0.35 |
| Alpine Mining II, east edge | 18 | 36% | 0.53 |
| Alpine Mining, west edge | 70 | 52% | 0.93 |
| Alpine Mining, east edge | 57 | 51% | 0.94 |
| the ridge alone, east | 24 | 36% | 0.96 |
| the ridge with its apron, east | **59**, z 53..112, 17 in from the edge | 57% | 0.79 |
| the ridge, apron and hills, east | **59** | 64% | 0.85 |

**The apron made it.** Every ridge frame ends at the same x, 40, so the mountain's east foot is a straight line, and
the apron, lofted from 4 blocks inside that foot to clicks pulled back inside the board, turned the line into a
59-row break 17 blocks in from the edge. The base under it rises to one height, 26, at the edge on every frame, so
nothing along the band changes either.

**The first Alpine Mining has the same fault at every edge, and the numbers say so.** Its median height across the
board rises from 12 at the west edge to 32 in the middle and falls to 7 at the east: the ground falls 7 blocks over
the last 12 to each edge, two thirds of the band within 10 of it is hillside, and a cut-off peak is the edge row only
18% of the time.

**Alpine Mining II is the other way round.** Its middle is the lowest, 22, its edges 27 to 32, the ground rises a block
to the edge, and the edge row is the highest within 10 of it on 61% of rows: the peaks cut off by the
map's edge that make its silhouette (`../scripts/night_am_tin.py`, `renders/edges-readings.txt`).

**The first Alpine Mining, lofted from triangles, four lofts across its blue half.** It was never lofted: the author
painted it with brushes in a height-map tool. The loft is a way to reach its ground, not a copy of how it was made.
With no road to loft from, its path a one-block gravel line, the frames run straight across the board, edge to edge,
every 4 blocks plus or minus 1, clicked where they cross a TIN of its bare ground.

| Alpine Mining's blue half, z 80..320 | clicks a frame | error mean | within 1 | relief coherence | hillside within 10 of the edges | edge rows a cut-off peak |
|---|---|---|---|---|---|---|
| the answer key | — | — | — | 0.29 at +87 degrees | 67% | 15% |
| 150-vertex TIN, 64 frames | 13 | 2.6 | 41% | 0.06 | 87% | 32% |
| 300-vertex TIN, 64 frames | 19 | 2.5 | 58% | 0.02 | 91% | 34% |

**Its relief has a direction the lofts lose:** coherence 0.29, its ridges running along z, the map's length, and the
rebuild has almost none. The error is twice Alpine Mining II's, because the map is a ridge down its middle with long
flanks, and a frame 97 blocks across with 13 to 19 clicks smooths what a 50-block frame from a road keeps. The edge
slopes come out steeper still.

![The first Alpine Mining's blue half, bare: the answer key (the spikes are trees the bare layer kept)](renders/am-tin-truth.png)

![Lofted from triangles: four lofts of frames across the board, clicked at a 150-vertex TIN's edges](renders/am-tin-150.png)

![The same at 300 vertices](renders/am-tin-300.png)

**The mountains seated again: offset peaks, the largest cut off by the edge, a fade round each.** Three mountains,
not in a line: at (54, 66), its centre 8 blocks beyond the east edge, at (6, 106) and at (32, 140). Each frame's
half-width varies by a quarter, its crest moves side to side, and its 5 to 8 clicks sit at uneven places, so no foot
is a straight line. A click past the edge is set on the edge at the height the mountain has there, so the edge
column is the mountain's highest (`../scripts/night_design2.py`, `renders/design2-readings.txt`).

**The hillier base:** the edge's height wanders between 22 and 36 along z, on random knots 14 to 30 blocks apart,
each frame rises at its own rate, and two low swells and a hollow run through the land.

**The fade round each mountain is a loft of its own:** radial frames from 3 to 6 blocks up its flank to the ground 6
to 16 blocks beyond its foot, both drawn afresh for every frame. A direction that leaves the board has no frame, and
the loop opens there, on the board's edge, so the gap is never inside the land.

| east edge band, mountains' quarter | longest straight run | flank in runs of 12+ | rows alike | straight creases per 1,000 columns | edge rows a cut-off peak |
|---|---|---|---|---|---|
| the first design: ridge, apron, hills | 59 | 64% | 0.85 | 2.2 | — |
| three offset mountains on the flat-edged base | 18 | 14% | 0.85 | 6.4 | 88% |
| on the hillier base | 14 | 21% | 0.81 | 7.6 | 89% |
| hillier base, a fade round each, three hills | **15** | **11%** | **0.65** | 4.3 | 76% |

**The straight run along the edge goes as soon as the feet are uneven, and the base's sameness goes with the fades.**
The offset mountains alone bring the longest run from 59 rows to 18, the hillier base to 14. The rows stay alike,
0.81, until the fades and hills are on, 0.65, between Alpine Mining II's 0.35 to 0.53 and the first Alpine Mining's
0.94.

**One crease is left, and it is not the mountains':** a 44-block run across the board at z 155, 4 blocks short of
its north end, where the base loft's last frames meet. The cut-off mountain stands 55 high on the edge at z 64,
where it was designed for 64 at a centre the board does not reach.

![Three offset mountains, the largest cut off by the east edge, on the hillier base with a fade round each and three hills](renders/design-2-faded.png)

![The same from the north-east, the east edge and its cut-off peak in front](renders/design2-faded-ne.png)

![The lofts as fire: the base (orange), the mountains (red), the fades (blue), the hills (green)](renders/design-2-faded-frames.png)

**Look:** `design-2-faded.png` beside `design-ridge-integrated.png`. Does the cut-off peak on the edge read as Alpine
Mining II's silhouette, and is the transition from the land to the mountains still noticeable?

## The fourth pass: triangles for the clicks, and gullies on a mountain

**The author's shards are measurable, and clicking where frames cross a triangulation of the ground removes them.**
The relief left once the ground is smoothed over 6 blocks is oriented by its structure tensor: coherence 0 means no
direction, 1 all one way. Alpine Mining II's is 0.17, its ridges running at -61 degrees from x. The 5-click rebuild's
is 0.61 at +1 degree: its relief lines up with the frames' heading, the thin segments the author saw
(`../scripts/night_amii_tin.py`, `renders/tin-readings.txt`).

**A straight frame across a triangulated surface breaks exactly where it crosses a triangle's edge, so those crossings
are its clicks.** The ground was compressed by inserting the column it missed most until a budget of vertices was
spent: 150 vertices fit it to 1.7 blocks, 300 to 0.9, 600 to 0.5, 1,200 to 0.3. Neighbouring frames cross the same
edges close together, so their clicks agree with each other where clicks at each frame's own breaks do not.

| six lofts, frames every 4 | clicks a frame, median | error mean | relief coherence, direction | back mountain, y 63 |
|---|---|---|---|---|
| Alpine Mining II | — | — | 0.17, -61 degrees | — |
| at the ground's breaks, up to 5 clicks | 5 | 1.8 | **0.61, +1 degree** | gone |
| at the ground's breaks, up to 15 clicks | 13 | 1.0 | 0.16, -37 degrees | y 59 |
| at the edges of a 150-vertex TIN | 9 | 1.7 | 0.16, -65 degrees | y 58 |
| at the edges of a 300-vertex TIN | 11 | 1.3 | 0.22, -69 degrees | y 58 |
| at the edges of a 600-vertex TIN | 17 | 1.0 | 0.26, -70 degrees | y 59 |
| 300-vertex TIN, frames square to the road | 12 | 2.5 | 0.26, -87 degrees | y 60, the peak at (-47, 151) gone |
| 150-vertex TIN, the back mountain stacked on | 9 | 1.6 | 0.16, -67 degrees | y 61 |

**The 15-click rebuild has no shards but is the one the author found jagged:** clicking every break of the real ground
copies its noise and its houses' foundations as well. The triangulation keeps the forms and drops the noise, which is
what the 5-click rebuild did by having too few clicks, without the shards that came with it.

![Alpine Mining II compressed into 300 triangle vertices, rasterised](renders/tin-300.png)

![The six lofts clicked at the edges of a 150-vertex TIN: no shards, the back mountain kept](renders/tin-loft-tin-150.png)

![The same with 300 vertices](renders/tin-loft-tin-300.png)

![150 vertices, the back mountain stacked on as a seventh loft](renders/tin-loft-tin-150-stacked.png)

**Gullies on a mountain have to be planned into its own loft, and they come out softer than clicked.** Three gullies
down the designed ridge's long east flank, each a frame dropping below the flank from 4 under the crest, deepest
halfway and gone at the foot, kept narrow by full-height frames 2 blocks either side. Planned 3.0, 4.5 and 2.5 deep,
they lie 1.5, 2.0 and 1.0 below the same ridge without them at the median, 4, 4 and 2 at their deepest, over about half
the flank.

![The designed ridge's east flank with three gullies planned in, close, from the north-east](renders/design-ridge-gullies-close-ne.png)

**Seen as triangles, Alpine Mining II is a few large facets on the plain ground and many small ones where it turns.**
The plan shows the 150-vertex TIN over the bare ground, and between z 100 and 160 the loft's frames with a click at
every edge they cross: few on the valley floor, many over the mountains (`../scripts/night_tin_view.py`).

![Alpine Mining II as 150 triangle vertices over its bare ground, the main road in red; the loft's frames between z 100 and 160 with their clicks at the triangles' edges](renders/tin-plan-150.png)

![The same TIN flat-shaded, seen from the south-east: the back mountain upper left, the lake end lower right](renders/tin-poly-150.png)

![300 vertices, flat-shaded](renders/tin-poly-300.png)

**A mountain is seated in the land by a loft going round it, and by hills of their own nearby.** The apron is one
loft of 31 radial frames, each from a point on the mountain's flank, a little under halfway up, out to the floor 9
to 15 blocks beyond its foot, with a click between on a concave foot slope; ordered round the mountain and closed.
The steepest step up to the mountain from the ground beside it falls from 5 blocks (p90) to 2, and the mountain's
footprint widens from 2,640 to 4,546 columns.

**Three hills of their own stand apart from it,** each a loft of five frames tapering into the ground under it, so the
mountain does not rise out of a flat plain (`../scripts/night_loft_design.py`, `ridge-integrated`).

**An apron with gaps creases.** With frames dropped wherever the outer click fell off the board, 22 of 40 were kept
and the loft spanned the gaps with long flat facets; pulling the outer click back inside the board keeps 31 and the
crease goes.

![The gullied ridge on its own, rising out of the plain](renders/design-ridge-alone-close.png)

![The same ridge with a loft round it and three hills of their own nearby](renders/design-ridge-integrated-close.png)

**Look:** `tin-loft-tin-150.png` beside `sections-4x5.png`. Does the triangulated rebuild keep what you liked in the
5-click one, without the shards?

**Look:** `design-ridge-gullies-close-ne.png`. Should a gully on a mountain be deeper and cut sharper than a loft makes
it, and would you then brush it rather than loft it?

## The third pass: terraforming by design with stacked lofts

**A loft only adds, so a landscape is a base loft with others stacked on it, and a dip is planned into the base.**
This pass built a design lab on one road and its land to the board's edge (`../scripts/night_loft_design.py`), then
rebuilt Alpine Mining II's green half from its road in six to seven lofts and scored it against the real ground
(`../scripts/night_amii_sections.py`). Roads are now two blocks of granite on a bed of ground, not a column of path,
and the views are `pgmvox.read.render.iso`.

**Three findings matter most.**

- **A cliff that sits inside terrain is a loft of its own plane, and the ground is lofted against its edges.** A plane
  of two-click frames, the ground lofted on from its top edge, keeps a face 9 blocks deep at the median. The same
  cliff clicked into the base's frames comes out as single steps.
- **Gullies come from the loft's spacing.** Frames running down a slope every 5 +- 2 blocks, two of them 3 below the
  hillside, cut those two gullies 2.3 and 4.0 deep and leave the rest smooth. Notches clicked into frames across the
  slope vanish, because the respacing spreads an 11-click frame's points 14 blocks apart.
- **Alpine Mining II's half comes back to a block in six lofts with 9 to 15 clicks a frame; a peak needs 9.** With 5
  clicks the back mountain is gone; one more loft stacked on the mountain alone brings it back to y 61 of 63.

### The base, and what can be stacked on it

| design | how it was lofted | what the readbacks say |
|---|---|---|
| the base | one loft of 37 frames, road to edge, 3 to 5 clicks | 0 spikes, 0 overhangs, no wall at the road |
| a dip lofted afterwards | frames below the finished ground | 0 columns lowered |
| a dip planned into the base | the hollow clicked into the base's frames, 9 deep | floor y 15 under a rim of 22 |
| a cliff in the base's own frames | the base's clicks raised 11 east of a line | the face: single steps (median 1) |
| a cliff as its own plane | two-click frames, foot and top, then the ground from its top | the face: median 9, least 6; its top joins flush |
| the same, tapered | height and the ground above fading over 12 blocks each end | the face 8 in its middle; 1-block steps across its ends |
| a mountain, cosine bell | 5 to 25 frames x 5 to 25 clicks | never over its highest click; a round cone |
| a mountain, designed | a curving ridge, two summits, a saddle, steep west, a shoulder east | 9 x 11 clicks find both summits; 5 x 7 finds one |

**A stacked loft that stops leaves a wall unless it tapers.** The first cliff's ground above it ended square at both
ends and read as a table; tapered over its last 12 blocks, the steepest step across its ends is 1.

**A smooth mountain did not fall apart within the plugin's 50 clicks a frame.** From 5 frames x 5 clicks to 40 x 49,
no loft rose above its highest click and none left a spike. A narrow peak, 38 high over 12 blocks, is rough at any
count (half its steps are multi-block), and jitter of +-3 on its clicks changed nothing measurable. More frames only
flatten a round top (flat-top columns 1 to 10); the bell reads as the cone the author rejected on G, the ridge does not.

![The base: one loft from the road to the board's edge, its frames as fire](renders/design-base-frames.png)

![A cliff clicked into the base's frames: no face](renders/design-cliff-in-base.png)

![A cliff as its own plane, the ground lofted on from its top, tapering at both ends](renders/design-cliff-tapered.png)

![A dip planned into the base: a loft cannot take one out afterwards](renders/design-dip-planned.png)

![A designed mountain stacked on the base: a curving ridge with two summits, 9 frames x 11 clicks](renders/design-ridge-9x11.png)

![The cosine bell for comparison: a round cone](renders/design-mountain-5x9.png)

### Gullies

| gullies | depth | held 2+ deep | width |
|---|---|---|---|
| notches in frames across the slope, 11 clicks | 0.0 to 0.5 | 0% | — |
| the same notches with 40 clicks a frame | 1.7 to 2.0 | 20 to 80% | 3 to 4 |
| frames down the slope every 6, alternately +-2 | 3.5 | 88% | 7, every 12 blocks: a washboard |
| two placed: frames every 5 +- 2, two of them 3 low | 2.3 and 4.0 | 80% and 95% | 4 and 5; elsewhere 0.0 to 0.7 |

![Gullies from spacing, everywhere: a washboard, standing on the base with a step at its foot](renders/design-gullies-ridges.png)

![Two gullies placed, the hillside rising out of the base](renders/design-gullies-placed.png)

### Alpine Mining II's half, lofted again from its road

**Six lofts, the road's two sides in three stretches each, frames every 4 blocks clicked where the real ground
breaks.** The answer key is the bare ground, river channel and house foundations included; the error leaves the
foundations out (`renders/sections-readings.txt`).

| frames, clicks | clicks in all | error mean | within 1 | back mountain, y 63 prom 60 | the peak at (-47, 151), y 54 prom 19 |
|---|---|---|---|---|---|
| every 4, up to 3 | 352 | 2.7 | 47% | gone | y 54 prom 48 |
| every 4, up to 5 | 568 | 1.8 | 60% | gone | y 54 prom 19 |
| every 4, up to 9 | 939 | 1.2 | 73% | y 59 prom 53 | y 54 prom 19 |
| every 4, up to 15 | 1,334 | 1.0 | 82% | y 59 prom 53 | y 55 prom 20 |
| every 4, up to 25 | 1,639 | 0.9 | 83% | y 60 prom 54 | y 55 prom 20 |
| every 8, up to 9 | 474 | 1.5 | 69% | gone | y 54 prom 19 |
| every 12, up to 9 | 317 | 1.8 | 61% | gone | y 51 prom 14 |
| the 5-click base and the mountain stacked on, 15 clicks | 703 | 1.8 | 62% | y 61 prom 54 | y 54 prom 19 |

**The lofted ground is smoother than the real one at every count.** Its curvature p90 is 1.3 to 1.5 against the real
ground's 1.7, and its grooves 18 to 23% against 24%. The real ground carries what came after the loft: the river, the
houses' foundations, the boulders brushed on.

**With few clicks, the slopes stripe along the frames.** At 5 clicks the render shows ridges running with every frame
down the slopes; the groove reading does not see them (20% against 24%), so this one is read by eye.

![The answer key: Alpine Mining II's bare ground, the green half](renders/sections-truth.png)

![Lofted again: six lofts, frames every 4, up to 15 clicks](renders/sections-4x15.png)

![Lofted again with up to 5 clicks: the back mountain gone, the slopes striped along the frames](renders/sections-4x5.png)

![The 5-click base with the back mountain lofted onto it as a seventh loft](renders/sections-stacked.png)

### What needs the author's eye

**Look:** `design-cliff-tapered.png`. Is a cliff lofted as its own plane, the ground lofted against its top, how you made
the walls in the mountains, or did you loft the ground first and the face against it?

**Look:** `design-gullies-placed.png`. Are these gullies, or do yours run deeper and narrower than two frames 5 blocks
apart can make?

**Look:** `sections-4x15.png` beside `sections-truth.png`. Where does it still read as lofted rather than as your map?

**Look:** `design-ridge-9x11.png`. Is a ridge with two summits and a shoulder a peak you would loft, and would you loft it
in one loft or as a base and a summit stacked on?

## The second pass, after the author's rulings

**The second pass read the author's five building screenshots into coordinates and grids.** It built a block
renderer and a set of readbacks, lofted Alpine Mining II's own ground again as an answer key, and rebuilt the board
twice, area by area the second time.

**Three findings matter most.**

- **Arceon's loft spaces every frame's points evenly along it, so a cliff clicked close to the road inside a long
  frame melts.** A click 2 out and 5 up rises 2 blocks per block in a frame running 30 blocks to the board's edge, and
  4 per block as its own two-click loft. That is why the author makes walls with few points.
- **One loft over two areas bridges them.** All the cliffs' faces lofted together drew a line of 18 pillars across the
  valley between two cliffs on opposite roads; lofted one cliff at a time, the board has 2 spikes.
- **A river clicked on its banks tunnels wherever the ground between two knots is higher than the spline.** The carve
  stops at the spline's height: 142 columns of water under a roof with knots on the bank, one with knots 2 above it.

### What the author's screenshots say

**The work-in-progress main path is the final main road.** The top-down screenshot, rectified by its slab's corners
and placed on the final world, puts 89% of its road pixels within 2 blocks of a final road block, and 93% of its
centre line. The slab is one half, z -26 to 199. The angled screenshot's second path is the secondary road, 52% within 2.

![The top-down WIP screenshot's main path on the final world: dark red where it lies on a final road block, bright red where it does not; white its centre line, yellow its knots](renders/wip-topdown-on-final.png)

**Read as one curve, the main road turns 24.4 degrees per 10 blocks and changes side 2.5 times per 100.** Split by
width, Alpine Mining II's road blocks are 6,120 columns 3 or more wide (the road tool) and 563 narrower (the brushed
small paths). Walked from the back to the middle, the main road is 353 blocks, 98% on road blocks, with a knot every
9.3 blocks within a block (`renders/amii-mainroads.txt`).

**The screenshot after the loft and before the river is the green half, seen from its long side.** Alpine Mining II's
bare ground, rendered as blocks from yaw 135, puts the back mountain, the second peak, the two monuments and the lake
loop where the screenshot has them.

![Left: the author's screenshot after the loft and the road tool, before the river. Right: Alpine Mining II's finished bare ground as blocks from about the same side](renders/amii-view-beside-screenshot.png)

**The fire particles show what a frame is.** Between two roads, each frame is one smooth sag from the far road's edge
down to the near road's, a few clicks, the frames side by side every few blocks and roughly square to both roads. On
a mountain wall a handful of frames climb steeply from the road and fan out, and the rails run along the wall.

![The fire particles of the first screenshot pulled out: frames between a road standing in the air and the road on the slab](renders/fire-between-roads.png)

![The second screenshot: a wall in the mountains, a few frames fanning up from the road, the rails running along the wall](renders/fire-mountain-wall.png)

### The loft lab: Alpine Mining II's own ground as the answer key

**The lab lofts the north bank of Alpine Mining II's main road again, z 60 to 205, with every click taking the real
ground's height.** The road is laid through the knots read off the world, stacked down. Each case is one change from
the frames every 4 blocks with up to 5 clicks where the ground breaks, and is read against the real ground and by every
readback (`renders/lab-readings.txt`).

| case | error, mean | within 1 | ditch / wall at the road | overhangs | overshoot columns |
|---|---|---|---|---|---|
| 2 clicks a frame | 1.6 | 56% | 6% / 10% | 0 | 301 |
| 3 clicks | 2.0 | 58% | 9% / 12% | 0 | 821 |
| 5 clicks | 1.0 | 80% | 10% / 35% | 0 | 583 |
| 8 clicks | 0.7 | 89% | 7% / 42% | 0 | 320 |
| 5 clicks, frames every 2 | 0.7 | 87% | 8% / 32% | 0 | 490 |
| 5 clicks, frames every 8 | 0.8 | 85% | 9% / 27% | 0 | 644 |
| 5 clicks, frames every 12 | 1.1 | 72% | 11% / 17% | 0 | 693 |
| mistake: frames square to the road, crossing on bends | 1.1 | 73% | 7% / 23% | 0 | 780 |
| mistake: the first click a block off the road | 1.0 | 83% | **37%** / 2% | 0 | 557 |
| mistake: no -d | 1.0 | 80% | 10% / 35% | **5,011** | 583 |

**Three clicks is worse than two.** With three, the middle click is respaced to the frame's halfway point, which moves
from frame to frame with the ground, and the rail through those points swings: 821 columns stand outside their frames'
heights, against 301 with two.

**The readbacks catch the mistakes they were built for.** A first click a block off the road leaves a ditch along 37%
of its edge; no `-d` leaves 5,011 overhanging columns. Frames square to the road cross on its bends and overshoot in
780 columns, a third more than frames kept apart.

**Even clicks were not worse than clicks at the breaks in the lab (0.6 against 1.0).** With heights taken from real
ground, even spacing has nothing to repeat. On the boards, frames at an even spacing did not show a repeat at that
spacing either; the ground beside every road repeats at 13 to 16 blocks, as Alpine Mining II's does (0.31 to 0.42).

![The answer key: Alpine Mining II's bare ground on the north bank of the main road, house foundations still in it](renders/lab-truth.png)

![Lofted again with 5 clicks a frame, every 4 blocks; the frames in yellow](renders/lab-breaks-5pt-every4.png)

![The same against the answer key: red too low, blue too high (6 blocks full)](renders/lab-breaks-5pt-every4-error.png)

#### Cliffs

**A cliff stands when its face is its own loft, or when the long frame's clicks are spread evenly enough that the
respacing cannot move them.** The face rise is the steepest step within 6 blocks of the road, per frame; the top is the
share of columns 4 to 10 out within a block of the cliff's top click.

| cliff | face, blocks of rise per block | top within 1 | grooves |
|---|---|---|---|
| clicked inside one long frame (2 out, 5 up, then 3 more to the edge) | 2 | 76% | 20% |
| the same with -p | 1 | 74% | 19% |
| one long frame, clicks every 4 to the edge | 4 | 89% | 23% |
| not the plugin: the clicks kept where made | 5 | 85% | 23% |
| layered: a two-click face, then a loft from its top | 4 | 100% | **92%** |

**The layered cliff's top is grooved: 92% of its single steps run down the slope, against Alpine Mining II's 30%.** Its
top clicks vary by a block from frame to frame over a gentle 30-block run, and the loft keeps every difference as a
furrow. Variety belongs inside a frame, not between neighbouring frames that disagree.

![A cliff clicked inside one long frame: the face melts into a slope](renders/lab-cliff-one-loft.png)

![The same cliff as its own two-click loft, the ground lofted on from its top](renders/lab-cliff-layered.png)

### The path rule, again

**A walked path matches the main road where pushed knots could not.** The rule pushing knots off a line changes side
3.5 to 5 times per 100 blocks at best. A walk whose heading turns 2 to 4 degrees per block for 20 to 50 blocks, then
flips, steered into its waypoints, gives 22.4 degrees per 10 blocks (24.4), p75 39.8 (39.2), 2.5 changes of side per 100
(2.5) and a knot every 12 blocks (9.3). It circled its waypoints until its bend faded near them.

### The boards: what each fix changed

**Board 4 lofted each road's side in one long loft; board 5 lofts area by area.** Each row is one fault the readbacks
found, its cause, and what the fix did to the reading (`renders/b4-readings.txt`, `renders/b5-readings.txt`).

| fault, as read | cause | fix | reading before / after |
|---|---|---|---|
| the main road crossed the valley | the walk wandered 20 blocks off its legs | the roads keep 12 off the valley's line | road edges wall 36% / 33% |
| the river dry in 35 of 124 samples | knots at the design height, the ground higher | knots clicked on the bank | dry 35 / 3; overhangs 357 / 54 |
| the water's top rose 11 times downstream | the carve leaves a block more water here and there | cleared to the lowest top so far | rises 11 / 0 |
| the lake drained near the inlet | that cleanup ran into the lake | it stops at the lake's edge | river end y 3 / 8 |
| the river a separate body from the lake | the lake filled before the river was carved through it | the river first, then the lake | joins: no / yes |
| the river's mouth 2 below the lake | the lake filled only its own footprint | the lake floods what joins it below its level | mouth y 6 / 8 |
| 18 spikes in a diagonal line across the valley | all cliffs' faces lofted as one loft | one loft per cliff | spikes 18 / 2 |
| 142 columns of roofed water | the carve stops at the spline's height | knots clicked 2 above the bank | roofed 142 / 1 |
| road edges 24% wall where no cliff was decided | frames climb from the road's edge | a shoulder click at the road's height | 24% / 10% |

**Two things the readbacks could not tell apart: even frame spacing and cliffs clicked inside long frames, on the
board.** The board's few cliffs move the whole-board numbers by a point or two; the lab's cliff table is where that
difference shows.

![Board 4, the first rebuild: long lofts along each road, frames to the valley running diagonally](renders/b4-author-frames.png)

![Board 5 from above: every frame drawn as the plugin's fire particles, area by area](renders/b5-areas-frames.png)

![Board 5's roads as ribbons in the air with the frames as fire, looking west as the author's first screenshot does](renders/b5-areas-fire.png)

![Board 5 built, from the side of the author's screenshot](renders/b5-areas-view.png)

![Board 5, the band between the roads close up](renders/b5-areas-between.png)

![Board 5, the back mountain lofted as a fan of frames](renders/b5-areas-mountain.png)

#### Board 5 against Alpine Mining II

| | Alpine Mining II | board 5 |
|---|---|---|
| road edges flush / one step / ditch / wall | 64 / 26 / 5 / 5 | 50 / 23 / 1 / 26 (10 at decided cliffs) |
| spikes | 0 | 2 |
| single steps among steps / grooves | 84% / 30% | 82% / 23% |
| fightable: whole land / the middle / path columns | 31 / 94 / 50 | 40 / 63 / 46 |
| median height across, edge to edge | 30, 27, 25, 26, 30 | 30, 28, 28, 32, 40 |
| cliff groups (whole map against one half) | 72, drop 9 | 11, drop 10 |
| river: rises downstream / joins the lake / roofed water | — | 0 / yes / 1 column |

### What needs the author's eye

**Look:** `b5-areas-fire.png` against your first fire screenshot. Do the frames between the roads sit and sag the way you
clicked them, or are they still too many or too regular?

**Look:** `b5-areas-view.png` against your screenshot after the loft. The east side's lofts climb in tall smooth faces;
should a side that high be cliffs layered against the road, or a slope with a shoulder?

**Look:** `lab-cliff-one-loft.png` against `lab-cliff-layered.png`. Is the layered one your wall, and does its grooved top
match what you remember, or did you smooth tops with more clicks?

**Look:** `b5-areas-mountain.png`. Is a fan of six frames from the road to the peak how you would loft the back mountain,
or did you loft it against a ridge line first?

**Look:** your road in the first fire screenshot stands in the air as a ribbon. Did you run `//road` without `-d` and
let the loft fill under it, or stack it down first?

### What I assumed

- **Arceon's loft respaces each frame's points evenly along its length,** as the brief's pseudocode says; every cliff
  finding rests on it, and one test in game settles it.
- **The river's bank test reads the ground before the cut,** as in the first night.
- **Clicks above the bank cost nothing:** knots 4 above it carve 4 more columns than knots 2 above it.
- **The levelling of the river and the lake's flooding are a person's cleanups, not the plugin;** both are their own
  steps in the journal.

### What it is made of

| script | what it does |
|---|---|
| `night_mainroad.py` | Alpine Mining II's road blocks split by width, its main road as one curve |
| `night_wip.py` | the WIP screenshots rectified onto the final world |
| `night_amii_view.py`, `night_fire.py` | the screenshot after the loft placed; the fire particles pulled out |
| `night_blocks.py` | the block renderer for frames drawn over blocks, and `studio_iso`, pgmvox's iso over the placeholders |
| `night_read.py` | the readbacks: spikes, seams, overhangs, coverage, overshoot, repeat, waviness, grooves |
| `night_amii_texture.py` | Alpine Mining II's bare ground by those readbacks |
| `night_loft_lab.py` | the loft lab against Alpine Mining II's own ground |
| `night_board4.py`, `night_board5.py` | the two rebuilds and their mistakes |
| `night_loft_design.py` | the design lab: a base and the lofts stacked on it, cliffs, dips, gullies, peaks |
| `night_amii_sections.py` | Alpine Mining II's half lofted again from its road in six lofts, scored |
| `night_amii_tin.py` | the ground as a TIN, frames clicked at its edges, and the shard reading |
| `night_tin_view.py` | the TIN drawn: in plan over the bare ground with the frames, and flat-shaded |
| `night_layout.py` | the board's places and both knot rules (`meander_knots`, `bend_knots`) |
| `pgmvox/ground/arceon.py` | the spline, `//road`, `//river`, the loft, the boulder brush, the block journal |

## The first night (superseded where the second pass says so)

Made unattended on 2026-12-02 to 03, on branch `claude/dtm-landscape-study`, following `../NIGHT-BRIEF.md`. Placeholders only:
terrain, path, water and markers. Every number here comes from the scripts in `../scripts/night_*.py`, and the full readings are
in `renders/*.txt`. `index.html` is this text with the pictures inlined.

**Three findings matter most.** The order is the shape: with the same heights, terrain lofted round laid paths keeps 6,112
road columns on top, and terrain made first buries all but 1,714 of them. A knot every 8 to 14 blocks, pushed 1.5 to 4.5 off
the line, turns as much as Alpine Mining II's main road, but changes side too often. And two of Arceon's tools as the
brief describes them disagree with the author's own measurements, which says how the plugin really behaves.

### What was built

**The board is Alpine Mining's footprint made even: 94 across and 512 long, one half turned 180 degrees about a 2x2 centre.**
Alpine Mining measures 93 x 513 (`renders/amii-measures.txt`); an even size is what a 2x2 centre needs. Only the half
z 0..255 is built, and the other half is its turn, `(x, z) -> (-1 - x, -1 - z)`.

**The places and their heights come from Alpine Mining II's.** The spawn is at (-36, 30, 165), dug into the slope under the
back mountain. The hill monument is at (-22, 40, 186), 24 blocks from the spawn. The river monument is at (6, 24, 104), about
70 from it. The back mountain peaks at y 63 in the corner and the middle lake lies at y 8; all of these are in `night_layout.py`.

**The steps run in the author's order, each through the block journal.** The order is base, roads, lofted sections, gap
fill, lake, river, cave, sprayed paths, markers. Each step returns a diff: blocks placed and cleared per material, the box,
the change in the walked surface, new steep columns, and blocks left with air under them.

### What I learned

#### The path

**Correction, after the author's reading (`../night-feedback.md`): the night's road read-back was wrong.** It split
Alpine Mining II's main road into pieces and counted brushed small paths and an offshoot as roads, so the numbers in the
row "6 roads of 40+" describe fragments. Split by width and walked from the back of the map to the middle, the main road
is one curve of 353 blocks, 98% of it on road blocks (`renders/amii-mainroads.txt`).

**Against the whole main road, the knot rule turns rightly and bends both ways too often.** Measured off rastered blocks
through the same skeleton, three seeds turn 20 to 26 degrees per 10 blocks, against the main road's 24.4. They change
direction 4.3 to 6.0 times per 100 blocks, against the main road's 2.5. The same waypoints with no knots between turn 16.1
with 2.2 inflections, and on the built board 3 and 5 degrees per 10.

| | turn per 10, median | p75 | inflections per 100 | sinuosity | knots per 100 blocks |
|---|---|---|---|---|---|
| Alpine Mining II, the main road, one curve | 24.4 | 39.2 | 2.5 | 1.7 | 11 (one per 9.3) |
| Alpine Mining II, 6 fragments of 40+ (withdrawn) | 26.4 | 34.1 | 4.3 | 1.3 | 9.8 |
| knot rule, seed 0 / 1 / 2 | 20.2 / 26.4 / 25.2 | 28.0 / 32.8 / 37.6 | 4.5 / 4.3 / 6.0 | 1.1-1.2 | about 10 |
| waypoints only (G's sweep) | 16.1 | 26.1 | 2.2 | 1.1 | 3-4 |

**The rule, stated so it can be checked.** Between waypoints a knot falls every 8 to 14 blocks, which is Alpine Mining II's
spacing (median 10, p25 8, p75 16). Each inner knot is pushed square off the leg by 1.5 to 4.5 blocks, on one side for one or
two knots, then the other, fading to nothing at a waypoint. Heights come in shelves: 60% of the intervals are level, and the
rise is spent in the rest.

**A road's measures are stable under rastering, so smooth splines and world blocks can be compared.** Alpine Mining II's road
R6, fitted to 13 knots, turns 22.1 degrees per 10 as a spline and 23.4 rastered and read back, against 22.4 off the world. The
pipeline adds about a degree.

![Paths on the flat before any terrain, knot rule seed 0: yellow knots, cyan spline, red road 5 wide (main, east) or 3 (spurs)](renders/exp-flat-0-meander.png)

![The same waypoints with no knots between: the long even sweeps the author called half-moons](renders/exp-flat-0-sweep.png)

![Alpine Mining II's bare ground with its roads split by width: red 3+ wide, green brushed paths; white, each half's main road as one curve with its fewest knots in yellow](renders/amii-mainroads.png)

#### The terrain round the path

**Path first and terrain first give different boards from the same heights.** In `first`, the same section heights are laid
as landforms with no road in them, and the roads are laid after with `//road -d`. Of 6,112 road columns, 1,714 are still on
top, and the main road has ground 3 or more above it along 78% of its length. Lofted round the laid roads, every road column
stays on top.

![Terrain first, roads laid after with -d: most of the road is under the landforms (the knots show where it should be)](renders/board-first-meander-v3-top.png)

**A road inside a section that is not one of the section's frames ends up in a slot.** In v1 the back section was lofted from
the board's edge to the river, ignoring the enchanting road and the hill road inside it. Ground 2-4 off those roads stood 11
and 8 above them, along 95% and 100% of their length. Made frames in v2, and given level shoulders in v3, the enchanting road
reads +3 at the median.

**Lofted roads now sit in their ground like Alpine Mining II's.** The same measure on both: the ground 2-4 off a road against
the road's own top.

| | median | 3+ below | 3+ above |
|---|---|---|---|
| Alpine Mining II | +1 | 4% | 18% |
| loft v1 | +1 | 4% | 25% |
| loft v3 | 0 | 4% | 17% |
| membrane v3 | 0 | 3% | 6% |
| terrain first v3 (the road columns still on top) | 0 | 11% | 5% |

**Ground above a road beside it is not a cut.** A fifth of Alpine Mining II's road length has ground 3 or more above it on
one side, and the night's notes read that as roads cut into slopes. The author has withdrawn it: the terrain was lofted after
the road and along it, so where ground stands above a road, it was lofted up from the road's edge.

**The middle needed a decision, and the numbers showed it at once.** v1 lofted a bowl round the lake, 38% fightable in the 40
blocks either side of the centre line against Alpine Mining II's 94%. v2 lofted the shores level with the roads, which gave 67%.
The membrane variant reaches 77%.

| % fightable (slope 1/4 or less) | Alpine Mining II | loft v1 | loft v3 | membrane v3 | first v3 | loft, sweep roads |
|---|---|---|---|---|---|---|
| whole land | 31 | 29 | 36 | 38 | 39 | 37 |
| the middle | 94 | 38 | 69 | 77 | 65 | 80 |
| path columns | 50 | 49 | 54 | 61 | 54 | 58 |
| within 12 of the hill monument | 31-34 | 33 | 24 | 14 | 14 | 24 |
| within 12 of the river monument | 36-38 | 26 | 29 | 24 | 12 | 65 |
| within 20 of the spawn | 15 | 12 | 10 | 17 | 18 | 11 |
| fight patches, % of land | 29 | 28 | 34 | 37 | 38 | 35 |

**The board is a trough, as Alpine Mining II is.** Median heights across the map, edge to edge, run 33, 29, 27, 29, 33 on loft
v3, against Alpine Mining II's 30, 27, 25, 26, 30. Alpine Mining, the counter-example, is a crown.

**The lofted board has a third of Alpine Mining II's cliffs.** Over the whole board, loft v3 has 26 groups of 4+ steps
(median drop 8, largest 15), and the membrane 14. Alpine Mining II has 72 (median drop 9, largest 32). Its rock outcrops were
brushed with stone boulders after the loft, which no variant here does yet.

**The back mountain is one mass, not a mountain with lesser peaks.** Its upper half covers 7,011 columns on loft v3, against
2,349 for Alpine Mining II's back mountain. Alpine Mining II has five peaks of prominence 5 or more per half and the board two.
The back section's frames give it one crest line, so it can make only one ridge.

**The journal's "loose" count found a bug in the loft.** The loft's `-d` filled down only from a column's highest sample, which
left 9,198 blocks of air under the v1 surface. It now stacks down at each sample, as the plugin does, and loose is 0.

![Loft v3 from above: yellow road knots, the loft frames in one colour per section, the river knots as cyan squares, the cave knots as orange rings](renders/board-loft-meander-v3-top.png)

![Loft v3 across the map at seven places: grey terrain, red road (stacked to the floor by -d), blue water](renders/board-loft-meander-v3-sections.png)

![Loft v1, the first try: the bowl in the middle, the enchanting and hill roads in slots, the river undercutting its banks](renders/board-loft-meander-v1-sections.png)

![The membrane variant: the same frames' heights pinned, the rest solved smooth; smoother than any loft and with fewer cliffs](renders/board-membrane-meander-v3-top.png)

#### The river

**A river clicked below its banks undercuts them.** In v1 the river's knots were at the heights the layout gave them, below the
lofted banks. The carve cleared air only up to the knot's height and left 523 overhanging columns over the channel, one of
which read as a peak of prominence 17. Clicked on the highest ground within 3 of each knot, as someone standing on the bank
clicks, the overhangs fall to 30.

**Read live, the river's bank test gives G's ditch; read off the ground before the cut, it gives Alpine Mining II's river.** The
plugin fills water while the ground one block outside the channel and one block up is solid. Testing that against the world
as earlier samples left it stops the water two blocks over the bed: a V-ditch with a little water at the bottom. Testing it
against the ground before the cut fills the channel to the land.

| `//river water 3 7`, decline 1, clicked on the bank | width | depth | bank above water 1/3/6 out | banks with a step of 4+ |
|---|---|---|---|---|
| Alpine Mining II | 6 | 4 | 1/3/3 | 19% |
| bank test read live | 4 | 2 | 1/5/6 | 17% |
| bank test read before the cut | 8 | 5 | 1/2/2 | 12% |
| the same, decline 2 | 6 | 5 | 1/2/2 | 4% |
| the same, `2 4` instead of `3 7` | 6 | 4 | 0/2/2 | 4% |

**Decline 2 or start and end 2 and 4 gives Alpine Mining II's width.** The author's recorded command was `//river water 3 7 -n`
before the first river was redone (`AMII-MAKING-OF.md`, #17-#19). The kept river's settings are not in any screenshot.

![The river across at five places per setting: live bank test (left), then read before the cut at four settings](renders/exp-river-sections.png)

**The river ends short of the lake.** Its last knot, (6, 9, 30), lies on the lake's shore, so the carve stops a few
blocks before the water. The author's ruling is that it runs into the lake, and that its knots only fall.

**The river cuts 305 road blocks where it passes under roads, which is where bridges go.** It is carved after the roads, as in
the making-of, so the diff of the river step names every crossing.

#### The boulder brush

**The brief's pseudocode makes the brush half the size the author measured.** On flat ground, scaling the icosphere to
1.2 x size/2 sprays a band 3 wide at size 3. Scaling it to 1.2 x size sprays exactly 7, which is the author's "about 7". All
v3 runs use 1.2 x size.

| band width on flat ground | size 1 | size 2 | size 3 |
|---|---|---|---|
| radius 1.2 x size/2 (the pseudocode) | 1.0 | 1.4 | 3.0 |
| radius 1.2 x size | 1.4 | 5.0 | 7.0 |

**The cave points the same way.** `/brush boulder 0 3 3 3` along the cave's spline, a click every 2.75 blocks, carves a passage
1.8 wide and 3 high at the pseudocode's scale. At 1.2 x size it is 6.2 wide and 5 high, against Alpine Mining II's largest
cave at 4.8 wide and 6 high. Both versions can be walked from mouth to end.

**On slopes the sprayed band is narrower than on the flat.** Over the knoll's flanks size 3 sprays 4.7 wide at 1.2 x size,
because the surface leaves the sphere's slice. The surface mask keeps every sprayed block on the top layer: none is buried.

![Sprayed paths over the knoll, sizes 1-3 (columns), pseudocode scale (top) and 1.2 x size (bottom); yellow is the flown curve](renders/exp-spray.png)

**My cave runs under the main road with a roof one to three blocks thick.** Its knots follow the road from the river monument to
the spawn, so the passage lies in the road's embankment and breaks the surface at 197 columns. The diff names it, and the
plate shows it.

![The cave from above (footprint black) and unrolled along its spline (carved air pale, road red, terrain grey)](renders/exp-cave.png)

#### The journal

**A river's banks must be judged above its water.** Counting only solid blocks, the journal read the whole channel as new steep
ground, 784 columns. Reading water as the walked surface leaves 54, which are the banks.

**The roads' own "new steep" is an artefact of the order.** A road laid with `-d` on bare floor is a wall until the loft
reaches it. How a road sits at the end is read by the fit table above, not by the road step's diff.

### What needs the author's eye

**Look:** the knot rule's roads on the flat (`exp-flat-0-meander.png`) against the sweep (`exp-flat-0-sweep.png`). Does seed 0
meander the way you click, or do its bends come too evenly?

**Look:** loft v3 (`board-loft-meander-v3-top.png`) against the membrane (`board-membrane-meander-v3-top.png`). The membrane has
better numbers and fewer cliffs. Which reads more like terrain you would loft?

**Look:** the river plate (`exp-river-sections.png`). Is the second column your river, and should the board use decline 2 or
`2 4` for Alpine Mining II's width?

**Look:** does Arceon's boulder brush at size 3 spray 7 wide on flat stone, as the tables say, or 3 wide as the brief's
pseudocode does? One click on flat ground settles it.

**Look:** the back mountain in `board-loft-meander-v3-sections.png` (z 236). Should one section's frames carry two crests, or
should the mountain be two sections?

**Look:** the middle at z 20 in the same plate. Is level ground at the lake's height what you mean by a clear middle, or should
it step?

### What I assumed

- **The bank test reads the ground before the cut.** Nothing in the brief says which; I chose it because it matches Alpine
  Mining II's river and the live reading reproduces G's ditch.
- **The boulder's radius is 1.2 x size.** Chosen from the author's 7-wide band and the cave's size, against the brief's
  pseudocode.
- **The noise is a seeded gradient noise of the plugin's wavelength and amplitude,** not OpenSimplex with its seed.
- **Places and heights are mine,** read off Alpine Mining II's: the spawn at y 30, monuments at 40 and 24, the lake at 8.
- **The section frames are clicked by me,** stated as data in `night_board.py` with the intent of each section beside it.
- **Spurs are `//road` width 3 and lanes are sprayed at size 2,** following the brief's advice for a board of this size.
- **The small paths on Alpine Mining II could not be measured whole:** no mushroom cap or hardened clay is left on its top
  surface. Its narrow stretches read 1.0 wide by their granite share alone.

### What it is made of

| script | what it does |
|---|---|
| `pgmvox/ground/arceon.py` | the spline, `//road`, `//river`, the loft, the boulder brush with masks, the block journal |
| `night_layout.py` | the rectangle, the places, the river's knots and the knot rule |
| `night_board.py` | every board variant, its frames, its readings and journal |
| `night_experiments.py` | river settings, brush sizes, the cave, paths on the flat |
| `night_terrain.py` | the reference measures over any surface |
| `night_compare.py` | Alpine Mining II read by those measures |
| `night_roads.py`, `night_measure.py` | Alpine Mining II's roads read back to knots; its river, paths and caves |
| `night_page.py` | this file to `index.html` |

**The earlier session's commits were verified, not redone.** The road read-back re-run here reproduces `roads-numbers.txt` byte
for byte, and the tool test passes. Twice a brief commit had deleted `arceon.py` and the night scripts, because two scheduled
runs were writing to the branch at once; they were restored from `77e35cb3`.
