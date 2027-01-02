# Materials and paint rules

## Definition

A material names what the studio lays: one block or a pattern of blocks. A shape states a material in `material`. A paint rule or a theme lays a material on the ground of a map.

## Fields

`GET /terrain/patterns` lists every material kind with each field, type and default.

| kind | lays |
|---|---|
| `solid` | one block, stated by `id` and `data`, or by `name` |
| `banded` | bands of materials along `axis`: `depth`, `inward`, `height` or `slope` |
| `cell`, `voronoi` | irregular cells; a `voronoi` also draws the borders between cells |
| `noise`, `turbulence`, `electric` | a smooth, lumpy or veined field over the ground |
| `checker`, `logChecker` | alternating squares |
| `laidLog`, `wallRun`, `wallDiagonal`, `wallFrame` | patterns on faces |
| `teamTint` | a coloured block in the colour of the owning team |

A `banded` material has a `stack` with `bands` and `ending`. Each band has a `material` and a `thickness`; on the `slope` axis the thickness is in degrees. `ending` is `hold`, `handOver` or `cycle`.

Fields of a paint rule:

| field | effect | default |
|---|---|---|
| `id` | names the rule; unique in the document | required |
| `material` | what the rule lays | none |
| `biome` | the biome of the rule's columns, such as `{"kind": "solid", "id": 35}` | the map's biome |
| `outline` | the ground on which the rule applies | all ground whose shape states no material |
| `masks` | the blocks the rule applies to; all masks must hold | the top block |
| `countsFrom` | `"shape"` starts stripes, checker, noise and places at each shape's low corner, and runs `inward` and the wall patterns along its own edge | `"map"` |
| `recipe` | a block list laid into the walls instead of a `material` (map rules only) | none |
| `every` | how far apart the places of a `recipe` start along a wall | the recipe's width |
| `label` | `path` marks the ground as a path | none |
| `patchFloor` | the smallest number of connected columns the rule lays; 12 is a starting value for a `slope` rule, and a worn path leaves it out | every patch |
| `off` | switches the rule off | `false` |

The rules stand in `paint` of the layout or of the refinement. A rule states a `material`, a `biome` or a `recipe`. Without a `depth` mask or a `side`, a rule lays the top block that is open to the sky.

**A `recipe` is a piece's recipe, drawn as a wall that faces north.** x runs along the wall, y up and z into it, and it turns to fit each other wall. A place takes the whole list or nothing: every face block passes the masks and stands open to air. A `depth` mask with `to` equal to its height keeps it under the edge.

## Usage

**Mix several blocks.** Use a `cell` material with a palette. A `cellSize` of 1 mixes block by block.

Example: gravel and cobblestone on a yard behind a house.

```json material
{"kind": "cell", "seed": 3, "cellSize": 2, "jitter": 50, "warp": 2,
 "palette": [{"kind": "solid", "id": 13}, {"kind": "solid", "id": 4}]}
```

**Lay layers down from the top.** Use a `banded` material. Grass over dirt is one application, and sand over sandstone is another.

Example: one course of grass over two of dirt on a meadow.

```json material
{"kind": "banded", "stack": {"ending": "hold", "bands": [
  {"material": {"kind": "solid", "id": 2}, "thickness": 1},
  {"material": {"kind": "solid", "id": 3}, "thickness": 2}]}}
```

**Change the material with the ground.** Use `axis` `height` to change it by altitude, and `axis` `slope` to change it by steepness.

Example: grass on the flat of a hill and stone on its sides.

```json material
{"kind": "banded", "axis": "slope", "stack": {"ending": "hold", "bands": [
  {"material": {"kind": "solid", "id": 2}, "thickness": 30},
  {"material": {"kind": "solid", "id": 1}, "thickness": 60}]}}
```

**Lay a material on part of the ground.** Use a paint rule with an `outline` and `masks`.

Example: scree on the steep ground inside one rectangle.

```json paint
{"id": "scree", "material": {"kind": "solid", "id": 13},
 "outline": {"type": "rectangle", "min_x": -20, "min_z": -20, "max_x": 20, "max_z": 20},
 "masks": [{"kind": "slope", "from": 30}]}
```

**Reuse one material.** Name it in `refinement.materials` and write `{"use": name}`. Only the refinement reads this form.

## Check and adjust

`POST /terrain/material-preview` draws a material and `POST /terrain/theme-preview` draws a theme. Both accept `?format=png`. `GET /terrain/blocks` lists every block a material may lay, with its colour. The preview draws on grey stone, so judge the fit with `GET /map/{slug}/render/eye`.

The studio refuses a material it cannot read and names the field. `GET /examples?group=material` lists whole examples.
