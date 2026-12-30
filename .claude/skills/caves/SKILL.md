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
- Tunnel: `cover` (roof kept or it opens to the sky), `mouth`, `brush` (`boulder` or `tube`). Shaft: `ladder`.
- **A tunnel's points say how it goes up and down.** A point is `[x, z, y]`, `y` the floor there, and the floor runs straight
  between two points. An end without `y` stands on the ground there. Two points of one height make a level mouth, one lower
  point a dip, and a floor that rises and falls has a point every 6 to 10 blocks.
- `"rough": {"cell": 12, "share": 0.23, "seed": 5}` on a tunnel's `polyline` makes it wider here and narrower there; without it the
  passage is as wide all along.
- **A tunnel's line bends like any other**: `"bend": {"way": {"wander": 2, "step": 14, "seed": 5}}` in the refinement, or
  `POST …/sketch/shapes/{id}/bend`, by the modifier's id. Every floor `[x, z, y]` stays with its place.
- Chamber: `floor`, `height`, `cover`. Its outline takes `"rough": {"cell": 5, "share": 0.15, "seed": 3}`; without it the
  wall is smooth. `cover` is how many blocks stay over the room, 3 when unstated. With 0 the room may open to the sky, and a
  rough edge can then leave single blocks loose.
- **The `floor` of a chamber is its first open block.** A piece that stands on it states exactly that height, as
  `"height": {"at": floor}`.
- **A shaft into a chamber stands at the chamber's wall.** Its ladder needs rock behind it, so in the middle of a room it ends at
  the ceiling, and `ladder reached` says so. Ask `walk` from the floor to the top.
- **A way through a cave is asked with `via`.** `GET …/walk?from=spawn&to=enemy%20monument&via=x,z&wide=4&high=3&team=<team>`
  goes through that place, so a route round the outside cannot stand in for the cave. Where the cave is 4 wide the answer
  says `4 of 4 wide`.
- **A carved cave is bare.** Paint rules dress it, and one hill of clay or sand is kept as it is by stating none.
- A tunnel floor is the ground's top course, so give it a shape of its own with rock or a path set.
- **Symmetry holds.** A cave on one side stands on every image.
- A goal or spawn inside a cave names its `layer`.

**A hall in the side of a mountain reads well with a tunnel as its entrance.** A `tunnel` opens to the sky only where its
roof is thinner than `cover`, so one that ends inside a hall keeps the mountain whole. State `mouth`, a number of blocks, to open
that much of each end.

**A `chamber` has a flat floor.** A more natural hall is a wide tunnel with the `boulder` brush, points at different
heights. Wider also means higher, so keep it under about 9 wide where the roof is thin.

```json
{"id": "way", "op": "tunnel", "brush": "boulder", "cover": 1, "seed": 2,
 "mask": {"mirror": false, "areas": [{"type": "polyline", "radius": 3, "rough": {"cell": 12, "share": 0.23, "seed": 76},
   "vertices": [[24, 33, 8], [24.6, 27, 8.3], [25, 23.9, 7.1], [27.1, 14, 13.9], [31.6, 12.6, 10.8], [35.9, 13, 7],
     [43.2, 15.8, 12.2], [45.9, 17.9, 12.4], [50, 25.5, 8.8], [52, 31, 8]]}]}}
{"id": "hall", "op": "tunnel", "brush": "boulder", "cover": 1, "seed": 5,
 "mask": {"mirror": false, "areas": [{"type": "polyline", "radius": 4, "rough": {"cell": 12, "share": 0.3, "seed": 20},
   "vertices": [[15, 13, 8], [21, 12, 10.5], [28, 13, 13.5], [35, 13, 8.8], [40, 13, 9]]}]}}
```

**Look at what the carves took after carving.** `GET …/record?format=png&piece=carve&did=removed` draws those blocks, and
`upside=true` turns them over to show the floors. Without `format` the same words count them; `piece=carve:way` asks
one carve.

## Dress it

**Six paint rules on `"of": "carve"` give gravel floors, mushrooms, hanging stone and ore.** The example `dressed-cave`
of `GET /api/examples` states them. They go first in `paint`, and `"of": "<modifier id>"` keeps one to a single cave.

| Rule | Lays | Where |
|---|---|---|
| ore | coal 3 to iron 2, 2 % | stone round the cave |
| floor | gravel 2, andesite, clay, cobble | the block under the cave's air |
| mushrooms | brown 3 to red 2, 1.5 % | air on the floor, rock within 16 above |
| stones | a stone block, 4 % | air under the roof, floor more than 4 below |
| tips | cobble wall | air under a stone |
| short-tips | cobble wall, 2 % | air under the roof, floor more than 3 below |

**A look of your own is the same rules with other blocks and masks.** A `blocks` mask `"of": "carve"` with `side` `above`
is a floor, `below` a ceiling, `beside` a wall and `around` all three, and a `cell` mask's `to` is the share taken.

A sandstone cave, sand underfoot and cut sandstone hanging:

```json
{"id": "sand-walls", "material": {"kind": "solid", "id": 24, "data": 0},
 "masks": [{"kind": "blocks", "of": "carve", "side": "around"}]}
{"id": "sand-floor", "material": {"kind": "solid", "id": 12, "data": 0},
 "masks": [{"kind": "blocks", "of": "carve", "side": "above", "blocks": ["air"]}]}
{"id": "sand-stalactites", "material": {"kind": "solid", "id": 24, "data": 2},
 "masks": [{"kind": "blocks", "blocks": ["air"]}, {"kind": "blocks", "of": "carve"},
   {"kind": "blocks", "of": "ground", "side": "above"},
   {"kind": "cell", "seed": 11, "cellSize": 1, "jitter": 0, "rise": 1, "to": 0.05}]}
```

A mossy cave, mossy walls, moss on the floor and vines of leaves under the roof. State the wall rule first:

```json
{"id": "moss-walls", "material": {"kind": "cell", "seed": 2, "cellSize": 3, "jitter": 1, "warp": 0, "rise": 1,
   "palette": [{"kind": "solid", "id": 48, "data": 0}, {"kind": "solid", "id": 4, "data": 0}]},
 "masks": [{"kind": "blocks", "of": "carve", "side": "around"}]}
{"id": "moss-floor", "material": {"kind": "solid", "id": 2, "data": 0},
 "masks": [{"kind": "blocks", "of": "carve", "side": "above", "blocks": ["air"]}]}
{"id": "moss-leaves", "material": {"kind": "solid", "id": 18, "data": 4},
 "masks": [{"kind": "blocks", "blocks": ["air"]}, {"kind": "blocks", "of": "carve"},
   {"kind": "blocks", "of": "ground", "side": "above"},
   {"kind": "blocks", "of": "ground", "side": "below", "within": 3, "not": true},
   {"kind": "cell", "seed": 12, "cellSize": 1, "jitter": 0, "rise": 1, "to": 0.12}]}
```

**A rule without an `outline` passes over ground whose shape states a material of its own.** Give it an outline to paint
that ground too.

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
theme, grass, flowers or trees, only paint rules on `carve`. A drawn cave is a floor layer and a roof layer.

- On a drawn cave, `layer` goes on every cover, piece, goal and spawn. A piece on a storey without it sinks to the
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
