# Night session brief — exploring paths, rivers and lofted terrain

Written 2026-12-02 for an unattended cloud session. The author is asleep; nobody will answer questions. The next
morning the author reviews what you found, stepwise, on their build server (`STEPWISE.md`).

## Why this exists

**A landscape layout (G) failed because the generator stamped shapes and graded roads through them.** The author
designs a natural map path first, then lofts terrain round the path, then carves the river and caves. G did the
reverse in effect: random landforms, roads cut through them as single half-moon curves, a river with vertical
faces, a cone for a peak. Read `round3-feedback.md` for the author's words.

**Tonight is exploration, not a board.** Learn how to make a path that meanders like the author's, a river that
sits in the land, and terrain lofted round a path, and measure each against Alpine Mining II, the author's own
map. Report what you learned, what you made, and what needs the author's eye.

## Read first, in this order

All under `freeform/lib/studies/dtm-plot/` unless named otherwise.

1. `STEPWISE.md`: the order of steps the author wants (rectangle, places, heights, paths, terrain per section,
   carving) and the review protocol.
2. `round3-feedback.md`, then `round2-feedback.md` (its last section, the author's answers), then
   `round1-feedback.md`: the author's rulings.
3. `AMII-MAKING-OF.md`: how the author built Alpine Mining II, step by step, from 52 screenshots and the author's
   own notes.
4. `ARCEON-PATH.md`: how Arceon's `//road` and `//river` work, read from the plugin's code.
5. `REFERENCES.md`: Alpine Mining II, Alpine Mining and Fire and Ice measured (path widths, turning, rise per 40,
   fightable ground, cliffs, caves).
6. `LANDSCAPE-G.md` and `scripts/landscape.py`: the failed layout, and how not to.
7. The repository's `CLAUDE.md` ("How an instruction here is written", the prose gate) and
   `freeform/lib/README.md` (pgmvox).
8. `freeform/lib/pgmvox/ground/journal.py`: every heightfield step returns a diff; `faults()` lists steep ground
   made by a step whose intent is not steepness.

## The reference worlds

- **Alpine Mining II** (the good one): `dtcm/alpine_mining_ii` in `https://github.com/rockymine/CommunityMaps`
  (a fork of OvercastCommunity/CommunityMaps; try the fork first). Its roads are granite, polished granite and
  brick (1:1, 1:2, 45); its small paths mushroom cap, granite and hardened clay; its river water.
- **Alpine Mining** (the counter-example): `dtcm/alpine_mining` in `https://github.com/OvercastCommunity/PublicMaps`.
- **Fire and Ice** (the author's hand-built half): `film/history/renders/hand-built/blocks-full.json` in this
  repository, with `README.md` beside it for the colours.
- Read worlds with `tools/anvil.py` (load it by file path: a pip package named `anvil` can shadow it).

## Rules for tonight

- **Placeholders only:** terrain one block, path one block, water, markers for trees and monuments. No paint.
- **The base is a rectangle,** of Alpine Mining's footprint (measure it). One half turned 180 degrees about a 2×2
  centre, as the study's other boards.
- **Path before terrain.** Terrain first with a path painted on top is allowed only as a labelled comparison.
- **Every operation returns a diff.** Heightfield steps through `Journal`; extend the same idea to block steps
  (road ribbons, loft shells, carving) and use the diffs to find your own mistakes.
- **A new feature is built in Python,** in pgmvox (`freeform/lib/pgmvox/`) or under this study's `scripts/`. You
  may read `pgm-studio` (the C# studio, at `https://github.com/rockymine/pgm-studio`) for its rules, such as the
  destroyable float rules in `docs/pgm/destroyables-and-cores.md`, but do not change it, and do not write to
  the deployed studio at pgmstudio.de.
- **Commit to this branch as you go and push.** Do not open a pull request. Do not touch other folders' boards.

## What to explore

### 1. The path

1. **Implement `//road` exactly** (pseudocode below). Test it against the plugin's behaviour described in
   `ARCEON-PATH.md`.
2. **Extract Alpine Mining II's road centrelines** from its world, and find **how few knots reproduce each road**
   through the spline: that tells how the author clicked (spacing, where the bends are, heights).
3. **Measure the author's roads:** turning per 10 blocks (median, spread), inflections per 100 blocks (the curve
   bending one way then the other), knot spacing, width, rise per 40. Do the same for G's roads; the contrast is
   the lesson.
4. **Make path networks on the rectangle** for a spawn, a monument and the middle at chosen heights: a main path
   and offshoots that each end somewhere. Several variants, from knots you choose by rules you can state.

### 2. The terrain round a path

1. **Implement the loft** (pseudocode below), including stackdown (`-d`), since the author lofts sections
   between path segments and the map's edge (`AMII-MAKING-OF.md`, phase 3).
2. **For each area beside the path, decide first what it is:** a flat plateau, a slope, a cliff, a hill with a
   flat top where a tree can stand. Then loft it.
3. **Try more than one way:** frames drawn along path edges and the board's edge; your existing pgmvox system;
   terrain first with the path laid on it as a labelled comparison.
4. **Run every variant through the journal.** A road or a level that makes steep ground is a fault; a cliff that
   was decided is not.
5. **Measure against Alpine Mining II:** fightable ground near the monuments and in the middle, the trough across
   the map, cliff heights, peaks that are peaks rather than cones.

### 3. The river, then the boulder brush

1. **Implement `//river`** (pseudocode below) and carve it through lofted terrain. Measure its cross-sections
   against Alpine Mining II's river (width, depth, bank slope) and check that no bank is a vertical wall.
2. **Implement the boulder brush** (pseudocode below), and with it a cave. The author made Alpine Mining II's
   cave by equipping an air boulder (each size parameter a range `min,max`), making the first hole into a
   mountain, then clicking again and again further in. **Model it as air boulders placed along a 3-D spline at
   intervals**, each with its size drawn from the ranges. The author also made the rock outcrops with stone
   boulders.

## What to deliver

**An artifact page** (publish it with the Artifact tool if the session has one; otherwise commit
`freeform/lib/studies/dtm-plot/night/index.html` and say so in the last commit message). It holds:

- **What you learned:** each claim with the measurement behind it, Alpine Mining II against your attempts.
- **What you made:** top-down renders and sections of each path, loft and river variant, placeholders only,
  with the knots and frames drawn on.
- **What needs the author's eye:** the variants you could not judge, each with a short question the author can
  answer by looking.
- **What is not known:** anything you assumed, such as the cave's boulder settings.

Commit the scripts, the renders and a `night/NOTES.md` with the same content in text, written to the prose rules
(`python tools/prose-check.py <file>`).

## Pseudocode: how the author's tools work

These are read from Arceon 0.3.1's decompiled code. The coordinates are block coordinates; a point taken from a
clicked block is its centre (x + 0.5, z + 0.5).

### The spline both use

```
spline(knots):                     # knots: list of (x, y, z), in click order
    a cubic Bezier segment between each pair of consecutive knots
    control points solved as a natural spline: C2-continuous through every knot,
    second derivative zero at both ends (the usual tridiagonal solve, per axis)
    point(t) for t in [0, len(knots) - 1]: segment floor(t), local parameter t - floor(t)
    length: summed over finely sampled segments
```

### `//road <block> <width> [height=3]` with `-n`, `-d`, over a convex polyhedral selection

```
knots = selection vertices in click order, each + (0.5, 0, 0.5)
L = spline(knots).length;  require L > 5
N = 5 * L                                    # samples
for i in 0 .. N-1:
    v  = point(i / N  * (len(knots)-1))
    v2 = point((i + 1e-4) / N * (len(knots)-1))
    if -n: v, v2 += simplex(v.x/20, v.z/20) * 5 * (7 / width)   (x and z, two noise fields)
    d = normalise(v - v2) in x,z
    left  = v + perp(d) * width/2;  right = v - perp(d) * width/2   (horizontal, at v.y)
    for each block b on the line left -> right:
        if -d: fill b and every block below it down to the highest ground under it
        else:  fill b and the `height` blocks below it
slab blocks: each filled cell becomes bottom slab, top slab or full block from the fractional y
```

### `//river <block> <start> <end> [decline]` with `-s`, `-n`

```
knots = selection vertices + (0.5, 0.5, 0.5);  N = 20 * L
last = +inf
for i in 0 .. N-2:
    v, v2 as for the road (noise amplitude 5, no width factor)
    bed = highest ground at v - (start + (end - start) * i/N)
    bed = min(bed, last); last = bed                      # never rises downstream
    for y from bed up to v.y:
        w = ceil( sqrt(5/decline * (y - bed)) + 0.25 * (y - bed) / decline )   # channel width at this height
        cells = the w blocks across the curve at height y
        if y <= bed + 1, or both banks one block further out are solid at y+1: fill cells with water
        else: cells become air, and the water surface is capped below y
    -s: the top water layer is flowing water stepping down every 20 samples
```

### The loft (`//loft frame` / `//loft pos`, paper in hand; `//loft set <pattern> [count]` with `-p -o -c -d`)

```
frames: each a polyline of clicked points (left click starts a frame, right click adds a point), max 50 each
M = most points in any frame (at least 2)
each frame resampled to M points evenly along it
rails[j] = spline( frame[0][j], frame[1][j], ..., frame[k][j] )   for j in 0..M-1   # along the loft
count = 5 * longest rail length  (unless given)
for s in 0..count:
    t = s / count * (frames - 1)
    cross = spline( rails[0](t), rails[1](t), ..., rails[M-1](t) )                # across the loft
    for each sample along cross (3 per block):
        place the block;  if -d: fill down to the highest ground below
-p low poly: straight segments instead of splines;  -o: only the four border curves;  -c: close the loop
the result is a surface one block thick, or a solid body down to the ground with -d
```

### The boulder brush (`/brush boulder <pattern> [size=8,8] [smoothness=3] [height] [width]`, `-h -f -a`)

```
on each brush click at position p:
    size, height, width = random in their [min,max] (height and width default to size)
    sphere = icosphere subdivided `smoothness` times (low = low poly), radius 1.2
    scale it to (size/2, height/2, size/2 * width/size), turn it by the player's yaw (and pitch with -a)
    for each triangle: fill from the triangle toward p (solid), or only the triangle (-h hollow)
    -f falling: instead of placing in the air, count blocks per column and stack them on the ground there
pattern air carves: a boulder of air is an ellipsoid hole, which is how a cave can be brushed out
```

### A cave, as the author brushed one

**Measured from the author's recorded session (2026-12-02, build log `2026-12-02_015405`).** At 02:07:31 the
author ran `/brush boulder 0 3 3 3` (air, size 3, smoothness 3, height 3, width defaulting to the size) and
clicked seven times in about four seconds while moving: one boulder every 2.5 to 3 blocks, the line falling 3
blocks over 12.

**The same brush made a path.** At 02:09:12 the author ran `/brush boulder 22 3 3 3` with `//gmask 1` (lapis that only replaces
stone) and clicked 31 times in six seconds while flying a smooth curve: one boulder every 2 blocks. **That second
use is how the small paths were made:** a placeholder sprayed onto the stone terrain from above along a curve,
later replaced (`AMII-MAKING-OF.md`, #41).

**A sprayed path needs a surface mask as well as a material mask.** The material mask alone (stone) lets every
boulder sink a half-sphere of lapis into the ground, most of it out of sight. The author also masks to the top
surface with Arceon's `#below[0][1]`: from its code, a block that is not air and has air within one block above
it, which is exactly the surface layer. So the path is the set of surface cells the boulders touch.

```
/brush boulder 0 <size min,max> <smoothness> <height min,max> <width min,max>     # air
knots = the cave's line in 3-D: its mouth in a mountain's face, then on into the rock
cave  = spline(knots)
for s in 0, step, 2*step, ... up to cave.length:        # step: a few blocks, about half a boulder
    p = cave.point_at_length(s)
    size, height, width = random in their ranges        # each click its own boulder
    boulder(p, air, size, smoothness, height, width, yaw = the cave's direction at s)
the first click makes the hole; each later one carries it further in; overlapping holes give the passage
```

### A small path, as the author sprayed one

```
/brush boulder 22 3 3 3          # lapis placeholder;  mask: stone AND #below[0][1]
#below[m][d] (Arceon): test(b) = (b is not m) and (some block b.y+1 .. b.y+d in the column matches m)
#below[0][1]: not air, air directly above = the surface layer
for each click along a flown curve, about every 2 blocks:
    boulder(p, lapis, 3, 3, 3, 3) but set only cells that pass the mask
result: a band of surface cells following the curve; later //replace 22 with the path blocks
```

**Size 3 makes a band about 7 blocks wide in game,** by the author's account, which was overdone on a board of
G's size. For a board this size the author would use about 2; for a small spur, 1. On Alpine Mining II perhaps 3.
Measure the band your model gives and compare it with Alpine Mining II's small paths before choosing.

### The selection

```
//sel poly : convex polyhedral selection; left click = first vertex, right click = each next vertex
           Arceon reads its vertices in the order they were added, so the selection is the knot list
```
