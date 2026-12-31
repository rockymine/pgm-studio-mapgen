# Ways and checks

## Definition

**Every way from a spawn to a goal, and between a team's own goals, is read and judged.**

## Fields

`GET /map/{slug}/goals` says how each goal is found from the spawns, control points and flags among them. `walk`, `preflight` and `criteria` are read on the same map.

## Usage

**Keep the ways 4 wide and 3 high**, which `way wide enough` asks. `way climbs little` allows 3 blocks placed at one place. Ask one way with `GET /map/{slug}/walk` and `wide=4&high=3`.

**Where a map means a way to be narrow, a line of the map lifts or changes the rule, and the run's report says why.** `{"id": "way wide enough", "for": ["map"]}` in `dressing.placement` lifts it, and `"least": 2` beside it asks for 2 instead. `way climbs little` takes `most` the same way. A new `id` with `from`, `to`, `via` and `high` states a rule for one way of its own.

## Surroundings

**State `build.maxHeight` to set the height players build to**; unstated, it is 20 blocks over the mean ground, and `ceiling near ground` complains under 20 or over 30. A goal over the build height needs ground or a stair to it, since no block is placed there and `everything reached` finds no way up through open air.

## Check and adjust

The goal checks are `goal spawn ratio`, `goal near own spawn`, `opposing goals apart`, `own goals apart`, `goal behind front`, `goal on a path`, `goal centred`, `goal near open sky`, `goal seen around`, `goal found early`, `goal stands low`, `goal under no roof`, `goal beside land`, `goal clear of edge`, `goal over land beside`, `goal raised as stated`, `monument over plate`, `monument on solid ground`, `monument left to break`, `core lava across`, `piece off goal`, `everything reached`, `spawn off wool way` and `nothing ends the match`.

`goal outside spawns`, `goal outside wool rooms` and `wool monument over ground` refuse.
