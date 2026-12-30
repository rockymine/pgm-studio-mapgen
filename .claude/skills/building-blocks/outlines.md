# Outlines

## Definition

An outline is a drawn area on the ground. Shapes, paint rules, modifier areas and fluids state outlines with the same fields.

## Fields

`type` selects the form. Coordinates are x and z in blocks.

| type | fields | notes |
|---|---|---|
| `rectangle` | `min_x`, `min_z`, `max_x`, `max_z` | `max_x` and `max_z` are one past the last block |
| `ellipse` | `center_x`, `center_z`, `radius`, `radius_z`, `turn` | `radius_z` is optional; the default is `radius` |
| `polygon` | `vertices`, `controls` | three or more points; `controls` curves an edge |
| `polyline` | `vertices`, `radius`, `ends` | two or more points; `radius` is the reach to each side; `ends` is `square` (default), `round` or `tapered` |
| `map` | none | all ground; a modifier area only |
| `point` | `vertices` | one spot, the first vertex; a place only |

A paint rule accepts `rectangle`, `ellipse`, `polygon` and `polyline`. A modifier area also accepts `map`. A paint rule can state `{"of": id}` in place of a drawn outline, with the id of a modifier or a place.

`rough` makes an edge irregular. `cell` is the width of the widest bump in blocks, `share` is how far the edge moves, from 0 to 0.5, and `seed` selects the variant (default 0).

## Usage

**Lay a material along a line.** State a polyline in the `outline` of a paint rule.

Example: a dirt track across open ground.

```json paint
{"id": "track", "material": {"kind": "solid", "id": 3, "data": 1},
 "outline": {"type": "polyline", "vertices": [[-28, -10], [2, 4], [28, -2]], "radius": 2}}
```

**Give a line an irregular edge.** Add `rough`. A starting value is a `cell` of 5 and a `share` of 0.25. Other applications are a shore and a patch of worn ground.

Example: the edge of a path that players have worn.

```json outline
{"type": "polyline", "vertices": [[-20, 0], [20, 6]], "radius": 3,
 "rough": {"cell": 5, "share": 0.25, "seed": 3}}
```

**Paint the ground of a modifier.** State `{"of": id}` as the outline. The rule then follows the modifier if the modifier is moved.

**Bend one edge of a shape.** Call `POST /map/{slug}/sketch/shapes/{shapeId}/bend`. The example `bend-one-edge` shows the body.

## Check and adjust

`GET /examples?group=outline` lists whole examples. `GET /map/{slug}/render/eye?look=x,z` shows the ground from the height of a player.

If a rectangle covers one block less than expected on one side, check `max_x` and `max_z`. The last block is one less than each value.
