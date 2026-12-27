# Glowmere (`outlook-glowmere`)

Capture the wool, two teams, half turn about (0, 0). World in `maps/ctw/glowmere`.

## What it is

Each half is a cave of giant glowing mushrooms under a lid of rock, and a meadow grows on the lid. Three pillars hold it.
Light falls through a hole over a lake, through a smaller one near the mouth and through the hatch where the way comes up.

## How it plays

- One wool lies in the cave, 55 blocks from its own spawn. The other lies on the meadow.
- A defender walks 129 blocks to the meadow, round the west wall and out of the hatch.
- An attacker walks 178 blocks to the cave wool and places 33. The meadow is 175 blocks away with 59 placed, or 293 with 24.
- The mouths of the two caves face each other, and so do the edges of the two meadows.

## Techniques

- The cave is one mesh of 677 points, its pillars and walls included.
- The lid is a layer with an `underside`. Its `undulation` hangs the ceiling in drips.
- Paths in the cave are shapes with a theme of their own, since paint does not reach ground under a lid.

## What went wrong

- One ring of points was in the wrong order and closed the mouth of the cave.
- The spawn stood on two courses of cobblestone with a step at every way out. A room takes the highest ground in its region as
  its floor, and the back of the region lay on the foot of the cave wall.
