# The material of a path

## Definition

**A path is a material and masks**, so each of these mixes with the others. They are examples to change, not styles to pick.

## Fields

A `cell` material lays one tone per cell, a `voronoi` material draws cells with seams, and `to` in a `cell` mask is the share of blocks that the rule takes.

## Usage

**Lay a street in three tones** of one colour family: gravel, andesite and cobblestone on hard ground, dirt, coarse dirt and spruce planks on soft.

Example: a street in three tones.

```json material
{"kind": "cell", "seed": 3, "cellSize": 2,
 "palette": [{"kind": "solid", "id": 13}, {"kind": "solid", "id": 1, "data": 5}, {"kind": "solid", "id": 4}]}
```

**Wear a track** with a mask that takes 7 of 10 blocks one by one. On a main road it looks like scattered waste.

```json mask
{"kind": "cell", "seed": 5, "cellSize": 1, "jitter": 0, "to": 0.7}
```

**Lay stepping stones** as the insides of a `voronoi` mask. `from` at 0.3 of `cellSize` covers about 4 blocks in 10, and more leaves smaller stones.

```json mask
{"kind": "voronoi", "seed": 8, "cellSize": 5, "from": 1.5}
```

**Loosen the edge of a road** with two rules on one line: first a wide finish, `radius` 3.5, with a `cell` mask `"to": 0.4`, then the path over it with `radius` 2.

## Check and adjust

Look at the path with `GET /map/{slug}/render/eye?look=x,z`.
