# Reflection: the stepwise lofted terrain, looked back on

## Report of the reflection session (3 December)

**All four tasks of `REFLECTION-BRIEF.md` are done, one commit each, on branch `claude/dtm-reflection`.** Nothing
was merged, nothing written to pgmstudio.de, no world written and no textured render made; every picture is a
height-line map or pgmvox's isometric render.

| task | what was done | the measurement | open first |
|---|---|---|---|
| 1. write-up | this document: the method, its history design by design with each design's checks run at its own commit, the comparison, the combination, the bot question | stamped noise doubles steps of 4+ (23 to 45); fed to the mesh, 23 to 30, ground over 45° 3.6% to 6.9%, caves, mouths, rocks and seam unchanged | §6, `renders/design16-combine/mesh/iso-se.png` beside `none/iso-se.png` |
| 2. clean-up | `pgmvox.ground.stepwise` (12 modules, a function per step, no rebinding, nothing from the studies) and `boards/design14.json`, `design16.json` | `scripts/prove_boards.py`: every block hash, stage hash and check line identical, 29 lines for 14 and 87 for 16 | `boards/README.md` |
| 3. explorations | an island turned 20°, a plateau behind a stepped cliff with a low meadow, a stepped pit, all as board files | the cliff's middle 4, 3, 2 from its foot; the pit's sides 4, 3, 2 on three sides and 1-2 on the walked side; the island's seam 5 places off by 1, none by 2 | §10, `renders/explore/*/iso-se.png` |
| 4. finishing | design 16 painted by angle, depth and material, 21 trees, one house | cuts from the board's own slope reading: grass under 30°, dirt to 45°, stone above | §11, `renders/design16-finished/none/iso-se.png` and `village.png` |

**The answer to the author's question: the ways combine, at the mesh and not after it.** The lofted steps keep the
ground a player walks; noise landforms may own the ground nobody laid, if they enter as mesh points (§6). About two
fifths of design 16's surface is clicks a bot could repeat; the mesh is the three fifths that is not (§7).

**What needs the author's eye, in order.**

1. The combined board, `renders/design16-combine/mesh/iso-se.png`: do these read as mountains standing on the land?
2. The stepped cliff and the pit, `renders/explore/height/iso-nw.png` and `renders/explore/pit/iso-se.png`.
3. The finish's dirt stripes along the height lines on the mesh's slopes (§11), and whether grass should end nearer 35°.
4. Two colouring faults the clean-up found in the old scripts (§8): the seat's blocks are coloured as flat area and
   the crest line's as floor. Fixing either changes design 16's hashes, so the package keeps them for now.


## 1. What the method is

**The stepwise lofted method builds a board the way the author lofted Alpine Mining II by hand: the path first, the
places on it, then the land outward from them.** One continuous main path is laid with the path tool. The flat
places (spawn, monument, village, the middle) are lofted as fabrics at the path's height. Small two-click lofts run
out from the road's edge (the first pass), mountains are given as crest lines, and a mesh of points on everything
laid fills the rest. Caves, rocks, water and painted side paths come last.

**Every step is a function of what the steps before it made, and that is the whole lesson of designs 7 to 10.** A
loft starts from the blocks a neighbour actually laid, a far click lands on a flat area's real rim, and the mesh takes
its points from every laid edge at its real height. The author's verdict on design 10 was that "each step ignores what
the steps before it made" (`design8-notes.md`, the walk of design 10), and designs 11 to 16 are that sentence turned
into rules.

**Each stage keeps its own colour of wool in the world and in the pictures** (`design11.STAGES`), so a fault on the
finished board names the step that made it. The table of steps is in `REFLECTION-BRIEF.md`, *The method as it stands*.

## 2. How it came about

**The method grew out of three failed ways of making a board, each rejected by the author on the ground.**

