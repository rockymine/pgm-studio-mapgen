# DTM plot, round 2 — routes, new layouts, painting

Done on the evening of 2026-12-01 while the author was away, from the answers in `round1-questions.md`.

## How a player moves, as the route search counts it

| Move | Rule |
|---|---|
| walk | step up at most one block |
| drop | any height, free: the standard kit carries a water bucket |
| jump | a gap of up to four blocks (a sprint jump), landing at most one higher |
| bridge | across a build zone (the author's glass) at three times a walked block; across other void at four |

A route is kept while it costs at most twice the best, and only if it crosses different ground: under
60% of its 5-block squares shared with the routes before it. `scripts/board.py` does this for the
author's four plots, and `scripts/layouts2.py` for the new ones.

## The author's four plots (A–D), each half on its own

The middle of these boards is not built yet. Every plot's gold mark stands 11–20 blocks out, over void, so
a whole-board walk is mostly bridging, and the walk ratio (GO1) says nothing until the middle exists. Each
half is therefore read from **our spawn out to our front edge** (the ground nearest the turning point), and
**from that edge in to our monument**. Sheets: `renders/round2/board-<id>.png`; lists:
`renders/round2/routes-<id>.txt`.

- **A Forecourt.** Out of spawn there are two ways along the two raised spawn lanes (cost 45–46), and three
  that drop off the raised section's cliff onto the wings (62–66): the cliff is already a shortcut. In from
  the front, the monument stands **on** the front edge, so attackers reach it in 3. This is the forecourt
  idea taken to its limit, and the plot most in need of the height difference the author wants.
- **B Two lanes.** Four ways out and three in, all walked at one height (20). The routes differ in where they
  go, not in how they go: no drop, no climb, no bridge. This matches the author's note that B still lacks
  height.
- **C High approach.** Six ways out:
  - **out over the staircase wall, a free drop, and 2 blocks bridged (64)**: the fastest, as the author
    expected. A correction: this search walked *over* the wall's top at 28, because the plans store one
    height per column. The author's corner walkway runs at floor 20 **inside** the wall (plot-local x
    40–42, z 10–20, air from 21 to 25), which the plans cannot express. The real route is the walkway, and
    it is shorter still.
  - walking round the east side at 14–25 (72)
  - bridging the build zone (72–76)
  - the long way west (92)

  Six ways in, including down off the wall at 28. **The jump from the platform across the build zone does
  not work:** the narrowest straight gap is 8 blocks, from y 20 down to y 14, and a sprint jump carries
  about five even falling six.
- **D Two islands.** Three ways out: two walked, and one bridging 5 blocks of build zone. Six ways in, all
  walked at 20–24, between 47 and 64: the islands give several distinct ground routes rather than a change
  of height.

## Two new layouts, E and F (`renders/round2/new-E.png`, `new-F.png`)

Drawn with the round-1 rulings applied from the start. The middle is part of the layout, so the board is
whole and walked whole. Both pass every check:

| | walk ratio (3–4×) | platform | narrow ground | loose stairs | dead ends |
|---|---|---|---|---|---|
| E Split level | 3.8× | 15, monument centred | none | none | none |
| F Bowl | 3.9× | 25, monument centred | none | none | none |

- **E Split level.** The spawn terrace stands six up (26), with two ways out: west down a 5-wide stair to
  the monument's platform (20), or east onto a long high ledge (26) that overlooks everything and steps
  down to the middle. Attackers come down the west lane onto the platform, or along a sunken channel (14)
  that ends in a court beside the platform and climbs onto it by a 5-wide stair (from below). A 6-wide build
  zone between the ledge and the court lets them bridge in from above.
- **F Bowl.** The monument sits in a bowl six down (14), overlooked by the spawn terrace (26). Attackers come
  along either rim (20) and **drop** in, take the 5-wide stairs down, or bridge across a build zone from the
  middle. Defenders come down a 12-step stair from the terrace, or drop. A first draft left a one-block
  strip between rim and bowl, which players simply jump, so the rims now end in a six-block drop.

Both are built as whole boards, both halves and the middle, in the world `dtm-plot-r2-new`, registered on
the build server: `/map tp dtm-plot-r2-new`. E is at x 0 and F at x 100. Plain materials, solid to a bedrock
floor at y 0, glass for build zones, gold at the turning point.

## Painting

Two agents painted the author's four plots from the plans in `plans/` and the brief `PAINT-BRIEF.md`, one
as a temperate river valley and one as a cold highland. Their results are under `paint-temperate/` and
`paint-highland/`, with worlds `dtm-paint-temperate` and `dtm-paint-highland` on the build server. Both
are registered on the build server. Neither changed the layout. Both added 5-wide stairs up A's 5-block
cliff, made every column solid to bedrock at y 0, and gave every drop a face. C's corner walkway is open in
both: verified, 33 of 33 columns.

- **Temperate (river valley, late summer)** reads best. The grass carries patches of dirt and coarse dirt
  and worn tracks along the routes; the walls are weathered stone brick on rock; the lanes are oak and dirt
  tracks; and the paving breaks up into grass where made ground meets grown.
- **Highland (grey stone, spruce)** is nearly all one grey from above. Made ground (stone brick) and grown
  ground (stone, andesite) are too close in tone, which the painter flagged itself and which
  `WHAT-A-BOARD-IS-MADE-OF.md` warns about. D's 16-wide lane became a large brown field.
- **Neither render shows textures.** The studio's textured renderer is missing from the local pgm-studio
  checkout, so the pictures are flat colour, or the highland painter's own small renderer. The worlds
  themselves are what to judge, in game.

**A limit of the plans, found while painting.** `plans/<id>.json` keeps only each column's top block, so a
passage under built mass (C's corner walkway) is invisible in them:
- The temperate painter built from the plans and filled the walkway solid. It was asked to carve it back
  from the author's world.
- The highland painter read the walkway from the author's world and kept it.
- The next plan format needs storeys: a second floor in a column wherever there is air over ground under
  more ground.

## For the author

- Do E and F feel like layouts you would have made? What would you change first?
- C's corner walkway is confirmed as the fastest way out, by about 8 over the next. Is that the margin you
  want, or should it be a little dearer (a longer drop, a narrower opening)?
- On A, the cliff already works as a shortcut to the wings by dropping. When stairs come, should the cliff
  stay as a drop-only way down?
