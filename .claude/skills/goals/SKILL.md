---
name: goals
description: Monuments, cores, control points, flags, score boxes and spawners: where they stand and how far. Load when placing an objective.
---

# Goals

**A goal's position is a walk.** A route that bends round an island meets the distances as well as a straight one.

## Decide

- A monument or core never stands at the end of a lane: that is what a wool does.
- Goals stand in front of their spawn, off to one side, seen by a defender. Two goals are an east and a west, or a
  front and a back.
- A core is the forward goal, a wool the deep one. A core wants ground all round its casing: a breach near an edge
  ends it at once.
- A board 100 blocks or less across has one destroyable a team.
- Distances of walking (complaints): own spawn 40 to 90, enemy goal 85 to 150, enemy walk 3 to 4 times own walk,
  two goals of a team 35 to 65. A board too small cannot satisfy all of them.

## State it

- Intent: `destroyables`, `cores`, `controlPoints`, `flags`, `scoreBoxes`, `spawners`, `scoreLimit`, `modes`, `shops`.
  Each names its `layer` where ground is stacked; unnamed takes the top.
- A goal's base is the standing level plus `float`; 0 is no goal. `leak` is what happens when a core breaks.
- **An anchor is a whole block `x, z`, never its centre**, and its half turn is `-x-1, -z-1`. A fraction
  names the block it lies in, so `-34.5` is block `-35`.
- **A goal and its partner stand on each other's image**, or `goal mirrored` complains. A pad of odd size cannot be its
  own half turn where the middle of the map is a block edge: give it an even size and an anchor one block before the edge.
- A goal's `name` is plain text with no angle brackets.
- A core and a floating monument stamp a loot chest under themselves; `stampsOff: ["loot"]` leaves it out.
- `goal keeps float` counts plants, thin snow and the chest as air. Where it complains, a block stands under the goal.
- State `build.maxHeight` to set the height players build to; unstated, it is 20 blocks over the mean ground. `ceiling near ground` complains under 20 or over 30.
- The protected square around a goal is 10 blocks each way (with every orbit image): a prop there is declined.
- `GET /objectives/vocabulary` lists designs, dyes and options.

## Capture points

- State every point in `controlPoints`, each with its own `name`: `anchor`, `size` (3 to 15, unstated 7), `shape`
  (`square` or `disc`), `points` a second (unstated 1), `captureTime` (a duration such as `"8s"`, unstated 5) and
  `captureMode` (`hold` or `touch`). State `scoreLimit` with them.
- **Use an even `size` under a half turn.** An odd pad is not its own half turn, and two stated odd pads miss each
  other by a block.

## Routes

`GET …/goals` (how each is found from the spawns), `GET …/walk`, `GET …/preflight`, `GET …/criteria`.

## Checks

`goal spawn ratio`, `goal near own spawn`, `opposing goals apart`, `own goals apart`, `goal behind front`,
`goal on a path`, `goal centred`, `goal near open sky`, `goal seen around`, `goal found early`, `goal stands low`,
`goal under no roof`, `goal outside spawns` and `goal outside wool rooms` (refuse), `goal beside land`,
`goal clear of edge`, `goal over land beside`, `goal keeps float`, `wool monument over ground` (refuses), `monument over plate`, `monument on solid ground`, `monument left to break`, `core lava across`,
`prop in a goal's clearance`, `everything reached`, `spawn off wool way`, `nothing ends the match`.
