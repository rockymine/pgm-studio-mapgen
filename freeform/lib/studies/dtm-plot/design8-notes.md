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
