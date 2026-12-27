# Ochregate (`outlook-ochregate`)

Destroy the monument, two teams, half turn about (0, 0). World in `maps/dtm/ochregate`.

## What it is

A town on both walls of an ochre gorge. A river runs at the bottom between two quays, the town stands on two terraces of
different height, and dry moor lies over both. Three bridges cross at three heights: a stone arch from quay to quay, a covered
street from the west terrace up to the east one, and a rope bridge from moor to moor over the roofs.

## How it plays

- Each team holds two monuments, one on each terrace, on an open square.
- The covered bridge is the short way between them. The stone bridge lies below it, with stairs on both sides.
- The rope bridge sees both squares and gives a drop onto the roofs.
- A tunnel leads from the west quay to the moor behind the west square.
- The attackers cross a void of about 28 blocks over a build zone and meet either the river mouth or a terrace street.
- Behind each spawn stands a wall of buttes with a window in it. Nothing is played there.

## Techniques

- Twelve `butte` modifiers in list order: three wide aprons first, then the rocks, then a crown on two of them. A `tunnel` cuts the window.
- One mesh of 681 points is all the ground. Its points come from a cut across the gorge, stated every four blocks.
- The bridges, windmill, water wheel, crane, boats and stalls are recipes in `made.py`, each looked at with `POST /preview`.
- A `placement` line with empty `masks` lets the rope bridge hang over houses.

- `town_house` in `made.py` draws every house: two storeys with shutters, sills, a chimney and furniture, as a jetty, a balcony or a hall.
- A level yard under each house keeps the ground out of it.
- The beds of the rock follow the land at 60 %.

## What went wrong

- Sandstone lay under the dirt ways, and scraps of it showed. A stall stood half in a wall.
- The east stair first came down right under the covered bridge, and the moor ramp ran through a house plot.
- The terrace sloped to the stair, since no point of the mesh stood between the two.
- The rope bridge sagged into a roof once its spacing was lifted. A flatter rope cleared it.
