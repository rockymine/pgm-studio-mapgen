# Olive Ford (`sonnet56-olive-ford`)

Capture the flag, two teams, half turn about (0, 0). World in `maps/ctf/olive_ford`.

## What it is

A savanna village among olive trees, cut by a river. Each team island holds, from back to front: three one-storey
cottages (one of them the spawn hall), the river with a plank bridge, the flag meadow, and the front over a
32-block void that the teams build across. A three-walled olive press stands east of the flag meadow, a knoll with
trees west of it.

## How it plays

- A defender walks 44 blocks from spawn to the flag and crosses their own bridge to get there.
- An attacker walks 129 blocks, placing 32 to cross the void, and meets the meadow, the press or the knoll first.
- The attacker takes the flag without crossing the river. The capture is at their own post, so the carrier goes
  back over the void.
- The river has one bridge and a dry strip about 4 to 5 blocks wide past each end. A player can also swim it.

## Techniques

- The bridge is three layers in one thing: deck, fence rails with end posts, stone piers.
- The road over it is a stroke of its own in the deck's planks, so it reads as one bridge.
- The press is a `thing` on `seat: "ground"` with its floor as a layer of its own, level with the ground.
- Paint: one slope-banded theme and one paint rule that lays dirt patches by noise.

## What went wrong

- The first bridge was twelve courses thick, because `height` is a thickness over `floor`.
- The first spawn faced the river, and its kept-clear lane left 146 columns of the river dry. The door faces west now.
- The flag post has no structure round it; a player finds it by the banner and the road.
