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
- **`hole width` takes the shortest row or column of blocks across the hole**, and asks at least 12. A pointed or slanted
  end leaves a row one or two blocks long, so draw a hole with square ends.
- **Plan the terraform right after the arrangement**, and try two or three stacks before settling one.
- **Level what a player stands on; leave the flanks to hills.** A Level on every area is a table with bumps.
- **A hill is measured against the lane it stands in.** Make it walkable (8 rise over 16 is) or keep it off the lane.
- **A hill at the board's edge may be placed over the void**: centre its mask outside the coast, and only its flank
  lands, which reads as a cliff. The mask must still cover some land.
- No hill on the front line or before a wall, and no house inside a hill.
- **Give the ground height lines, in broad terraces.** Changes of one block, on large treads, keep a lane runnable. A
  lane may drop at its start and run flat, or drop at the front and rise toward the back.
- **A flat ground with one modifier pulling on it or pushing into it reads as an accident.** Either the whole lane or
  side has levels, or it stays flat.
- **How flat depends on the mode.** Wool and conquest boards want flatter ground than destroy boards, with changes of
  height a sprint takes in. A king of the hill board, and the ground round a monument, may be flat.
- **Keep hills inside the landscape.** A hill that sticks up out of flat ground looks placed; one at the back of a
  side may be steep, and the front takes a change of one or two blocks.
- **Where players dig, keep bedrock close.** About 12 blocks down at most in front of a wool room, and about 10 at a
  front line. More than 20 is a chore. This is for capture the wool, destroy the monument and destroy the core.

## Digging depth

- Depth is the surface height over bedrock. Lower the ground's `height` to shorten it.
- A last rule of bedrock in a theme keeps the look and shortens the dig: a `depth` mask `from` 13 leaves 12 painted blocks
  under each surface. `{"kind": "blocks", "blocks": ["air"], "side": "below", "within": 16, "not": true}` keeps it off decks. A theme is per shape, so an
  area is its own shape.
- `bedrock where allowed` and `bedrock hidden` complain about bedrock laid this way. Leave them and name them in the
  run report.

## State it

- Shapes: `add` or `subtract`, with `floor`, `height` (the column's thickness over `floor`, so the top block is at
  `floor + height - 1`), `theme`.
- A shape's `type` is `rectangle` (`min_x`, `min_z`, `max_x`, `max_z`), `ellipse` (`center_x`, `center_z`, `radius`, and
  for a longer one `radius_z` and `turn` in degrees), `polygon` (`vertices`, `controls` for curved edges) or `polyline`
  (`vertices` and `radius`, its reach to each side). A field left out of these is refused; `radius_z`, `turn` and
  `controls` may be.
- **The taller add wins a column**, whatever the order. A cut needs `subtract` or an
  override add. A wall across a ramp is drawn in halves.
- `points` on a `polygon` lays it as a mesh through `[x, z, height]` points, the height a thickness over
  `floor`. One mesh can be the whole ground, cliff included. The shape then states no `height_mode`. Two meshes side by side meet.
- **State mesh points past the outline too, all the way round**, about 3 blocks out and at the height the coast should have.
  With none out there the ground falls to one block at the edge, and water runs off it. A low point past the outline makes a
  shore that falls on purpose.
- **A mesh joins places, and modifiers go on top.** Flats and roads taken over from places keep their heights, and the mesh
  follows when one is raised. A way at a fixed height gives the mesh points along its sides, and the land then slopes from the way
  to your next point: state points on the flat close beside it. Two rows of points about 4 blocks apart make a cliff. A `butte`, `crater` or `tunnel` works on
  a mesh as on any ground.
- `relief_scope: "hold"` keeps a shape out of the modifiers; `height_mode` (`level`, `raise`, `sink`, `drape`) stands it
  at its own height. Never state both.
- **A modifier leaves out every shape that states a `height_mode`.** `drape` holds its height over the ground at each
  cell, so it rides a slope that `raise` cuts flat.
