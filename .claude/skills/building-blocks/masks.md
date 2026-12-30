# Masks

## Definition

A mask is a condition for a block. A paint rule places material only on blocks that meet all its masks. Placement lines and the build record also use masks.

## Fields

`masks` is a list. Each mask has a `kind`.

| kind | condition | fields |
|---|---|---|
| `depth` | position in the column; 1 is the top block | `from`, `to` |
| `height` | y of the block; for a rule on a house, courses above its floor | `from`, `to` |
| `slope` | slope of the ground in degrees | `from`, `to` |
| `blocks` | a given block at or near the position | second table |
| `cell` | random value from 0 to 1 per block or cell | `from`, `to`, `cellSize`, `jitter`, `warp`, `rise`, `seed` |
| `noise` | patches with smooth edges, value from 0 to 1 | `from`, `to`, `scale`, `octaves`, `rise`, `seed` |
| `turbulence` | patches in round lumps | as `noise` |
| `electric` | thin lines | as `noise` |
| `voronoi` | distance to the border between two cells, in blocks | `from`, `to`, `cellSize`, `rise`, `seed`; `to` 1 draws cracks |
| `checker` | squares of value 0 and 1 | `from`, `to`, `cellSize` |
| `stripes` | position across a stripe period, value from 0 to 1 | `from`, `to`, `cellSize`, `angle` |

`from` and `to` are optional inclusive limits.

Defaults: `cellSize` 1 for `cell`, `jitter` 100 with a `cellSize` and 0 without, `warp` 0, `angle` 0, `octaves` 2, `rise` 0 (the same at every height), `seed` made from the rule's `id` and the mask's position. `voronoi`, `checker` and `stripes` require `cellSize`, and a noise requires a `scale` of at least 2.

Fields of the `blocks` mask:

| field | effect | default |
|---|---|---|
| `blocks`, `groups` | names of blocks or block groups to find; `water` and `lava` mean still and flowing | any block |
| `of` | limits the mask to the blocks of one piece or shape (its id, dug blocks included), a painted rule, or a kind | the whole map |
| `parts` | limits `of` to named parts, such as `wall` of a house or `floor` of an enclosure | all parts |
| `side` | where the block is searched: `at`, `above`, `below`, `beside` (same height), `around` (all directions), `across` (horizontal distance at any height) | `at` |
| `within` | search distance in blocks; `beside` and `around` 1 to 8, `above` and `below` 1 to 16, `across` 0 to 16 | 1 |
| `not` | inverts the mask | `false` |

A `blocks` mask names `blocks`, `groups` or `of`. `across` needs `of` and accepts no `blocks` or `groups`. Kind words for `of` include `shape`, `modifier`, `fluid`, `path`, `enclosure`, `carve`, `room`, `tree`, `boulder`, `house`, `object`, `cloud`, `wall`, `spawn` and `woolRoom`. With `across`, `of` also accepts region words, such as `"of": "spawn ground"` or `"of": "kept clear"`.

`void` with `side` `beside` finds a column with no block.

## Usage

To restrict a material to a type of ground, add one mask for each property: slope, height and distance to other blocks.

Example: gravel patches on a steep, low hillside.

```json masks
[{"kind": "slope", "from": 25}, {"kind": "height", "to": 20},
 {"kind": "noise", "scale": 8, "from": 0.5, "seed": 4}]
```

For bare rock near the peak, change the material and replace `to` with `from` in the height mask.

To paint the ground around a piece, use `of` with `"side": "around"`, and add a `depth` mask with `"to": 1` to paint the surface only. The area follows the position of the piece.

Example: a gravel yard, 3 blocks wide, around a house with the id `mill`.

```json masks
[{"kind": "blocks", "of": "mill", "side": "around", "within": 3},
 {"kind": "depth", "to": 1}]
```

Other applications are sand around a pond and dirt around a trunk.

To exclude blocks, a piece, a kind of piece or a painted area from a pattern, add a `blocks` mask with `"not": true`.

Example: a track that ends at the gravel yard.

```json mask
{"kind": "blocks", "of": "mill", "side": "around", "within": 3, "not": true}
```

To lay a pattern over a material, add a second paint rule with its own mask. Do not nest the pattern inside the material, as the example `veined-rock` shows.

To add detail to a finished building, select a part with `of` and `parts`, and limit it with `height` and `noise` masks, such as moss on the lowest courses of a wall.

```json masks
[{"kind": "blocks", "of": "mill", "parts": ["wall"]}, {"kind": "height", "to": 2},
 {"kind": "noise", "scale": 4, "from": 0.5, "seed": 2}]
```

A noise `from` of 0.49 lays about half the ground, 0.6 a third and 0.78 under a tenth.

## Check and adjust

To preview what masks select, request `GET /map/{slug}/record?did=stands&masks=[…]&format=png`.

| problem | correction |
|---|---|
| A rule places nothing | Remove the masks one at a time to find the one that excludes all blocks. Under a bridge, `depth` starts at the bridge. |
| The rule does not paint a shape that has its own material | Add an `outline` to the rule. |
| The result is scattered single blocks | Increase `scale` or `cellSize`, or set `patchFloor` in the rule. |
| The border is straight | Add a `noise` mask. |
