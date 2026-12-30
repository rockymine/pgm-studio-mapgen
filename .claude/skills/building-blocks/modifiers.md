# Modifiers

## Definition

A modifier changes the height of the ground, or carves a space into it, inside an area. The studio applies the modifiers in the order of the list, so a later modifier acts on the result of an earlier one.

## Fields

Every modifier has these fields. A mask area uses the outline types `rectangle`, `polygon`, `ellipse`, `polyline` and `board`.

| field | effect | default |
|---|---|---|
| `id`, `name` | the name in lists and reads | |
| `op` | the operation, see below | required |
| `mask` | `{"areas": […], "mirror": …}`: where it works; `mirror` repeats each area under the map's symmetry | `mirror` `true` |
| `masks` | columns it moves: `blocks` masks with `of` a shape id, `not`, and `parts` `["floor"]` for an enclosure | all columns |
| `off` | switches it off and keeps its numbers | `false` |
| `mode` | `lift` keeps rises only, `cut` keeps falls only | both |
| `soft` | share of the area, in from its rim, over which the change fades | none |
| `seed` | variant of the noise, for `noise`, `gullies`, `warp`, `lumps`, `shatter` and the carves | 1 |

`soft` and `mode` apply to every operation except the carves. Operations that move the ground, with their own fields and defaults:

| op | shape | fields and defaults |
|---|---|---|
| `mound` | hill, highest in the middle | `rise` 8, `power` 1.6, `join` 0 |
| `crater` | bowl to a floor | `floor` 0, `flat` 0, `slope` 1, `melt` 0, `join` 0 |
| `level` | one height, eased outward | `top` median ground, `inner` 1, `outer` 1.5 (1 is the rim of the area) |
| `noise` | roughness | `sizes`: `cell` 12, `octaves` 2, `rise` 1 |
| `ridge` | crest along a line or area | `rise` 8 |
| `butte` | flat top with cliffs | `top` 12 over median, `cliff` 1.5, `talus` 6, `apron` 0.3 |
| `spire` | needle | `top` 20 over median, `taper` 1.6 |
| `scarp` | one side of a line raised | `height` 6, `side` 1, `cliff` 2, `talus` 5, `apron` 0.3 |
| `canyon` | trench with walls | `depth` 12, `bed` 0.35, `wall` 2.5, `ledges` 0 |
| `river` | bed that holds water | `depth` 2, `water` 1, `bank` 4 |
| `road` | graded route | `grade` 0.25, `shoulder` 4 |
| `gullies` | grooves from the middle | `count` 8, `depth` 3, `wander` 0.9, `sharpness` 3 |
| `warp` | ground shifted by noise | `amount` 6, `cell` 24 |
| `profile` | steps out from a line | `steps`, `talus` 0, `apron` 0.3 |
| `coast` | sea over an area | `level` read from the rim, `shelf` 10, `depth` 6, `slope` 0.35 |
| `lumps` | fallen blocks, hummocks | `count` 12, `across` [6, 16], `heights` [2, 5], `stretch` [0.5, 1], `power` 1.8, `angle` random, `rough` none |
| `shatter` | tilted plates with clefts | `cell` 10, `amount` 3, `tilt` 0.25, `gap` 1, `depth` 4, `wander` 3 |

Carves cut after the paint:

| op | carves | fields and defaults |
|---|---|---|
| `tunnel` | passage along a line; each point states its floor, `[x, z, y]` | `cover` 3, `mouth` 0, `brush` `boulder` |
| `chamber` | domed hall under an area | `floor` lowest ground minus `height` and `cover`, `height` 6, `cover` 3 |
| `shaft` | well up to the sky | `floor` 16 under the lowest ground, `ladder` `true` |

`steps` of a `profile` are `{"start", "end", "rise"}` triples, ordered from the line outward.

## Usage

**Raise a hill.** Place a `mound` with an ellipse.

Example: a rise that hides a team's entrance from the other side.

```json modifier
{"id": "hill", "op": "mound", "rise": 9, "soft": 0.3, "mask": {"areas": [
  {"type": "ellipse", "center_x": -20, "center_z": 8, "radius": 12, "radius_z": 9}]}}
```

**Flatten a site.** Place a `level` after the shaping modifiers.

Example: a yard for two houses next to a spawn.

```json modifier
{"id": "yard", "op": "level", "top": 10, "mask": {"mirror": false, "areas": [
  {"type": "ellipse", "center_x": 0, "center_z": 0, "radius": 8}]}}
```

**Keep a shape unmoved.** Add `masks` with its id and `not`.

**Make the ground uneven.** Place a `noise` with a `board` area last.

Example: small irregularities on a meadow.

```json modifier
{"id": "rough", "op": "noise", "mask": {"areas": [{"type": "board"}]},
 "sizes": [{"cell": 12, "octaves": 2, "rise": 1}], "seed": 7}
```

## Surroundings

A modifier leaves out every shape that states a `height_mode`. A shape with `relief_scope` `"hold"` is also left unchanged.

## Check and adjust

`GET /examples?name=modifier-stack` shows a stack of modifiers. `GET /map/{slug}/slopes` and `GET /map/{slug}/column?at=x,z` read the result. A field that an operation does not use raises a complaint.
