# Quicklime (`outlook-quicklime`)

A new design on the idea of Gypsum Reach. World in `maps/dtcm/quicklime`.

## What it is

Two teams, one monument each, at a plaster works on white rock. Gypsum is burnt to plaster, so fire takes the place of the old oasis.

A gorge full of lava cuts each side in two, and a brick bridge of three arches crosses it. The rock turns from white over red to black toward the fire.

The monument stands behind the gorge in the open. North of it bottle kilns stand in a paved yard, south of it a white mesa. Crystals of selenite grow
out of the ground, and a hall under the mesa is full of them.

## How it plays

- The own walk is 45 and 47 blocks, the enemy's 201 and 199.
- The bridge is the short way. The gorge closes at both ends, so a player can also go round it.
- A path goes down either wall to a ledge over the lava, and four stones cross the lava from one to the other.
- A tunnel leads from the western ledge through the crystal hall and out behind the mesa.
- Two islands lie between the sides.

## Techniques

- The ground is one mesh, taken from a height function every two blocks: mesa, ramp, gorge and ledges are terms of it.
- The colour of the rock is a stack of bands by height, so every cut shows the same beds.

## What went wrong

- Crystals that lean touched by edges alone. A step to the side is now taken before the step up.
- Seven props were declined at first, for doors, roads and the edge of the board.
