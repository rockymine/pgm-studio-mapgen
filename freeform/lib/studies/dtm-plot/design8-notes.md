# Design 8 — the first look, and G against designs 7 and 8 in numbers

## The author's first look (from the renders, 2026-12-02)

- **Fewer obvious flaws than before.** The monument's side looks good.
- **Three dramatic seams by the larger building area, the back-east:**
  - one running straight beside the path
  - one straight ahead of the spawn
  - one at the map's edge

## The three seams found and fixed

| the author's seam | where | what made it | seam columns before → after |
|---|---|---|---|
| beside the path | x 24..28, z 112..129 | the building area's west edge: a straight side of its skirt standing 2-4 above the land toward the road | 46 → 14 |
| at the map's edge | x 44..46, z 104..129 | the same skirt running into the board's east edge | 32 → 8 |
| ahead of the spawn | x 13..24, z 144..145 | a straight frame line in the back-east land | 12 → 1 |
| (not named) the west terrace's edge | x 1..5, z 111..122 | the terrace's skirt against the land by the road | 24 → 5 |

**The fix frames now end on the board's edge row** where the far side lies off the board; before, no frame was laid
there at all. **Along a flat area's edge, a fix frame is as long as the step needs** (twice the step plus 2): a step
of 3 or more is ramped at about 1 in 2. Longer frames everywhere were tried and dropped, since the broad flat ramps
of two-click frames make straight creases of their own (steps 480, creases 146).

Over the whole board, steps of 2+ between neighbouring columns fall from 496 (the version the author saw) to 397,
and straight crease columns stay at 94 (96).

## G, design 7 and design 8 against Alpine Mining II (`renders/score-terrain.txt`)

| | steps of 2+, per 1,000 pairs | straight creases, per 1,000 | streaks (coherence) | flat land | ground over 55° | road turn per 10 | road changes side, per 100 |
|---|---|---|---|---|---|---|---|
| Alpine Mining II | 69 | 19 | 0.20 | 5% | 29% | 24° | 2.5 |
| layout G | 131 | 20 | **0.55** | 7% | 29% | 19° | 1.5 |
| design 7 | 21 | 12 | 0.13 | 8% | 2% | 30° | 2.6 |
| design 8 | 18 | 9 | 0.07 | 13% | 1% | 28° | 2.7 |

**A score of closeness to Alpine Mining II ranks the boards backwards:** G 72, design 7 58, design 8 47. Alpine Mining
II's bare ground is rough by design: mountains, boulders, house foundations and its river. G matches its 29% of steep
ground by accident, with road cuts and vertical river faces. A score against one map cannot tell a designed cliff from
a fault, so it is kept as a record of what not to do.

**The measures whose direction the author has ruled all rank the boards as the author does,** G, then 7, then 8:
streaks (0.55, 0.13, 0.07), steps (131, 21, 18), straight creases (20, 12, 9), flat land (7%, 8%, 13%). The roads of 7
and 8 turn and change side as Alpine Mining II's do; G's half moons turn least and change side least.

**The one measure pointing the other way is steep ground: 1-2% on the designs against Alpine Mining II's 29%.** The
lofted land is soft, with no real peaks or cliffs. The author's rule from the night study is that the loft makes a
soft, connected base and steeper mountains are stacked on it; designs 7 and 8 have the base only.

**The flat share is a comparison between these boards only.** Read here, Alpine Mining II has 5% flat land; the night
study read 15% over a different mask.

## The author's walk of design 8 (2026-12-02, 19:08–19:39)

On the finished board. Transcript: `pgm-buildlog/voice/2026-12-02_190829/voice-placed.txt`; edits in the build log
`2026-12-02_190732` (about 790 blocks placed and 710 broken by hand, eight lofts, gold where something is wrong).
Places are on the board, z 0 the middle, east +x.

- **"Overall this already improved a lot."**
- **The village shelf (x -44..-16, z 40..55) is ringed by a 3-block cliff.** It has to come down a lot; going into it
  from the village path the author expected it to be flat. The seam there still exists, probably from the loft's
  direction: it would have to be lofted from the path toward the shelf. Gold marks the seam at x -18..-16, z 43..46.
- **The east shelf (x 28, z 58) is flat enough,** but the wall beside it is too vertical.
- **The monument is still not placed properly. "Never do that again, please."** A destroyable floats: the studio's
  generator floats it 3 to 5 blocks over the ground, 4 by default (`pgm-studio/docs/pgm/destroyables-and-cores.md`,
  DT3; OB22 caps it at 12). Designs 7 and 8 set it on a pedestal.
- **The spawn's surroundings got worse:** a ditch (gold, x -26..-22, z 144..150), a line, single blocks, a hole, an
  obvious seam. Something blocks the path there. Move the spawn a little; a hill is missing beside it.
