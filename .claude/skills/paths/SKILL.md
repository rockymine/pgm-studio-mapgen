---
name: paths
description: Paint paths and roads between places, and keep them walkable, wandering and clear. Load before drawing strokes.
---

# Paths

**A path states where players go.** One that ends nowhere or runs through a building says the board was assembled.

## Decide

- **Draw the routes before the scenery**: spawn door to goal, goal to flank, wool to hub, between places.
- **Every walk the players make has a path**: spawn to front, to the other side, to every wool room.
- **A path wanders.** It need not follow the shortest walk: wind it, split it around a feature, cross water on a
  bridge, take it through a tunnel, fork it to a hut.
- Ideas per place: a village street with side lanes, a ridge path, a causeway over marsh (stated as an object, since a road does not cross water), stepping stones over a beck.

## State it

- **A road ends at an objective, a house, a cave mouth, another road or the void.** A junction is an end point of
  every road that meets there. At least half the width of the road
  touches the place, a corner is not enough, and the finding names the nearest one with the blocks between.
- **Run the line of a road onto the place itself.** A road repaints ground and other roads only, so it paves up
  to a pad, a room floor, a house, a boulder or an object and leaves it whole. A recipe labelled `object`
  is a place at its part named `door`.
- **A road to a room without a building ends at the edge of its protection.** It may also run on to the pad.
- **A road ends at an object by reaching the blocks of its `door` part.** The part stands on the ground, since a recipe
  replaces no ground: paving stated as the door is dropped.
- A road that claims ground also stays 3 blocks from the object's lowest course (`prop back from road`). Let the `door`
  part reach that far past the foot, or state `claimsGround: false` on the road.
- **A road does not cross water.** The complaint `road stays dry` names the water and the blocks of the road
  that were not placed on it. Lead the road round a pond, or state a bridge over a river as a recipe labelled
  `object`, with a part named `door` at each end for the roads to end at and piers in the water where it needs them.
- **The void ends a road only where a build zone begins.** A road to any other edge leads nowhere.
- **An end at the coast is the last block of land.** Put points on block centres (`x + 0.5`): a whole number lies on a
  block's edge, and one image of an end can pass where the other fails.
- A gate or arch over a road keeps each foot 3 blocks off the paving: about 11 wide over a three-wide road.
- A `stroke` prop: `points`, `radius`, `style`, `pave` (a material), `claimsGround`, `wander` (0 to 8),
  `wanderLength` (4 to 64, unstated 16).
- **A street players run along is five blocks wide** (`radius` 2.5), a side path three.
- **Solid, one tone laid a third each** (a `cell`): dirt, coarse dirt and spruce planks on soft
  ground; gravel, andesite and cobblestone on hard. `worn` and `rough` read as litter.
- Wander about 3 blocks over a bend of 14, or 2 on a tight lane.
- A stroke takes five styles; `stones` draws stepping stones. A pave answers only the surface axis, so banding a
  path takes two strokes. Only `worn` reads `coverage`.
- A plaza or a river shore is no road: state it as a paint rule with an `outline` or a `near` (`painting`).
- A `path` place kind paints a secondary path; a `road` place is laid through the ground.

## Routes

`POST /map/{slug}/sketch/props`, `GET /terrain/stroke-styles`, `GET /map/{slug}/stroke` (walk a stroke),
`GET /map/{slug}/walk?from=x,z&to=x,z`.

## Checks

`path level across`, `path walked along`, `road keeps its width` (two thirds of the stated width stay free beside a boulder, house or object), `stroke outside buildings`,
`road ends at place`, `road standoff` (a tree or an object keeps 3 blocks off paving), `stroke laps itself`,
`goal on a path`, `road cut by a building`.

## Watch for

- A wandering path moves the ground it claims: read pre-flight again after adding `wander`.
- A stroke ignores `layer` and repaints the top of what it crosses. It stops only at `keepClear` and stamped blocks,
  so mark a covered floor with a shape instead.
