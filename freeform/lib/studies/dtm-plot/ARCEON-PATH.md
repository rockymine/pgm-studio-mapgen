# Arceon's path command, read from its code

Read from `plugins/Arceon-0.3.1.jar` on the build server (decompiled `CurveHandler`, `BezierSpline`,
`RiverHandler`), in preparation for the stepwise sessions (`STEPWISE.md`). The author made Alpine Mining II's path
network with it (`AMII-MAKING-OF.md`, #2–#3).

## The command

**`//road <block> <width> [height]`, flags `-n` and `-d`, over a convex polyhedral selection** (`//sel poly`:
left click the first point, right click each next one). A cuboid selection gives a straight road between its two
corners.

## What it does, step by step

1. **The clicked points, in order, are the knots,** each taken at its block's centre in x and z and at the
   block's y. At least two, more than 5 blocks of curve in all.
2. **A cubic Bézier spline runs through every knot,** in x, y and z, with its control points solved so the curve is
   smooth through each knot (a natural spline, flat at the two ends). So:
   - **the path passes exactly through every clicked point**, and its meander is the author's hand
   - **its height is interpolated between the clicked heights**: the heights of the places become the path's
     profile directly
3. **The curve is sampled five times per block of its length.** At each sample, a horizontal line `width` blocks
   long is laid across the curve, square to its direction.
4. **Every block on that line is filled from the curve's height down `height` blocks** (default 3), so the road
   is a ribbon three deep, standing at its own height whatever is or is not under it.
5. **`-d` stacks it down instead,** filling each column from the curve down to the highest ground beneath: an
   embankment to the ground.
6. **`-n` adds noise to the curve itself:** each sample is pushed sideways by OpenSimplex noise of about 20 blocks'
   wavelength, up to 5 × (7 / width) blocks. A wobble on top of the hand-drawn line.
7. **Slab blocks give a half-block road** (stone, sandstone, wood or purpur slabs): each cell becomes a bottom slab,
   a top slab or a full block by where the curve's height falls, so a slope climbs in half blocks.

## What this means for the sessions

- **The path is a set of chosen points, and the line through them is fixed by the spline.** Designing a path is
  designing its knots: where they stand, how far apart, at what height. A meandering path needs knots that make
  the curve bend both ways and unevenly; G's roads were each a few knots smoothed into one sweep.
- **The path comes before the terrain, standing at its own heights.** In the making-of the roads stand as ribbons
  on the flat plane (#2) and on raised ground (#4) before any terrain is lofted up to them.
- **I can reproduce the command exactly in pgmvox** (the spline and the sampling are a few dozen lines), so a path
  I draw is the path the author would get with the same clicks.
- **The bot can also run the real command:** `//sel poly`, stand at each point and set it, then `//road`. That lets
  the author see the same knots drawn by Arceon itself.

## The river, for later

**`//river <block> <start> <end> [decline]`, flags `-s` and `-n`, over the same kind of selection.** It follows the
same spline through the clicked points, and at each sample cuts down from the surface: `start` blocks deep at the
first point, `end` at the last, never rising downstream.

**The channel's banks slope.** It widens with height above its bed by
`decline` (a lower decline gives a wider, shallower bank), so the banks slope. It fills the bed with the block
given (water as source blocks, `-s` making the top layer flowing) and clears the air above. `-n` adds the same
noise as the road. In the making-of it was `//river water 3 7 -n`: 3 deep at the spring, 7 at the mouth.
