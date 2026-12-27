# Ochregate (`outlook-ochregate`)

Destroy the monument, two teams, half turn about (0, 0). World in `maps/dtm/ochregate`.

## What it is

A town on both walls of an ochre gorge. A river runs at the bottom between two quays, the town stands on two terraces of
different height, and dry moor lies over both. Two bridges cross at two heights: a stone arch from quay to quay and a covered
street from the west terrace up to the east one. A rope bridge hangs high behind the spawn, between two rocks.

Observers start on a small butte of the same beds beside the gorge, in a camp with an acacia, a spyglass and a pillar of rock.

## How it plays

- Each team holds two monuments: one on a square of the east terrace, one on the moor road before the west farm.
- The covered bridge is the short way between them. The stone bridge lies below it, with stairs on both sides.
- A tunnel leads from the west quay to the moor behind the old west square, which stays empty.
- The attackers cross a void of about 28 blocks over a build zone and meet either the river mouth or a terrace street.
- Behind each spawn stands a wall of buttes with a window in it. A goat path climbs to it from the moor road.
- Behind the window one passage leads to a ladder up to the rope bridge, and one down to a hidden hall with a golden apple. The hall
  has a second way out, over a swamp beside the spawn.

## Techniques

- Twelve `butte` modifiers in list order: three wide aprons first, then the rocks, then a crown on two of them. A `tunnel` cuts the window.
- One mesh of 681 points is all the ground. Its points come from a cut across the gorge, stated every four blocks.
- The bridges, windmill, water wheel, crane, boats and stalls are recipes in `made.py`, each looked at with `POST /preview`.
- The caves are `tunnel`, `chamber` and `shaft` without `dress`, and paint rules lay their floors.

- `town_house` in `made.py` draws every house: two storeys with shutters, sills, a chimney and furniture, as a jetty, a balcony or a hall.
- A level yard under each house keeps the ground out of it.
- The beds of the rock follow the land at 60 %. Paint rules on the faces break them with slipped cells and pockets of one colour.
- The skeleton in the hall is quartz stairs and slabs. The swamp is a `crater`, three `pool` fluids and mud laid by paint rules.

## What went wrong

- Sandstone lay under the dirt ways, and scraps of it showed. A stall stood half in a wall.
- The east stair first came down right under the covered bridge, and the moor ramp ran through a house plot.
- The terrace sloped to the stair, since no point of the mesh stood between the two.
- The ladder first hung six blocks over the floor, since its shaft stood in the middle of the room.
