# Shape the land

## Definition

A shape adds or cuts ground inside an outline. A modifier changes its height or carves it, and a mesh lays one surface through points.

## Fields

**A shape states `add` or `subtract`, `floor` and `height`, and a `theme`.** `height` is the thickness over `floor`, so the top block is at `floor + height - 1`. Outlines and modifiers are described in `building-blocks`.

**The taller add wins a column**, whatever the order, except a mesh over another shape. A cut needs `subtract` or an override add, and a wall across a ramp is drawn in halves.

**`points` on a `polygon` lays it as a mesh** through `[x, z, height]` points, the height a thickness over `floor`. Such a shape states no `height_mode`. One mesh can be the whole ground, cliffs included, and two meshes side by side meet.

**A mesh over other ground needs `floor` at its top block**, such as 9, and else stays unseen without a finding. A mesh as the whole ground keeps `floor` 0.

**State mesh points past the outline too**, about 3 blocks out all the way round, at the height that the coast should have. With none, the ground falls to one block at the edge, and water runs off it. A low point out there makes a shore that falls on purpose.

**A mesh joins places, and modifiers go on top.** Flats and roads taken from places keep their heights, and the mesh follows a raised one. A way at a fixed height needs mesh points along its sides, close beside it; the land slopes from there to your next point. Two rows of points about 4 blocks apart make a cliff. A `butte`, `crater` or `tunnel` works on a mesh.

**`height_mode` and `relief_scope` keep a shape out of the modifiers.** `level`, `raise`, `sink` and `drape` stand it at its own height; `relief_scope` `"hold"` does the same. Never state both. `drape` follows the ground, and `raise` measures from the median ground under the footprint.

**`skirt` is the slope of a raised side**: 0 is a sheer face, and a skirt at or over the lift gives walkable risers.

## Usage

**A `level`'s `top` is one above the top block that it lays**: `top` 20 builds ground whose top block is y 19.

**Level what a player stands on and leave the flanks to hills.** Either a whole lane or side has levels, or it stays flat. Height lines in broad terraces, one block on large treads, keep a lane runnable.

**Measure a hill against the lane it stands in.** 8 up over 16 forward can be walked. Make a hill walkable or keep it off the lane.

**Keep hills inside the landscape.** A hill at the back of a side may be steep, and the front takes a change of one or two blocks. A hill centred outside the coast keeps only its flank, which is seen as a cliff, but the mask must still cover some land.

**Stack mountains as a range** on one wide `mound`, at different heights, offset and partly over each other. A range suits the outer edge; in the middle of a map, cut a wide tunnel or cave through it.

**Stand rock on ground that already rolls.** A `butte` wants a `rough` edge and a long `talus`, a `spire` a `rough` edge and a `taper`. A `noise` over either keeps the top from being flat. `lumps` state `rough` on the modifier, the other carves and shapes on the area.

**Cut a canyon with a worn rim**: a shallow cut first, then a deep one along the same line.

Example: the rim of a canyon.

```json modifier
{"id": "rim", "op": "canyon", "depth": 3, "bed": 0.6, "wall": 1.2,
 "mask": {"mirror": false, "areas": [{"type": "polyline", "vertices": [[-30, -20], [0, 0], [30, 20]], "radius": 12}]}}
```

Example: the deep cut along the same line.

```json modifier
{"id": "deep", "op": "canyon", "depth": 10, "bed": 0.4, "wall": 2.2,
 "mask": {"mirror": false, "areas": [{"type": "polyline", "vertices": [[-30, -20], [0, 0], [30, 20]], "radius": 8}]}}
```

**Change one point of an outline, not the number of shapes.** `PATCH`, `POST` and `DELETE` on `/map/{slug}/sketch/shapes/{shapeId}/vertices` move the points. `POST /map/{slug}/sketch/shapes/{shapeId}/bend` roughens a coast, after the edits. Bezier `controls` bulge past the ring of vertices, and a `rough` edge hardly shows on a wall under 2 blocks to each side.

**Keep bedrock close where players dig.** About 12 blocks in front of a wool room and 10 at a front line are starting values; more than 20 takes players too long. This holds for capture the wool, destroy the monument and destroy the core.

Digging depth is the height of the surface over bedrock. Lower `height` to shorten it.

A last rule of bedrock in a theme also shortens the dig and keeps the look: a `depth` mask `from` 13 leaves 12 painted blocks under each surface, and a mask `blocks` `air`, `"side": "below"`, `within` 16 and `"not": true` keeps it off decks. A theme belongs to a shape, so an area with its own depth is its own shape.

 The rules `bedrock where allowed` and `bedrock hidden` complain about such bedrock; name them in the run report.

## Check and adjust

A folded polygon stores without a complaint: read a `column` after many inserts. If `share` times `radius` is more than 0.3 of `cell`, blocks come loose from the edge.