| stage | dates | what was tried | the author's ruling | file |
|---|---|---|---|---|
| plot rounds 1-2 | 1-2 Dec | layouts A-F as plans of areas | every area weighed; a void gap in the middle; gaps, stairs, alignment | `round1-feedback.md`, `round2-feedback.md` |
| layout G | 2 Dec, 02:00 | a whole landscape from noise forms, roads cut in, a river | "almost as if you didn't listen": no clear path, stamps recognisable, a cone peak, rims and ditches where roads cut the forms | `round3-feedback.md` |
| the night study | 2-3 Dec, night | Alpine Mining II read back; the author's screenshots; loft lab; night designs 1-6 | roads are never cut into slopes; the land is lofted after the road and along it; few points make a face, many smooth; plateaus are spanned as fabric | `NIGHT-BRIEF.md`, `night-feedback.md`, `AMII-MAKING-OF.md` |
| the stepwise protocol | 2 Dec | one step at a time, the author judging step n beside n-1 | "a tool set that shows in numbers what the author tells by eye" | `STEPWISE.md` |

**Designs 7 to 9 taught the seam.** The author marked seven seams in lapis on design 7 and showed how to fix one:
short frames clicked on the blocks that are there, all in the same direction (`design7-feedback.md`). Design 8 planned
the flat areas first; the author's hand edits on it changed 1,931 of 15,040 columns, and design 9 learned enough of
them to come within 1 block on 85% of those columns, from 71% (`design8-notes.md`).

**Design 9's walk gave the method its first step.** The author laid six lofts in lapis to show how the land should
start: a band of short two-click frames from the road's edge, laid along the road, a ring of short frames round each
flat area, and a loft spanning wherever two lofts meet. "The bigger a loft, the more mistakes it brings down the line;
small ones keep control" (`design8-notes.md`, the author's account of the six lapis lofts).

## 3. Design by design, 10 to 16

**Each row is one design: what changed, the feedback that settled it, and the numbers its script prints.** The
numbers are taken by running each design at its own commit with the textured renderer stubbed out; the commands are
in §12. Steps are counted between neighbouring columns off the road; "slim strips" are noodles of one stage 1-2 wide.