- `raise` measures from the median ground under the footprint. `skirt` 0 is a sheer face; skirt at or over the lift
  gives walkable risers.
- Modifiers: `modifiers[]` in list order, each with a `mask`. `op` includes `mound`, `crater`, `level`, `noise`,
  `ridge`, `butte`, `scarp`, `canyon`, `road`, `coast` and more; `GET /api/openapi/v1.json` has their numbers.
  `off: true` disables one and keeps its numbers. Masks are mirrored unless `mask.mirror` is false.
- An area of a mask is a `rectangle`, `polygon`, `ellipse` or `polyline` with the fields a shape has, or
  `{"type": "board"}` for the whole map. A `polyline`'s `radius` is half the width of a road, a river or a tunnel.
- **Each op reads its own numbers, and another's comes back as `field not read`.** A `crater` reads `floor`, `flat`, `slope` and
  `melt`, a `canyon` `depth`, `bed`, `wall` and `ledges`, a `level` `top`, `inner` and `outer`, a `mound` `rise` and
  `power`, a `ridge` its `rise`.
- **A `level`'s `inner` and `outer` count in units of its mask, not in blocks**: 1 is the rim, the `radius` of an ellipse
  or a `polyline`. `outer: 4` on a mask of radius 8 eases back to the ground 32 blocks out.
- A `level`'s `top` is one above the top block it lays: `top: 20` builds ground whose top block is y 19.

## Ground laid from places

**A spec lays ground from its places with `<base>.takeover.json`.** The places document states what each named place is for.
The studio turns a flat, a road or a crest into a shape only when its verdict is `approved` and
`POST /map/{slug}/places/{place}/shape` is asked for the place. The takeover lists those calls in order and the edits after
them, and `drive.py` makes them all before it stores.

```json
{"takeOver": [{"place": "spawn-flat", "floor": 0, "layer": "ground", "group": "red-side"},
              {"place": "dell-road", "floor": 0, "layer": "ground", "group": "red-side", "radius": 2}],
 "edits": [{"method": "PATCH", "route": "sketch/shapes/dell-road",
            "body": {"id": "dell-road", "sides": {"left": {"setback": [3, 6], "rise": [2, 5]}}}},
           {"method": "PATCH", "route": "sketch/shapes/terrace", "body": {"id": "terrace", "anchor_heights": [18, 15, 15, 18]}},
           {"method": "POST", "route": "sketch/shapes/land/bend", "body": {"edges": [9], "side": "out", "wander": 2.5}}]}
```

**What a shape states on top of its outline is an edit.** A road's `sides`, a flat's tilt as `anchor_heights`, a mound's
`frames`, a moved vertex and a bent coast are each one call on a route under `/map/{slug}/`. The shapes the places lay are
laid again on every run, and `--dry` stops before the take-over.

## Outlines

- **Move one point at a time**: `PATCH`, `POST` and `DELETE` on `/map/{slug}/sketch/shapes/{shapeId}/vertices`
  (`editShapes` in a refinement). Never add a second shape to enlarge the first.
- `POST …/shapes/{shapeId}/bend` roughens a coast; `side` is `out`, `in` or `both`. Run edits before bends.
- A `polyline` shape is a flowing wall or lane (the studio splines it), with `ends` `square`, `round` or
  `tapered`. Bezier `controls` bulge past the vertex ring.
- `"rough": {"cell": 8, "share": 0.3, "seed": 3}` lets the edges of a `polyline` wander: `cell` is the width of a bump in
  blocks, `share` how far the edge moves, 0 to 0.5: at 0.5 it reaches from two thirds to twice the half width. Keep
  `share` times `radius` under 0.3 of `cell`, or blocks come loose from the edge. A wall under 2 blocks to each side
  hardly shows it.
- A ring is one polygon (outer loop, slit, inner loop reversed). Nested discs with a falling top build a flat plate.
- A folded ring stores and exports without complaint: check a `column` after many inserts.

