# Painting the four DTM plots — the brief

The author laid out four small destroy-the-monument plots by hand (round 1, A–D) and wants to see them
**designed**: given colour, materials, ground cover and made-versus-grown detail, so the layout reads as a place.
The layout is **settled**. Your job is the look, not the plan.

## Read first, in this order

1. `freeform/lib/studies/dtm-plot/round1-feedback.md`: what the author ruled while walking the plots.
2. `freeform/lib/studies/dtm-plot/round1-questions.md`, its last section: the author's answers.
3. `WHAT-A-BOARD-IS-MADE-OF.md` at the repository root: from *What a board is painted with* to the end. This
   is the author's ruling on paint, ground as sets, grain, where grounds meet, buildings, ground cover and
   where made ground meets grown. Follow it.
4. `freeform/lib/README.md` and `freeform/lib/AGENT-GUIDE.md`: the pgmvox library you build with.

## Your input

`freeform/lib/studies/dtm-plot/plans/{A,B,C,D}.json` holds one plot each:
- `cells`: `[x, z, kind, h]` for every non-void column of the plot (0..63 each way), where h is the top
  block's y.
- `monument`: its blocks `[x, y, z, material]`.
- `spawn`: the spawn cell.
- `turn_about`: the point the whole board turns around by 180°.

The kinds mean:

| kind | is | was drawn as |
|---|---|---|
| `spawn`, `plaza` | built structure | red clay, stone brick |
| `lane`, `stair` | built paths and steps | sandstone |
| `floor`, `low`, `hill` | grown terrain | grass |
| `build` | a build zone | (no ground; marked in glass) |

`renders/round2/overview.png` shows the four plots, and `renders/round2/board-<id>.png` each whole board
with its routes. **Look at them.**

## What you may change, and what you may not

- **Keep** every column's footprint and top height, the monument (material, size, position), the spawn, and
  every route the boards show. Plot C's corner walkway inside the staircase wall is a route attackers use.
- **Make it solid:** every column down to a **bedrock floor at y 0**. No floating shells.
- **Add what the layout needs to be walkable,** and say so in your notes:
  - stairs where one level meets another more than a block higher, such as plot A's raised section, 5 above
    its neighbour, about 5 blocks wide and landing on ground at both ends
  - a stair that runs into void, fixed so it lands
- **Build zones stay air.** Do not put ground there. You may mark them in the sketch and notes.
- **Paint:**
  - the ground as sets, not single blocks
  - structure (`spawn`, `plaza`, paths) as made ground in a style that says what it is
  - terrain as grown ground with grain and cover
  - an authored transition where made meets grown
  - cliffs and drops given faces
- **No props** (trees, boulders, buildings) within 4 blocks of the monument, or 10 of its marker.
- Minecraft **1.8** block ids only.

## Your direction

Your prompt names a direction (a biome and a mood). Hold all four plots to it, so the four read as one set,
and make each plot's own idea legible:
- A: a forecourt with a raised spawn
- B: two lanes, central monument
- C: a high approach with stairs
- D: two islands and a covered run

## What to deliver

Put everything under `freeform/lib/studies/dtm-plot/paint-<your-name>/`:
- `scripts/`: your generator. Read the plans JSON, build with pgmvox, and write one world holding all four
  plots 80 blocks apart along x, in order A B C D, the same layout as `scripts/world.py`.
- The world, written to `C:\Users\Michael\Desktop\Spiele\BuildServer-1.8\dtm-paint-<your-name>\` (a
  `level.dat` and `region/`). **Do not start any server**, and touch nothing else in that folder.
- `renders/`: a top-down and at least one low oblique or section per plot. Look at your renders and fix what
  looks wrong before you finish.
- `NOTES.md`: your palette (the sets and why), what you added (stairs, faces) and where, what you were unsure
  of, and what the author should look at.

## Practical notes

- **pgmvox's world writer** (`pgmvox.core.world.write`) runs `pgmvox/data/write_world.cs`. That script names
  the cloud checkout `/home/user/pgm-studio`. `studies/dtm-plot/scripts/world.py` has a `write()` that copies
  the script with the local path (`C:/Users/Michael/source/repos/pgm-studio`) and runs it. Use that. Do the
  same for `render_world.cs` if you render through pgmvox.
- The machine is short of memory. Run one heavy job at a time, and do not leave background processes behind.
- Do not edit the plans, the round-1 or round-2 scripts, or anything outside your `paint-<your-name>/` folder
  and your world folder.
