---
name: paths
description: Paint paths and roads between places, and keep them walkable, wandering and clear. Load before drawing a road.
---

# Paths

**A path states where players go.** One that ends nowhere or runs through a building says the board was assembled.

## Decide

- **Draw the routes before the scenery**: spawn door to goal, goal to flank, wool to hub, between places.
- **Every walk the players make has a path**: spawn to front, to the other side, to every wool room.
- **A path wanders.** It need not follow the shortest walk: wind it, split it around a feature, cross water on a
  bridge, take it through a tunnel, fork it to a hut.
- Ideas per place: a village street with side lanes, a ridge path, a causeway over marsh (stated as a bridge, since a road does not cross water), stepping stones over a beck.

## State it

- **A road ends at a goal, a house, a cave mouth, another road or the void.** A junction is an end point of
  every road that meets there. At least half the width of the road
  touches the place, a corner is not enough, and the finding names the nearest one with the blocks between.
- **Run the line of a road onto the place itself.** A road repaints ground and other roads only, so it paves up
  to a pad, a room floor, a house, a boulder or an object and leaves it whole. A recipe labelled `object`
  is a place at its part named `door`.
- **A road to a room without a building ends at the edge of its protection.** It may also run on to the pad.
- **A road ends at an object by reaching the blocks of its `door` part.** The part stands on the ground, since a recipe
  replaces no ground: paving stated as the door is dropped.
- A path also stays 3 blocks from the object's lowest course (`prop back from road`). Let the `door` part reach that far
  past the foot, or paint the last blocks with a rule that has no `label`.
- **A road does not cross water.** Its colour lies on the bed, and the complaint `road stays dry` names the channel or
  pool in its way. Lead the road round a pond, or state a bridge over a river as a recipe labelled
  `bridge`, with piers in the water where it needs them. The road is drawn through under it as one line.
- **The void ends a road only where a build zone begins.** A road to any other edge leads nowhere.
- **An end at the coast is the last block of land.** Put points on block centres (`x + 0.5`): a whole number lies on a
  block's edge, and one image of an end can pass where the other fails.
- A gate or arch over a road keeps each foot 3 blocks off the paving: about 11 wide over a three-wide road.
- **A path is a paint rule with a line and the label `path`**, in `paint` of the refinement or the layout:

```json
{"id": "to-mill", "label": "path", "material": {"kind": "solid", "id": 13},
 "outline": {"type": "polyline", "vertices": [[0.5, 0.5], [18.5, 6.5], [40.5, 2.5]], "radius": 2.5}}
```

- `radius` is half the width. `ends` is `square`, `round` or `tapered`, narrow at both ends and whole in the middle.
- `rough` lets both sides wander, as on a ground line: `{"cell": 8, "share": 0.3}`; absent, they are even.
- **A street players run along is five blocks wide** (`radius` 2.5), a side path three.
- **A line wanders by a bend**: `"bend": {"to-mill": {"wander": 3, "step": 14, "seed": 5}}` in the refinement, or
  `POST …/sketch/shapes/{id}/bend`. About 3 blocks over 14, or 2 on a tight lane.
- **`label` makes it a path**: trees and objects keep 3 blocks off it, snow and plants stay off it, and the path checks judge it.
  A rule without a label is a finish, and anything may stand on it.
- **A placement line keeps things off a plaza that is no path**, naming the rule by its id with `not` and no `side`:
  `{"id": "plaza stays open", "for": ["tree", "boulder", "object", "chest", "flora"], "masks": [{"kind": "blocks", "of": "plaza", "not": true}]}`
  in `dressing.placement`.
- **A path on a cave's floor or under a bridge** needs a mask, since a rule lays the top block:
  `{"kind": "blocks", "blocks": ["air"], "side": "above"}` lays every floor with air over it, and `height` beside it picks the storey.
- **A mask spares what the line crosses**: `{"kind": "blocks", "of": "plaza", "not": true}`.
- A `path` place kind paints a secondary path; a `road` place is laid through the ground.

## Looks

**These are examples to change, not styles to pick.** A path is a material and masks, so each of them mixes with the others.

- **A street in three tones**: one tone laid a third each. Gravel, andesite and cobblestone on hard ground; dirt, coarse dirt and
  spruce planks on soft.
  `"material": {"kind": "cell", "seed": 3, "cellSize": 2, "palette": [{"kind": "solid", "id": 13}, {"kind": "solid", "id": 1, "data": 5}, {"kind": "solid", "id": 4}]}`
- **A worn track**: a mask that takes 7 of 10 blocks, one by one.
  `{"kind": "cell", "seed": 5, "cellSize": 1, "jitter": 0, "to": 0.7}`. It reads as litter on a main road.
- **Stepping stones**: the insides of a Voronoi pattern, with the ground in the seams.
  `{"kind": "voronoi", "seed": 8, "cellSize": 5, "from": 1.5}`. `from` at 0.3 of `cellSize` covers about 4 blocks in 10; more leaves smaller stones.
- **A road with a loose edge**: two rules on one line. First a wide finish, `radius` 3.5, with a `cell` mask `"to": 0.4`, then the path over it, `radius` 2.

## Routes

`PUT /map/{slug}/sketch`, `GET /map/{slug}/path?id=` (walk a path along its line),
`GET /map/{slug}/walk?from=x,z&to=x,z`.

## Checks

`path level across`, `path walked along`, `road keeps its width` (two thirds of the stated width stay free beside a boulder, house or object), `path outside buildings`,
`road ends at place`, `prop back from road` (a tree or an object keeps 3 blocks off paving), `stroke laps itself`,
`goal on a path`, `road cut by a building`.

**What a tree or an object keeps from paving is a placement line.** `GET /api/examples`, group `placement`, lists it,
and a map states its own in the `placement` list of `dressing`.

## Watch for

- A bend moves the ground a path keeps clear: read pre-flight again after it.
- A path drawn as a polygon has no line, so the checks along a line are silent for it.
- A later rule paints over a path. Write the paths last in the list.