## Made ground and stairs

- **Made ground is `hold`, meeting the grown ground at a face.** Its edge is not a ruled line: cut re-entrants,
  each sized to the stair that fills it.
**A flight is stated in one of three ways.** An object of stair blocks and slabs placed on the finished ground, shapes
on a layer of their own made of full blocks or slabs, or a ramp with a paint rule that lays a stair block before every
step. `GET /api/examples?group=look` holds one of each.

- An object needs no shape in the layout, so it can be placed last, as a house is.
- The ramp is one polygon, `height_mode: "level"`, two anchors at the foot and two at the head, `skirt: 0`, and a
  `material`. Its rule asks the air cell over the ramp with a ramp block beside it:

```json
{"id": "stair-north", "material": {"kind": "solid", "id": 109, "data": 3},
 "masks": [{"kind": "blocks", "blocks": ["air"]},
           {"kind": "blocks", "of": "stair-north", "side": "below"},
           {"kind": "blocks", "of": "stair-north", "side": "beside"}]}
```

**The painted ramp runs one block into the upper ground, as high as it there.** 6 up over 12 forward is a ramp of 13,
and its last block lies in the upper ground at full height.

**A ramp's run is a whole multiple of its rise.** 6 up over 12 gives treads of 2 blocks each. 6 up over 15 gives treads
of 2 and 3, which reads as bumps.

**Leave `keepClear` off a ramp that a rule paints**, because the mark keeps the rule out.

**A flight may climb one block for each column.** A stair block is walked without a jump, and a full block is a step the
player jumps. A long slope of whole blocks suits earth and roads.

**Both ends of a flight stand on free ground.** Leave three blocks before the first step and past the last with nothing
on them. Prove the flight with a `walk` from foot to head and back.

**A placement line states the clear ground for your flight.** It keeps what you place three blocks off the flight, on
every side. `of` takes the id of the flight's shape, or of the object's piece:

```json
"placement": [{"id": "clear of the flight", "for": ["object", "tree", "boulder", "chest", "house"],
  "masks": [{"kind": "blocks", "of": "stair-north", "side": "across", "within": 3, "not": true}]}]
```

- The flight's piece comes before the pieces it keeps off in `dressing.pieces`. A piece placed ahead of it is placed all
  the same, and the finished map complains of it.
- Where the flight is an object, `for` names your other styles and not its own.
- A line asks placed pieces only. A wall of drawn ground or a score box at the foot is for the walk and your eye to find.

## Ideas for ways, rock and mountains

These are ideas of what can be done. Take one where it suits the map, and leave it where it does not.

**A way up through higher land can ease the land down to it.** A stair at a fixed height cuts whatever land is higher,
and leaves walls. A `road` modifier along the same line, straight or curved, lowers the land to the way. With
`shoulder: 0` a wall stays, which can become a retaining wall in its own material. A polyline with sides lays a road
with banks.

**A road's end can start high.** It takes the height of the land before shapes at a fixed height are set, so a line starting on a
low landing cut into high land starts high.

**The studio complains about a stair walled in by the land.** `stair cut into the land` speaks where natural ground
stands 4 or more over both sides of a climbing shape whose floor does not wear that ground. It never refuses.

**Which fix suits depends on where the way leads.** The straight cut shows the layers of the ground. A way that leads
underground wants a retaining wall in its own material, as a shape beside it, which makes the transition clear.

**A retaining wall is three thin shapes.** For ground at height 20 and a stair 4 wide, lay a rectangle one block thick
along each side, `height: 21`, and one over the entrance, `floor: 16`, `height: 5`, over a floor at height 12, which leaves the way 4 high. Give them
the material of the rooms below. Level with the ground works too.

A way to a lower part of the map can have the land eased down with a `road` modifier, and a `canyon` suits a gully.
Layers that show at the edge or front of the map, against the void, are normal. A wall only painted onto the face
keeps grass on top, so the complaint may still stand there.