| design | commit | what changed | settled by | printed checks |
|---|---|---|---|---|
| 10 | `286aa653` | the land from the road outward in small two-click lofts, rings round bent flat areas, meetings spanned | design 9's lapis lofts | steps of 2+ 730, 656 after the fixes; straight creases 169, then 143; flat land 12%; mean distance to the author's lapis lofts 1.97 (design 9: 1.24) |
| 11 | `589cbcc8`-`09042680` | the first pass with far clicks on what is there; no crowding (far 3, road 2.5, none cross); a frame in every bay; no frame under 3; frames at the edge aim 4 past it; a flat area joined by a run of frames or none; stage colours; crests and the mesh | design 10's walk: the band one width everywhere, rings lofted over ground already there | after the mesh: steps of 2+ 237, of 4+ 0, slim strips 13; 76 first-pass frames, 50 at the band's distance, 12 on a rim, 6 in a bay, 5 past the edge |
| 12 | `73a6e156` | a different board from 11's steps unchanged; basins as low points in the mesh; a lake | whether the steps carry to a new board | steps of 2+ 139, of 4+ 5, slim strips 7, water 288 columns |
| 13 | `1e0a38e8` | every flat area seated (the first pass's last 3 blocks graded to the rim); basins as bowls; the road bends several ways; the road's two sides differ; far clicks climb at most 0.8 a block and never land behind the last | the author's look at 12: 17 steps of 2-4 along the monument's shelf, triangles showing in the basins, one kind of bend | steps of 2+ 148, of 4+ 4 (the monument's float alone), slim strips 5, water 366; the road turns 26.5° per 10 blocks and changes side 2.5 times per 100 (Alpine Mining II 24.4 and 2.5) |
| 14 | `65093fcd`-`cc0e4f5d` | a small board (60 by 72, Frog Pond's half); only the main path laid, the rest painted on; the middle a symmetric section laid first, the road through the centre point, the mesh seeing the other half; the middle at the road's own top | the sizes of Minuyo's smallest maps; the author's rule that side paths are sprayed, not laid; the line along the middle in design 7 | steps of 2+ 52, of 4+ 4, slim strips 3; the seam: 11 places differ from their turned copy by 1, none by 2; the road meets itself |
| 15 | `5f6bc236` | where a cave can begin on design 13's finished board | the author's caves marked on design 7 | 9 columns, 3 places, 2 near a place: lofted land rises too gently for 3 blocks of rock over a passage |
| 16 | `fe807314`-`2545bd06` | a large board with its caves planned into the layout: mouth faces laid with the flat areas, cover points in the mesh, winding passages of varying size, rooms, a loop; rocks with the plugin's boulder brush, `-a` on slopes, strays trimmed, rocks apart | design 15's finding; the author's rules on caves and rocks; the author's walk of 16 (draping left corner blocks) | see below |

**Design 16 prints the most checks of any design, and they are all green but two.** Steps of 2+ 655 and of 4+ 124
with its rocks, 278 and 23 on the land without them; slim strips 11; water 113 columns. The seam has 4 places off by
1 and none by 2, and 6 of the road's 7 columns go on across. The road turns 22.2° per 10 blocks and changes side 1.5
times per 100.

| cave | length | headroom least (median) | width | rock over the roof, least | holes to the sky |
|---|---|---|---|---|---|
| A | 76 | 4 (5) | 3.6-7.5 | 2, at (39, 54) | 0 |
| B | 175 | 4 (5) | 3.6-8.0 | 3 | 0 |
| B, the branch | 23 | 4 (5) | 3.6-4.5 | 4 | 0 |
| B, the loop | 30 | 4 (5) | 3.3-4.1 | 4 | 0 |

**The two that are not green: cave A has 2 blocks of rock over its roof at one place, and 7 cover points lie under
laid ground.** Both are printed by the script as warnings: the cover the mesh could give is short where the course
runs under the first pass by mouth A1 (four points), under the monument's shelf, by mouth B1 and under the branch
(one each). The 25 rocks stand as 25 footprints 2 to 3 blocks apart, every wall mouth's way in stays walkable, and
mouth B2 is seen from 6 of 11 places on the road beside it.

## 4. Where it stands, in numbers

**Read by the study's own terrain score, the lofted boards are far smoother than Alpine Mining II, and the smoothness
is the method's limit.** `scripts/score_terrain.py` reads bare ground off the road and the water. The rows for
Alpine Mining II, layout G and designs 7 and 8 are from `renders/score-terrain.txt`; the rest were read the same way
for this write-up.

| board | steps of 2+, per 1,000 pairs | straight creases, per 1,000 | flat land | coherence | ground over 55° |
|---|---|---|---|---|---|
| Alpine Mining II | 69 | 19 | 5% | 0.20 | 29% |
| layout G | 131 | 20 | 7% | 0.55 | 29% |
| design 7 | 21 | 12 | 8% | 0.13 | 2% |
| design 8 | 18 | 9 | 13% | 0.07 | 1% |
| design 12 | 4.6 | 5.1 | 10% | 0.07 | 0.0% |
| design 13 | 5.4 | 6.5 | 14% | 0.04 | 0.0% |
| design 14 | 6.5 | 4.2 | 12% | 0.13 | 0.0% |
| design 16, bare ground | 10.2 | 2.2 | 15% | 0.16 | 0.3% |

**Every measure the author has ruled on moves the right way from G to 16.** Steps fell from 131 per 1,000 pairs to
5-10, straight creases from 20 to 2, streaks (coherence) from 0.55 to under 0.2, and flat land rose from 7% to 15%.

**The one measure that moves the other way is steep ground, and it is the one the author keeps naming.** Alpine
Mining II has 29% of its bare ground over 55°; design 16 has 0.3%, and 3.6% over 45°. Its mountains are one-block
crest lines the mesh draws ramps up to, which is why the author finds the studio better at proper mountains and why
peaks, flat areas and lakes all come out one shape and size.

## 5. The three other ways terrain is made here

**The studio's noise maps, the recent pgmvox boards and the Fire and Ice rebuild each do one thing the lofted method
cannot.** The facts below come from a digest written for this session from the sources named in each row.

| | the studio's grounds, themes and hills | the latest pgmvox boards | the Fire and Ice rebuild |
|---|---|---|---|
| sources | pgm-studio `docs/tools/sketch.md` (the modifier stack), `src/PgmStudio.Geom/Relief/` | `BOARDS-BUILT.md` (22 Oct), `freeform/lib/boards/chantry-gill/scripts/terrain.py`, `analysis/freeform-vs-studio/experiment/` | branch `claude/compassionate-cerf-fg7m17`, `sketches/fire-and-ice/study/README.md`, `LESSONS.md` |
| how the ground is made | drawn shapes with heights, then an ordered list of modifiers each inside a mask: Hill (`rise·(1−e^power)`), Ridge (`rise·(1−e²)` with a wandering foot), Butte, Spire, Scarp, Canyon, River, Lake, Roughness and 12 more | heights in numpy: a base of fbm noise, a highland band cut into nine pieces like a puzzle (+5 to +28), eased tops, then a layer document for water, paint, carves and soil | the author's hand-built half read back as ordered lines lofted into a ruled mesh; agents then designed the missing middle and cover under a gated kit |
| better than the loft at | mountains with width, shoulders, plateaus and talus from six numbers; rivers and lakes that settle their level; exact symmetry; paint by slope band; editing in a browser | variety of height and shape in the highlands; water, levels, carves and slope paint in one document; seconds per change | being measured against a real author: 3 of 18,801 blocks off by more than 1; the author's density (10-13 points per 100 square blocks) and steepness by material (mountains 50°, floor 17°); basins and glacier tongues as lofts |
| worse at | nothing reads a laid path: no step seats land against a road's edge, as the first pass does; Roughness is noise, and the author's ruling elsewhere is "no noise" | no laid path either; fbm everywhere, which the author called "extreme noise" on layout G; not a sequence of clicks | it fills slots in an existing map, so it has no path-first order, no caves, rocks or water |
| author's word | "a little clunky" (the studio's Abbeymoor, 10 Oct) | the pgmvox Abbeymoor "won the author over"; Chantry Gill lowered from y 40 to 18 as too tall | five variants accepted; "lines that follow the feature beat dense cross-sections" |

**The studio's modifiers are pgmvox's landform functions ported to C#, so a noise mountain can be tried on a lofted
board without the studio.** Mound, Hollow, Level and Roughness came from `pgmvox/document/layers.py` and thirteen
others from `pgmvox/ground/landform.py` (pgm-studio `docs/tools/sketch.md`, *The modifier stack*). The experiment in
§6 uses the studio's own formulas from `Landforms.Ridge` and `Modifiers.MoundChange`.

**The lofted method is better than all three at one thing: the land answers the path.** No other way here seats
ground against a road's edge, gives a bay its own frame, or makes a cliff by the road from few clicks and a meadow
from many. The night study found that Alpine Mining II's roads are never cut into slopes because the land was lofted
after them, and only this method reproduces that order.

**Fire and Ice is the nearest relative and has the measure this method lacks.** Its `variants/compare.py` reads
points per 100 square blocks and the tilt by material against the author's own terrain. Design 16 has 277 loft clicks
and 35 road knots against 15,040 columns, about 2 points per 100 before the mesh. The author's density of 10-13
shows the method leaves most of the board to the mesh where the author would have clicked.

## 6. Combined, or its own setting?

**The question: can noise mountains stand on the lofted board, or is the loft a setting of its own?** It was tried
on design 16 with `scripts/combine16.py`. The studio's Ridge runs along each of design 16's five crest lines, one with
a plateau's flat top and one sharper. Four studio Hills (two peaked, one rounded, one a small plateau) stand on unlaid
ground.

**The noise may touch only ground the mesh or the crests made, faded in from 3 to 10 blocks away from anything
laid.** It stays off the road, the flat areas, the first pass, the middle, the cave faces and the lake, and fades out
toward the seam. It runs after the mesh and before the single blocks are evened, so tidying, caves, rocks, water and
painted paths all run on the combined ground and print their checks.

**Two ways of combining were measured.** *Stamped*: the landforms are added on top of the finished mesh, in a stage
colour of their own (green wool). *Fed to the mesh*: the same landforms become mesh points every 2 blocks at the
mesh's own height plus the landform's, so the triangles carry them. A control run with the hook in place and nothing
added gives design 16's checks line for line.

| | design 16 | stamped: ridges | stamped: hills | stamped: both | fed to the mesh: both |
|---|---|---|---|---|---|
| columns raised (most, mean) | — | 1,112 (9, 3.1) | 487 (9, 3.6) | 1,575 (9, 3.3) | 402 points (up to 8 over the mesh) |
| bare land: steps of 2+ | 278 | 764 | 435 | 913 | 521 |
| bare land: steps of 4+ | 23 | 44 | 24 | 45 | 30 |
| slim strips | 11 | 12 | 13 | 13 | 9 |
| single blocks evened | 9 | 13 | 12 | 17 | 13 |
| steps of 2+ per 1,000 pairs | 10.2 | 28.1 | 16.0 | 33.6 | 19.1 |
| ground over 45° | 3.6% | 7.4% | 5.3% | 9.0% | 6.9% |
| ground over 55° | 0.3% | 2.2% | 0.9% | 2.8% | 1.3% |
| coherence | 0.16 | 0.06 | 0.13 | 0.05 | 0.01 |
| seam: off by 1 / by 2+ | 4 / 0 | 4 / 0 | 4 / 0 | 4 / 0 | 4 / 0 |
| caves: headroom, holes to the sky | 4, 0 | 4, 0 | 4, 0 | 4, 0 | 4, 0 |
| mouths walkable | 4 of 4 | 4 of 4 | 4 of 4 | 4 of 4 | 4 of 4 |

**Stamping works in numbers and fails the look.** The green landforms sit on the board's edges as lumps with steep
sides, the recognisable stamp the author named on layout G, and the steps of 4+ double from 23 to 45. A stamp knows
nothing of the triangles under it, so its foot meets the mesh along a line.

**Fed to the mesh, the same landforms read as mountains rising out of the land.** Steps of 4+ go from 23 to 30, not
45; coherence falls to 0.01, so nothing runs one way; slim strips fall to 9. Ground over 45° nearly doubles (3.6% to
6.9%), the board's back corner carries a real peak, and every check on caves, mouths, rocks and the seam is unchanged.
Pictures: `renders/design16-combine/mesh/iso-se.png` beside `both/iso-se.png` and `none/iso-se.png`.

**The answer is that they combine, at the mesh and not after it.** The lofted steps own the ground a player walks:
the path, the places, the band beside the road. Noise landforms may own the ground nobody laid, as long as they enter
the method where the mesh does, as points. That keeps the loft its own setting for the walked ground. It also gives
the studio's six-number mountain a place in the lofted order, the same place the crest lines have now.

**What this leaves undone.** Over 55° the combined board still has 1.3% against Alpine Mining II's 29%, so its
mountains are higher but not yet cliffs; a Butte or a Scarp fed the same way, or stepped cliffs of 4, 3 and 2 as the
author rules, is the next try. The noise here is pgmvox's fbm sampled on the half's own grid, which the turned copy
handles; carried to the studio it would be read at the drawn point, as the studio does.

## 7. How close it is to a bot playing it back

**About two fifths of design 16's surface is made by clicks a player could repeat, and three fifths is not.** Counted
off a run of design 16 with the plugin's functions wrapped, and the top block's stage counted over the finished board:

| step | in clicks | share of the top surface |
|---|---|---|
| the main path | 1 path, 35 knots (the half's and its turned copy's) | 7.1% |
| flat areas, middle, cave faces, first pass | 22 lofts, 124 frames, 277 clicks | 23.4% |
| rocks | 47 boulder-brush clicks for 25 rocks (the rest tried and moved, so a bot would undo them) | 7.9% |
| caves | 307 boulder clicks along the courses | under the surface |
| painted paths | 4 brush strokes, 145 columns | 1.0% |
| the mesh and the crests | none | 60.4% |

**The clicks follow the plugin where it matters.** The loft resamples by its spline's parameter as Arceon does, and
the boulder brush follows `RockBrush` and `IcoSphere` as their bytecode reads (`pgmvox.ground.arceon.rock`). The
path's noise is a seeded gradient noise of the plugin's wavelength, not its OpenSimplex.

**Five steps are not clicks at all.**

- **The mesh:** a Delaunay surface through points, eased by a Gaussian of 1 block. It has no tool in the game; a bot
  would set every column. The author's own way for this ground is lofts between laid edges and crests, and the Fire
  and Ice finding is that a few long lines along a feature carry it.
- **The seat:** the first pass's last 3 blocks before a flat area are cut or filled to the rim's height.
- **The tidy:** single blocks evened (9 on design 16) and stray rock blocks trimmed; a player does this by hand, and
  it is clicks, but nothing records them as such.
- **The caves' carving:** clicks, but of the old smooth sphere, not the plugin's rock; the brush with `-h`, or air as
  its material, is what a bot would use.
- **The water:** filled into closed basins below a level. In game it is a bucket or a fill per basin, close to a
  click but not one.

**To make the whole board playable back, the mesh is the one step to replace.** Its points could become lofts: frames
from each laid edge to the nearest crest, as the author lofted the back-east area of design 9, or Fire and Ice's long
lines. The combination in §6 points the other way, so the choice is the author's: a board a bot can repeat, or
mountains from noise.

## 8. What is open

- **Rivers** are still missing. Pits and planned height now have a way (§10), and the combination gives varied
  hilltops one (§6).
- **The 7 cover points under laid ground** on design 16 and cave A's 2 blocks of rock over its roof at (39, 54).
- **Design 14's committed height maps differ from a fresh run in 22 pixels**, because later steps shared with design
  16 changed after they were made; design 16's are identical.
- **Faults the clean-up found in the old scripts, kept so the proof holds.** The seat step's name contains "flat
  area", so its blocks take the flat area's colour and the tidy skips them; the crest line's step contains no "peak",
  so its blocks take the floor's colour. Each rock draws from seed 1000 plus its place in the list, so moving a rock
  in the list changes its shape. The seat reads only the flat stage, so the middle and the cave faces are never
  seated against. The full list, each found while porting and left as it is in the old scripts:

| where | what |
|---|---|
| `design11.py:88` | the seat's step name contains "flat area", so its blocks take the flat stage, and the tidy skips them |
| `design11.py:377` | the crest step's name contains no "peak", so the crest line's blocks take the floor stage |
| `design13.py:255-264` | the seat reads its mask from the flat stage only: the middle and the cave faces are never seated against |
| `design16.py:520`, `:658` | each rock draws from `default_rng(1000 + j)`; the `default_rng(162)` passed in is never used |
| `design16.py:600-605` | the hidden-mouth check names mouth B2 and the road's x 5 in the code, and its caller drops a line by position |
| `design16.py:160`, `:234` | `courses()` caches in a module global and adds the loop to `PASSAGES` as a side effect |
| `design14.py:68-75` | `resize()` rebinds the box on seven modules; `design13` and `design16` copied it at import |
| `design12.py:63` | `mesh_points` fails on a board with no basins (the package guards it) |
| `design16.py:574` | `min()` of an empty list when only one rock is placed (the package keeps it) |
| `design7.py:140` | a marker whose box reaches past the board's corner is dropped without a word |

- **A density reading** like Fire and Ice's (points per 100 square blocks, tilt by stage) would say how close a board
  is to the author's own hand.

## 10. Explorations

**Three boards were built from data with the new builder, each changing design 14's file only where the
exploration asks.** `scripts/explore_boards.py` writes `boards/explore-island.json`, `explore-height.json` and
`explore-pit.json`, builds them, and writes `renders/explore/<board>/` with a map per step, isometric views and
`checks.txt`. Two small additions to the package made them possible, and the proof of designs 14 and 16 still
matches line for line after both.

### A board that is not a rectangle

**The half board is a ten-cornered polygon turned about 20 degrees off the axes, an island in void.** Its side along
the seam runs from `[-26, 0]` to `[26, 0]`, symmetric round the centre, so its turned copy closes the island.

**Three things change for a polygon, and the path is not one of them.** The road, the places and the first pass
read no axis: the road runs diagonally across the island as easily as along a rectangle. What changes:

- **The first pass's aim at the edge** asks whether a column is inside the outline instead of inside the box
  (`first_pass(…, inside=…)`). On this island no frame reached the outline: 28 landed at the band's distance, 2 in
  bays, 3 across a flat area to the edge. A board whose road runs nearer its coast would aim past it as before.
- **The mesh's edge points** follow the outline, pushed 4 blocks past it, at heights given by the share of its length
  (`edges.outline`), where a rectangle has three lists, one per side.
- **The cut:** after the mesh, everything outside the outline is void, floor included, and the checks count no step
  against an empty column.

**The island passes the same checks as the rectangles.** Steps of 2+ 104 and of 4+ 14 on 4,716 columns of land,
no slim strip, the seam 5 places off by 1 and none by 2. The island's sides stand straight from the floor to the
ground; a coast that falls away (a beach, a cliff into water) is not part of the method yet.

### Height planned into the layout

**West of the road a plateau stands 9 above the cliff's foot behind a stepped cliff; east of it a low meadow lies 4-5
below the road.** Both are flat areas laid in step 2, so the first pass meets the cliff's foot and the meadow's rim
as it meets any flat area, and the mesh rises to high west edges and falls to low east ones.

**A stepped cliff has to be laid as one loft per riser and per ledge, each riser 0.3 blocks deep.** A loft through
all the rows rounded the steps into a ramp, and a riser a block deep split each step in two. Laid piece by piece, the
cliff's middle reads 4, 3, 2 from its foot exactly, and its lowered ends 3, 3, 3 and 3, 3, 2, so it does not just
end. Its foot needs a ledge of its own: without one, the road ran under the cliff and the drop was 6.

**From the road the meadow is reached by steps of 1, five in a row.** Over the board 26% of the land is over 30° and
4.5% over 45°, against 3.6% over 45° on design 16. The seam has 16 places off by 1 and none by 2.

### A pit

**A dry pit 9 deep where design 14's pond was, laid as rings with the flat areas: a floor, a riser of 4, a ledge,
3, a ledge, 2, the rim.** A ring is a flat area whose frames are closed rings of 16 clicks. It needs `"fill": false`,
the second addition to the package, because a flat area otherwise fills the hole inside its outline.

**Measured across it, the pit's sides step 4, 3, 2 from the floor on three sides, and 1-2 on the side facing the
road.** On that side each ring's riser is halved, so the pit can be walked into from the painted path that reaches
it. Its floor is at 6, the land round it at 13-15.

**What the three say about the method.** Height and pits plan in the same place the caves did, with the flat areas,
before the first pass. The loft makes clean steps only when each step is its own loft, which is also how the author
clicks a cliff: "few points make a face".

## 11. Design 16 finished

**Design 16 is painted by angle, depth and material, with 21 trees and one house, by `scripts/finish16.py`.** It
writes no world. The pictures are pgmvox's isometric renders in the blocks' own colours, since the game's textures
live on the author's machine: `renders/design16-finished/none/iso-se.png`, `iso-nw.png` and `village.png`, and
`mesh/` for the board with the landforms fed to its mesh.

**The cuts come from the board's own slope reading, as the `pgm-board` skill asks.** Read as the studio reads slope
(Horn's gradient over a window of 2), design 16's land is 13% under 10°, 44% at 10-19°, 22% at 20-29°, 13% at
30-39°, 6% at 40-49° and 2% steeper. Grass ends at 30°, dirt with coarse dirt half and half runs to 45°, and stone
with andesite and at most 30% cobblestone is above. Under grass or dirt lie 3 blocks of dirt, then stone.

**Where the author's own Alpine Mining II recipes are known, they are used.** The road is granite, polished granite
and hardened clay in cells of 4 (making-of #24); the painted paths mushroom cap, granite and hardened clay (#41); the
lake's bed gravel, cobblestone, andesite, dirt and coarse dirt in cells of 3 (#23). The rocks are stone, andesite and
cobblestone.

**Trees are two species, 17 spruces and 4 oaks, placed by rule.** Pines go by the lake's shore first, as the author
planted Alpine Mining II, then groups of two to five on open slopes under 26°. None stands within 4 of a path, on a
flat area, a cave face or the middle, or with its crown in another's. The house is 7 by 5 of spruce planks between
spruce log corners on the village's flat area, its door west toward the painted path's end.

**How the stage colours relate to the paint: the stage says what a column is, the angle says what it is covered
with.** Only the road, the painted paths, the rocks and the lake's bed are painted by stage. Every other stage is
painted by its slope, and the share each gets reads back what the stage made:

| stage | columns | grass | dirt | stone |
|---|---|---|---|---|
| flat areas | 606 | 98% | 2% | 0% |
| the middle | 108 | 100% | 0% | 0% |
| first pass | 2,734 | 91% | 6% | 3% |
| mesh | 9,159 | 77% | 18% | 3% |
| crests | 801 | 59% | 28% | 14% |
| cave faces | 381 | 12% | 58% | 30% |

**The steepest stages are the crests and the cave faces, and the first pass is nearly all grass.** With the
landforms fed to the mesh, the mesh's stone share rises from 3% to 9% and its grass falls to 65%, which is the
combination's mountains showing in the paint.

**What needs the author's eye.** The dirt band shows on the mesh's slopes as stripes along the height lines, where
each terrace's riser reads over 30° and its tread under it; a wider window, or a cut nearer 35°, would calm it. The
trees are simple shapes, not the corpus's, and the house is a placeholder for a style from the studio's presets.

## 12. How the numbers were taken

**Every number in this document comes from a script in `scripts/` run with the textured renderer stubbed out and no
world directory.** The textured renderer and the build server are on the author's machine. Each design was also run
from an export of its own commit, so §3 records what the design printed when it was made.

- `python combine16.py none|crests|ground|both|mesh`: §6, written to `renders/design16-combine/<variant>.txt`.
- `python build_board.py ../boards/<board>.json` and `python prove_boards.py`: the boards as data (task 2).
- `python explore_boards.py`: §10. `python finish16.py none|mesh`: §11.
- `python score_terrain.py`'s `measure`: §4 and §6.
- Stage shares and click counts: §7, by wrapping `road`, `loft`, `boulder` and `rock` in a run of design 16.
