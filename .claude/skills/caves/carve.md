# Carve

## Definition

**Caves are the modifiers `tunnel`, `chamber` and `shaft`**, and they cut after the paint.

## Fields

- A tunnel states `cover` (the roof kept, or the sky opens), `mouth` and `brush` (`boulder` or `tube`). A shaft states `ladder`.
- A tunnel point is `[x, z, y]`, `y` the floor there, and the floor runs straight between points. An end without `y` stands on the ground.
- A chamber states `floor`, `height` and `cover`, 3 if not stated. Its `floor` is its first open block, so a piece on it states `"height": {"at": floor}`.

## Usage

**Set the floor with points.** Two points of one height make a level mouth, one lower point a dip, and a floor that rises and falls has a point every 6 to 10 blocks.

**Vary the width with `rough`** on the polyline, such as `{"cell": 12, "share": 0.23, "seed": 5}`, and bend the line with `"bend"` in the refinement or `POST /map/{slug}/sketch/shapes/{shapeId}/bend` by the modifier's id. A chamber's outline takes `rough` too.

**Set a tunnel's `cover` and `mouth` to 0 below a thin roof**, so that the roof stays whole. A tunnel opens to the sky where its roof is thinner than `cover`, and `mouth` opens that many blocks of each end.

**A chamber's `cover` is the blocks kept over the room**, so the room is cut lower. With 0 it may open to the sky, and a rough edge can leave single blocks loose.

Example: a winding tunnel.

```json modifier
{"id": "way", "op": "tunnel", "brush": "boulder", "cover": 1, "seed": 2,
 "mask": {"mirror": false, "areas": [{"type": "polyline", "radius": 3, "rough": {"cell": 12, "share": 0.23, "seed": 76},
   "vertices": [[-30, -10, 4], [-10, 0, 4.5], [10, 4, 3.5], [30, 10, 4]]}]}}
```

**Make a natural hall as a wide tunnel** with the `boulder` brush and points at different heights; a `chamber` has a flat floor. Wider is also higher, so keep it under about 9 wide where the roof is thin.

**Stand a shaft at the wall of a chamber.** Its ladder needs rock behind it, or `ladder reached` complains. Ask `walk` from the floor to the top.

**Ask the way through a cave with `via`**: `GET /map/{slug}/walk?from=spawn&to=enemy%20monument&via=x,z&wide=4&high=3&team=<team>` goes through that place, so a route round the outside cannot count.

## Check and adjust

`GET /map/{slug}/record?format=png&piece=carve&did=removed` draws what the carves took, `upside=true` turns them over to show floors, and `piece=carve:way` asks one carve.
