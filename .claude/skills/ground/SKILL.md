---
name: ground
description: Shape the land: arrangement, outlines, modifiers, levels, hills, stairs, made ground, layers and holes. Load when drawing or terraforming.
---

# Ground

**The arrangement says which ground is where, at what height, next to what.** Draw few shapes; the look comes
from the modifiers and the paint.

## Decide

- **One terrain shape, or three or four height zones.** A shape earns its place by stating a height a lane climbs,
  the ground a room sits on, or a footprint the symmetry fans.
- **A hole is drawn, never terraformed**: shapes ring a gap, or a `subtract` cuts one. A wool board is where holes belong.
- A hole may cross the symmetry seam: it and its image are cut from both halves.
- **Plan the terraform right after the arrangement**, and try two or three stacks before settling one.
- **Level what a player stands on; leave the flanks to hills.** A Level on every area is a table with bumps.
- **A hill is measured against the lane it stands in.** Make it walkable (8 rise over 16 is) or keep it off the lane.
- **A hill at the board's edge may be placed over the void**: centre its mask outside the coast, and only its flank
  lands, which reads as a cliff. The mask must still cover some land.
- No hill on the front line or before a wall, and no house inside a hill.

## State it

- Shapes: `add` or `subtract`, with `floor`, `height` (top block at `height - 1`), `theme`.
- **The taller add wins a column**, whatever the order. A cut needs `subtract` or an
  override add. A wall across a ramp is drawn in halves.
- `points` on a `polygon` or `lasso` lays it as a mesh through `[x, z, height]` points, the height a thickness over
  `floor`. One mesh can be the whole ground, cliff included. The shape then states no `height_mode`.
- `relief_scope: "hold"` keeps a shape out of the modifiers; `height_mode` (`level`, `raise`, `sink`) stands it at its
  own height. Never state both.
- `raise` measures from the median ground under the footprint. `skirt` 0 is a sheer face; skirt at or over the lift
  gives walkable risers.
- Modifiers: `modifiers[]` in list order, each with a `mask`. `op` includes `mound`, `crater`, `level`, `noise`,
  `ridge`, `butte`, `scarp`, `canyon`, `road`, `coast` and more; `GET /api/openapi/v1.json` has their numbers.
  `off: true` disables one and keeps its numbers. Masks are mirrored unless `mask.mirror` is false.
- **Each op reads its own numbers, and another's comes back as `field not read`.** A `crater` reads `floor`, `flat`, `slope` and
  `melt`, a `canyon` `depth`, `bed`, `wall` and `ledges`, a `level` `top`, `inner` and `outer`, a `mound` `rise` and
  `power`.

## Outlines

- **Move one point at a time**: `PATCH`, `POST` and `DELETE` on `/map/{slug}/sketch/shapes/{shapeId}/vertices`
  (`editShapes` in a refinement). Never add a second shape to enlarge the first.
- **Pull the outline irregular and leave the edge at a build zone straight.**
- `POST …/shapes/{shapeId}/bend` roughens a coast; `side` is `out`, `in` or `both`. Run edits before bends.
- A `polyline` shape is a flowing wall or lane (the studio splines it), with `stroke_edge` `solid`, `rough` or
  `tapered`. Bezier `controls` bulge past the vertex ring.
- A ring is one polygon (outer loop, slit, inner loop reversed). Nested discs with a falling top build a flat plate.
- A folded ring stores and exports without complaint: check a `column` after many inserts.

## Made ground and stairs

- **Made ground is `hold`, meeting the grown ground at a face.** Its edge is not a ruled line: cut re-entrants,
  each sized to the stair that fills it.
- A stair is one polygon, `height_mode: "level"`, two anchors at the foot and two at the head, `skirt: 0`,
  `keepClear: true` and a `material`. **Run at least twice the rise**, then prove it with a `transect`.

## Layers

- A board is one storey unless decided otherwise, before the paint. A layer keeps one span per column.
- `layers[]`, or `addLayers` with `base_y`; `below` puts one under the ground. A placement names its `layer`.
- Two layers may share one course and no more. Reads past the rasterizer take the top surface.
- Overlap a ramp and a slab by one column and it arrives.

## Routes

`PUT /map/{slug}/source` (the whole map), `…/sketch/layers`, `…/sketch/relief`, `…/sketch/modifiers/changes`,
`GET …/incline`, `…/slopes`, `…/transect`, `…/column`, `…/heightmap`, `…/coverage`.

## Checks

`layers overlap`, `stacked in one layer`, `island not reached`, `shape without area`, `drawn over a subtract`,
`ground off the land`, `bend held back`, `ground joins without lip`, `flat joins land`, `dead ground`,
`bedrock under ground`, `ground marked over void`, `symmetry held`, `shape mirrored`, `goal mirrored`.