- **Tiny artifacts everywhere the fixes ran:** one-block holes and single blocks standing out. The author fills the
  holes and removes the blocks by hand; most come from the loft's direction.
- **A repeating pattern and a straight line near the back-west mountain (x -46, z 144):** broken up by continuing the
  mountain's shapes.
- **Kept as they are:** a section at x -46, z 60 ("looks interesting"); the long hillside at x 17..20, z 90..96 reads
  very flat from afar, which is not a mistake. A split line lofted into it would give the hill two faces.

**How the author touches up (from the log):** the larger sections still with the loft (`/loft s 1 -d`), some lofted in
lapis first to see them and then replaced with stone (`//replacenear`); the rest by hand, turning a staircase into a
curve, filling one-block gaps, removing blocks that stand out.

## The author's hand edits, read from the saved world (`scripts/edits8.py`)

**1,931 of 15,040 columns changed (13%), by +5 to -4:** 1,006 raised, 925 lowered. Drawn in `renders/design8/edits.png`.

| kind | columns | of what the generated board had |
|---|---|---|
| one-block holes filled | 72 | 124 holes |
| single blocks taken down | 63 | 117 single blocks |
| reshaped | 1,796 | — |

| reshaped area | columns | blocks added / removed | what had made it |
|---|---|---|---|
| the village shelf and round it, x -47..-12, z 24..59 | 555 | +311 / -813 | the village shelf and its skirt; the west land by the middle |
| the back-east building area, x 7..46, z 109..155 | 414 | +396 / -72 | its shelf and skirt; the east land at the back |
| the spawn and round it, x -36..-8, z 137..159 | 244 | +208 / -126 | the spawn shelf and skirt; two of my seam fixes |
| four of my seam fixes (z 77..87, 101..120, 145..159) | 207 | +20 / -242 | the fix lofts: ground piled where it was not wanted |
| the east shelf's wall at the board's edge, x 44..46, z 49..65 | 44 | 0 / -119 | the east shelf's skirt |

- **The village shelf came down from 19 to 16,** the height of the village path where it reaches it at x -15. The
  generator had let the path climb onto a shelf 2-3 higher, and its fixes stay off the flat areas, so the cliff round
  the shelf could not be ramped from the inside: that is why it survived two rounds.
- **The monument: a pillar of three obsidian, its bottom 4 above the ground (ground 23, obsidian 27..29), air under
  it.** The pedestal is gone.
- **The spawn pad moved 4 blocks west,** and the ground west of it was built up.

## Design 9: those rules, and how close it comes (`scripts/design9.py`, `closeness9.py`)

**Taken over:** the floating monument; the village shelf at 16 with the path running level onto it; the spawn pad 4
west on the same shelf; a cleanup pass after the fixes that fills a one-block hole (1+ below three of its four
neighbours) and takes down a single block standing 1+ above three. World: `dtm-design9`, one copy per step in one line.

| against the author's edited board | design 8 | design 9 |
|---|---|---|
| on the 1,931 columns the author edited: exact / within 1 / mean difference | 0% / 71% / 1.45 | 18% / 85% / 1.03 |
| on the columns the author left alone: exact | 100% | 93% |
| the village shelf, mean difference | 2.33 | 1.27 |
| the spawn shelf, mean difference | 0.59 | 0.38 |

**A rebuilt board cannot carry 1,931 hand edits.** Moving the spawn's whole shelf west was tried and dropped (its
difference rose to 2.04). The back-east raise and the undone fixes are not learned as rules yet.

## The author's walk of design 9, and the lofts the author laid to show how (2026-12-02, 19:57–20:09)

Transcript: `pgm-buildlog/voice/2026-12-02_195733/voice-placed.txt`, 51 sentences; lofts read from the build log
`2026-12-02_195433`. **"Not yet acceptable."**

- **Fixed:** the monument's area; the east side at z 62; the spawn's corner has improved.
- **Still wrong:** the village keeps its seam, a vertical wall and blobs inside: "your loft is wrong from the start".
  Beside the road at the back-east (x 4, z 112) the land is very vertical: "it seems you didn't start your loft at the
  edges of the path". Missing curves, everything straight; a noodle shape running on to the board's edge (x 40,
  z 121..149); a vertical wall at x -19, z 157; a straight line at x -42, z 142.
