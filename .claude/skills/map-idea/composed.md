# Composed maps

## Definition

**Take a composed arrangement, then make it a place.** The composer knows the hub, spawn, wool approaches, front line and mid band, and draws one flat storey of rectangles. It composes capture maps for two teams, never destroy maps.

## Fields

`GET /compose?players=&symmetry=&hub=&front=&wools=` pages the library, and `POST /compose/map` makes a map and answers its slug. Hubs are `ring`, `bar`, `double-hole`, `twin`, `P`, `G` or `single`; fronts `twin`, `single`, `bar` or `none`; wools `i`, `l`, `donut`, `u`, `h` or `clamp`.

## Usage

**Know what it does not do**: it does not tier the ground, draw curves, add layers, build a defender bridge or balance the two wools. It places walls on the wool approaches, so read them before adding one.

**Adapt in this order.**

1. Read the walk from the attacking spawn to each wool and fix a ratio over about 1.2.
2. Deform the footprint point by point and bend the coast (`ground`). Keep the holes, which players go round; redraw a `subtract` to change one. A slightly irregular layout is seen as grown, while the build zone stays flat.
3. Check every gap a move opens: at least 16 blocks by a goal or spawn.
4. Keep wool rooms with two faces on void, and no ground past a wall's ends.
5. Add the middle and the defender's bridge (`walls-and-crossings`), the storeys and landmarks (`objects`), then shape part of it and hold the rest flat.
6. Paint last (`painting`), since a map that is only painted looks like every other.

**Store the intent before placing pieces**, then ask `POST /map/{slug}/sketch/placement` where each may stand.

## Check and adjust

`GET /map/{slug}/walk` reads the ratio again after each change.
