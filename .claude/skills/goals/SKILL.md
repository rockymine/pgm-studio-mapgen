---
name: goals
description: Monuments, cores, control points, flags, score boxes and spawners: where they stand and how far. Load when placing a goal.
---

# Goals

**A goal's position is a walk.** A route that bends round an island meets the distances as well as a straight one.

## Decide

- A monument or core never stands at the end of a lane: that is what a wool does.
- Goals stand in front of their spawn, off to one side, seen by a defender. Two goals are an east and a west, or a
  front and a back.
- A core is the forward goal, a wool the deep one. A core wants ground all round its casing: a breach near an edge
  ends it at once.
- A board 100 blocks or less across has one monument a team.
- Distances of walking (complaints): own spawn 40 to 90, enemy goal 85 to 150, enemy walk 3 to 4 times own walk,
  two goals of a team 35 to 65. A board too small cannot satisfy all of them.

## State it

- Intent: `destroyables`, `cores`, `controlPoints`, `flags`, `scoreBoxes`, `spawners`, `scoreLimit`, `modes`, `shops`.
  Each names its `layer` where ground is stacked; unnamed takes the top.
- A goal states `height`: `{"over": n}` for n blocks of air under it, or `{"at": y}` for the course of its lowest block. An unstated
  monument is `{"over": 4}`.
- A wool, monument, core or control point states `markerHeight` the same way. Unstated, its marker hangs over the build ceiling.
- A goal stated `at` lays no plate and no chest, and its height is not checked.
- **A monument and a core name a `recipe`** of blocks, from `dressing.recipes` of the layout or the studio's library,
  which `GET /objectives/vocabulary` lists.
- **A monument counts the blocks `materials` names**, any block of the recipe; unstated, the block it holds most of.
  Every other block is trim. It may be any shape, but longer than 4 on a side only as a seal.
- **A core's recipe is its casing and its lava.** It needs lava and obsidian, with the lava closed on the sides and the
  bottom; an open top is fine. The library offers `core-5` (the default), `core-5-open`, `core-4`, `core-6` and `core-7`.
- A core states `height` (unstated `{"over": 6}`) and `leak` (unstated 5). Lava must fall `leak` blocks below it to
  count, so players dig `leak + 1 - over` where that is above 0.
- **A goal's `x` and `z` name a whole block, never its centre**, and its half turn is `-x-1, -z-1`. A fraction
  names the block it lies in, so `-34.5` is block `-35`.
- **A goal and its partner stand on each other's image**, or `goal mirrored` complains. A pad of odd size cannot be its
  own half turn where the middle of the map is a block edge: give it an even size and put it one block before the edge.
- A goal's `name` is plain text with no angle brackets.
- **A monument or core is named by where it sits, or not at all.** `Front` and `Back`, or `East` and `West`; never a place.
  An unnamed monument is "Blue Monument", then "Blue Monument 2". Both teams may use one name, and a copy keeps it, its side
  word turned.
- A flag (`flags`): `posts` (each `x`, `z`, `height` and `turn`, 0 south, the first where it starts), `team` (empty for nobody's), `name`, `color`,
  `pointsRate`, `carrier` (`lowered`, `absorption`, `boost`, `none`), `carrierHearts`, `recoverTime`.
- A flag's `patterns` (each `pattern` code and dye `color`, the first lowest) lie over its dye. A mirrored side swaps left and right.
- A team's flag also takes `net` (the boxes it scores in) and `capture` (`anytime` or `home`).
- A core and a monument stated `over` stamp a loot chest under themselves; `stampsOff: ["loot"]` leaves it out.
- `goal raised as stated` counts plants, thin snow and the chest as air. Where it complains, a block stands under the goal.
- State `build.maxHeight` to set the height players build to; unstated, it is 20 blocks over the mean ground. `ceiling near ground` complains under 20 or over 30.
- **A goal over the build height needs ground or a stair to it.** No block is placed there, so `everything reached`
  finds no way up through open air.
- The protected square around a goal is 10 blocks each way (with every orbit image): a piece there is declined.
- A control point keeps pieces 10 blocks from its `x`, `z` (`piece off goal marker`).
- `GET /objectives/vocabulary` lists designs, dyes and options.

## Control points

- State every point in `controlPoints`, each with its own `name`: `x`, `z`, `size` (3 to 15, unstated 7), `shape`
  (`square` or `disc`), `points` a second (unstated 1), `captureTime` (a duration such as `"8s"`, unstated 5) and
  `captureMode` (`hold` or `touch`). State `scoreLimit` with them.
- **`point named` wants a compass word or a team in the name**: `north`, `south`, `east`, `west`, `centre`, `center`, `middle`,
  `mid`, or a team's id or name. A point with no name is called `Hill` by PGM and fails it.
- **Use an even `size` under a half turn.** An odd pad is not its own half turn, and two stated odd pads miss each
  other by a block.

## Routes

`GET …/goals` (how each is found from the spawns, control points and flags among them), `GET …/walk`, `GET …/preflight`,
`GET …/criteria`. No check judges a control point or flag, so report every team's walk to each.

## Ways

**`way wide enough` wants each way from a spawn to a goal, and between a team's own goals, 4 wide and 3 high.**
`way climbs little` allows 3 blocks placed at one place. Ask the way itself with `GET …/walk` and `wide=4&high=3`.

**Where a map means a way to be narrow, a line of the map lifts or changes the rule, and the run's report says why.**
`{"id": "way wide enough", "for": ["map"]}` in `dressing.placement` lifts it, and `"least": 2` beside it asks for 2
instead. `way climbs little` takes `most` the same way. A new `id` with `from`, `to`, `via` and `high` states a rule for one
way of its own.

## Checks

`goal spawn ratio`, `goal near own spawn`, `opposing goals apart`, `own goals apart`, `goal behind front`,
`goal on a path`, `goal centred`, `goal near open sky`, `goal seen around`, `goal found early`, `goal stands low`,
`goal under no roof`, `goal outside spawns` and `goal outside wool rooms` (refuse), `goal beside land`,
`goal clear of edge`, `goal over land beside`, `goal raised as stated`, `wool monument over ground` (refuses), `monument over plate`, `monument on solid ground`, `monument left to break`, `core lava across`,
`piece off goal`, `everything reached`, `spawn off wool way`, `nothing ends the match`.
`way wide enough` and `way climbs little` (complaints).
