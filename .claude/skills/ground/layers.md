# Layers, holes and floating ground

## Definition

A layer is one storey of the map with one span per column. A hole is a gap in the ground.

## Fields

- `layers[]` and `addLayers` state `base_y`; `below` puts a layer under the ground, and a placement names its `layer`.
- A layer stating `underside` hangs rock under itself: `edge` blocks thick at the rim (4 if not stated), `taper` more for each block inward, `undulation` blocks of noise, and `sheer` shape ids whose sides drop steeply.

## Usage

**Draw a map as one storey unless you decide otherwise**, and decide before painting. Two layers may share one course and no more. To join a ramp and a slab, overlap them by one column.

**Draw a hole, never terraform it.** Ring a gap with shapes, or cut one with `subtract`. A wool map is where holes belong. A hole may cross the symmetry seam, and it and its image are cut from both halves.

**Draw a hole with square ends.** `hole width` takes the shortest row or column of blocks across it and asks at least 12; a pointed or slanted end leaves a row one or two blocks long.

**A ring is one polygon**: the outer loop, a slit and the inner loop reversed. Nested discs with a falling top build a flat plate.

**Part two land masses with a canyon or a flooded basin** where a map would use void. It can cut a lane to a wool, so that players bridge it, which suits capture the wool less than other modes. Made wide, it holds lava, or buttes as platforms for two levels of play.

To hold water, flood it with a fluid piece of shape `basin`, drawn loosely round it, and keep its ends closed, because water at the void runs off. The bed keeps the ground, less its grass, until a paint rule colours it (`water`).

**Show layers where they are meant.** Layers that show at the edge or front of a map against the void are normal. A mesh on a layer that floats is as thick as its `underside` states, whatever its heights.

## Check and adjust

Read `GET /map/{slug}/column` on a column that two layers reach: a read takes the top surface only. The rules `layers overlap`, `stacked in one layer`, `shape without area` and `drawn over a subtract` name a wrong stack.

Routes: `PUT /map/{slug}/source` stores the whole map, `PUT /map/{slug}/sketch/layers/{layerId}` one layer, `POST /map/{slug}/sketch/relief` reads the relief and `POST /map/{slug}/sketch/modifiers/changes` changes modifiers.