- **Straight lines of 15 to 20 blocks could be measured.**
- **Traced back on step 4 (the flat areas and skirts):** the next step did not take the flat areas' corner points,
  which would have given a smooth transition; two lofts were laid without accounting for where they meet (the spawn's
  and the west terrace's, z 141..147); the back-east area is too rectangular: its corners should be pulled out, with
  high points imagined where the land rises.

**The author's lofts, laid in lapis on step 4 (all `-d`):**

| where | frames × clicks | how |
|---|---|---|
| round the village shelf | 7 × 2 | each frame from the shelf's rim (y 16-17) out 3-6 blocks to the land (y 18-21), the frames going round the shelf in order |
| the village's west side | 4 × 2 | the next ring out, from y 22-27 to 25-30, laid against the first |
| beside the road on the climb, z 54..97 | 9 × 2 | each frame from the road's edge out 4-10 blocks and 4-5 up; the frames follow the road |
| beside the road at the back-east, z 106..121 | 4 × 2, twice | from the road's edge, 4-6 out, 4-6 up |
| the back-east slope, z 114..134 | 6 × 2-4 | frames from the road side up the slope |
| where the spawn's and the terrace's lofts meet, z 141..147 | 3 × 2, then 3 × 2-3 | spanning the meeting |
| the back-east area, z 123..160 | 8 × 2-5 | frames across the whole area from the road side (y 27-31) up to high points at its far side (y 35-37) |
| the west land on the climb, z 59..84; west by the middle, z 28..43 | 4 × 3; 5 × 2 | across, a few clicks |

**What the lofts say, together:**

- **The land starts at the road's edge.** The first loft on each side is a band of short frames, each from the road's
  edge a few blocks out and up, laid along the road.
- **A flat area joins the land by a ring of short frames from its rim outward,** in order round it, not by loops
  through its corners. The next loft out is laid against that ring's outer edge.
- **Where two lofts would meet, a loft spans the meeting.**
- **A large area is lofted across its whole width from the road side to high points on its far side,** not as a
  rectangle with a skirt.

## The author's account of the six lapis lofts

1. **The village: small on purpose, mostly two-click frames, its clicks on the corners of the lofts already there.**
   The bigger a loft, the more mistakes it brings down the line; small ones keep control. It does not go all the way
   round the shelf: the entrance into the pit still holds design 9's failed first loft, left unfixed.
2. **Between the two bowls: a ridge.** A small loft of mostly three-click frames spans the shortest distance between
   the shapes already lofted in the stone, then joins the path, following it exactly.
3. **Along the path, in two lofts,** following the path exactly, each frame's far click on a block of the terrain
   already there: a smooth loft all the way.
4. **The spawn's corner, where design 9's lofts collided and made the wall.** Lofted across, it no longer has the steep
   walls the spawn had, nor those the village had before the first fix.
5. **The far side of the path: the straight edge comes from the first loft of that flat area.** The flat area needed a
   kink, a bend, so there are fewer straight lines. Long straight lines, about 50 blocks or more, should be found and
   rounded off afterwards, as a hand would place blocks to curve them.
6. **The largest loft, the back-east: it worked, with shortcomings, because it is so large.** Better: strictly
   two-click frames along the path again, as in the first, each setting the angle of the ground beside that stretch (a
   wall here, flat there), making one tilted sheet of fabric; the smaller area left behind it filled later.

**The author's approach never gives the vertical walls design 9 made for itself.** The other side of the road was left,
since lofting it means deciding where the mountain ridge runs, and the generated mountain ranges already look good.

## The author's walk of design 10 (2026-12-02, 20:31–20:42)

Transcript: `pgm-buildlog/voice/2026-12-02_203154/voice-placed.txt`, 25 sentences, walked step by step from step 3.

| step | where | the author |
|---|---|---|
| 3, places and heights | the village | **its height was set too high from the start:** the village's marker stands at about 19 while its floor is 16, so the difference was built in before any loft |
| 4, flat areas | the village | **the shelf's slope does not run the way the path's does:** its height lines should follow the path's |
| 4 | by the monument, z 86..93 | the gap is big enough for a larger piece of fabric; a hill appears where the connection is flat |
| 4 | x 4, z 140 | **"here everything goes wrong"** |
| 5, the land along the road | x 12, z 72 | a high point is already there and has to be considered; prone to a vertical wall: go further out and strictly two clicks |
| 5 | x 3, z 131 | **the band is the same width everywhere;** a tiny section left beside it should have been filled, and now pokes out |
| 6, the rings | x 7, z 112..124 | **a new loft that did not consider the loft already there:** a seam and a vertical wall |
| 7, the rest of the land | x 31, z 143 | **a ridge that was not there before, a hole, a seam, a pizza slice: "you're ignoring what was there already"** |
| 7 | x 40, z 118 | extremely noisy, a nose running down |
| 8 to 10 | x 17, z 72; x 10, z 110 | vertical walls that should never have happened |
| 10 | x 43, z 144 | the section is destroyed: a pit, things blocking the path |
| 10 | the village | **for the first time the bowl feels somewhat okay** |
| 10 | x -38, z 86; x 40, z 126 | the hill that gave the land beside the village character is lost; the area has degraded into noise, with a hole |

**The thread through all of it: each step ignores what the steps before it made.** The heights were set wrong before
the first loft; the band is one width everywhere whatever room there is; rings and the land beyond are lofted over
ground already there instead of from it.
