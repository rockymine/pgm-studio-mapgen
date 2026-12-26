---
name: caves
description: Carve tunnels, chambers and shafts, and dress them. Load before cutting under the ground.
---

# Caves

**A cave is cut through one rock.** Floor, walls and ceiling are the board's rock, never the surface on top.

## Decide

- **A tunnel can be a second way in**, from the front line to the wall before a wool room. Do not make it narrow, and leave a flat way round
  it on the surface.

## State it

- Modifiers: `tunnel`, `chamber`, `shaft`, in `modifiers[]`.
- Tunnel: `cover` (roof kept or it opens to the sky), `mouth`, `sag`, `undulation`, `max_climb`,
  `level_mouths`, `brush` (`boulder` or `tube`), `dress`. Shaft: `ladder`.
- `"rough": {"cell": 12, "share": 0.23, "seed": 5}` on a tunnel's `polyline` makes it wider here and narrower there; without it the
  passage is as wide all along.
- **A tunnel's line bends like any other**: `"bend": {"way": {"wander": 2, "step": 14, "seed": 5}}` in the refinement, or
  `POST …/sketch/shapes/{id}/bend`, by the modifier's id. Every floor `[x, z, y]` stays with its place.
- Chamber: `floor`, `height`, `cover`, `dress`. Its outline takes `"rough": {"cell": 5, "share": 0.15, "seed": 3}`; without it the
  wall is smooth. `cover` is how many blocks stay over the room, 3 when unstated. With 0 the room may open to the sky, and a
  rough edge can then leave single blocks loose.
- `dress` lays gravel and clay floors, stalactites and ore. State `dress: false` to keep one rock, above all in a clay
  or sand hill.
- A tunnel floor is the ground's top course, so give it a shape of its own with rock or a path set.
- **Symmetry holds.** A cave on one side stands on every image.
- A goal or spawn inside a cave names its `layer`.

**A hall in the side of a mountain reads well with a tunnel as its entrance.** A `tunnel` opens to the sky only where its
roof is thinner than `cover`, so one that ends inside a hall keeps the mountain whole. State `mouth` to open its ends.

**A `chamber` has a flat floor.** A more natural hall is a wide tunnel with the `boulder` brush, points at different
heights and a little `undulation`. Wider also means higher, so keep it under about 9 wide where the roof is thin.

```json
{"id": "way", "op": "tunnel", "brush": "boulder", "cover": 1, "undulation": 2,
 "mask": {"mirror": false, "areas": [{"type": "polyline", "vertices": [[24, 33], [25, 24, 8], [27, 14, 12], [36, 13, 9]], "radius": 3,
   "rough": {"cell": 12, "share": 0.23, "seed": 76}}]}}
{"id": "hall", "op": "tunnel", "brush": "boulder", "cover": 1, "undulation": 1.5,
 "mask": {"mirror": false, "areas": [{"type": "polyline", "vertices": [[15, 13, 8], [21, 12, 11], [28, 13, 12], [35, 13, 9]], "radius": 4,
   "rough": {"cell": 12, "share": 0.3, "seed": 20}}]}}
```

**Look at the mold after carving.** `GET …/render/xray?mold=all` draws only the blocks the carves took away, `upside=true`
turns it over to show the floors, and `?format=text` counts them.

## A built underground

**A polygon with `operation: enclose` is the floor of an underground hall**: the build derives the air, a void round it,
a bedrock ring and one flat roof. State its `floor` and `height`, `clearance` (roof, unstated 13; 3 to 12 for a lower
room), `cover` (1 or 2 deep) and `entries`, each on an edge along x or z with a `width`, and a `rise` of up to 7 for a
flight out.

`no_void`, `added_void`, `openings` and `cores` shape what the floor cannot. Polygons whose floors touch
form one hall, and a piece inside names the layer `enclosure <id>`. It reads as straight corridors and bunkers, where
a modifier gives a natural cave.

## Carved or drawn

**Only a drawn cave can be planted.** A `chamber` or `tunnel` is cut after the paint and has no layer, so it takes no
theme, grass, flowers or trees. A drawn cave is a floor layer and a roof layer.

- On a drawn cave, `layer` goes on every cover, prop, goal and spawn. A prop on a storey without it sinks to the
  lowest one.
- State the roof one course thick with `underside`; a thicker stated floor wins and leaves the ceiling flat.
- Give each cave floor `relief_scope: "hold"`, or the hills above lift it.
- A modifier works on the topmost ground only, so compute cave floor heights in `build-spec.py`.
- Draw only the rock that is left. A `subtract` is compared with shapes on other layers.
- `render/isometric` with `box` cut at roof height is the overview.

A deep cave goal fails `goal near open sky`. Mycelium is not counted as soil by `tree on soil`.

## Routes

`GET /api/openapi/v1.json` (modifier numbers), `GET …/column`, `GET …/section`, `GET …/walk?from=x,z,y`.

## Checks

`cuts it may not make`, `record disagrees`, `island not reached`, `everything reached`.
