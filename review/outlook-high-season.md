# High Season (`outlook-high-season`)

A new design on the idea of Halcyon Cays. World in `maps/dtcm/high_season`.

## What it is

Two teams, one monument each, at two beach hotels that share a lagoon. The board is mirrored.

The hotel rises in steps of five storeys, each with a terrace, rooms and a rail of glass, and a ladder leads up to the bar on the roof. Two smaller
houses stand beside it. Its lido lies below, and the monument stands in the middle of the pool where four walks meet.

A reef closes the lagoon. Coral, weed, sponges, boulders and a wreck lie on its bed. Observers stand by a lighthouse.

## How it plays

- The own walk is 39 blocks, the enemy's 161.
- Sandbanks lead to the beach bar in the middle and on to the other beach.
- Hanging bridges go from rock to rock onto the western headland, 12 blocks over the lido.
- The water is the third way, past the villas on stilts and the pier.
- There is no void between the sides.

## Techniques

- All that lies under water is whole blocks, because water leaves a gap round slabs, stairs and fences.
- The things of the reef are placed by a seeded search over the bed, which keeps them off steep ground and off each other.
- The four walks of the pool are shapes at a stated height over the mesh.

## What went wrong

- The first version had no plants. Its masks named `grass`, which is the plant, and the ground is `grass block`.
- The first search was so strict that five corals found a place. It finds 22 on each side now.
- Mesh points gave walks one block under the water. Rectangles of their own settled it.
- The porch had posts in the way kept free before the door, and the whole hotel was declined.
- The picture of the reef is of a copy without water, since the renderer draws water as solid.