**Rock reads better when it stands on ground that already rolls.** Stacked flat shapes look like cylinders. A `butte`
wants a `rough` edge and a longer `talus`, a `spire` a `rough` edge and its own `taper`. A `noise` modifier over either keeps
its top from being flat.

**The edge is `rough` on the area of the mask**: `{"type": "ellipse", "center_x": 25, "center_z": 12, "radius": 8,
"rough": {"cell": 8, "share": 0.3, "seed": 8}}`. `share` is how far the edge moves, as a share of its distance from the
middle, 0 to 0.5. Without `rough` the edge is as smooth as it is drawn.

**A `ridge`, a `profile`, a `tunnel` and a `chamber` take the same `rough` on their area.** `lumps` state it on the modifier instead,
`"rough": {"cell": 4, "share": 0.25}`, since their area only says where they are strewn.

**Several mountains make a range.** Put them at different heights, offset and partly over each other, on one wide
`mound`. A range suits the outer edge of a map. In the middle it wants a wide, open cave or tunnel through it that joins
two valleys.

**A canyon looks better with a lightly worn rim.** Cut one about 3 deep and a little wider first, then the deep one along
the same line, with broad noise. To hold water, flood it to one height with a fluid piece of shape `basin` drawn loosely
round it, rather than a row of puddles. Keep the ends of a flooded canyon closed with ground, because water at the void
passes the checks and runs off once a block beside it changes. The bed keeps the ground, its grass
aside, until a paint rule colours it (`water`).

```json
{"id": "rim", "op": "canyon", "depth": 3, "bed": 0.6, "wall": 1.2,
 "mask": {"mirror": false, "areas": [{"type": "polyline", "vertices": [[14, -4], [34, 20], [54, 64]], "radius": 15}]}}
{"id": "deep", "op": "canyon", "depth": 18, "bed": 0.4, "wall": 2.2,
 "mask": {"mirror": false, "areas": [{"type": "polyline", "vertices": [[14, -4], [34, 20], [54, 64]], "radius": 11.5}]}}
{"kind": "fluid", "id": "flood", "shape": "basin", "level": 8, "fluid": "water",
 "outline": {"type": "rectangle", "min_x": 0, "min_z": 0, "max_x": 70, "max_z": 60}}
```

The first two are `modifiers`, the third a piece in `dressing.pieces`.

A canyon or a flooded basin can part two halves or two land masses where a map would use void. It can cut a lane to a
wool in place of a bedrock wall, so that players bridge it; it suits capture the wool less than other modes. Made wide,
it can hold lava, or smaller buttes as platforms, which gives two levels of play.

## Layers

- A board is one storey unless decided otherwise, before the paint. A layer keeps one span per column.
- `layers[]`, or `addLayers` with `base_y`; `below` puts one under the ground. A placement names its `layer`.
- Two layers may share one course and no more. Reads past the rasterizer take the top surface.
- Overlap a ramp and a slab by one column and it arrives.

## Floating ground

A layer stating `underside` hangs rock under itself: `edge` blocks thick at the rim (unstated 4), `taper` more for each
block inward, `undulation` blocks of noise, and `sheer` shape ids whose sides drop steeply.
A mesh on such a layer is as thick as the underside states, whatever its heights.

## Routes

`PUT /map/{slug}/source` (the whole map), `…/sketch/layers`, `…/sketch/relief`, `…/sketch/modifiers/changes`,
`GET …/incline`, `…/slopes`, `…/transect`, `…/column`, `…/heightmap`, `…/coverage`.

## Checks

`layers overlap`, `stacked in one layer`, `island not reached`, `shape without area`, `drawn over a subtract`,
`ground off the land`, `bend held back`, `ground joins without lip`, `flat joins land`, `dead ground`,
`bedrock under ground`, `ground marked over void`, `symmetry held`, `shape mirrored`, `goal mirrored`.
